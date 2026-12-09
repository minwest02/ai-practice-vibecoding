"""serve.py 테스트 — 실제 OpenRouter 호출 없음.  실행: python3 -m pytest -q"""
import json
import sys
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import serve  # noqa: E402


@pytest.fixture
def server(monkeypatch):
    monkeypatch.setattr(serve, 'ENV', {})
    httpd = ThreadingHTTPServer(('127.0.0.1', 0), serve.Handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield f'http://127.0.0.1:{httpd.server_address[1]}'
    httpd.shutdown()


def get(url):
    with urllib.request.urlopen(url) as r:
        return r.status, r.read().decode()


def post(url, data):
    req = urllib.request.Request(url, data=json.dumps(data).encode(), method='POST', headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def test_pages_served(server):
    assert '공감 다이어리' in get(server + '/')[1]
    assert 'PDF 요약 AI' in get(server + '/index_pdf.html')[1]


@pytest.mark.parametrize('path', ['/.env', '/.env.example', '/serve.py', '/../README.md', '/.claude/agents/qa-engineer.md'])
def test_other_files_not_served(server, path):
    with pytest.raises(urllib.error.HTTPError) as e:
        get(server + path)
    assert e.value.code == 404


def test_health_without_key(server):
    assert json.loads(get(server + '/api/health')[1]) == {'proxy': True, 'key': False, 'model': serve.TEXT_MODEL}


def test_chat_without_key_returns_503(server):
    status, body = post(server + '/api/chat', {'messages': [{'role': 'user', 'content': '안녕'}]})
    assert status == 503 and 'OPENROUTER_API_KEY' in body['error']


def test_chat_bad_request(server):
    assert post(server + '/api/chat', {'nope': 1})[0] == 400


def test_forward_adds_key_server_side(monkeypatch):
    monkeypatch.setattr(serve, 'ENV', {'OPENROUTER_API_KEY': 'sk-or-v1-secret'})
    seen = {}

    class Res:
        def __enter__(self): return self
        def __exit__(self, *a): pass
        def read(self): return json.dumps({'choices': [{'message': {'content': '{"emotion":"기쁨"}'}}]}).encode()

    def fake_urlopen(req, timeout):
        seen['auth'] = req.get_header('Authorization')
        seen['body'] = json.loads(req.data)
        return Res()
    monkeypatch.setattr(serve.urllib.request, 'urlopen', fake_urlopen)
    status, body = serve.forward([{'role': 'user', 'content': 'x'}], 'deepseek/deepseek-chat-v3.1:free')
    assert status == 200 and body['content'] == '{"emotion":"기쁨"}'
    assert seen['auth'] == 'Bearer sk-or-v1-secret' and seen['body']['model'] == 'deepseek/deepseek-chat-v3.1:free'


def test_env_parser(tmp_path):
    p = tmp_path / '.env'
    p.write_text('# 주석\nOPENROUTER_API_KEY="sk-abc"\nTEXT_MODEL=x/y:free\n', encoding='utf-8')
    assert serve.load_env(p) == {'OPENROUTER_API_KEY': 'sk-abc', 'TEXT_MODEL': 'x/y:free'}


def test_no_key_in_html():
    for page in ('index.html', 'index_pdf.html'):
        html = (Path(serve.ROOT) / page).read_text(encoding='utf-8')
        assert 'sk-or-' not in html and 'Authorization' not in html
