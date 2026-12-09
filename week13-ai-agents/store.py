"""3단계: 사용자·저장 레시피를 data/users.json 파일에 보관하는 프로토타입 저장소."""
import json
import os
import re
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


def _write_atomic(path, text):
    """임시 파일에 다 쓴 뒤 바꿔치기 — 쓰는 도중 멈춰도 기존 파일이 깨지지 않는다 (code-bug-analyzer #6)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + '.tmp')
    tmp.write_text(text, encoding='utf-8')
    os.replace(tmp, path)


def _save(db):
    _write_atomic(DATA, json.dumps(db, ensure_ascii=False, indent=2))


# ---- 작업 공간: 인식 결과·레시피를 세션 쿠키 대신 서버 파일에 둔다 (code-bug-analyzer #3) ----
def _work_path(wid):
    if not re.fullmatch(r'[0-9a-f]{32}', wid or ''):
        raise ValueError('잘못된 작업 공간 id')
    return DATA.parent / 'work' / f'{wid}.json'


def load_work(wid):
    try:
        return json.loads(_work_path(wid).read_text(encoding='utf-8'))
    except (ValueError, FileNotFoundError, json.JSONDecodeError):
        return {}


def save_work(wid, work):
    _write_atomic(_work_path(wid), json.dumps(work, ensure_ascii=False))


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
