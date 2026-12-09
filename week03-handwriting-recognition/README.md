# 3주차 · 클로드 코드로 손글씨 인식 프로그램 만들기 (Study-01)

## 학습 내용
- **터미널과 CLI**: 텍스트 명령어(`dir`, `mkdir`, `cd`)로 컴퓨터를 다루는 방법
- **클로드 코드 설치**: Node.js, Git 설치 → PowerShell에서 네이티브 인스톨러 실행 → PATH 등록 → `claude --version` 확인
- **수업용 접속**: 학교 팩트챗 API 키를 `%USERPROFILE%\.claude\settings.json`의 `env`에 등록
  (`ANTHROPIC_BASE_URL`, `ANTHROPIC_AUTH_TOKEN`, `ANTHROPIC_MODEL`) — **API 키는 절대 저장소에 올리지 않음**
- **MNIST**: 0~9 손글씨 숫자 이미지 7만 장(28×28 흑백)으로 이뤄진 표준 데이터세트
- **CLAUDE.md**: 클로드 코드가 실행할 때마다 읽는 프로젝트 설정 파일
  - `/init` — 현재 폴더를 분석해 CLAUDE.md 자동 생성
  - `#` — 대화 중 규칙을 CLAUDE.md(Project memory)에 바로 추가
  - **계층 구조** — 루트에는 공통 규칙, 하위 폴더에는 버전별 특화 규칙

## 실습 과정과 프롬프트
| 단계 | 프롬프트 / 명령 | 결과 |
|---|---|---|
| 1 | `손글씨로 숫자를 입력하면 이것을 인식하는 코드를 만들어서 실행해 줘. 모든 코드와 주석을 영어로 작성해 줘.` | `digit_recognition.py`, `requirements.txt` 생성 |
| 2 | `숫자 인식 프로그램을 윈도우 탐색기에서 클릭해서 실행할 수 있게 해 줘.` | 배치 파일(`.bat`) 생성 |
| 3 | `/init` | 프로젝트를 분석한 `CLAUDE.md` 생성 |
| 4 | `# 앞으로 만드는 모든 파일은 날짜와 시간을 주석으로 표시해 줘.` → 2. Project memory | 모든 파일 상단에 `Created:` 주석 |
| 5 | `손글씨 인식 프로그램을 웹 버전과 데스크톱 버전으로 나누어 개발하고 싶어. web_version과 desktop_version 폴더를 만들고, 각 폴더에 해당하는 CLAUDE.md 파일도 생성해 줘.` | 계층 구조 완성 |
| 6 | `웹 버전 프로그램을 브라우저에서 실행해 줘.` | `http://localhost:5000` 에서 실행 |

## 폴더 구조
```
week03-handwriting-recognition/      (= Study-01)
├── CLAUDE.md                 공통 규칙 (영어 코드/주석, 날짜·시간 주석, 실행 명령)
├── digit_model.py            두 버전이 함께 쓰는 모델: 학습·캐시·전처리·예측
├── requirements.txt
├── desktop_version/
│   ├── CLAUDE.md             데스크톱 전용 규칙
│   ├── digit_recognition.py  tkinter 그림판 + [Clear] [Recognize]
│   └── run_digit_recognition.bat   더블 클릭으로 실행
└── web_version/
    ├── CLAUDE.md             웹 전용 규칙
    ├── app.py                Flask 서버 (POST /predict)
    ├── templates/index.html  캔버스 + 확률 막대그래프
    └── run_web.bat
```

## 실행 방법 (Windows)
1. Python 3.10 이상 설치
2. **데스크톱 버전**: `desktop_version/run_digit_recognition.bat` 더블 클릭
3. **웹 버전**: `web_version/run_web.bat` 더블 클릭 → 브라우저에서 `http://localhost:5000` 자동 열림

또는 터미널에서:
```bash
pip install -r requirements.txt
python desktop_version/digit_recognition.py
python web_version/app.py
```

처음 실행하면 MNIST를 내려받아 1~3분 동안 학습하고 `model.joblib`에 저장합니다. 그다음부터는 바로 실행됩니다.
인터넷이 안 되면 scikit-learn에 내장된 8×8 숫자 데이터로 대신 학습합니다(정확도는 낮아짐).

## 모델 설명
- 모델: scikit-learn `MLPClassifier` (은닉층 256-128, ReLU)
- 전처리(MNIST 방식): 그린 숫자만 잘라 내기 → 20×20 상자에 비율 유지해 맞추기 → 28×28 가운데에 무게중심 정렬
- 결과: 예측 숫자와 신뢰도, 0~9 각각의 확률

## 핵심 키워드
- **손글씨 인식**: 사람이 쓴 글자를 컴퓨터가 판독해 디지털 데이터로 바꾸는 AI 기술 (OCR의 한 분야)
- **배치 파일**: 여러 명령어를 순서대로 실행하는 윈도우용 텍스트 파일
- **로컬호스트**: 내 컴퓨터를 가리키는 이름. `localhost:5000`은 내 컴퓨터의 5000번 포트
