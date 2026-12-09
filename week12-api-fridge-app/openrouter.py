"""OpenRouter API 연결 모듈.

API 키는 코드에 쓰지 않고 .env 의 OPENROUTER_API_KEY 에서 읽는다.
모델 이름도 .env 에서 바꿀 수 있게 해 둔다 (무료 모델은 자주 바뀐다).
"""
import base64
import mimetypes
import os
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv(Path(__file__).with_name('.env'))

API_URL = 'https://openrouter.ai/api/v1/chat/completions'
VISION_MODEL = os.getenv('VISION_MODEL', 'google/gemma-3-27b-it:free')
TEXT_MODEL = os.getenv('TEXT_MODEL', 'deepseek/deepseek-chat-v3.1:free')


class OpenRouterError(RuntimeError):
    """사용자에게 그대로 보여 줘도 되는 한국어 오류 메시지를 담는다."""


def get_api_key():
    key = os.getenv('OPENROUTER_API_KEY', '').strip()
    if not key:
        raise OpenRouterError('API 키가 없습니다. .env.example 을 .env 로 복사하고 OPENROUTER_API_KEY 를 채워 주세요.')
    return key


def masked(key):
    """화면·로그에 키를 보여 줄 때는 앞 8자와 마지막 4자만."""
    return f'{key[:8]}…{key[-4:]}' if len(key) > 12 else '****'


def image_to_data_url(path):
    mime = mimetypes.guess_type(str(path))[0] or 'image/jpeg'
    data = base64.b64encode(Path(path).read_bytes()).decode()
    return f'data:{mime};base64,{data}'


def chat(model, messages, timeout=60, **options):
    """채팅 완성 요청을 보내고 답변 텍스트를 돌려준다."""
    try:
        res = requests.post(
            API_URL,
            headers={'Authorization': f'Bearer {get_api_key()}', 'Content-Type': 'application/json'},
            json={'model': model, 'messages': messages, **options},
            timeout=timeout,
        )
    except requests.RequestException as e:
        raise OpenRouterError(f'네트워크 오류: {e.__class__.__name__}') from e
    if res.status_code == 401:
        raise OpenRouterError('API 키가 올바르지 않습니다 (401). 키를 다시 확인해 주세요.')
    if res.status_code == 429:
        raise OpenRouterError('요청 한도를 넘었습니다 (429). 무료 모델은 분당·하루 요청 수가 제한됩니다. 잠시 후 다시 시도하세요.')
    if res.status_code == 404:
        raise OpenRouterError(f'모델을 찾을 수 없습니다 (404): {model}. 무료 모델 이름이 바뀌었는지 확인하세요.')
    if not res.ok:
        raise OpenRouterError(f'API 오류 {res.status_code}: {res.text[:200]}')
    body = res.json()
    if 'error' in body:
        raise OpenRouterError(f"API 오류: {body['error'].get('message', body['error'])}")
    try:
        return body['choices'][0]['message']['content']
    except (KeyError, IndexError, TypeError) as e:
        raise OpenRouterError('응답 형식이 예상과 다릅니다.') from e


def describe_image(path, prompt, model=None):
    """비전 모델에 이미지와 질문을 함께 보낸다."""
    return chat(model or VISION_MODEL, [{
        'role': 'user',
        'content': [
            {'type': 'text', 'text': prompt},
            {'type': 'image_url', 'image_url': {'url': image_to_data_url(path)}},
        ],
    }])


def ask(prompt, model=None, system=None):
    """텍스트 생성 모델에 질문한다."""
    messages = ([{'role': 'system', 'content': system}] if system else []) + [{'role': 'user', 'content': prompt}]
    return chat(model or TEXT_MODEL, messages)
