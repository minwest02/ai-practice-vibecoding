"""AI 기능: 재료 인식(1단계)과 레시피 생성(2단계). API 키가 없으면 데모 결과를 돌려준다."""
import json
import os
import re

import imaging
import openrouter as orr

_recognize_cache = {}  # 사진 해시 → 인식 결과. 같은 사진을 다시 올리면 API를 부르지 않는다 (무료 모델 요청 한도 절약)
_CACHE_LIMIT = 100

CUISINES = ['아무거나', '한식', '양식', '중식', '일식']
DIFFICULTIES = ['쉬움', '보통', '어려움']

RECOGNIZE_PROMPT = (
    '이 냉장고 사진에 보이는 식재료를 모두 찾아 주세요. '
    '반드시 JSON 배열로만 답하세요. 형식: [{"name": "달걀", "amount": "6개"}]. '
    '재료 이름은 한국어로, 양을 알 수 없으면 amount는 빈 문자열로 두세요.'
)

DEMO_INGREDIENTS = [
    {'name': '달걀', 'amount': '6개'}, {'name': '우유', 'amount': '1병'}, {'name': '토마토', 'amount': '3개'},
    {'name': '당근', 'amount': '2개'}, {'name': '대파', 'amount': '1대'}, {'name': '양배추', 'amount': '1통'},
]
DEMO_RECIPES = [
    {'title': '토마토 달걀볶음', 'time_minutes': 15, 'difficulty': '쉬움',
     'ingredients': ['토마토 2개', '달걀 3개', '대파 약간', '소금', '설탕 약간'], 'missing': ['식용유'],
     'steps': ['토마토는 한입 크기로, 대파는 송송 썬다.', '달걀을 풀어 소금을 넣고 반숙으로 볶아 덜어 둔다.',
               '같은 팬에 대파와 토마토를 볶다가 설탕을 약간 넣는다.', '달걀을 다시 넣고 가볍게 섞어 완성한다.']},
    {'title': '양배추 당근 달걀전', 'time_minutes': 20, 'difficulty': '보통',
     'ingredients': ['양배추 1/4통', '당근 1/2개', '달걀 2개', '소금'], 'missing': ['부침가루', '식용유'],
     'steps': ['양배추와 당근을 가늘게 채 썬다.', '달걀, 부침가루, 소금과 함께 섞는다.',
               '달군 팬에 기름을 두르고 얇게 펴서 앞뒤로 노릇하게 굽는다.']},
]


def demo_mode():
    return not os.getenv('OPENROUTER_API_KEY', '').strip()


def extract_json(text):
    """모델 답변에서 JSON 배열/객체 부분만 꺼낸다 (```json 코드 블록이나 앞뒤 설명이 섞여도)."""
    m = re.search(r'```(?:json)?\s*(.*?)```', text, re.S)
    if m:
        text = m.group(1)
    start = min([i for i in (text.find('['), text.find('{')) if i >= 0], default=-1)
    end = max(text.rfind(']'), text.rfind('}'))
    if start < 0 or end < start:
        raise ValueError('JSON을 찾을 수 없음')
    return json.loads(text[start:end + 1])


def parse_ingredients(text):
    try:
        data = extract_json(text)
        if isinstance(data, dict):
            data = data.get('ingredients', [])
        items = [{'name': str(d.get('name', '')).strip(), 'amount': str(d.get('amount', '') or '').strip()}
                 if isinstance(d, dict) else {'name': str(d).strip(), 'amount': ''} for d in data]
    except (ValueError, json.JSONDecodeError):
        # JSON이 아니면 쉼표·줄바꿈으로 나눠 이름만이라도 쓴다
        parts = re.split(r'[,\n]', re.sub(r'[\-\*\d\.]+\s', ' ', text))
        items = [{'name': p.strip(' -*•'), 'amount': ''} for p in parts]
    return [i for i in items if i['name']][:30]


def recognize(image_path):
    """(재료 목록, 데모 여부)"""
    if demo_mode():
        return DEMO_INGREDIENTS, True
    key = imaging.file_hash(image_path)
    if key not in _recognize_cache:
        small = imaging.prepare_for_api(image_path)
        if len(_recognize_cache) >= _CACHE_LIMIT:
            _recognize_cache.pop(next(iter(_recognize_cache)))
        _recognize_cache[key] = parse_ingredients(orr.describe_image(small, RECOGNIZE_PROMPT))
    return _recognize_cache[key], False


def recipe_prompt(ingredients, cuisine, difficulty, count):
    return (
        f'냉장고에 있는 재료: {", ".join(ingredients)}\n'
        f'요리 종류: {cuisine} / 난이도: {difficulty} / 레시피 개수: {count}\n'
        '위 재료를 최대한 활용한 레시피를 추천해 주세요. 꼭 필요하지만 목록에 없는 재료는 missing에 적으세요.\n'
        '반드시 JSON 배열로만 답하세요. 형식: '
        '[{"title": "요리명", "time_minutes": 20, "difficulty": "쉬움", '
        '"ingredients": ["재료 양"], "missing": ["없는 재료"], "steps": ["조리 순서"]}]'
    )


def parse_recipes(text):
    data = extract_json(text)
    if isinstance(data, dict):
        data = data.get('recipes', [data])
    recipes = []
    for r in data:
        if not isinstance(r, dict) or not r.get('title'):
            continue
        recipes.append({
            'title': str(r['title']),
            'time_minutes': int(r.get('time_minutes') or 0),
            'difficulty': str(r.get('difficulty', '')),
            'ingredients': [str(x) for x in r.get('ingredients', [])],
            'missing': [str(x) for x in r.get('missing', [])],
            'steps': [str(x) for x in r.get('steps', [])],
        })
    if not recipes:
        raise ValueError('레시피가 비어 있음')
    return recipes


def generate(ingredients, cuisine='아무거나', difficulty='쉬움', count=2):
    """(레시피 목록, 데모 여부)"""
    if demo_mode():
        # 데모에서도 입력한 재료와 겹치는 샘플을 먼저 보여 준다 (리뷰 #8)
        have = set(ingredients)
        ranked = sorted(DEMO_RECIPES, key=lambda r: -sum(any(h in x for h in have) for x in r['ingredients']))
        return ranked[:count], True
    text = orr.ask(recipe_prompt(ingredients, cuisine, difficulty, count),
                   system='당신은 집밥 요리 전문가입니다. 한국어로 답합니다.')
    return parse_recipes(text), False
