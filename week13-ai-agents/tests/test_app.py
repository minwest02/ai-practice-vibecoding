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
    assert '체험 모드' in page and '재료 6개를 찾았습니다' in page and '달걀' in page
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


# ---- 13주차: 코드 리뷰에서 찾은 문제의 회귀 테스트 ----
def test_review1_non_numeric_count_no_500(client):
    r = client.post('/recipes', data={'ingredients': '달걀', 'count': 'abc'})
    assert r.status_code == 302


@pytest.mark.parametrize('target', ['https://evil.example', '//evil.example', '/\\evil.example'])
def test_review2_no_open_redirect(client, target):
    r = client.post('/login?next=' + target, data={'demo': '1'})
    assert r.headers['Location'] == '/dashboard'


def test_review2_internal_next_allowed(client):
    r = client.post('/login?next=/my', data={'demo': '1'})
    assert r.headers['Location'] == '/my'


def test_review3_cookie_small_with_long_recipes(client, monkeypatch):
    import json, random
    random.seed(2)
    syl = lambda n: ''.join(chr(0xAC00 + random.randrange(11172)) for _ in range(n))
    long = [{'title': syl(6), 'time_minutes': 30, 'difficulty': '보통', 'ingredients': [syl(7) for _ in range(10)],
             'missing': [], 'steps': [' '.join(syl(3) for _ in range(12)) for _ in range(8)]} for _ in range(3)]
    monkeypatch.setattr(ai, 'demo_mode', lambda: False)
    monkeypatch.setattr(ai.orr, 'ask', lambda *a, **k: json.dumps(long, ensure_ascii=False))
    r = client.post('/recipes', data={'ingredients': '달걀', 'count': '3'})
    assert len(r.headers.get('Set-Cookie', '')) < 300  # 이전: 4,474바이트(브라우저 한도 초과)
    assert long[2]['title'] in client.get('/').get_data(as_text=True)


def test_review5_upload_too_large(client):
    import app as app_module
    big = io.BytesIO(b'0' * (app_module.MAX_UPLOAD_MB * 1024 * 1024 + 1))
    page = client.post('/recognize', data={'image': (big, 'big.jpg')}, content_type='multipart/form-data',
                       follow_redirects=True).get_data(as_text=True)
    assert '사진이 너무 큽니다' in page


def test_fake_image_rejected(client):
    page = client.post('/recognize', data={'image': (io.BytesIO(b'not an image'), 'x.jpg')},
                       content_type='multipart/form-data', follow_redirects=True).get_data(as_text=True)
    assert '사진 파일을 읽을 수 없습니다' in page


def test_perf_resize_and_cache(client, monkeypatch, tmp_path):
    from PIL import Image
    import imaging
    big = tmp_path / 'big.jpg'
    Image.new('RGB', (4032, 3024), '#88aa66').save(big)
    calls = []

    def fake_describe(path, prompt, model=None):
        with Image.open(path) as im:
            calls.append(max(im.size))
        return '[{"name":"달걀"}]'
    monkeypatch.setattr(ai, 'demo_mode', lambda: False)
    monkeypatch.setattr(ai.orr, 'describe_image', fake_describe)
    ai._recognize_cache.clear()
    for _ in range(2):
        client.post('/recognize', data={'image': (io.BytesIO(big.read_bytes()), 'p.jpg')}, content_type='multipart/form-data')
    assert calls == [imaging.MAX_SIDE]  # 줄인 사진으로 한 번만 호출


def test_other_users_upload_hidden(client, tmp_path):
    upload(client)
    import app as app_module
    name = next(p.name for p in app_module.UPLOADS.iterdir())
    import app as m
    other = m.app.test_client()
    assert other.get('/uploads/' + name).status_code == 404
    assert client.get('/uploads/' + name).status_code == 200


def test_duplicate_save_prevented(client):
    upload(client)
    client.post('/recipes', data={'ingredients': '달걀, 토마토', 'count': '1'})
    client.post('/login', data={'demo': '1'})
    client.post('/save/0')
    page = client.post('/save/0', follow_redirects=True).get_data(as_text=True)
    assert '이미 저장되어 있어요' in page
    assert len(store.user('demo')['recipes']) == 1
