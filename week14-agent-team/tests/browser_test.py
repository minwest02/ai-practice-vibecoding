#!/usr/bin/env python3
"""QA 브라우저 시나리오 테스트 (Playwright). 실제 AI 대신 /api/* 응답을 가짜로 바꿔 끼운다.
실행: python3 tests/browser_test.py   (serve.py를 임시 포트로 띄워 테스트)
"""
import json
import sys
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import serve  # noqa: E402

PDFJS = Path('/opt/npm-tools/node_modules/pdfjs-dist/build')  # CDN 대신 로컬 pdf.js (네트워크 없는 테스트 환경)
OUT = ROOT / 'docs'
results = []


def check(name, cond):
    results.append((name, bool(cond)))
    print(('  ✓ ' if cond else '  ✗ ') + name)


def route_cdn(page):
    def handler(route):
        name = 'pdf.worker.min.mjs' if 'worker' in route.request.url else 'pdf.min.mjs'
        route.fulfill(path=str(PDFJS / name), content_type='text/javascript')
    page.route('https://cdn.jsdelivr.net/**', handler)


def fake_ai(page, replies, health_key=True, fail=None):
    page.route('**/api/health', lambda r: r.fulfill(json={'proxy': True, 'key': health_key, 'model': 'test'}))
    calls = []

    def chat(route):
        body = json.loads(route.request.post_data)
        calls.append(body)
        if fail:
            return route.fulfill(status=fail[0], json={'error': fail[1]})
        route.fulfill(json={'content': replies[min(len(calls) - 1, len(replies) - 1)]})
    page.route('**/api/chat', chat)
    return calls


def main():
    serve.ENV = {}
    httpd = ThreadingHTTPServer(('127.0.0.1', 0), serve.Handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{httpd.server_address[1]}'
    with sync_playwright() as p:
        b = p.chromium.launch()

        print('[공감 다이어리 — AI 모드]')
        pg = b.new_page(viewport={'width': 760, 'height': 1000})
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        calls = fake_ai(pg, ['```json\n{"emotion":"뿌듯함","intensity":5,"message":"3주 동안 정말 애썼어요. 무사히 끝낸 자신을 마음껏 칭찬해 주세요.","tip":"오늘은 좋아하는 음식으로 스스로에게 상을 주세요."}\n```'])
        pg.goto(base + '/')
        pg.wait_for_function("document.getElementById('mode').textContent.includes('AI')")
        pg.fill('#text', '3주 동안 준비한 발표를 무사히 끝냈다!')
        pg.click('#analyze')
        pg.wait_for_selector('#resultCard:not([hidden])')
        check('코드 블록에 싸인 JSON 답도 파싱해 감정 표시', pg.inner_text('#rEmotion') == '뿌듯함')
        check('세기 5 → 막대 100%', pg.eval_on_selector('#rBar', 'e => e.style.width') == '100%')
        check('시스템 프롬프트와 일기가 함께 전송', calls[0]['messages'][0]['role'] == 'system' and '발표' in calls[0]['messages'][1]['content'])
        check('요청에 API 키가 없음 (키는 서버가 붙임)', 'sk-' not in json.dumps(calls))
        check('기록 목록에 저장', pg.locator('.entry').count() == 1)
        pg.screenshot(path=str(OUT / 'diary.png'), full_page=True)
        pg.reload()
        pg.wait_for_selector('.entry')
        check('새로고침 후에도 기록 유지', pg.locator('.entry').count() == 1)
        check('콘솔 오류 없음', not errors)
        pg.close()

        print('[공감 다이어리 — 오류·오프라인·위기 문구]')
        pg = b.new_page(viewport={'width': 390, 'height': 844})
        fake_ai(pg, [], fail=(429, '요청 한도를 넘었습니다.'))
        pg.goto(base + '/')
        pg.fill('#text', '내일 시험인데 너무 걱정되고 긴장된다')
        pg.click('#analyze')
        pg.wait_for_selector('#resultCard:not([hidden])')
        check('429 오류 → 오프라인 분석으로 대체', pg.inner_text('#rEmotion') == '불안' and '요청 한도' in pg.inner_text('#rSource'))
        check('일반 일기에는 상담 안내 숨김', pg.is_hidden('#care'))
        pg.fill('#text', '요즘 다 그만두고 사라지고 싶다')
        pg.click('#analyze')
        pg.wait_for_function("!document.getElementById('care').hidden")
        check('위기 표현에는 109 상담 안내 표시', '109' in pg.inner_text('#care'))
        pg.click('.chip >> text=불안')
        check('감정 필터', pg.locator('.entry').count() == 1)
        pg.screenshot(path=str(OUT / 'diary_mobile.png'), full_page=True)
        pg.close()

        pg = b.new_page()
        pg.route('**/api/health', lambda r: r.fulfill(json={'proxy': True, 'key': False}))
        pg.goto(base + '/')
        pg.wait_for_function("document.getElementById('mode').textContent.includes('오프라인')")
        pg.fill('#text', '친구 덕분에 힘든 하루를 버텼다. 정말 고맙다')
        pg.click('#analyze')
        pg.wait_for_selector('#resultCard:not([hidden])')
        check('키 없음 → 오프라인 분석 (감사)', pg.inner_text('#rEmotion') == '감사')
        pg.close()

        print('[PDF 요약 AI]')
        pg = b.new_page(viewport={'width': 900, 'height': 1100})
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        route_cdn(pg)
        calls = fake_ai(pg, ['- 생성형 AI는 개념 설명·문제 연습·요약·디버깅에 쓸 수 있는 학습 도우미다.\n- 역할·맥락·형식을 담은 프롬프트로 요청하고 답을 다듬는다.\n- 사실은 반드시 검증하고 AI 사용 사실을 밝힌다.'])
        pg.goto(base + '/index_pdf.html')
        pg.set_input_files('#file', str(ROOT / 'sample_ai_study_guide.pdf'))
        pg.wait_for_function("!document.getElementById('run').disabled")
        check('2쪽 PDF 추출', pg.inner_text('#iPages') == '2')
        pg.click('label[for=m-brief]')
        pg.click('#run')
        pg.wait_for_selector('#resultCard:not([hidden])')
        check('간단 요약 모드 프롬프트(3줄) 전송', '3줄' in calls[0]['messages'][1]['content'])
        check('추출한 원문이 프롬프트에 포함', '환각' in calls[0]['messages'][1]['content'])
        check('AI 요약 표시', '학습 도우미' in pg.inner_text('#output'))
        pg.screenshot(path=str(OUT / 'pdf_summary.png'), full_page=True)
        check('콘솔 오류 없음', not errors)
        long_parts = pg.evaluate("window.__pdfApp.split('가'.repeat(15000))")
        check('긴 문서 분할 (15,000자 → 3조각)', len(long_parts) == 3 and sum(map(len, long_parts)) == 15000)
        pg.close()

        pg = b.new_page(viewport={'width': 900, 'height': 1100})
        route_cdn(pg)
        pg.route('**/api/health', lambda r: r.fulfill(json={'proxy': True, 'key': False}))
        pg.goto(base + '/index_pdf.html')
        pg.set_input_files('#file', str(ROOT / 'sample_ai_study_guide.pdf'))
        pg.wait_for_function("!document.getElementById('run').disabled")
        pg.click('#run')
        pg.wait_for_selector('#resultCard:not([hidden])')
        out = pg.inner_text('#output')
        check('오프라인 일반 요약: 원문 문장 추출', '생성형 AI' in out and len(out) < 1200)
        pg.click('label[for=m-keywords]')
        pg.click('#run')
        pg.wait_for_function("document.querySelectorAll('.kw').length > 0")
        kws = pg.locator('.kw').all_inner_texts()
        print('    키워드:', ', '.join(kws))
        check('오프라인 키워드 10개', len(kws) == 10 and 'AI' in kws)
        pg.screenshot(path=str(OUT / 'pdf_keywords_offline.png'), full_page=True)
        pg.set_input_files('#file', {'name': 'note.txt', 'mimeType': 'text/plain', 'buffer': b'hello'})
        check('PDF가 아닌 파일 거부', 'PDF 파일만' in pg.inner_text('#error'))
        pg.set_input_files('#file', {'name': 'broken.pdf', 'mimeType': 'application/pdf', 'buffer': b'%PDF-1.4 broken'})
        pg.wait_for_function("!document.getElementById('error').hidden")
        check('손상된 PDF 안내', 'PDF를 읽지 못했어요' in pg.inner_text('#error'))
        pg.close()
        b.close()
    httpd.shutdown()
    failed = [n for n, ok in results if not ok]
    print(f'\n{len(results) - len(failed)} / {len(results)} 통과')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
