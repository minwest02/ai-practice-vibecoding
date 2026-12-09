// 상식 퀴즈 게임 — 2단계: 점수 시스템, 게임 모드 3종, 힌트, 순위표
const CATEGORY_ORDER = ['한국사', '과학', '지리', '예술과 문화'];
const PER_CATEGORY = 3;
const POINTS = { 초급: 10, 중급: 20, 고급: 30 };
const HINT_COST = 5;
const SPEED_SECONDS = 15;
const SURVIVAL_LIVES = 3;
const RANK_KEY = 'quiz.rankings';
const MODES = {
  normal: { label: '일반 모드' },
  speed: { label: '스피드 퀴즈' },
  survival: { label: '서바이벌' },
};

const $ = (id) => document.getElementById(id);
const cssName = (category) => category.replace(/\s/g, '-');

const game = {
  mode: 'normal',
  round: [],
  index: 0,
  score: 0,
  streak: 0,
  bestStreak: 0,
  hintsUsed: 0,
  lives: SURVIVAL_LIVES,
  answers: [],
  hintUsedThisQuestion: false,
  answered: false,
  timer: null,
  deadline: 0,
  lastSavedId: null,
};

function shuffle(arr) {
  const a = [...arr];
  for (let i = a.length - 1; i > 0; i -= 1) {
    const j = Math.floor(Math.random() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}

function buildRound(mode) {
  if (mode === 'survival') return shuffle(QUESTIONS);
  return CATEGORY_ORDER.flatMap((cat) =>
    shuffle(QUESTIONS.filter((q) => q.category === cat)).slice(0, PER_CATEGORY));
}

function show(screenId) {
  ['startScreen', 'quizScreen', 'resultScreen', 'rankScreen'].forEach((id) => { $(id).hidden = id !== screenId; });
}

// ---------- 게임 진행 ----------
function startGame() {
  Object.assign(game, {
    round: buildRound(game.mode), index: 0, score: 0, streak: 0, bestStreak: 0,
    hintsUsed: 0, lives: SURVIVAL_LIVES, answers: [], lastSavedId: null,
  });
  show('quizScreen');
  renderQuestion();
}

function renderQuestion() {
  const q = game.round[game.index];
  game.hintUsedThisQuestion = false;
  game.answered = false;

  $('qCategory').textContent = q.category;
  $('qCategory').className = 'tag ' + cssName(q.category);
  $('qCounter').textContent = game.mode === 'survival'
    ? `${game.index + 1}번째 문제`
    : `${game.index + 1} / ${game.round.length}`;
  $('qDifficulty').textContent = `${q.difficulty} · ${POINTS[q.difficulty]}점`;
  $('qDifficulty').className = 'difficulty ' + q.difficulty;
  $('qProgress').style.width = `${(game.index / game.round.length) * 100}%`;
  $('qText').textContent = q.question;
  $('qBasis').hidden = !q.basis;
  $('qBasis').textContent = q.basis ? `📏 기준: ${q.basis}` : '';
  $('qHintBox').hidden = true;
  $('hintBtn').disabled = false;
  $('qFeedback').hidden = true;
  $('nextBtn').hidden = true;
  $('qLives').hidden = game.mode !== 'survival';
  $('qLives').textContent = '❤️'.repeat(game.lives) + '🤍'.repeat(SURVIVAL_LIVES - game.lives);
  updateScoreboard();

  const box = $('qOptions');
  box.innerHTML = '';
  q.options.forEach((text, i) => {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'option';
    btn.innerHTML = `<span class="num">${i + 1}</span><span></span>`;
    btn.lastChild.textContent = text;
    btn.addEventListener('click', () => choose(i));
    box.appendChild(btn);
  });

  if (game.mode === 'speed') startTimer();
  else { $('qTimer').hidden = true; $('qTimebar').hidden = true; }
}

function updateScoreboard() {
  $('qScore').textContent = game.score;
  $('qStreak').textContent = game.streak >= 2 ? `🔥 ${game.streak}연속 정답` : '';
}

// ---------- 스피드 모드 타이머 ----------
function startTimer() {
  stopTimer();
  game.deadline = Date.now() + SPEED_SECONDS * 1000;
  $('qTimer').hidden = false;
  $('qTimebar').hidden = false;
  const tick = () => {
    const left = Math.max(0, game.deadline - Date.now());
    $('qTimeLeft').textContent = Math.ceil(left / 1000);
    $('qTimer').classList.toggle('urgent', left <= 5000);
    $('qTimebarFill').style.width = `${(left / (SPEED_SECONDS * 1000)) * 100}%`;
    if (left <= 0) choose(-1); // 시간 초과 = 오답
  };
  tick();
  game.timer = setInterval(tick, 100);
}
function stopTimer() {
  clearInterval(game.timer);
  game.timer = null;
}
function secondsLeft() {
  return Math.max(0, Math.ceil((game.deadline - Date.now()) / 1000));
}

// ---------- 힌트 ----------
function useHint() {
  if (game.answered || game.hintUsedThisQuestion) return;
  const q = game.round[game.index];
  game.hintUsedThisQuestion = true;
  game.hintsUsed += 1;
  game.score = Math.max(0, game.score - HINT_COST);
  $('qHintBox').textContent = `💡 ${q.hint}`;
  $('qHintBox').hidden = false;
  $('hintBtn').disabled = true;
  updateScoreboard();
}

// ---------- 정답 판정 ----------
function choose(picked) {
  if (game.answered) return;
  game.answered = true;
  const q = game.round[game.index];
  const timeLeft = game.mode === 'speed' ? secondsLeft() : 0;
  stopTimer();

  const correct = picked === q.answer;
  let gained = 0;
  const parts = [];
  if (correct) {
    game.streak += 1;
    game.bestStreak = Math.max(game.bestStreak, game.streak);
    gained = POINTS[q.difficulty];
    parts.push(`${q.difficulty} ${gained}점`);
    if (game.mode === 'speed' && timeLeft > 0) { gained += timeLeft; parts.push(`스피드 +${timeLeft}`); }
    if (game.streak >= 3) {
      const bonus = Math.min(5 * (game.streak - 2), 20);
      gained += bonus;
      parts.push(`연속 보너스 +${bonus}`);
    }
    game.score += gained;
  } else {
    game.streak = 0;
    if (game.mode === 'survival') game.lives -= 1;
  }
  game.answers.push({ q, picked, correct, gained });

  $('qOptions').querySelectorAll('.option').forEach((b, i) => {
    b.disabled = true;
    if (i === q.answer) b.classList.add('correct');
    else if (i === picked) b.classList.add('wrong');
  });
  $('hintBtn').disabled = true;

  const fb = $('qFeedback');
  fb.className = 'feedback ' + (correct ? 'correct' : 'wrong');
  const title = correct ? '⭕ 정답입니다!' : picked === -1 ? '⏰ 시간 초과!' : '❌ 아쉬워요!';
  fb.innerHTML = `<strong>${title}</strong>`;
  const body = document.createElement('div');
  body.textContent = (correct ? '' : `정답은 ${q.answer + 1}번 '${q.options[q.answer]}'입니다. `) + q.explanation;
  fb.appendChild(body);
  if (correct) {
    const pts = document.createElement('span');
    pts.className = 'points';
    pts.textContent = `+${gained}점 (${parts.join(', ')})`;
    fb.appendChild(pts);
  }
  fb.hidden = false;

  $('qLives').textContent = '❤️'.repeat(game.lives) + '🤍'.repeat(SURVIVAL_LIVES - game.lives);
  updateScoreboard();
  const isLast = game.index === game.round.length - 1 || (game.mode === 'survival' && game.lives <= 0);
  $('nextBtn').textContent = isLast ? '결과 보기' : '다음 문제';
  $('nextBtn').hidden = false;
  $('nextBtn').focus();
}

function next() {
  game.index += 1;
  const over = game.index >= game.round.length || (game.mode === 'survival' && game.lives <= 0);
  if (over) showResult();
  else renderQuestion();
}

// ---------- 결과 ----------
function showResult() {
  stopTimer();
  show('resultScreen');
  const total = game.answers.length;
  const correct = game.answers.filter((a) => a.correct).length;
  $('rMode').textContent = `· ${MODES[game.mode].label}`;
  $('rScore').textContent = `${game.score}점`;
  $('rCorrect').textContent = `${correct}/${total}`;
  $('rBestStreak').textContent = `${game.bestStreak}연속`;
  $('rHints').textContent = `${game.hintsUsed}회`;
  const rate = total ? correct / total : 0;
  $('rMessage').textContent = game.mode === 'survival'
    ? (game.lives > 0 ? '모든 문제를 버텨 냈어요! 🏆' : `${total}번째 문제에서 도전 종료!`)
    : rate === 1 ? '완벽해요! 상식 박사 🎉'
    : rate >= 0.75 ? '훌륭해요! 👏'
    : rate >= 0.5 ? '좋아요, 조금만 더! 💪'
    : '해설을 읽고 다시 도전해 보세요 📚';

  const breakdown = $('rBreakdown');
  breakdown.innerHTML = '';
  CATEGORY_ORDER.forEach((cat) => {
    const list = game.answers.filter((a) => a.q.category === cat);
    if (!list.length) return;
    const ok = list.filter((a) => a.correct).length;
    const row = document.createElement('div');
    row.className = 'row';
    row.innerHTML = `<span>${cat}</span><div class="bar"><div style="width:${(ok / list.length) * 100}%"></div></div><span>${ok}/${list.length}</span>`;
    breakdown.appendChild(row);
  });

  const review = $('rReview');
  review.innerHTML = '';
  game.answers.filter((a) => !a.correct).forEach((a) => {
    const li = document.createElement('li');
    li.textContent = `${a.q.question} → ${a.q.options[a.q.answer]}`;
    review.appendChild(li);
  });
  $('rReviewTitle').hidden = review.children.length === 0;
  $('saveForm').hidden = false;
  $('nickname').value = '';
}

// ---------- 순위표 (localStorage) ----------
function loadRankings() {
  try {
    const data = JSON.parse(localStorage.getItem(RANK_KEY));
    return data && typeof data === 'object' ? data : {};
  } catch (e) {
    return {};
  }
}
function saveRanking(name) {
  const rankings = loadRankings();
  const list = rankings[game.mode] || [];
  const entry = {
    id: Date.now().toString(36),
    name,
    score: game.score,
    correct: game.answers.filter((a) => a.correct).length,
    total: game.answers.length,
    date: new Date().toISOString(),
  };
  list.push(entry);
  list.sort((a, b) => b.score - a.score || b.correct - a.correct || a.date.localeCompare(b.date));
  rankings[game.mode] = list.slice(0, 10);
  try { localStorage.setItem(RANK_KEY, JSON.stringify(rankings)); } catch (e) { /* 저장 불가 환경 */ }
  game.lastSavedId = entry.id;
  return rankings[game.mode].some((e) => e.id === entry.id);
}
function renderRanking(mode) {
  document.querySelectorAll('#rankTabs button').forEach((b) => b.classList.toggle('active', b.dataset.mode === mode));
  const list = loadRankings()[mode] || [];
  const ol = $('rankList');
  ol.innerHTML = '';
  list.forEach((e) => {
    const li = document.createElement('li');
    if (e.id === game.lastSavedId) li.classList.add('me');
    const name = document.createElement('span');
    name.textContent = e.name;
    const d = new Date(e.date);
    li.append(name);
    li.insertAdjacentHTML('beforeend',
      `<span class="date">${d.getMonth() + 1}/${d.getDate()} · ${e.correct}/${e.total}</span><b>${e.score}점</b>`);
    ol.appendChild(li);
  });
  $('rankEmpty').hidden = list.length > 0;
}

// ---------- 이벤트 ----------
document.querySelectorAll('#modeList .mode').forEach((btn) => {
  btn.addEventListener('click', () => {
    game.mode = btn.dataset.mode;
    document.querySelectorAll('#modeList .mode').forEach((b) => b.classList.toggle('active', b === btn));
  });
});
$('startBtn').addEventListener('click', startGame);
$('nextBtn').addEventListener('click', next);
$('hintBtn').addEventListener('click', useHint);
$('restartBtn').addEventListener('click', () => show('startScreen'));
$('saveForm').addEventListener('submit', (e) => {
  e.preventDefault();
  const name = $('nickname').value.trim();
  if (!name) return;
  const inTop10 = saveRanking(name);
  $('saveForm').hidden = true;
  show('rankScreen');
  renderRanking(game.mode);
  if (!inTop10) {
    $('rankEmpty').textContent = '아쉽게도 상위 10위 안에 들지 못했어요. 다시 도전해 보세요!';
    $('rankEmpty').hidden = false;
  }
});
$('showRankBtn').addEventListener('click', () => { show('rankScreen'); renderRanking(game.mode); });
$('rankBackBtn').addEventListener('click', () => {
  $('rankEmpty').textContent = '아직 기록이 없습니다. 첫 번째 주인공이 되어 보세요!';
  show('startScreen');
});
document.querySelectorAll('#rankTabs button').forEach((b) => b.addEventListener('click', () => renderRanking(b.dataset.mode)));

// 키보드: 1~4 답 선택, H 힌트
document.addEventListener('keydown', (e) => {
  if ($('quizScreen').hidden || document.activeElement.tagName === 'INPUT') return;
  if (['1', '2', '3', '4'].includes(e.key) && !game.answered) choose(Number(e.key) - 1);
  else if ((e.key === 'h' || e.key === 'H') && !game.answered) useHint();
});
