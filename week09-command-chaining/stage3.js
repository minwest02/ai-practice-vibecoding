// 상식 퀴즈 게임 — 3단계: 플레이 기록 저장, 통계 대시보드, 프로필, 결과 파일 내보내기
// game.js의 showResult()가 끝날 때 기록을 남기도록 감싼다.
const HISTORY_KEY = 'quiz.history';
const PROFILE_KEY = 'quiz.profile';
const AVATARS = ['🦊', '🐯', '🐼', '🐧', '🦉', '🐬', '🌱', '🚀'];

function readJSON(key, fallback) {
  try {
    const v = JSON.parse(localStorage.getItem(key));
    return v ?? fallback;
  } catch (e) {
    return fallback;
  }
}
function writeJSON(key, value) {
  try { localStorage.setItem(key, JSON.stringify(value)); } catch (e) { /* 저장 불가 환경 */ }
}

let profile = readJSON(PROFILE_KEY, { name: '', studentId: '', avatar: AVATARS[0], favorite: '' });
let history = readJSON(HISTORY_KEY, []);

// ---------- 기록 저장 ----------
function recordGame() {
  const perCategory = {};
  game.answers.forEach((a) => {
    const c = perCategory[a.q.category] || (perCategory[a.q.category] = { correct: 0, total: 0 });
    c.total += 1;
    if (a.correct) c.correct += 1;
  });
  history.push({
    id: Date.now().toString(36),
    date: new Date().toISOString(),
    name: profile.name || '익명',
    studentId: profile.studentId || '',
    mode: game.mode,
    score: game.score,
    correct: game.answers.filter((a) => a.correct).length,
    total: game.answers.length,
    bestStreak: game.bestStreak,
    hints: game.hintsUsed,
    perCategory,
    wrongIds: game.answers.filter((a) => !a.correct).map((a) => a.q.id),
  });
  history = history.slice(-200); // 최근 200판만 보관
  writeJSON(HISTORY_KEY, history);
}

const originalShowResult = showResult;
// eslint-disable-next-line no-global-assign
showResult = function showResultWithRecord() {
  originalShowResult();
  recordGame();
  if (profile.name) $('nickname').value = profile.name;
};

// ---------- 통계 대시보드 ----------
function renderStats() {
  const has = history.length > 0;
  $('statsEmpty').hidden = has;
  $('statsBody').hidden = !has;
  if (!has) return;
  const correct = history.reduce((a, h) => a + h.correct, 0);
  const total = history.reduce((a, h) => a + h.total, 0);
  $('sGames').textContent = `${history.length}판`;
  $('sAvg').textContent = Math.round(history.reduce((a, h) => a + h.score, 0) / history.length);
  $('sBest').textContent = Math.max(...history.map((h) => h.score));
  $('sRate').textContent = `${total ? Math.round((correct / total) * 100) : 0}%`;

  // 카테고리별 정답률
  const box = $('sCategory');
  box.innerHTML = '';
  CATEGORY_ORDER.forEach((cat) => {
    let ok = 0;
    let all = 0;
    history.forEach((h) => {
      const c = h.perCategory[cat];
      if (c) { ok += c.correct; all += c.total; }
    });
    const pct = all ? Math.round((ok / all) * 100) : 0;
    const row = document.createElement('div');
    row.className = 'row';
    row.innerHTML = `<span>${cat}</span><div class="bar"><div style="width:${pct}%"></div></div><span>${all ? `${pct}%` : '-'}</span>`;
    box.appendChild(row);
  });

  // 최근 10판 점수 추이 (SVG)
  const recent = history.slice(-10);
  const W = 560, H = 170, padL = 36, padR = 16, padT = 18, padB = 28;
  const max = Math.max(50, ...recent.map((h) => h.score));
  const x = (i) => padL + (recent.length === 1 ? (W - padL - padR) / 2 : (i * (W - padL - padR)) / (recent.length - 1));
  const y = (v) => padT + (1 - v / max) * (H - padT - padB);
  const grid = [0, 0.5, 1].map((t) => {
    const v = Math.round(max * t);
    return `<line x1="${padL}" x2="${W - padR}" y1="${y(v)}" y2="${y(v)}" stroke="#e2e8f0"/><text x="${padL - 6}" y="${y(v) + 4}" text-anchor="end" font-size="11" fill="#64748b">${v}</text>`;
  }).join('');
  const line = recent.map((h, i) => `${i ? 'L' : 'M'}${x(i)} ${y(h.score)}`).join(' ');
  const dots = recent.map((h, i) => `<circle cx="${x(i)}" cy="${y(h.score)}" r="4" fill="#6366f1"/><text x="${x(i)}" y="${H - 8}" text-anchor="middle" font-size="11" fill="#64748b">${history.length - recent.length + i + 1}</text>`).join('');
  $('sTrend').innerHTML = `${grid}<path d="${line}" fill="none" stroke="#6366f1" stroke-width="2.5"/>${dots}`;

  // 모드별 기록
  const modes = Object.entries(MODES).map(([key, m]) => {
    const list = history.filter((h) => h.mode === key);
    if (!list.length) return `<tr><td>${m.label}</td><td>0판</td><td>-</td><td>-</td></tr>`;
    const best = Math.max(...list.map((h) => h.score));
    const avg = Math.round(list.reduce((a, h) => a + h.score, 0) / list.length);
    return `<tr><td>${m.label}</td><td>${list.length}판</td><td>${avg}</td><td>${best}</td></tr>`;
  }).join('');
  $('sModes').innerHTML = `<tr><th>모드</th><th>플레이</th><th>평균</th><th>최고</th></tr>${modes}`;
}

// 선생님에게 제출할 결과 파일(JSON) — 선생님 모드의 data/results/ 폴더에 넣어 분석
function exportResults() {
  const payload = {
    exportedAt: new Date().toISOString(),
    player: { name: profile.name || '익명', studentId: profile.studentId || '' },
    games: history,
  };
  const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' });
  const a = document.createElement('a');
  const who = (profile.studentId || profile.name || 'player').replace(/[^\w가-힣-]/g, '');
  a.href = URL.createObjectURL(blob);
  a.download = `quiz-results-${who}.json`;
  a.click();
  URL.revokeObjectURL(a.href);
}

// ---------- 프로필 ----------
function renderProfile() {
  $('pName').value = profile.name;
  $('pId').value = profile.studentId;
  $('pFavorite').value = profile.favorite;
  const box = $('pAvatars');
  box.innerHTML = '';
  AVATARS.forEach((emo) => {
    const b = document.createElement('button');
    b.type = 'button';
    b.textContent = emo;
    b.className = emo === profile.avatar ? 'active' : '';
    b.setAttribute('aria-label', `아바타 ${emo}`);
    // 입력 중인 닉네임·학번이 지워지지 않도록 아바타 선택 표시만 바꾼다
    b.addEventListener('click', () => {
      profile.avatar = emo;
      box.querySelectorAll('button').forEach((x) => { x.className = x === b ? 'active' : ''; });
    });
    box.appendChild(b);
  });
}
function renderHello() {
  $('helloName').textContent = profile.name ? `${profile.avatar} ${profile.name}님` : '👋 프로필을 만들어 보세요';
}

$('profileForm').addEventListener('submit', (e) => {
  e.preventDefault();
  profile = {
    ...profile,
    name: $('pName').value.trim(),
    studentId: $('pId').value.trim(),
    favorite: $('pFavorite').value,
  };
  writeJSON(PROFILE_KEY, profile);
  renderHello();
  show('startScreen');
});

// ---------- 메뉴 ----------
$('navHome').addEventListener('click', () => { stopTimer(); show('startScreen'); });
$('navRank').addEventListener('click', () => { stopTimer(); show('rankScreen'); renderRanking(game.mode); });
$('navStats').addEventListener('click', () => { stopTimer(); show('statsScreen'); renderStats(); });
$('navProfile').addEventListener('click', () => { stopTimer(); show('profileScreen'); renderProfile(); });
$('toRankBtn').addEventListener('click', () => { show('rankScreen'); renderRanking(game.mode); });
$('toStatsBtn').addEventListener('click', () => { show('statsScreen'); renderStats(); });
$('exportResultsBtn').addEventListener('click', exportResults);
$('clearHistoryBtn').addEventListener('click', () => {
  history = [];
  writeJSON(HISTORY_KEY, history);
  renderStats();
});
document.querySelectorAll('[data-go]').forEach((b) => b.addEventListener('click', () => show(b.dataset.go)));

renderHello();
