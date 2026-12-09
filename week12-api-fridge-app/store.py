"""3단계: 사용자·저장 레시피를 data/users.json 파일에 보관하는 프로토타입 저장소."""
import json
import uuid
from collections import Counter
from datetime import datetime
from pathlib import Path

from werkzeug.security import check_password_hash, generate_password_hash

DATA = Path(__file__).with_name('data') / 'users.json'
DEMO_USER, DEMO_PASSWORD = 'demo', 'demo1234'


def _load():
    if DATA.exists():
        return json.loads(DATA.read_text(encoding='utf-8'))
    return {}


def _save(db):
    DATA.parent.mkdir(exist_ok=True)
    DATA.write_text(json.dumps(db, ensure_ascii=False, indent=2), encoding='utf-8')


def _new_user(password, nickname):
    return {'password': generate_password_hash(password), 'nickname': nickname,
            'recipes': [], 'stats': {'recognitions': 0, 'generations': 0}, 'created': datetime.now().isoformat(timespec='seconds')}


def ensure_demo():
    db = _load()
    if DEMO_USER not in db:
        db[DEMO_USER] = _new_user(DEMO_PASSWORD, '데모 사용자')
        _save(db)


def register(username, password, nickname):
    username = username.strip()
    if not username or len(password) < 4:
        return '아이디를 입력하고 비밀번호는 4자 이상으로 정해 주세요.'
    db = _load()
    if username in db:
        return '이미 있는 아이디입니다.'
    db[username] = _new_user(password, nickname.strip() or username)
    _save(db)
    return None


def login(username, password):
    user = _load().get(username)
    return bool(user and check_password_hash(user['password'], password))


def user(username):
    return _load().get(username)


def bump(username, key):
    db = _load()
    if username in db:
        db[username]['stats'][key] += 1
        _save(db)


def save_recipe(username, recipe):
    db = _load()
    db[username]['recipes'].insert(0, {**recipe, 'id': uuid.uuid4().hex[:8], 'saved': datetime.now().isoformat(timespec='minutes')})
    _save(db)


def delete_recipe(username, recipe_id):
    db = _load()
    db[username]['recipes'] = [r for r in db[username]['recipes'] if r['id'] != recipe_id]
    _save(db)


def dashboard(username):
    u = user(username)
    words = Counter()
    for r in u['recipes']:
        for item in r['ingredients']:
            words[item.split()[0]] += 1
    return {'saved': len(u['recipes']), **u['stats'], 'top_ingredients': words.most_common(5), 'recent': u['recipes'][:3]}
