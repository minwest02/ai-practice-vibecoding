"""냉장고를 부탁해 — Flask 웹앱.  실행: python app.py → http://localhost:5000"""
import os
import uuid
from functools import wraps
from pathlib import Path

from flask import Flask, abort, flash, redirect, render_template, request, session, url_for, send_from_directory

import ai
import imaging
import openrouter as orr
import store

ROOT = Path(__file__).parent
UPLOADS = ROOT / 'uploads'
ALLOWED = {'.jpg', '.jpeg', '.png', '.webp'}
MAX_UPLOAD_MB = 10


def secret_key():
    """재시작해도 로그인이 풀리지 않도록 비밀 키를 한 번 만들어 data/에 보관한다 (리뷰 #4)."""
    if os.getenv('FLASK_SECRET_KEY'):
        return os.getenv('FLASK_SECRET_KEY')
    path = ROOT / 'data' / 'secret_key'
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        path.write_text(os.urandom(24).hex())
    return path.read_text().strip()


app = Flask(__name__)
app.secret_key = secret_key()
app.config['MAX_CONTENT_LENGTH'] = MAX_UPLOAD_MB * 1024 * 1024  # 리뷰 #5: 업로드 크기 제한


# ---- 작업 공간 (리뷰 #3): 쿠키에는 id만, 내용은 서버 파일에 ----
def work():
    if 'wid' not in session:
        session['wid'] = uuid.uuid4().hex
    return store.load_work(session['wid'])


def save_work(**changes):
    w = work()
    w.update(changes)
    store.save_work(session['wid'], w)


def safe_next(target):
    """로그인 후 이동할 주소는 이 사이트 안의 경로만 허용 (리뷰 #2: 오픈 리다이렉트)."""
    if target and target.startswith('/') and not target.startswith('//') and '\\' not in target:
        return target
    return url_for('dashboard')


@app.errorhandler(413)
def too_large(_):
    flash(f'사진이 너무 큽니다. {MAX_UPLOAD_MB}MB 이하의 사진을 올려 주세요.')
    return redirect(url_for('index'))


def login_required(view):
    @wraps(view)
    def wrapper(*a, **kw):
        if 'user' not in session:
            flash('로그인이 필요합니다.')
            return redirect(url_for('login', next=request.path))
        return view(*a, **kw)
    return wrapper


@app.context_processor
def inject():
    return {'demo': ai.demo_mode(), 'me': session.get('user'), 'nickname': session.get('nickname')}


@app.route('/', methods=['GET'])
def index():
    w = work()
    saved_titles = {r['title'] for r in store.user(session['user'])['recipes']} if session.get('user') else set()
    return render_template('index.html', ingredients=w.get('ingredients', []), image=w.get('image'),
                           recipes=w.get('recipes', []), cuisines=ai.CUISINES, difficulties=ai.DIFFICULTIES,
                           opts=w.get('opts', {}), saved_titles=saved_titles, max_mb=MAX_UPLOAD_MB)


@app.route('/recognize', methods=['POST'])
def recognize():
    f = request.files.get('image')
    if not f or not f.filename:
        flash('사진을 선택해 주세요.')
        return redirect(url_for('index'))
    ext = Path(f.filename).suffix.lower()
    if ext not in ALLOWED:
        flash('jpg, png, webp 사진만 올릴 수 있습니다.')
        return redirect(url_for('index'))
    UPLOADS.mkdir(exist_ok=True)
    name = uuid.uuid4().hex + ext
    path = UPLOADS / name
    f.save(path)
    if not imaging.is_image(path):
        path.unlink()
        flash('사진 파일을 읽을 수 없습니다. 다른 사진으로 다시 시도해 주세요.')
        return redirect(url_for('index'))
    try:
        items, _ = ai.recognize(path)
    except orr.OpenRouterError as e:
        flash(str(e))
        return redirect(url_for('index'))
    old = work().get('image')
    for stale in (UPLOADS.glob(Path(old).stem + '*') if old else []):  # 리뷰 #7: 이전 사진 정리
        stale.unlink(missing_ok=True)
    save_work(image=name, ingredients=items, recipes=[])
    if session.get('user'):
        store.bump(session['user'], 'recognitions')
    flash(f'재료 {len(items)}개를 찾았습니다.')
    return redirect(url_for('index'))


@app.route('/uploads/<name>')
def uploaded(name):
    if work().get('image') != name:  # 자기 작업 공간의 사진만 볼 수 있게
        abort(404)
    return send_from_directory(UPLOADS, name)


@app.route('/recipes', methods=['POST'])
def recipes():
    names = [s.strip() for s in request.form.get('ingredients', '').replace('\n', ',').split(',') if s.strip()]
    if not names:
        flash('재료를 하나 이상 입력해 주세요.')
        return redirect(url_for('index'))
    cuisine = request.form.get('cuisine', '아무거나')
    difficulty = request.form.get('difficulty', '쉬움')
    try:
        count = max(1, min(3, int(request.form.get('count', 2))))
    except ValueError:  # 리뷰 #1: 숫자가 아니면 500 오류가 났다
        count = 2
    try:
        result, _ = ai.generate(names, cuisine, difficulty, count)
    except (orr.OpenRouterError, ValueError) as e:
        flash(f'레시피를 만들지 못했습니다: {e}')
        return redirect(url_for('index'))
    save_work(ingredients=[{'name': n, 'amount': ''} for n in names], recipes=result,
              opts={'cuisine': cuisine, 'difficulty': difficulty, 'count': count})
    if session.get('user'):
        store.bump(session['user'], 'generations')
    return redirect(url_for('index') + '#recipes')


@app.route('/save/<int:idx>', methods=['POST'])
@login_required
def save(idx):
    recipes = work().get('recipes', [])
    if 0 <= idx < len(recipes):
        if any(r['title'] == recipes[idx]['title'] for r in store.user(session['user'])['recipes']):
            flash(f"'{recipes[idx]['title']}'은(는) 이미 저장되어 있어요.")
        else:
            store.save_recipe(session['user'], recipes[idx])
            flash(f"'{recipes[idx]['title']}'을(를) 나의 레시피에 저장했어요.")
    return redirect(url_for('index') + '#recipes')


@app.route('/my')
@login_required
def my_recipes():
    return render_template('my.html', recipes=store.user(session['user'])['recipes'])


@app.route('/my/<rid>/delete', methods=['POST'])
@login_required
def delete(rid):
    store.delete_recipe(session['user'], rid)
    return redirect(url_for('my_recipes'))


@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', d=store.dashboard(session['user']))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        if request.form.get('demo'):
            username, password = store.DEMO_USER, store.DEMO_PASSWORD
        else:
            username, password = request.form.get('username', ''), request.form.get('password', '')
        if store.login(username, password):
            session.update(user=username, nickname=store.user(username)['nickname'])
            return redirect(safe_next(request.args.get('next')))
        flash('아이디 또는 비밀번호가 맞지 않습니다.')
    return render_template('login.html')


@app.route('/register', methods=['POST'])
def register():
    err = store.register(request.form.get('username', ''), request.form.get('password', ''), request.form.get('nickname', ''))
    if err:
        flash(err)
        return redirect(url_for('login'))
    session.update(user=request.form['username'].strip(), nickname=store.user(request.form['username'].strip())['nickname'])
    return redirect(url_for('dashboard'))


@app.route('/logout')
def logout():
    session.pop('user', None)
    session.pop('nickname', None)
    return redirect(url_for('index'))


store.ensure_demo()

if __name__ == '__main__':
    app.run(debug=True, port=5000)
