#!/usr/bin/env python3
"""쇼핑 리스트 자동 테스트 — 강의에서 Playwright MCP가 한 순서를 그대로 스크립트로 옮겼다.
(사과·우유·빵 추가 → 사과 체크/해제 → 우유·빵 삭제 → 스크린샷 .playwright-mcp/shopping-list-test.png)

실행: python3 tests/test_shopping_list.py      (pip install playwright && playwright install chromium)
"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
APP = (ROOT / 'shopping-list.html').as_uri()
SHOT = ROOT / '.playwright-mcp' / 'shopping-list-test.png'
results = []


def check(name, cond):
    results.append(bool(cond))
    print(('  ✓ ' if cond else '  ✗ ') + name)


def names(page):
    return page.locator('#list li:not(.empty) label').all_inner_texts()


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={'width': 600, 'height': 700})
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.goto(APP)

        print('[아이템 추가]')
        for item in ('사과', '우유', '빵'):
            page.fill('#itemInput', item)
            page.click('#addBtn')
        check('사과·우유·빵이 순서대로 추가', names(page) == ['사과', '우유', '빵'])
        check('입력창이 비워짐', page.input_value('#itemInput') == '')
        page.fill('#itemInput', '   ')
        page.press('#itemInput', 'Enter')
        check('빈 입력은 추가되지 않고 안내', len(names(page)) == 3 and '입력하세요' in page.inner_text('#msg'))
        page.fill('#itemInput', '사과')
        page.click('#addBtn')
        check('같은 아이템 중복 추가 방지', len(names(page)) == 3)

        print('[체크(구매 완료)]')
        apple = page.locator('#list li', has_text='사과')
        apple.locator('input').check()
        deco = apple.locator('label').evaluate('e => getComputedStyle(e).textDecorationLine')
        check('체크하면 삭선 표시', deco == 'line-through')
        check('요약에 구매 완료 1개', '구매 완료 1개' in page.inner_text('#summary'))
        apple.locator('input').uncheck()
        deco = apple.locator('label').evaluate('e => getComputedStyle(e).textDecorationLine')
        check('체크 해제하면 삭선 해제', deco == 'none')

        print('[삭제]')
        page.click('button[aria-label="우유 삭제"]')
        page.click('button[aria-label="빵 삭제"]')
        check('우유·빵 삭제 후 사과만 남음', names(page) == ['사과'])

        print('[저장]')
        apple.locator('input').check()
        page.reload()
        check('새로고침 후에도 목록·체크 상태 유지', names(page) == ['사과'] and page.locator('#list li input').is_checked())
        check('콘솔 오류 없음', not errors)

        SHOT.parent.mkdir(exist_ok=True)
        page.screenshot(path=str(SHOT))
        print(f'스크린샷: {SHOT.relative_to(ROOT)}')
        browser.close()
    print(f'\n{sum(results)} / {len(results)} 통과')
    return 0 if all(results) else 1


if __name__ == '__main__':
    sys.exit(main())
