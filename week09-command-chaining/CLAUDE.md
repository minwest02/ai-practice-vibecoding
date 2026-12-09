# CLAUDE.md — Study-03 상식 퀴즈 게임

## Project Overview
한국사 · 과학 · 지리 · 예술과 문화 4개 분야의 4지선다 상식 퀴즈. 정답 여부를 즉시 알려 주고 최종 점수를 보여 준다.

## Commands
- 실행: `index.html`을 브라우저로 열기
- 문제 점검: `node tools/quiz-check.js lint` / `summary` / `superlatives 한국사` / `range 1 20`
- 전체 점검(체이닝용, 실패 시 종료 코드 1): `node tools/quiz-check.js check` · 통계 `stats` · 백업 `backup` · 리더보드 `leaderboard`
- 선생님 모드: `node tools/teacher.js collect | analyze | report [--absolute] | export | dashboard`
- 커스텀 명령어: `/quiz-validate`, `/quiz-range`, `/quiz-add`, `/quiz-check`, `/quiz-stats`, `/quiz-leaderboard`, `/quiz-daily`(통합)
- 선생님 명령어: `/collect-results`, `/analyze-results`, `/create-report`, `/export-report`, `/teacher-dashboard`(통합)

## Architecture
- `questions.js` — 문제 데이터 `QUESTIONS` 배열 (id, category, difficulty, question, options[4], answer, hint, explanation, basis)
- `game.js` — 게임 모드(일반·스피드·서바이벌), 점수 계산, 힌트, 타이머, 결과, 순위표(localStorage `quiz.rankings`)
- `style.css` — 화면 스타일
- `tools/quiz-check.js` — 문제 품질 점검 도구 (Node.js): `lint`, `superlatives [카테고리]`, `range <시작> <끝>`, `summary`
- `.claude/commands/` — 프로젝트 커스텀 명령어 `/quiz-validate`, `/quiz-range`, `/quiz-add`

## Game Rules
- 점수: 초급 10 · 중급 20 · 고급 30, 3연속 정답부터 연속 보너스 +5씩(최대 +20)
- 스피드 모드: 문제당 15초, 남은 초만큼 보너스, 시간 초과는 오답
- 서바이벌: 전체 문제 무작위, 목숨 3개
- 힌트: 문제당 1회, 사용 즉시 5점 차감(0점 아래로는 내려가지 않음)

## Code Style
- 문제를 추가·수정할 때는 `questions.js`만 바꾼다. 게임 로직에 문제를 하드코딩하지 않는다
- 사용자에게 보이는 문구는 한국어

## 교차 검증 가이드라인 (중요 — 문제를 만들거나 고칠 때 반드시 지킬 것)
퀴즈는 정보의 정확성이 생명이다. 할루시네이션을 막기 위해 모든 문제는 아래 항목을 통과해야 한다.

1. **사실이 검증 가능한가?**
   교과서, 백과사전, 정부·공식 기관(유네스코, 문화재청 등) 자료로 확인할 수 있는 사실만 출제한다.
   출처를 확인할 수 없는 정보는 절대 만들지 않는다.
2. **최상급 표현에 기준이 있는가?**
   '가장', '최초', '최대', '최고', '최소', '제일' 같은 표현을 쓰면 반드시 측정 기준을 `basis`에 적는다.
   예) 세계에서 가장 긴 강 → `basis: '전통적 측정 기준 (약 6,650km)'`
3. **논란이 있는 주제인가?**
   학설이나 측정 방법에 따라 답이 달라지면 문제에 기준을 밝히고, `explanation`에 다른 주장도 함께 소개한다.
   예) 아마존강이 더 길다는 연구가 있음을 해설에 명시
4. **정답이 하나뿐인가?**
   보기 중 정답으로 볼 수 있는 것이 둘 이상이면 안 된다. 범위(남한 지역, 현존하는 것 등)를 명확히 한다.
5. **숫자와 연도가 정확한가?**
   연도·수치는 두 개 이상의 자료로 교차 확인하고, 측정값이 바뀔 수 있는 것은 '약'을 붙이거나 측정 연도를 밝힌다.
6. **해설이 정답의 근거를 설명하는가?**
   정답인 이유와 헷갈리기 쉬운 오답이 틀린 이유를 함께 적는다.

## Data (3단계)
- `localStorage`: `quiz.rankings`(순위표), `quiz.history`(게임 기록), `quiz.profile`(프로필)
- 학생이 내보낸 결과 파일 → `data/results/*.json` 형식 `{player:{name,studentId}, games:[...]}`
- `data/results/`의 기본 파일은 `tools/make-sample-results.js`로 만든 **가상 학생 샘플**이다. 실제 학생 데이터와 섞지 않는다.

## Development Notes
- 정답 위치(answer 0~3)가 한쪽으로 몰리지 않게 고르게 배치한다
- 문제를 추가·수정한 뒤에는 반드시 `node tools/quiz-check.js lint`를 실행한다
- 난이도는 초급 / 중급 / 고급 세 단계
- 체이닝(`&&`)은 앞 단계가 실패하면 멈춘다. 그래서 점검 도구는 실패 시 반드시 0이 아닌 종료 코드를 돌려준다
- 백업 파일은 `backups/`에 쌓이며 Git에는 올리지 않는다
