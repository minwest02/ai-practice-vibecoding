# CLAUDE.md — 냉장고를 부탁해 (Study-04, 에이전트 개선판)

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
- `store.py` — `data/users.json` 사용자 저장소 + `data/work/<id>.json` 작업 공간 (원자적 쓰기)
- `imaging.py` — API 전송 전 사진 축소(1024px), 해시, 사진 여부 확인
- `backup.py` — 백업/복원 (`python backup.py`, `python backup.py restore`)
- `templates/`, `static/style.css`

## Rules
- API 키는 `.env`에만. 키가 없으면 데모 모드로 동작하고 화면에 표시한다
- 모델 답변은 항상 JSON으로 요청하고, `ai.extract_json()`으로 코드 블록·설명이 섞인 답에 대비한다
- 비밀번호는 해시로만 저장한다
- 세션 쿠키에는 작은 값(user, wid)만 넣는다. 큰 데이터는 작업 공간 파일로
- 리다이렉트 대상은 `safe_next()`를 거친다

## Agents (.claude/agents)
- `code-bug-analyzer` (읽기 전용, opus, blue) — 리뷰 보고서만 작성
- `performance-optimizer` (모든 도구, inherit, green) — 측정 → 수정 → 테스트
- `ux-design-advisor` (모든 도구, inherit, orange) — 템플릿·CSS·문구만 수정
- 협업 순서: 리뷰 → 최적화 → UX (같은 파일을 동시에 고치지 않도록 **직렬**로)
