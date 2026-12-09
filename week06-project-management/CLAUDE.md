# CLAUDE.md — Study-02 할 일 관리 앱 (6주차)

## Project Overview
5주차 할 일 관리 앱(키워드 자동 분류 포함)을 데스크톱 전체 화면에 맞게 다시 배치한 버전.
이전 결과를 보관하려고 새 버전은 `web_version/` 폴더에 저장한다.

## Commands
- 실행: `web_version/index.html`을 브라우저로 열기

## Architecture
- `screenshot-before.png` — 개선 전 화면 캡처 (클로드 코드에 이미지로 전달한 것)
- `screenshot-after.png` — 개선 후 화면
- `web_version/index.html` — 2단 레이아웃 (사이드바 + 메인). 모든 요소 id는 5주차와 동일
- `web_version/style.css` — 5주차 기본 스타일 그대로
- `web_version/desktop.css` — 데스크톱 레이아웃 덮어쓰기 (사이드바 고정, 목록 다열 카드, 900px 미만 1단)
- `web_version/script.js`, `classifier.js` — 5주차와 동일한 기능 코드

## Rules
- 레이아웃을 바꿀 때 요소 id를 바꾸지 않는다 (script.js가 id로 요소를 찾음)
- 기능 변경 없이 화면 배치만 바꿀 때는 `desktop.css`만 수정한다
- 할 일 텍스트는 `textContent`로만 넣는다
