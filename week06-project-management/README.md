# 6주차 · 프로젝트 개선과 작업 관리 — 데스크톱 UI 개선 (Study-02 계속)

## 학습 내용
- **멀티모달 AI**: 텍스트·코드뿐 아니라 이미지도 함께 이해하는 AI. 화면을 캡처해 주면 긴 설명 없이 요구사항이 전달됨
- **이미지 전달**: 캡처 파일을 클로드 코드 창에 드래그 앤 드롭 → 입력창에 `[Image #1]` 표시 (파일 경로를 직접 입력해도 됨)
- **`@` 참조**: `@script.js`, `@web_version`처럼 파일·폴더를 바로 불러와 분석
- **프로젝트 관리 명령어**
  | 명령어 | 용도 |
  |---|---|
  | `/config` | 클로드 코드 설정 확인·변경 (권한, 출력 형식 등) |
  | `/doctor` | 설치 방식, 버전, 업데이트 권한 등 환경 진단 |
  | `/export` | 현재 대화를 클립보드나 파일(`todo-app-conversation.txt`)로 내보내기 |

## 실습 1: 캡처 이미지로 UI 개선
캡처 도구로 5주차 앱을 캡처해 [`screenshot-before.png`](./screenshot-before.png)로 저장하고 클로드 코드에 드래그했습니다.

```
[Image #1] 현재 디자인은 모바일에 최적화되어 있는 것 같아. 데스크톱 환경에서도 전체 화면에서 UI를 볼 수
있도록 디자인을 수정해 줘. 수정한 디자인은 'web_version'이라는 새로운 폴더를 생성한 뒤, 그곳에 저장해 줘.
```

| 개선 전 (5주차) | 개선 후 (`web_version`) |
|---|---|
| ![before](./screenshot-before.png) | ![after](./screenshot-after.png) |

**바뀐 점**
- 가운데 좁은 카드(560px) → 화면 전체를 쓰는 2단 레이아웃
- 진행률·카테고리·자동 분류·데이터 버튼을 왼쪽 고정 사이드바로 이동
- 할 일 목록을 여러 열 카드로 표시
- 창이 좁아지면(900px 미만) 자동으로 1단 배치

동작 확인: "내일 회사 스케줄 확인"을 입력하면 자동으로 '업무'로 분류되는 것까지 그대로 작동합니다.

## 실습 2: @ 참조로 코드 점검
```
@script.js 파일에서 다크 모드 관련 함수를 찾고 설명해 줘.
@web_version 폴더에 있는 파일들을 분석해서 할 일 관리 앱이 데스크톱 환경에 최적화되었는지 확인해 줘.
```
→ 결과는 [`code-review.md`](./code-review.md)에 정리했습니다.

## 실습 3: 프로젝트 관리 명령어
- `/config`로 현재 설정값 확인
- `/doctor`로 설치 상태 진단
- `/export` → `2. Save to file` → `todo-app-conversation.txt`로 대화 저장
  (대화 기록 파일은 개인 작업 기록이라 저장소에는 올리지 않았습니다)

## 결과물
```
week06-project-management/
├── CLAUDE.md
├── code-review.md            @ 참조 분석 결과
├── screenshot-before.png     개선 전 캡처
├── screenshot-after.png      개선 후 화면
└── web_version/
    ├── index.html            데스크톱 2단 레이아웃
    ├── desktop.css           데스크톱 전용 스타일
    ├── style.css
    ├── script.js
    └── classifier.js
```
실행: `web_version/index.html`을 브라우저로 엽니다.

## 핵심 키워드
- 캡처 이미지 전달 · `@` 파일/폴더 참조 · `/config` 설정 관리 · `/doctor` 시스템 진단 · `/export` 작업 기록 저장
