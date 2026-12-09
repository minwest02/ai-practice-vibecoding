#!/usr/bin/env node
// 퀴즈 품질 점검 도구 — 커스텀 명령어(/quiz-validate, /quiz-range, /quiz-add)가 호출한다.
//
// 사용법
//   node tools/quiz-check.js lint                    데이터 형식 검사 (필드, 보기 4개, 정답 범위, id 중복)
//   node tools/quiz-check.js superlatives [카테고리]  최상급 표현 문제와 측정 기준(basis) 누락 검사
//   node tools/quiz-check.js range <시작> <끝>        구간의 난이도 평균·편차와 정답 위치 분포 분석
//   node tools/quiz-check.js summary                 카테고리·난이도·정답 위치 요약
//   node tools/quiz-check.js check                   9주차: 형식 + 중복 문제 + 최상급 기준을 한 번에 점검 (실패 시 종료 코드 1)
//   node tools/quiz-check.js stats                   9주차: 카테고리×난이도 표, 정답 위치 편향 진단
//   node tools/quiz-check.js backup                  9주차: questions.js를 backups/에 시각 붙여 복사
//   node tools/quiz-check.js leaderboard [폴더]       9주차: 결과 파일(JSON)을 모아 리더보드 집계 (기본 data/results)

const fs = require('fs');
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

// ───────── 9주차 추가 ─────────
const norm = (t) => t.replace(/[\s.,?!·〈〉《》'"]/g, '');

function duplicates() {
  const seen = new Map();
  const dups = [];
  QUESTIONS.forEach((q) => {
    const key = norm(q.question);
    if (seen.has(key)) dups.push([seen.get(key), q.id]);
    else seen.set(key, q.id);
  });
  // 같은 정답을 묻는 다른 문장 (정답 보기 + 카테고리가 같음)
  const sameAnswer = [];
  const byAnswer = new Map();
  QUESTIONS.forEach((q) => {
    const key = `${q.category}|${q.options[q.answer]}`;
    if (byAnswer.has(key)) sameAnswer.push([byAnswer.get(key), q.id, q.options[q.answer]]);
    else byAnswer.set(key, q.id);
  });
  return { dups, sameAnswer };
}

function check() {
  console.log('▶ 1/3 형식 검사');
  lint();
  const lintFailed = process.exitCode === 1;
  console.log('\n▶ 2/3 중복 검사');
  const { dups, sameAnswer } = duplicates();
  if (dups.length) dups.forEach(([a, b]) => console.log(`  ✗ #${a}와 #${b}의 문제 문장이 같음`));
  else console.log('  ✓ 같은 문장의 문제 없음');
  sameAnswer.forEach(([a, b, ans]) => console.log(`  ⚠ #${a}와 #${b}의 정답이 모두 '${ans}' — 같은 내용을 묻는지 확인`));
  console.log('\n▶ 3/3 최상급 기준 검사');
  process.exitCode = 0;
  superlatives('');
  const supFailed = process.exitCode === 1;
  const failed = lintFailed || dups.length > 0 || supFailed;
  console.log(`\n${failed ? '✗ 점검 실패 — 다음 단계로 넘어가지 마세요' : '✓ 모든 점검 통과'}`);
  process.exitCode = failed ? 1 : 0;
}

function stats() {
  summary();
  console.log('\n[카테고리 × 난이도]');
  console.log(`  ${'카테고리'.padEnd(8)} 초급 중급 고급 합계`);
  CATEGORIES.forEach((c) => {
    const pool = QUESTIONS.filter((q) => q.category === c);
    const n = (d) => String(pool.filter((q) => q.difficulty === d).length).padStart(4);
    console.log(`  ${c.padEnd(8)} ${n('초급')} ${n('중급')} ${n('고급')} ${String(pool.length).padStart(4)}`);
  });
  const counts = [0, 0, 0, 0];
  QUESTIONS.forEach((q) => { counts[q.answer] += 1; });
  const exp = QUESTIONS.length / 4;
  const biased = counts.map((n, i) => [n, i]).filter(([n]) => Math.abs(n - exp) > exp * 0.3);
  console.log('\n[진단]');
  if (biased.length) biased.forEach(([n, i]) => console.log(`  ⚠ 정답이 ${i + 1}번 보기에 ${n}개 (기대값 약 ${exp.toFixed(1)}개)`));
  else console.log('  ✓ 정답 위치 편향 없음');
  CATEGORIES.forEach((c) => Object.keys(DIFFICULTY).forEach((d) => {
    if (!QUESTIONS.some((q) => q.category === c && q.difficulty === d)) console.log(`  ⚠ 결손: ${c} ${d} 문제가 없음`);
  }));
}

function backup() {
  const dir = path.join(__dirname, '..', 'backups');
  fs.mkdirSync(dir, { recursive: true });
  const d = new Date();
  const p2 = (n) => String(n).padStart(2, '0');
  const name = `questions-${d.getFullYear()}${p2(d.getMonth() + 1)}${p2(d.getDate())}-${p2(d.getHours())}${p2(d.getMinutes())}${p2(d.getSeconds())}.js`;
  fs.copyFileSync(path.join(__dirname, '..', 'questions.js'), path.join(dir, name));
  console.log(`백업 완료: backups/${name} (${QUESTIONS.length}문제)`);
}

function loadResults(dirArg) {
  const dir = path.resolve(dirArg || path.join(__dirname, '..', 'data', 'results'));
  if (!fs.existsSync(dir)) return { dir, players: [] };
  const players = fs.readdirSync(dir).filter((f) => f.endsWith('.json')).map((f) => {
    const data = JSON.parse(fs.readFileSync(path.join(dir, f), 'utf-8'));
    return { file: f, ...data };
  });
  return { dir, players };
}

function leaderboard(dirArg) {
  const { dir, players } = loadResults(dirArg);
  if (!players.length) {
    console.log(`결과 파일이 없습니다: ${dir}`);
    process.exitCode = 1;
    return;
  }
  const rows = players.map((p) => {
    const games = p.games || [];
    const best = games.length ? Math.max(...games.map((g) => g.score)) : 0;
    const correct = games.reduce((a, g) => a + g.correct, 0);
    const total = games.reduce((a, g) => a + g.total, 0);
    return { name: p.player.name, id: p.player.studentId, games: games.length, best, rate: total ? correct / total : 0 };
  }).sort((a, b) => b.best - a.best || b.rate - a.rate);
  console.log(`리더보드 (${players.length}명, ${dir})`);
  rows.forEach((r, i) => console.log(`  ${String(i + 1).padStart(2)}. ${r.name.padEnd(6)} 최고 ${String(r.best).padStart(4)}점 · 정답률 ${(r.rate * 100).toFixed(0).padStart(3)}% · ${r.games}판`));
}

const [cmd, ...args] = process.argv.slice(2);
const commands = {
  lint,
  superlatives: () => superlatives(args.join(' ').trim()),
  range: () => range(args[0], args[1]),
  summary,
  check,
  stats,
  backup,
  leaderboard: () => leaderboard(args[0]),
};
if (commands[cmd]) commands[cmd]();
else {
  console.log('사용법: node tools/quiz-check.js <lint | superlatives [카테고리] | range <시작> <끝> | summary | check | stats | backup | leaderboard [폴더]>');
  process.exitCode = 1;
}
