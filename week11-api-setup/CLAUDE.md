# CLAUDE.md — Study-04 API 설정

## Project Overview
OpenRouter API로 이미지 인식 모델과 텍스트 생성 모델을 연결하는 준비 단계. 12주차 '냉장고를 부탁해' 앱의 기반.

## Commands
- 연동 테스트(실제 호출): `python3 test_api.py [이미지]`
- 단위 테스트(가짜 응답, 키 불필요): `python3 -m pytest -q`

## Architecture
- `openrouter.py` — `chat()`, `describe_image()`, `ask()`, 한국어 오류 `OpenRouterError`
- 모델: 이미지 인식 `VISION_MODEL`(기본 google/gemma-3-27b-it:free), 텍스트 `TEXT_MODEL`(기본 deepseek/deepseek-chat-v3.1:free)

## Security Rules (반드시 지킬 것)
- API 키는 `.env`의 `OPENROUTER_API_KEY`에만 둔다. 코드·README·커밋 메시지·로그에 키를 쓰지 않는다
- 키를 출력해야 하면 `masked()`로 앞 8자와 끝 4자만 보여 준다
- `.env`는 `.gitignore`에 있다. 새 비밀 값이 생기면 `.env.example`에 **빈 값으로** 항목만 추가한다

## Notes
- 무료 모델은 분당·하루 요청 수 제한이 있다 (429). 사용 기록은 OpenRouter → Activity
- 무료 모델 이름은 바뀔 수 있다 (404) → `.env`에서 모델 이름만 바꾸면 된다
