// 할 일 관리 앱 — 순수 JavaScript (프레임워크 없음)
// Step 1: 추가/완료/삭제 + localStorage 저장
// Step 2: 카테고리(업무/개인/공부)와 탭 필터
// Step 3: 진행률 대시보드, 더블 클릭 수정
// Step 4: 다크 모드, 완료 항목 일괄 삭제, 단축키
// Step 5: 정렬, 오늘의 격언, JSON 내보내기/가져오기
// 5주차: 키워드 기반 자동 카테고리 분류 (classifier.js) — 추천, 자동 재분류, 분류 설정

const STORAGE_KEY = 'todoApp.todos';
const THEME_KEY = 'todoApp.theme';

const CATEGORIES = {
  work: { label: '업무', icon: '💼', color: 'var(--work)' },
  personal: { label: '개인', icon: '🏠', color: 'var(--personal)' },
  study: { label: '공부', icon: '📚', color: 'var(--study)' },
};

const QUOTES = [
  ['천 리 길도 한 걸음부터.', '속담'],
  ['시작이 반이다.', '속담'],
  ['티끌 모아 태산.', '속담'],
  ['낙숫물이 댓돌을 뚫는다.', '속담'],
  ['구슬이 서 말이라도 꿰어야 보배.', '속담'],
  ['백지장도 맞들면 낫다.', '속담'],
  ['오늘 할 일을 내일로 미루지 말자.', '격언'],
];

// ---------- 상태 ----------
const state = {
  todos: loadTodos(),
  category: 'all',   // 탭 필터
  status: 'all',     // all | active | done
  search: '',
  sort: 'newest',
  editingId: null,
  classifier: loadClassifierSettings(),
};

const $ = (sel) => document.querySelector(sel);

// ---------- 저장/불러오기 ----------
function loadTodos() {
  try {
    const data = JSON.parse(localStorage.getItem(STORAGE_KEY));
    return Array.isArray(data) ? data.filter(isValidTodo) : [];
  } catch (e) {
    return [];
  }
}
function saveTodos() {
  try { localStorage.setItem(STORAGE_KEY, JSON.stringify(state.todos)); } catch (e) { /* 저장 불가 환경 */ }
}
function isValidTodo(t) {
  return t && typeof t.text === 'string' && t.text.trim() !== '' && CATEGORIES[t.category] && typeof t.done === 'boolean';
}
function uid() {
  return Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
}

// ---------- 할 일 조작 ----------
function addTodo(text, category, autoClassified = false) {
  state.todos.unshift({ id: uid(), text, category, done: false, createdAt: Date.now(), completedAt: null, autoClassified });
  saveTodos();
  render();
}
function toggleTodo(id) {
  const t = state.todos.find((x) => x.id === id);
  if (!t) return;
  t.done = !t.done;
  t.completedAt = t.done ? Date.now() : null;
  saveTodos();
  render();
}
function deleteTodo(id) {
  state.todos = state.todos.filter((x) => x.id !== id);
  saveTodos();
  render();
  toast('삭제했습니다');
}
function updateTodoText(id, text) {
  const t = state.todos.find((x) => x.id === id);
  if (t && text.trim()) t.text = text.trim();
  state.editingId = null;
  saveTodos();
  render();
}

// ---------- 필터/정렬 ----------
function visibleTodos() {
  const q = state.search.trim().toLowerCase();
  const list = state.todos.filter((t) =>
    (state.category === 'all' || t.category === state.category)
    && (state.status === 'all' || (state.status === 'done' ? t.done : !t.done))
    && (!q || t.text.toLowerCase().includes(q)));
  const order = Object.keys(CATEGORIES);
  const sorters = {
    newest: (a, b) => b.createdAt - a.createdAt,
    oldest: (a, b) => a.createdAt - b.createdAt,
    name: (a, b) => a.text.localeCompare(b.text, 'ko'),
    category: (a, b) => order.indexOf(a.category) - order.indexOf(b.category) || b.createdAt - a.createdAt,
    activeFirst: (a, b) => Number(a.done) - Number(b.done) || b.createdAt - a.createdAt,
  };
  return list.sort(sorters[state.sort]);
}

// ---------- 렌더링 ----------
function render() {
  renderTabs();
  renderDashboard();
  renderList();
}

function renderTabs() {
  const tabs = $('#categoryTabs');
  tabs.innerHTML = '';
  const entries = [['all', { label: '전체', icon: '📋' }], ...Object.entries(CATEGORIES)];
  entries.forEach(([key, c]) => {
    const count = key === 'all' ? state.todos.length : state.todos.filter((t) => t.category === key).length;
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'tab' + (state.category === key ? ' active' : '');
    btn.innerHTML = `${c.icon} ${c.label}<span class="count">${count}</span>`;
    btn.addEventListener('click', () => { state.category = key; render(); });
    tabs.appendChild(btn);
  });
}

function renderDashboard() {
  const total = state.todos.length;
  const done = state.todos.filter((t) => t.done).length;
  const pct = total ? Math.round((done / total) * 100) : 0;
  $('#overallRing').style.setProperty('--pct', pct);
  $('#overallPct').textContent = pct + '%';
  $('#overallText').textContent = total
    ? `${total}개 중 ${done}개 완료 · ${total - done}개 남음`
    : '할 일이 없습니다';

  const mini = $('#miniProgress');
  mini.innerHTML = '';
  Object.entries(CATEGORIES).forEach(([key, c]) => {
    const items = state.todos.filter((t) => t.category === key);
    const d = items.filter((t) => t.done).length;
    const p = items.length ? Math.round((d / items.length) * 100) : 0;
    const row = document.createElement('div');
    row.className = 'mini';
    row.innerHTML = `<span>${c.icon} ${c.label}</span>
      <div class="track"><div class="fill" style="width:${p}%;background:${c.color}"></div></div>
      <span>${d}/${items.length}</span>`;
    mini.appendChild(row);
  });
}

function renderList() {
  const list = $('#todoList');
  list.innerHTML = '';
  const items = visibleTodos();
  $('#emptyMessage').hidden = items.length > 0;

  items.forEach((t) => {
    const li = document.createElement('li');
    li.className = 'todo' + (t.done ? ' done' : '');
    li.dataset.id = t.id;

    const cb = document.createElement('input');
    cb.type = 'checkbox';
    cb.checked = t.done;
    cb.setAttribute('aria-label', `${t.text} 완료`);
    cb.addEventListener('change', () => toggleTodo(t.id));
    li.appendChild(cb);

    if (state.editingId === t.id) {
      const input = document.createElement('input');
      input.type = 'text';
      input.className = 'edit';
      input.value = t.text;
      input.maxLength = 100;
      let finished = false;
      const finish = (save) => {
        if (finished) return;
        finished = true;
        if (save) updateTodoText(t.id, input.value);
        else { state.editingId = null; render(); }
      };
      input.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') finish(true);
        if (e.key === 'Escape') { e.stopPropagation(); finish(false); }
      });
      input.addEventListener('blur', () => finish(true));
      li.appendChild(input);
      setTimeout(() => { input.focus(); input.select(); });
    } else {
      const span = document.createElement('span');
      span.className = 'text';
      span.textContent = t.text;
      span.title = '더블 클릭해서 수정';
      span.addEventListener('dblclick', () => { state.editingId = t.id; render(); });
      li.appendChild(span);
    }

    const badge = document.createElement('span');
    badge.className = `badge ${t.category}`;
    badge.textContent = CATEGORIES[t.category].label;
    li.appendChild(badge);

    if (t.autoClassified) {
      const auto = document.createElement('span');
      auto.className = 'auto';
      auto.textContent = '🤖';
      auto.title = '키워드 분석으로 자동 분류됨';
      li.appendChild(auto);
    }

    const time = document.createElement('time');
    const date = new Date(t.createdAt);
    time.dateTime = date.toISOString();
    time.textContent = `${date.getMonth() + 1}/${date.getDate()}`;
    li.appendChild(time);

    const del = document.createElement('button');
    del.type = 'button';
    del.className = 'delete';
    del.textContent = '×';
    del.title = '삭제';
    del.setAttribute('aria-label', `${t.text} 삭제`);
    del.addEventListener('click', () => deleteTodo(t.id));
    li.appendChild(del);

    list.appendChild(li);
  });
}

// ---------- 확인 창 / 토스트 ----------
function confirmDialog(message, okText = '확인', cancelText = '취소') {
  return new Promise((resolve) => {
    const modal = $('#modal');
    $('#modalMessage').textContent = message;
    $('#modalOk').textContent = okText;
    $('#modalCancel').textContent = cancelText;
    modal.hidden = false;
    $('#modalOk').focus();
    const close = (result) => {
      modal.hidden = true;
      $('#modalOk').onclick = null;
      $('#modalCancel').onclick = null;
      document.removeEventListener('keydown', onKey, true);
      resolve(result);
    };
    const onKey = (e) => {
      if (e.key === 'Escape') { e.stopPropagation(); close(false); }
    };
    $('#modalOk').onclick = () => close(true);
    $('#modalCancel').onclick = () => close(false);
    document.addEventListener('keydown', onKey, true);
  });
}
let toastTimer;
function toast(message) {
  const el = $('#toast');
  el.textContent = message;
  el.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove('show'), 1800);
}

// ---------- 다크 모드 ----------
function applyTheme(theme) {
  document.body.classList.toggle('dark', theme === 'dark');
  $('#themeToggle').textContent = theme === 'dark' ? '☀️' : '🌙';
  try { localStorage.setItem(THEME_KEY, theme); } catch (e) { /* 무시 */ }
}
function toggleTheme() {
  applyTheme(document.body.classList.contains('dark') ? 'light' : 'dark');
}

// ---------- 내보내기 / 가져오기 ----------
function exportTodos() {
  const blob = new Blob([JSON.stringify(state.todos, null, 2)], { type: 'application/json' });
  const a = document.createElement('a');
  const d = new Date();
  a.href = URL.createObjectURL(blob);
  a.download = `todos-${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}.json`;
  a.click();
  URL.revokeObjectURL(a.href);
  toast(`${state.todos.length}개 항목을 내보냈습니다`);
}
async function importTodos(file) {
  try {
    const data = JSON.parse(await file.text());
    if (!Array.isArray(data)) throw new Error('형식 오류');
    const valid = data.filter(isValidTodo).map((t) => ({
      id: t.id || uid(),
      text: t.text.trim(),
      category: t.category,
      done: t.done,
      createdAt: Number(t.createdAt) || Date.now(),
      completedAt: t.completedAt || null,
      autoClassified: Boolean(t.autoClassified),
    }));
    const ok = await confirmDialog(`${valid.length}개 항목을 가져옵니다.\n현재 목록을 가져온 목록으로 바꿀까요?`, '바꾸기');
    if (!ok) return;
    state.todos = valid;
    saveTodos();
    render();
    toast('목록을 복원했습니다');
  } catch (e) {
    toast('JSON 파일을 읽을 수 없습니다');
  }
}

// ---------- 이벤트 ----------
$('#addForm').addEventListener('submit', async (e) => {
  e.preventDefault();
  const input = $('#todoInput');
  const text = input.value.trim();
  if (!text) { input.focus(); return; }
  const chosen = $('#categorySelect').value;
  let category = chosen;
  let auto = false;

  // 키워드 분석: 선택한 카테고리와 추천 카테고리가 다르면 물어본다
  if (state.classifier.enabled) {
    const suggestion = suggestCategory(text, state.classifier.keywords);
    if (suggestion && suggestion.category !== chosen) {
      const to = CATEGORIES[suggestion.category];
      const ok = await confirmDialog(
        `"${text}"은(는) '${to.label}' 카테고리로 보여요.\n감지된 키워드: ${suggestion.matched.join(', ')}\n\n'${to.label}'(으)로 분류할까요?`,
        `${to.icon} ${to.label}(으)로 분류`,
        `${CATEGORIES[chosen].label} 유지`,
      );
      if (ok) { category = suggestion.category; auto = true; }
    }
  }
  addTodo(text, category, auto);
  if (auto) toast(`'${CATEGORIES[category].label}' 카테고리로 분류했습니다`);
  input.value = '';
  input.focus();
});

// 자동 재분류: 기존 항목 전체를 키워드로 다시 분석
$('#reclassifyBtn').addEventListener('click', async () => {
  const changes = state.todos
    .map((t) => ({ t, s: suggestCategory(t.text, state.classifier.keywords) }))
    .filter(({ t, s }) => s && s.category !== t.category);
  if (!changes.length) { toast('바꿀 항목이 없습니다. 모두 알맞게 분류되어 있어요'); return; }
  const preview = changes.slice(0, 5)
    .map(({ t, s }) => `· ${t.text}: ${CATEGORIES[t.category].label} → ${CATEGORIES[s.category].label}`).join('\n');
  const more = changes.length > 5 ? `\n…외 ${changes.length - 5}개` : '';
  if (!(await confirmDialog(`${changes.length}개 항목의 카테고리를 바꿀까요?\n\n${preview}${more}`, '재분류'))) return;
  changes.forEach(({ t, s }) => { t.category = s.category; t.autoClassified = true; });
  saveTodos();
  render();
  toast(`${changes.length}개 항목을 재분류했습니다`);
});

// 분류 설정 창
function renderClassifyStatus() {
  const el = $('#classifyStatus');
  el.textContent = state.classifier.enabled ? '🤖 스마트 키워드 분석 켜짐' : '🤖 자동 분류 꺼짐';
  el.classList.toggle('on', state.classifier.enabled);
}
function fillSettings(settings) {
  $('#classifyEnabled').checked = settings.enabled;
  $('#kwWork').value = settings.keywords.work.join(', ');
  $('#kwPersonal').value = settings.keywords.personal.join(', ');
  $('#kwStudy').value = settings.keywords.study.join(', ');
}
const splitKeywords = (v) => [...new Set(v.split(',').map((s) => s.trim()).filter(Boolean))];
$('#classifySettingsBtn').addEventListener('click', () => {
  fillSettings(state.classifier);
  $('#settingsModal').hidden = false;
  $('#classifyEnabled').focus();
});
$('#settingsCancel').addEventListener('click', () => { $('#settingsModal').hidden = true; });
$('#settingsReset').addEventListener('click', () => fillSettings({ enabled: true, keywords: DEFAULT_KEYWORDS }));
$('#settingsForm').addEventListener('submit', (e) => {
  e.preventDefault();
  state.classifier = {
    enabled: $('#classifyEnabled').checked,
    keywords: {
      work: splitKeywords($('#kwWork').value),
      personal: splitKeywords($('#kwPersonal').value),
      study: splitKeywords($('#kwStudy').value),
    },
  };
  saveClassifierSettings(state.classifier);
  $('#settingsModal').hidden = true;
  renderClassifyStatus();
  toast('분류 설정을 저장했습니다');
});
$('#settingsModal').addEventListener('keydown', (e) => {
  if (e.key === 'Escape') { e.stopPropagation(); $('#settingsModal').hidden = true; }
});
$('#searchInput').addEventListener('input', (e) => { state.search = e.target.value; renderList(); });
$('#statusFilter').addEventListener('change', (e) => { state.status = e.target.value; renderList(); });
$('#sortSelect').addEventListener('change', (e) => { state.sort = e.target.value; renderList(); });
$('#themeToggle').addEventListener('click', toggleTheme);
$('#clearDone').addEventListener('click', async () => {
  const count = state.todos.filter((t) => t.done).length;
  if (!count) { toast('완료된 항목이 없습니다'); return; }
  if (!(await confirmDialog(`완료된 항목 ${count}개를 삭제할까요?`, '삭제'))) return;
  state.todos = state.todos.filter((t) => !t.done);
  saveTodos();
  render();
  toast(`${count}개 항목을 삭제했습니다`);
});
$('#exportBtn').addEventListener('click', exportTodos);
$('#importBtn').addEventListener('click', () => $('#importFile').click());
$('#importFile').addEventListener('change', (e) => {
  if (e.target.files[0]) importTodos(e.target.files[0]);
  e.target.value = '';
});

// 단축키 (입력 중일 때는 동작하지 않음)
document.addEventListener('keydown', (e) => {
  const typing = ['INPUT', 'SELECT', 'TEXTAREA'].includes(document.activeElement.tagName);
  if (e.key === 'Escape') {
    if (document.activeElement === $('#searchInput')) { $('#searchInput').value = ''; state.search = ''; renderList(); }
    document.activeElement.blur();
    return;
  }
  if (typing || e.ctrlKey || e.metaKey || e.altKey || !$('#modal').hidden || !$('#settingsModal').hidden) return;
  if (e.key === 'n' || e.key === 'N') { e.preventDefault(); $('#todoInput').focus(); }
  else if (e.key === '/') { e.preventDefault(); $('#searchInput').focus(); }
  else if (e.key === 'd' || e.key === 'D') { toggleTheme(); }
});

// ---------- 시작 ----------
(function init() {
  const d = new Date();
  const days = ['일', '월', '화', '수', '목', '금', '토'];
  $('#today').textContent = `${d.getFullYear()}년 ${d.getMonth() + 1}월 ${d.getDate()}일 ${days[d.getDay()]}요일`;
  const [q, who] = QUOTES[Math.floor(Math.random() * QUOTES.length)];
  $('#quote').innerHTML = `“${q}”<cite>— ${who}</cite>`;
  let theme = 'light';
  try { theme = localStorage.getItem(THEME_KEY) || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'); } catch (e) { /* 무시 */ }
  applyTheme(theme);
  renderClassifyStatus();
  render();
})();
