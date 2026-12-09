# CLAUDE.md — 냉장고를 부탁해 (Study-04)

## Project Overview
냉장고 사진 → 이미지 인식 모델이 식재료 인식 → 텍스트 생성 모델이 레시피 추천 → 로그인 사용자는 레시피 저장·대시보드.
PRD: `PRD_step1.md`(재료 인식) → `PRD_step2.md`(레시피) → `PRD_step3.md`(프로필·저장)

## Commands
- 실행: `python app.py` → http://localhost:5000
- 테스트: `python -m pytest -q` (실제 API를 부르지 않음)

## Architecture
- `app.py` — Flask 라우트 (`/recognize`, `/recipes`, `/save/<i>`, `/my`, `/dashboard`, `/login`, `/register`)
- `ai.py` — 프롬프트, JSON 추출·파싱, 데모 모드
- `openrouter.py` — OpenRouter 호출 (11주차)
- `store.py` — `data/users.json` 파일 저장소 (프로토타입)
- `templates/`, `static/style.css`

## Rules
- API 키는 `.env`에만. 키가 없으면 데모 모드로 동작하고 화면에 표시한다
- 모델 답변은 항상 JSON으로 요청하고, `ai.extract_json()`으로 코드 블록·설명이 섞인 답에 대비한다
- 비밀번호는 해시로만 저장한다
