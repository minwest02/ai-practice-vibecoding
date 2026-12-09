# CLAUDE.md — Study-02 할 일 관리 앱

## Project Overview
업무·개인·공부 카테고리로 할 일을 관리하는 브라우저 앱. 빌드 도구나 서버 없이 `index.html`을 열면 실행된다.

## Commands
- 실행: `index.html`을 브라우저로 열기 (Windows: `start index.html`)
- 테스트: 별도 테스트 도구 없음. 브라우저에서 추가 → 완료 → 수정 → 삭제 → 내보내기/가져오기 순서로 수동 확인

## Tech Stack
- HTML5, CSS3 (CSS 변수로 라이트/다크 테마), Vanilla JavaScript (ES2020)
- 저장소: localStorage (`todoApp.todos`, `todoApp.theme`, `todoApp.classifier`)

## Architecture
- `index.html` — 화면 구조 (헤더, 대시보드, 입력 폼, 탭, 툴바, 목록, 푸터, 확인 창, 토스트)
- `style.css` — 레이아웃과 테마 변수
- `classifier.js` — 키워드 기반 자동 분류: `DEFAULT_KEYWORDS`, `suggestCategory(text, keywords)`, 설정 저장(`todoApp.classifier`)
- `script.js` — 상태(`state`) → `render()` 단방향 흐름
  - 조작: `addTodo`, `toggleTodo`, `deleteTodo`, `updateTodoText`
  - 화면: `renderTabs`, `renderDashboard`, `renderList`
  - 기타: `confirmDialog`, `toast`, `applyTheme`, `exportTodos`, `importTodos`

## Code Style
- 사용자에게 보이는 문구와 주석은 한국어
- 할 일 텍스트는 반드시 `textContent`로 넣는다 (innerHTML 금지 → XSS 방지)
- 데이터를 바꾼 뒤에는 항상 `saveTodos()` → `render()` 순서
- `alert/confirm` 대신 `confirmDialog()`와 `toast()` 사용

## Development Notes
- 자동 분류: 키워드가 가장 많이 일치한 카테고리를 추천. 동점이거나 일치가 없으면 추천하지 않음
- 추천은 항상 사용자 확인을 거친 뒤 적용 (자동 분류된 항목은 🤖 표시, `autoClassified: true`)
- 카테고리 키: `work`(업무), `personal`(개인), `study`(공부)
- 가져오기 시 `isValidTodo()`로 형식이 잘못된 항목은 걸러낸다
