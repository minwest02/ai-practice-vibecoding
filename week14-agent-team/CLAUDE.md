# CLAUDE.md — Study-05 AI 개발팀

## Project Overview
서브에이전트 5명(PM·백엔드·프런트엔드·QA·AI 통합)으로 두 개의 웹앱을 만든다.
- `index.html` — AI 공감 다이어리 (한 줄 일기 → 감정 분석·공감 메시지, 기록 저장)
- `index_pdf.html` — PDF 요약 AI (PRD: `PRD_PDF_Summary_App.md`)

## Commands
- 실행: `python3 serve.py` → http://127.0.0.1:8000/ , /index_pdf.html  (표준 라이브러리만 사용)
- 서버 테스트: `python3 -m pytest -q`
- 브라우저 시나리오 테스트: `python3 tests/browser_test.py` (Playwright, 가짜 API 응답)

## Architecture
- `serve.py` — 페이지 2개 제공 + `/api/health`, `/api/chat` (OpenRouter 중계, 키는 `.env`에서 서버가 붙임)
- 각 HTML은 단일 파일(CSS·JS 포함). AI 호출은 `/api/chat` 한 곳으로만
- 키가 없거나 API가 실패하면 오프라인 분석(키워드 사전 / 문장 추출)으로 대체

## Rules
- API 키를 HTML·JS·README·커밋에 쓰지 않는다 (`tests/test_serve.py::test_no_key_in_html`)
- 모델 답은 JSON(다이어리)이나 정해진 형식(요약)으로 요청하고, 형식이 깨져도 앱이 멈추지 않게 한다
- 다이어리: 위기 표현이 있으면 자살예방 상담전화 109 안내를 보여 준다. 진단하지 않는다
- 저장소: 다이어리 기록은 localStorage `diary.entries`. PDF 파일은 어디에도 저장하지 않는다

## Agents (.claude/agents) — 모두 Sonnet, All tools
product-manager-prd(red) · backend-developer(blue) · frontend-developer(green) · qa-engineer(yellow) · ai-integration-specialist(purple)
