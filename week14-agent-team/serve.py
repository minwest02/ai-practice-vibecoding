#!/usr/bin/env python3
"""로컬 서버 + OpenRouter 중계 (backend-developer).

브라우저에서 바로 연 HTML 파일은 보안상 .env 파일을 읽을 수 없다. 그렇다고 HTML에 API 키를 적으면
깃허브에 올릴 때 키가 노출된다. 그래서 이 서버가 .env의 키를 읽어 OpenRouter 요청에 붙여 준다.
키는 서버(내 컴퓨터) 안에만 있고 브라우저로는 전달되지 않는다.

  python3 serve.py        → http://127.0.0.1:8000/ (공감 다이어리), /index_pdf.html (PDF 요약)
표준 라이브러리만 사용 (설치할 패키지 없음).
"""
import json
import os
import urllib.error
import urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).parent
API_URL = 'https://openrouter.ai/api/v1/chat/completions'
PAGES = {'/': 'index.html', '/index.html': 'index.html', '/index_pdf.html': 'index_pdf.html'}
MAX_BODY = 2 * 1024 * 1024


def load_env(path=ROOT / '.env'):
    env = {}
    if path.exists():
        for line in path.read_text(encoding='utf-8').splitlines():
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                k, v = line.split('=', 1)
                env[k.strip()] = v.strip().strip('"').strip("'")
    return env


ENV = {**load_env(), **{k: v for k, v in os.environ.items() if k in ('OPENROUTER_API_KEY', 'TEXT_MODEL')}}
TEXT_MODEL = ENV.get('TEXT_MODEL') or 'deepseek/deepseek-chat-v3.1:free'


def forward(messages, model):
    key = ENV.get('OPENROUTER_API_KEY', '')
    if not key:
        return 503, {'error': '.env에 OPENROUTER_API_KEY가 없습니다.'}
    req = urllib.request.Request(API_URL, method='POST', data=json.dumps({'model': model, 'messages': messages}).encode(),
                                 headers={'Authorization': f'Bearer {key}', 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=90) as res:
            body = json.loads(res.read())
    except urllib.error.HTTPError as e:
        msg = {401: 'API 키가 올바르지 않습니다.', 404: f'모델을 찾을 수 없습니다: {model}',
               429: '요청 한도를 넘었습니다. 잠시 후 다시 시도하세요.'}.get(e.code, f'API 오류 {e.code}')
        return e.code, {'error': msg}
    except (urllib.error.URLError, TimeoutError) as e:
        return 502, {'error': f'네트워크 오류: {e.__class__.__name__}'}
    try:
        return 200, {'content': body['choices'][0]['message']['content']}
    except (KeyError, IndexError, TypeError):
        return 502, {'error': (body.get('error') or {}).get('message', '응답 형식이 예상과 다릅니다.')}


class Handler(SimpleHTTPRequestHandler):
    def _json(self, status, data):
        raw = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        path = self.path.split('?')[0]
        if path == '/api/health':
            return self._json(200, {'proxy': True, 'key': bool(ENV.get('OPENROUTER_API_KEY')), 'model': TEXT_MODEL})
        if path not in PAGES:  # .env 등 다른 파일은 내보내지 않는다
            return self.send_error(404)
        raw = (ROOT / PAGES[path]).read_bytes()
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_POST(self):
        if self.path != '/api/chat':
            return self.send_error(404)
        length = int(self.headers.get('Content-Length') or 0)
        if length > MAX_BODY:
            return self._json(413, {'error': '요청이 너무 큽니다.'})
        try:
            data = json.loads(self.rfile.read(length))
            messages = data['messages']
        except (ValueError, KeyError):
            return self._json(400, {'error': '잘못된 요청'})
        self._json(*forward(messages, data.get('model') or TEXT_MODEL))


if __name__ == '__main__':
    port = int(os.getenv('PORT', 8000))
    print(f'http://127.0.0.1:{port}/  (공감 다이어리)\nhttp://127.0.0.1:{port}/index_pdf.html  (PDF 요약)')
    print('API 키:', '있음 (.env)' if ENV.get('OPENROUTER_API_KEY') else '없음 → 오프라인 분석으로 동작')
    ThreadingHTTPServer(('127.0.0.1', port), Handler).serve_forever()
