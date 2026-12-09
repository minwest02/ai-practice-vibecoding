#!/usr/bin/env node
// 선생님 모드 시연용 샘플 결과 파일을 만든다. (가상 학생 8명 — 실제 학생 데이터가 아님)
// 같은 결과가 나오도록 고정 시드 난수를 쓴다. 실행: node tools/make-sample-results.js
const fs = require('fs');
const path = require('path');
const QUESTIONS = require(path.join(__dirname, '..', 'questions.js'));

let seed = 20261209;
const rand = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
const POINTS = { 초급: 10, 중급: 20, 고급: 30 };
const CATEGORIES = ['한국사', '과학', '지리', '예술과 문화'];

// 이름, 가상 학번, 기본 실력(정답 확률), 분야별 보정
const STUDENTS = [
  ['가온', 'S01', 0.88, { 과학: 0.05 }], ['나래', 'S02', 0.80, { 한국사: 0.1 }],
  ['다솜', 'S03', 0.74, { '예술과 문화': 0.1, 과학: -0.1 }], ['라온', 'S04', 0.70, {}],
  ['마루', 'S05', 0.66, { 지리: -0.15 }], ['바다', 'S06', 0.61, { 지리: 0.1 }],
  ['사랑', 'S07', 0.55, { 한국사: -0.1 }], ['아라', 'S08', 0.48, {}],
];

const dir = path.join(__dirname, '..', 'data', 'results');
fs.mkdirSync(dir, { recursive: true });

STUDENTS.forEach(([name, id, skill, bonus], si) => {
  const games = [];
  const n = 3 + Math.floor(rand() * 4);
  for (let gi = 0; gi < n; gi += 1) {
    const picked = CATEGORIES.flatMap((c) => QUESTIONS.filter((q) => q.category === c).sort(() => rand() - 0.5).slice(0, 3));
    let score = 0;
    let streak = 0;
    let best = 0;
    const perCategory = {};
    const wrongIds = [];
    picked.forEach((q) => {
      const p = Math.min(0.97, skill + (bonus[q.category] || 0) - (q.difficulty === '고급' ? 0.15 : 0) + gi * 0.02);
      const ok = rand() < p;
      const c = perCategory[q.category] || (perCategory[q.category] = { correct: 0, total: 0 });
      c.total += 1;
      if (ok) {
        c.correct += 1;
        streak += 1;
        best = Math.max(best, streak);
        score += POINTS[q.difficulty] + (streak >= 3 ? Math.min(5 * (streak - 2), 20) : 0);
      } else {
        streak = 0;
        wrongIds.push(q.id);
      }
    });
    const day = String(1 + si + gi).padStart(2, '0');
    games.push({
      id: `${id}-${gi + 1}`, date: `2026-11-${day}T10:${String(10 + gi * 7).padStart(2, '0')}:00.000Z`, name, studentId: id,
      mode: 'normal', score, correct: picked.length - wrongIds.length, total: picked.length,
      bestStreak: best, hints: 0, perCategory, wrongIds,
    });
  }
  const file = path.join(dir, `quiz-results-${id}.json`);
  fs.writeFileSync(file, JSON.stringify({ sample: true, note: '선생님 모드 시연용 가상 데이터', player: { name, studentId: id }, games }, null, 2));
});
console.log(`가상 학생 ${STUDENTS.length}명의 샘플 결과 파일을 data/results/에 만들었습니다.`);
