"""실제 API를 부르지 않고(requests.post를 가짜로 바꿔) 연결 모듈을 검사한다.  실행: python3 -m pytest -q"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import openrouter as orr  # noqa: E402


class FakeResponse:
    def __init__(self, status=200, body=None):
        self.status_code, self._body = status, body or {}
        self.ok = 200 <= status < 300
        self.text = str(body)

    def json(self):
        return self._body


@pytest.fixture
def key(monkeypatch):
    monkeypatch.setenv('OPENROUTER_API_KEY', 'sk-or-v1-test-0000000000000000')


def capture(monkeypatch, response):
    sent = {}

    def fake_post(url, headers, json, timeout):
        sent.update(url=url, headers=headers, json=json)
        return response
    monkeypatch.setattr(orr.requests, 'post', fake_post)
    return sent


def test_missing_key(monkeypatch):
    monkeypatch.delenv('OPENROUTER_API_KEY', raising=False)
    with pytest.raises(orr.OpenRouterError, match='API 키가 없습니다'):
        orr.ask('안녕')


def test_ask_sends_bearer_and_model(monkeypatch, key):
    sent = capture(monkeypatch, FakeResponse(body={'choices': [{'message': {'content': '달걀볶음밥'}}]}))
    assert orr.ask('요리 추천', model='deepseek/deepseek-chat-v3.1:free') == '달걀볶음밥'
    assert sent['url'] == orr.API_URL
    assert sent['headers']['Authorization'] == 'Bearer sk-or-v1-test-0000000000000000'
    assert sent['json']['model'] == 'deepseek/deepseek-chat-v3.1:free'
    assert sent['json']['messages'][-1] == {'role': 'user', 'content': '요리 추천'}


def test_describe_image_sends_data_url(monkeypatch, key, tmp_path):
    img = tmp_path / 'a.png'
    img.write_bytes(b'\x89PNG fake')
    sent = capture(monkeypatch, FakeResponse(body={'choices': [{'message': {'content': '우유, 달걀'}}]}))
    assert orr.describe_image(img, '재료?') == '우유, 달걀'
    parts = sent['json']['messages'][0]['content']
    assert parts[0] == {'type': 'text', 'text': '재료?'}
    assert parts[1]['image_url']['url'].startswith('data:image/png;base64,')


@pytest.mark.parametrize('status,needle', [(401, '올바르지 않습니다'), (429, '요청 한도'), (404, '모델을 찾을 수 없습니다'), (500, 'API 오류 500')])
def test_http_errors_are_korean(monkeypatch, key, status, needle):
    capture(monkeypatch, FakeResponse(status=status, body={'error': 'x'}))
    with pytest.raises(orr.OpenRouterError, match=needle):
        orr.ask('hi')


def test_masked_never_shows_whole_key():
    k = 'sk-or-v1-abcdefghijklmnopqrstuvwxyz'
    assert orr.masked(k) == 'sk-or-v1…wxyz'
    assert 'mnop' not in orr.masked(k)


def test_env_is_gitignored():
    ignore = (Path(__file__).resolve().parents[1] / '.gitignore').read_text()
    assert '.env' in ignore.splitlines() and '!.env.example' in ignore.splitlines()
