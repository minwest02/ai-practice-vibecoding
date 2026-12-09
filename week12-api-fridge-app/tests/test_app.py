"""단위·통합 테스트 (실제 API 호출 없음).  실행: python3 -m pytest -q"""
import io
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import ai  # noqa: E402
import store  # noqa: E402


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.delenv('OPENROUTER_API_KEY', raising=False)
    monkeypatch.setattr(store, 'DATA', tmp_path / 'users.json')
    import app as app_module
    monkeypatch.setattr(app_module, 'UPLOADS', tmp_path / 'uploads')
    store.ensure_demo()
    app_module.app.config['TESTING'] = True
    return app_module.app.test_client()


def upload(client, name='fridge.png'):
    data = {'image': (io.BytesIO((ROOT / 'sample_fridge.png').read_bytes()), name)}
    return client.post('/recognize', data=data, content_type='multipart/form-data', follow_redirects=True)


# 1단계: 파싱
def test_parse_ingredients_plain_json():
    assert ai.parse_ingredients('[{"name":"달걀","amount":"6개"}]') == [{'name': '달걀', 'amount': '6개'}]


def test_parse_ingredients_code_block_and_text():
    text = '사진에서 찾은 재료입니다.\n```json\n[{"name": "우유"}, {"name": "토마토", "amount": "3개"}]\n```'
    assert [i['name'] for i in ai.parse_ingredients(text)] == ['우유', '토마토']


def test_parse_ingredients_fallback_comma_list():
    assert [i['name'] for i in ai.parse_ingredients('달걀, 우유, 대파')] == ['달걀', '우유', '대파']


# 2단계: 프롬프트·레시피 파싱
def test_recipe_prompt_contains_edited_ingredients_and_options():
    p = ai.recipe_prompt(['두부', '김치'], '한식', '보통', 3)
    assert '두부, 김치' in p and '한식' in p and '보통' in p and '레시피 개수: 3' in p


def test_parse_recipes_skips_invalid_items():
    text = '[{"title":"김치찌개","time_minutes":"25","ingredients":["김치"],"steps":["끓인다"]}, {"foo":1}]'
    r = ai.parse_recipes(text)
    assert len(r) == 1 and r[0]['time_minutes'] == 25 and r[0]['missing'] == []


def test_generate_calls_text_model(monkeypatch):
    monkeypatch.setenv('OPENROUTER_API_KEY', 'sk-test')
    seen = {}

    def fake_ask(prompt, model=None, system=None):
        seen['prompt'] = prompt
        return '[{"title":"두부김치","time_minutes":10,"difficulty":"쉬움","ingredients":["두부"],"missing":[],"steps":["굽는다"]}]'
    monkeypatch.setattr(ai.orr, 'ask', fake_ask)
    recipes, demo = ai.generate(['두부', '김치'], '한식', '쉬움', 1)
    assert not demo and recipes[0]['title'] == '두부김치' and '두부, 김치' in seen['prompt']


# 전체 흐름 (데모 모드)
def test_flow_recognize_generate_save_dashboard(client):
    page = upload(client).get_data(as_text=True)
    assert '데모 모드' in page and '재료 6개를 찾았습니다' in page and '달걀' in page
    page = client.post('/recipes', data={'ingredients': '달걀, 토마토', 'cuisine': '한식', 'difficulty': '쉬움', 'count': '2'},
                       follow_redirects=True).get_data(as_text=True)
    assert '토마토 달걀볶음' in page
    assert client.post('/save/0').status_code == 302  # 로그인 전에는 로그인 화면으로
    client.post('/login', data={'demo': '1'})
    client.post('/save/0')
    assert '토마토 달걀볶음' in client.get('/my').get_data(as_text=True)
    dash = client.get('/dashboard').get_data(as_text=True)
    assert '저장한 레시피' in dash and '토마토' in dash


def test_rejects_non_image(client):
    page = upload(client, 'notes.txt').get_data(as_text=True)
    assert 'jpg, png, webp 사진만' in page


def test_password_is_hashed(client):
    raw = store.DATA.read_text(encoding='utf-8')
    assert 'demo1234' not in raw and store.login('demo', 'demo1234') and not store.login('demo', 'wrong')
