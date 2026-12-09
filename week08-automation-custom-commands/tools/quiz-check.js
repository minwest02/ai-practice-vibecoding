#!/usr/bin/env node
// 퀴즈 품질 점검 도구 — 커스텀 명령어(/quiz-validate, /quiz-range, /quiz-add)가 호출한다.
//
// 사용법
//   node tools/quiz-check.js lint                    데이터 형식 검사 (필드, 보기 4개, 정답 범위, id 중복)
//   node tools/quiz-check.js superlatives [카테고리]  최상급 표현 문제와 측정 기준(basis) 누락 검사
//   node tools/quiz-check.js range <시작> <끝>        구간의 난이도 평균·편차와 정답 위치 분포 분석
//   node tools/quiz-check.js summary                 카테고리·난이도·정답 위치 요약

const path = require('path');
const QUESTIONS = require(path.join(__dirname, '..', 'questions.js'));

const CATEGORIES = ['한국사', '과학', '지리', '예술과 문화'];
const DIFFICULTY = { 초급: 1, 중급: 2, 고급: 3 };
const SUPERLATIVES = ['가장', '최초', '최대', '최고', '최소', '최장', '제일'];

const pct = (n, total) => (total ? `${((n / total) * 100).toFixed(1)}%` : '0%');

function lint() {
  const problems = [];
  const ids = new Set();
  QUESTIONS.forEach((q) => {
    const where = `#${q.id}`;
    if (ids.has(q.id)) problems.push(`${where}: id 중복`);
    ids.add(q.id);
    ['category', 'difficulty', 'question', 'hint', 'explanation'].forEach((f) => {
      if (!q[f] || typeof q[f] !== 'string') problems.push(`${where}: '${f}' 없음`);
    });
    if (!CATEGORIES.includes(q.category)) problems.push(`${where}: 알 수 없는 카테고리 '${q.category}'`);
    if (!(q.difficulty in DIFFICULTY)) problems.push(`${where}: 난이도는 초급/중급/고급 중 하나`);
    if (!Array.isArray(q.options) || q.options.length !== 4) problems.push(`${where}: 보기는 4개여야 함`);
    else if (new Set(q.options).size !== 4) problems.push(`${where}: 보기에 중복이 있음`);
    if (!Number.isInteger(q.answer) || q.answer < 0 || q.answer > 3) problems.push(`${where}: answer는 0~3`);
  });
  console.log(`형식 검사: 문제 ${QUESTIONS.length}개`);
  if (problems.length) {
    problems.forEach((p) => console.log(`  ✗ ${p}`));
    process.exitCode = 1;
  } else {
    console.log('  ✓ 문제 없음');
  }
}

function superlatives(category) {
  const pool = category ? QUESTIONS.filter((q) => q.category === category) : QUESTIONS;
  if (category && !pool.length) {
    console.log(`'${category}' 카테고리가 없습니다. 사용 가능: ${CATEGORIES.join(', ')}`);
    process.exitCode = 1;
    return;
  }
  const found = pool
    .map((q) => ({ q, words: SUPERLATIVES.filter((w) => q.question.includes(w)) }))
    .filter((x) => x.words.length);
  console.log(`최상급 표현 검사 (${category || '전체'}, ${pool.length}문제 중 ${found.length}문제 해당)`);
  let missing = 0;
  found.forEach(({ q, words }) => {
    const ok = Boolean(q.basis);
    if (!ok) missing += 1;
    console.log(`  ${ok ? '✓' : '✗'} #${q.id} [${q.category}] ${q.question}`);
    console.log(`      표현: ${words.join(', ')} | 기준: ${q.basis || '없음 → 측정 기준을 추가해야 함'}`);
  });
  if (missing) {
    console.log(`\n측정 기준이 없는 문제 ${missing}개`);
    process.exitCode = 1;
  } else {
    console.log('\n모든 최상급 표현에 측정 기준이 있습니다.');
  }
}

function range(start, end) {
  const s = Number(start);
  const e = Number(end);
  if (!Number.isInteger(s) || !Number.isInteger(e) || s > e) {
    console.log('사용법: node tools/quiz-check.js range <시작 번호> <끝 번호>  예) range 1 20');
    process.exitCode = 1;
    return;
  }
  const pool = QUESTIONS.filter((q) => q.id >= s && q.id <= e);
  if (!pool.length) {
    console.log(`${s}~${e}번 구간에 문제가 없습니다. (현재 1~${Math.max(...QUESTIONS.map((q) => q.id))}번)`);
    process.exitCode = 1;
    return;
  }
  const levels = pool.map((q) => DIFFICULTY[q.difficulty]);
  const mean = levels.reduce((a, b) => a + b, 0) / levels.length;
  const sd = Math.sqrt(levels.reduce((a, b) => a + (b - mean) ** 2, 0) / levels.length);

  console.log(`구간 분석: ${s}~${e}번 (${pool.length}문제)\n`);
  console.log('[난이도]  (초급=1, 중급=2, 고급=3)');
  Object.keys(DIFFICULTY).forEach((d) => {
    const n = pool.filter((q) => q.difficulty === d).length;
    console.log(`  ${d}: ${'■'.repeat(n).padEnd(20)} ${n}개 (${pct(n, pool.length)})`);
  });
  console.log(`  평균 ${mean.toFixed(2)} / 표준편차 ${sd.toFixed(2)}`);

  console.log('\n[정답 위치]');
  const counts = [0, 0, 0, 0];
  pool.forEach((q) => { counts[q.answer] += 1; });
  counts.forEach((n, i) => console.log(`  ${i + 1}번: ${'■'.repeat(n).padEnd(20)} ${n}개 (${pct(n, pool.length)})`));

  console.log('\n[카테고리]');
  CATEGORIES.forEach((c) => {
    const n = pool.filter((q) => q.category === c).length;
    if (n) console.log(`  ${c}: ${n}개`);
  });

  const warnings = [];
  const expected = pool.length / 4;
  counts.forEach((n, i) => {
    if (pool.length >= 8 && n > expected * 1.6) warnings.push(`정답이 ${i + 1}번에 몰려 있음 (${n}개)`);
    if (pool.length >= 8 && n < expected * 0.4) warnings.push(`${i + 1}번이 정답으로 거의 쓰이지 않음 (${n}개)`);
  });
  if (mean < 1.4) warnings.push('쉬운 문제가 많음 → 중급·고급 문제 보강 권장');
  if (mean > 2.4) warnings.push('어려운 문제가 많음 → 초급 문제 보강 권장');
  if (pool.length >= 6 && sd < 0.4) warnings.push('난이도가 한 단계에 몰려 있음 → 난이도를 섞을 것');
  console.log('\n[진단]');
  if (warnings.length) warnings.forEach((w) => console.log(`  ⚠ ${w}`));
  else console.log('  ✓ 난이도와 정답 위치가 고르게 분포되어 있습니다.');
}

function summary() {
  console.log(`전체 ${QUESTIONS.length}문제 · 다음 id: ${Math.max(...QUESTIONS.map((q) => q.id)) + 1}`);
  CATEGORIES.forEach((c) => {
    const pool = QUESTIONS.filter((q) => q.category === c);
    const byLevel = Object.keys(DIFFICULTY).map((d) => `${d} ${pool.filter((q) => q.difficulty === d).length}`).join(', ');
    console.log(`  ${c}: ${pool.length}문제 (${byLevel})`);
  });
  const counts = [0, 0, 0, 0];
  QUESTIONS.forEach((q) => { counts[q.answer] += 1; });
  console.log(`  정답 위치: ${counts.map((n, i) => `${i + 1}번 ${n}`).join(' · ')}`);
}

const [cmd, ...args] = process.argv.slice(2);
const commands = {
  lint,
  superlatives: () => superlatives(args.join(' ').trim()),
  range: () => range(args[0], args[1]),
  summary,
};
if (commands[cmd]) commands[cmd]();
else {
  console.log('사용법: node tools/quiz-check.js <lint | superlatives [카테고리] | range <시작> <끝> | summary>');
  process.exitCode = 1;
}
