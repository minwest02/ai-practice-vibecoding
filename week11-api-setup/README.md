# 11주차 · API 설정 (Study-04)

외부 AI 모델을 내 프로그램에 연결하는 **API**의 개념을 익히고, **오픈라우터(OpenRouter)** 에서 API 키를 발급받아 이미지 인식 모델(Gemma 3 27B)과 텍스트 생성 모델(DeepSeek V3.1)을 연결할 준비를 했습니다.

## 학습 내용
- **API(Application Programming Interface)**: 프로그램과 AI 모델을 잇는 다리. 레스토랑의 웨이터처럼 요청을 전달하고 결과만 받아 온다
- 직접 AI 모델을 만드는 대신 API를 쓰는 이유: 방대한 학습 데이터와 컴퓨팅 자원 없이 고성능 모델을 바로 사용
- **오픈라우터**: 여러 회사의 AI 모델을 한 곳에서 제공하는 API 통합 플랫폼 (푸드코트). 키 하나로 모델을 바꿔 가며 쓸 수 있다
  - 무료 모델에는 요청 수 제한이 있다 (강의 자료 기준 2025년 11월: 분당 20회, 하루 50회)
- **API 키**: 누가 요청했는지 인증하고 사용량을 관리하는 비밀 열쇠. 발급 화면에서 **한 번만** 보인다
- **`.env`**: API 키 같은 설정값을 코드와 분리해 두는 파일 → 무료/유료 모델 전환도 코드 수정 없이 가능
- **`.gitignore`**: `.env`가 깃허브에 올라가지 않도록 제외

## 실습
| 단계 | 내용 | 결과 |
|---|---|---|
| 1 | OpenRouter 가입 → Keys → Create API Key | 키는 내 컴퓨터의 `.env`에만 저장 (이 저장소에는 없음) |
| 2 | Models에서 Prompt pricing을 FREE로, Input Modalities로 모델 고르기 | 이미지: `google/gemma-3-27b-it:free` · 텍스트: `deepseek/deepseek-chat-v3.1:free` |
| 3 | `/init` → `CLAUDE.md` 생성 | [`CLAUDE.md`](./CLAUDE.md) — 키 보안 규칙 포함 |
| 4 | "OpenRouter에서 받은 API 키를 .env 파일로 저장했어. 이 키를 안전하게 사용할 수 있도록 준비해 줘." | [`.gitignore`](./.gitignore), [`.env.example`](./.env.example), [`openrouter.py`](./openrouter.py) |
| 5 | 두 모델 이름으로 API 연동 테스트 요청 | [`test_api.py`](./test_api.py) |

## 사용 방법
```bash
pip install requests python-dotenv
cp .env.example .env        # 윈도우: copy .env.example .env
# .env 를 열어 OPENROUTER_API_KEY= 뒤에 내 키를 붙여 넣기
python3 test_api.py         # 이미지 인식 + 텍스트 생성 각각 1회 호출
```
성공하면 OpenRouter → 프로필 → **Activity**의 Timestamp 열에 Gemma와 DeepSeek 호출 기록이 남습니다.

키가 없을 때는 이렇게 안내하고 끝납니다:
```
$ python3 test_api.py
✗ API 키가 없습니다. .env.example 을 .env 로 복사하고 OPENROUTER_API_KEY 를 채워 주세요.
```

## 키 없이 하는 검증 (단위 테스트)
실제 API 대신 가짜 응답을 넣어 요청 형식과 오류 처리를 확인합니다.
```
$ python3 -m pytest -q
9 passed
```
- 요청에 `Authorization: Bearer <키>`와 모델 이름이 들어가는지
- 이미지가 `data:image/png;base64,…` 형식으로 함께 전송되는지
- 401(잘못된 키) · 429(요청 한도) · 404(모델 이름 변경) · 500 오류가 한국어 안내로 바뀌는지
- 키를 화면에 보여 줄 때 가려지는지, `.env`가 `.gitignore`에 있는지

> `sample_fridge.png`는 테스트용으로 직접 그린 단순한 냉장고 그림입니다 (실제 사진 아님).
> 이 저장소에는 API 키가 들어 있지 않습니다. 실제 호출 결과는 각자 키를 넣어 확인해야 합니다.
