// 상식 퀴즈 게임 — 1단계: 기본 퀴즈 진행, 즉시 피드백, 최종 점수
const CATEGORY_ORDER = ['한국사', '과학', '지리', '예술과 문화'];
const PER_CATEGORY = 3;

const $ = (id) => document.getElementById(id);
const cssName = (category) => category.replace(/\s/g, '-');

let round = [];     // 이번 판에 출제할 문제
let index = 0;
let score = 0;
let answers = [];   // { q, picked, correct }

function shuffle(arr) {
  const a = [...arr];
  for (let i = a.length - 1; i > 0; i -= 1) {
    const j = Math.floor(Math.random() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}

// 분야별로 무작위 3문제씩 뽑아 분야 순서대로 출제
function buildRound() {
  return CATEGORY_ORDER.flatMap((cat) =>
    shuffle(QUESTIONS.filter((q) => q.category === cat)).slice(0, PER_CATEGORY));
}

function show(screenId) {
  ['startScreen', 'quizScreen', 'resultScreen'].forEach((id) => { $(id).hidden = id !== screenId; });
}

function startGame() {
  round = buildRound();
  index = 0;
  score = 0;
  answers = [];
  show('quizScreen');
  renderQuestion();
}

function renderQuestion() {
  const q = round[index];
  $('qCategory').textContent = q.category;
  $('qCategory').className = 'tag ' + cssName(q.category);
  $('qCounter').textContent = `${index + 1} / ${round.length}`;
  $('qScore').textContent = score;
  $('qProgress').style.width = `${(index / round.length) * 100}%`;
  $('qText').textContent = q.question;
  $('qBasis').hidden = !q.basis;
  $('qBasis').textContent = q.basis ? `📏 기준: ${q.basis}` : '';
  $('qFeedback').hidden = true;
  $('nextBtn').hidden = true;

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
}

function choose(picked) {
  const q = round[index];
  const correct = picked === q.answer;
  if (correct) score += 1;
  answers.push({ q, picked, correct });

  const buttons = $('qOptions').querySelectorAll('.option');
  buttons.forEach((b, i) => {
    b.disabled = true;
    if (i === q.answer) b.classList.add('correct');
    else if (i === picked) b.classList.add('wrong');
  });

  const fb = $('qFeedback');
  fb.className = 'feedback ' + (correct ? 'correct' : 'wrong');
  fb.innerHTML = `<strong>${correct ? '⭕ 정답입니다!' : '❌ 아쉬워요!'}</strong>`;
  const body = document.createElement('div');
  body.textContent = (correct ? '' : `정답은 ${q.answer + 1}번 '${q.options[q.answer]}'입니다. `) + q.explanation;
  fb.appendChild(body);
  fb.hidden = false;

  $('qScore').textContent = score;
  $('nextBtn').textContent = index === round.length - 1 ? '결과 보기' : '다음 문제';
  $('nextBtn').hidden = false;
  $('nextBtn').focus();
}

function next() {
  index += 1;
  if (index < round.length) renderQuestion();
  else showResult();
}

function showResult() {
  show('resultScreen');
  const total = round.length;
  $('rScore').textContent = `${score} / ${total}`;
  const rate = score / total;
  $('rMessage').textContent = rate === 1 ? '완벽해요! 상식 박사 🎉'
    : rate >= 0.75 ? '훌륭해요! 👏'
    : rate >= 0.5 ? '좋아요, 조금만 더! 💪'
    : '해설을 읽고 다시 도전해 보세요 📚';

  const breakdown = $('rBreakdown');
  breakdown.innerHTML = '';
  CATEGORY_ORDER.forEach((cat) => {
    const list = answers.filter((a) => a.q.category === cat);
    const ok = list.filter((a) => a.correct).length;
    const row = document.createElement('div');
    row.className = 'row';
    row.innerHTML = `<span>${cat}</span><div class="bar"><div style="width:${(ok / list.length) * 100}%"></div></div><span>${ok}/${list.length}</span>`;
    breakdown.appendChild(row);
  });

  const review = $('rReview');
  review.innerHTML = '';
  answers.filter((a) => !a.correct).forEach((a) => {
    const li = document.createElement('li');
    li.textContent = `${a.q.question} → ${a.q.options[a.q.answer]}`;
    review.appendChild(li);
  });
  $('rReviewTitle').hidden = review.children.length === 0;
}

$('startBtn').addEventListener('click', startGame);
$('nextBtn').addEventListener('click', next);
$('restartBtn').addEventListener('click', () => show('startScreen'));

// 키보드: 1~4로 답 고르기, Enter로 다음 문제
document.addEventListener('keydown', (e) => {
  if ($('quizScreen').hidden) return;
  if (['1', '2', '3', '4'].includes(e.key) && $('nextBtn').hidden) choose(Number(e.key) - 1);
});
