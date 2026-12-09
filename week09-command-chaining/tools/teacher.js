#!/usr/bin/env node
// 선생님 모드 — 학생들이 내보낸 결과 파일(data/results/*.json)을 모아 분석하고 보고서를 만든다.
//
// 사용법
//   node tools/teacher.js collect                 결과 파일 수집·검증 (몇 명, 몇 판)
//   node tools/teacher.js analyze                 학생별·카테고리별·문제별 분석 결과를 콘솔에 출력
//   node tools/teacher.js report [--absolute]     teacher_report.html 생성 (기본: 상대평가 등급)
//   node tools/teacher.js export                  report_detailed.csv 생성 (엑셀에서 열림, UTF-8 BOM)
//   node tools/teacher.js dashboard               collect → analyze → report → export 를 차례로 실행
const fs = require('fs');
const path = require('path');
const QUESTIONS = require(path.join(__dirname, '..', 'questions.js'));

const ROOT = path.join(__dirname, '..');
const RESULTS_DIR = path.join(ROOT, 'data', 'results');
const CATEGORIES = ['한국사', '과학', '지리', '예술과 문화'];

function collect(quiet = false) {
  if (!fs.existsSync(RESULTS_DIR)) throw new Error(`결과 폴더가 없습니다: ${RESULTS_DIR}`);
  const files = fs.readdirSync(RESULTS_DIR).filter((f) => f.endsWith('.json')).sort();
  const players = [];
  const problems = [];
  files.forEach((f) => {
    try {
      const data = JSON.parse(fs.readFileSync(path.join(RESULTS_DIR, f), 'utf-8'));
      if (!data.player || !Array.isArray(data.games)) throw new Error('player 또는 games 없음');
      players.push({ file: f, ...data });
    } catch (e) {
      problems.push(`${f}: ${e.message}`);
    }
  });
  if (!quiet) {
    console.log(`▶ collect: 결과 파일 ${files.length}개, 학생 ${players.length}명, 게임 ${players.reduce((a, p) => a + p.games.length, 0)}판`);
    problems.forEach((p) => console.log(`  ✗ 읽을 수 없는 파일 ${p}`));
  }
  if (!players.length) throw new Error('분석할 학생이 없습니다');
  return players;
}

function analyze(players, quiet = false) {
  const students = players.map((p) => {
    const g = p.games;
    const correct = g.reduce((a, x) => a + x.correct, 0);
    const total = g.reduce((a, x) => a + x.total, 0);
    const cat = {};
    CATEGORIES.forEach((c) => {
      let ok = 0;
      let all = 0;
      g.forEach((x) => { const v = x.perCategory && x.perCategory[c]; if (v) { ok += v.correct; all += v.total; } });
      cat[c] = all ? ok / all : null;
    });
    const rated = Object.entries(cat).filter(([, v]) => v !== null);
    const weakest = rated.length ? rated.sort((a, b) => a[1] - b[1])[0][0] : '-';
    return {
      name: p.player.name,
      studentId: p.player.studentId || '',
      games: g.length,
      avg: g.length ? g.reduce((a, x) => a + x.score, 0) / g.length : 0,
      best: g.length ? Math.max(...g.map((x) => x.score)) : 0,
      rate: total ? correct / total : 0,
      cat,
      weakest,
      lastPlayed: g.length ? g.map((x) => x.date).sort().at(-1) : '',
    };
  });

  // 문제별 오답 횟수 (게임에 기록된 wrongIds 기준)
  const wrongCount = {};
  players.forEach((p) => p.games.forEach((x) => (x.wrongIds || []).forEach((id) => { wrongCount[id] = (wrongCount[id] || 0) + 1; })));
  const hardest = Object.entries(wrongCount)
    .map(([id, n]) => ({ q: QUESTIONS.find((q) => q.id === Number(id)), n }))
    .filter((x) => x.q)
    .sort((a, b) => b.n - a.n)
    .slice(0, 5);

  const classCat = {};
  CATEGORIES.forEach((c) => {
    const vals = students.map((s) => s.cat[c]).filter((v) => v !== null);
    classCat[c] = vals.length ? vals.reduce((a, b) => a + b, 0) / vals.length : null;
  });

  if (!quiet) {
    console.log('▶ analyze');
    students.slice().sort((a, b) => b.avg - a.avg).forEach((s) => {
      console.log(`  ${s.name.padEnd(5)} 평균 ${s.avg.toFixed(0).padStart(4)} · 최고 ${String(s.best).padStart(4)} · 정답률 ${(s.rate * 100).toFixed(0).padStart(3)}% · 약한 분야 ${s.weakest}`);
    });
    console.log(`  반 카테고리 정답률: ${CATEGORIES.map((c) => `${c} ${classCat[c] === null ? '-' : `${Math.round(classCat[c] * 100)}%`}`).join(' · ')}`);
    console.log(`  가장 많이 틀린 문제: ${hardest.map((h) => `#${h.q.id}(${h.n}회)`).join(', ') || '없음'}`);
  }
  return { students, hardest, classCat };
}

// 등급: 처음(절대평가)에는 평균 점수 기준이라 모두 C가 나왔다 → 상대평가로 수정 (9주차 '기존 커스텀 명령만 업데이트하기')
function grade(students, mode = 'relative') {
  if (mode === 'absolute') {
    return students.map((s) => ({ ...s, grade: s.avg >= 400 ? 'A' : s.avg >= 300 ? 'B' : s.avg >= 200 ? 'C' : 'D' }));
  }
  // 상대평가: 평균 점수 순위 백분위 — 상위 20% A, 50%까지 B, 80%까지 C, 나머지 D (동점은 같은 등급)
  const sorted = students.slice().sort((a, b) => b.avg - a.avg);
  const n = sorted.length;
  return students.map((s) => {
    const rank = sorted.findIndex((x) => x.avg === s.avg) + 1; // 동점은 가장 높은 순위
    const pct = rank / n;
    const g = pct <= 0.2 ? 'A' : pct <= 0.5 ? 'B' : pct <= 0.8 ? 'C' : 'D';
    return { ...s, rank, grade: g };
  });
}

const esc = (t) => String(t).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const pct = (v) => (v === null ? '-' : `${Math.round(v * 100)}%`);

function report(result, mode) {
  const graded = grade(result.students, mode).sort((a, b) => b.avg - a.avg);
  const gradeCount = ['A', 'B', 'C', 'D'].map((g) => [g, graded.filter((s) => s.grade === g).length]);
  const html = `<!DOCTYPE html>
<html lang="ko"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>선생님 모드 — 상식 퀴즈 성적 보고서</title>
<style>
body{margin:0;background:#f1f5f9;color:#1e293b;font-family:"Pretendard","Apple SD Gothic Neo","Malgun Gothic",system-ui,sans-serif}
main{max-width:1040px;margin:0 auto;padding:32px 20px}
h1{margin:0 0 4px}.muted{color:#64748b}
.cards{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:20px 0}
.card{background:#fff;border-radius:14px;padding:16px;box-shadow:0 2px 8px rgba(15,23,42,.05)}
.card b{display:block;font-size:26px}
section{background:#fff;border-radius:14px;padding:20px;margin-bottom:16px;box-shadow:0 2px 8px rgba(15,23,42,.05)}
table{width:100%;border-collapse:collapse;font-size:14px}th,td{padding:9px 8px;border-bottom:1px solid #e2e8f0;text-align:center}
th{color:#64748b;font-weight:600}td.name{text-align:left;font-weight:600}
.g{display:inline-block;min-width:28px;padding:2px 8px;border-radius:8px;font-weight:800}
.gA{background:#dcfce7;color:#166534}.gB{background:#dbeafe;color:#1e40af}.gC{background:#fef3c7;color:#92400e}.gD{background:#fee2e2;color:#991b1b}
.bar{height:10px;background:#e2e8f0;border-radius:99px;overflow:hidden}.bar div{height:100%;background:#6366f1}
.catrow{display:grid;grid-template-columns:100px 1fr 50px;gap:10px;align-items:center;margin:8px 0}
@media(max-width:700px){.cards{grid-template-columns:repeat(2,1fr)}}
</style></head><body><main>
<h1>📋 상식 퀴즈 성적 보고서</h1>
<p class="muted">생성 ${new Date().toLocaleString('ko-KR')} · 등급 ${mode === 'absolute' ? '절대평가(평균 점수 기준)' : '상대평가(평균 점수 순위: 상위 20% A · 50% B · 80% C · 나머지 D)'}</p>
<div class="cards">
<div class="card"><span class="muted">학생</span><b>${graded.length}명</b></div>
<div class="card"><span class="muted">총 게임</span><b>${graded.reduce((a, s) => a + s.games, 0)}판</b></div>
<div class="card"><span class="muted">반 평균 점수</span><b>${Math.round(graded.reduce((a, s) => a + s.avg, 0) / graded.length)}</b></div>
<div class="card"><span class="muted">등급 분포</span><b style="font-size:18px">${gradeCount.map(([g, c]) => `${g} ${c}`).join(' · ')}</b></div>
</div>
<section><h2>학생별 성적</h2><table>
<tr><th>순위</th><th>이름</th><th>학번</th><th>게임</th><th>평균</th><th>최고</th><th>정답률</th>${CATEGORIES.map((c) => `<th>${c}</th>`).join('')}<th>약한 분야</th><th>등급</th></tr>
${graded.map((s, i) => `<tr><td>${i + 1}</td><td class="name">${esc(s.name)}</td><td>${esc(s.studentId)}</td><td>${s.games}</td><td>${Math.round(s.avg)}</td><td>${s.best}</td><td>${pct(s.rate)}</td>${CATEGORIES.map((c) => `<td>${pct(s.cat[c])}</td>`).join('')}<td>${esc(s.weakest)}</td><td><span class="g g${s.grade}">${s.grade}</span></td></tr>`).join('\n')}
</table></section>
<section><h2>반 전체 카테고리 정답률</h2>
${CATEGORIES.map((c) => `<div class="catrow"><span>${c}</span><div class="bar"><div style="width:${result.classCat[c] === null ? 0 : Math.round(result.classCat[c] * 100)}%"></div></div><span>${pct(result.classCat[c])}</span></div>`).join('')}
</section>
<section><h2>가장 많이 틀린 문제 Top 5</h2><table><tr><th>번호</th><th>분야</th><th>문제</th><th>정답</th><th>오답 횟수</th></tr>
${result.hardest.map((h) => `<tr><td>#${h.q.id}</td><td>${h.q.category}</td><td style="text-align:left">${esc(h.q.question)}</td><td>${esc(h.q.options[h.q.answer])}</td><td>${h.n}</td></tr>`).join('\n') || '<tr><td colspan="5">기록 없음</td></tr>'}
</table></section>
</main></body></html>`;
  fs.writeFileSync(path.join(ROOT, 'teacher_report.html'), html);
  console.log(`▶ report: teacher_report.html 생성 (${mode === 'absolute' ? '절대평가' : '상대평가'}, 등급 ${gradeCount.map(([g, c]) => `${g}${c}`).join(' ')})`);
  return graded;
}

function exportCsv(graded) {
  const head = ['순위', '이름', '학번', '게임 수', '평균 점수', '최고 점수', '정답률(%)', ...CATEGORIES.map((c) => `${c}(%)`), '약한 분야', '등급', '마지막 플레이'];
  const cell = (v) => (/[",\n]/.test(String(v)) ? `"${String(v).replace(/"/g, '""')}"` : String(v));
  const rows = graded.map((s, i) => [i + 1, s.name, s.studentId, s.games, Math.round(s.avg), s.best, Math.round(s.rate * 100),
    ...CATEGORIES.map((c) => (s.cat[c] === null ? '' : Math.round(s.cat[c] * 100))), s.weakest, s.grade, s.lastPlayed.slice(0, 10)]);
  const csv = '﻿' + [head, ...rows].map((r) => r.map(cell).join(',')).join('\r\n');
  fs.writeFileSync(path.join(ROOT, 'report_detailed.csv'), csv);
  console.log(`▶ export: report_detailed.csv 생성 (${graded.length}명)`);
}

const [cmd, ...args] = process.argv.slice(2);
const mode = args.includes('--absolute') ? 'absolute' : 'relative';
try {
  if (cmd === 'collect') collect();
  else if (cmd === 'analyze') analyze(collect(true));
  else if (cmd === 'report') report(analyze(collect(true), true), mode);
  else if (cmd === 'export') exportCsv(grade(analyze(collect(true), true).students, mode).sort((a, b) => b.avg - a.avg));
  else if (cmd === 'dashboard') {
    const players = collect();
    const result = analyze(players);
    const graded = report(result, mode);
    exportCsv(graded);
    console.log('✓ 선생님 대시보드 완료: teacher_report.html, report_detailed.csv');
  } else {
    console.log('사용법: node tools/teacher.js <collect | analyze | report [--absolute] | export | dashboard>');
    process.exitCode = 1;
  }
} catch (e) {
  console.log(`✗ ${e.message}`);
  process.exitCode = 1;
}
