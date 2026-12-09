"""냉장고를 부탁해 — Flask 웹앱.  실행: python app.py → http://localhost:5000"""
import os
import uuid
from functools import wraps
from pathlib import Path

from flask import Flask, flash, redirect, render_template, request, session, url_for, send_from_directory

import ai
import openrouter as orr
import store

app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY') or os.urandom(16)
UPLOADS = Path(__file__).with_name('uploads')
ALLOWED = {'.jpg', '.jpeg', '.png', '.webp'}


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
    return render_template('index.html', ingredients=session.get('ingredients', []), image=session.get('image'),
                           recipes=session.get('recipes', []), cuisines=ai.CUISINES, difficulties=ai.DIFFICULTIES,
                           opts=session.get('opts', {}))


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
    try:
        items, _ = ai.recognize(path)
    except orr.OpenRouterError as e:
        flash(str(e))
        return redirect(url_for('index'))
    session.update(image=name, ingredients=items, recipes=[])
    if session.get('user'):
        store.bump(session['user'], 'recognitions')
    flash(f'재료 {len(items)}개를 찾았습니다.')
    return redirect(url_for('index'))


@app.route('/uploads/<name>')
def uploaded(name):
    return send_from_directory(UPLOADS, name)


@app.route('/recipes', methods=['POST'])
def recipes():
    names = [s.strip() for s in request.form.get('ingredients', '').replace('\n', ',').split(',') if s.strip()]
    if not names:
        flash('재료를 하나 이상 입력해 주세요.')
        return redirect(url_for('index'))
    cuisine = request.form.get('cuisine', '아무거나')
    difficulty = request.form.get('difficulty', '쉬움')
    count = max(1, min(3, int(request.form.get('count', 2))))
    try:
        result, _ = ai.generate(names, cuisine, difficulty, count)
    except (orr.OpenRouterError, ValueError) as e:
        flash(f'레시피를 만들지 못했습니다: {e}')
        return redirect(url_for('index'))
    session.update(ingredients=[{'name': n, 'amount': ''} for n in names], recipes=result,
                   opts={'cuisine': cuisine, 'difficulty': difficulty, 'count': count})
    if session.get('user'):
        store.bump(session['user'], 'generations')
    return redirect(url_for('index') + '#recipes')


@app.route('/save/<int:idx>', methods=['POST'])
@login_required
def save(idx):
    recipes = session.get('recipes', [])
    if 0 <= idx < len(recipes):
        store.save_recipe(session['user'], recipes[idx])
        flash(f"'{recipes[idx]['title']}'을(를) 저장했습니다.")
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
            return redirect(request.args.get('next') or url_for('dashboard'))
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
