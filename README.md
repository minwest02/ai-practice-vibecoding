# 인공지능활용실습 — 1~8주차 과제

클로드(Claude)와 클로드 코드(Claude Code)로 바이브 코딩을 실습한 결과물을 주차별로 정리한 저장소입니다.

| 항목 | 내용 |
|---|---|
| 과목 | 인공지능활용실습 |
| 이름 / 학번 | (박민서) / (243432) |
| GitHub | [@minwest02](https://github.com/minwest02) |
| 웹 데모 | https://minwest02.github.io/ai-practice-vibecoding/ (GitHub Pages) |

## 주차별 과제

| 주차 | 주제 | 결과물 | 데모 |
|---|---|---|---|
| 1주차 | [AI 어시스턴트](./week01-ai-assistant) | 클로드 아티팩트로 만든 시작 페이지 (시계·날씨·검색·기술 뉴스·할 일) | [열기](https://minwest02.github.io/ai-practice-vibecoding/week01-ai-assistant/) |
| 2주차 | [프롬프트 활용](./week02-prompt-prd) | 5W1H 기반 PRD, 단계별 프롬프트, 마케터 포트폴리오 웹페이지 | [열기](https://minwest02.github.io/ai-practice-vibecoding/week02-prompt-prd/) |
| 3주차 | [손글씨 인식 프로그램](./week03-handwriting-recognition) | MNIST 숫자 인식 (데스크톱 tkinter + 웹 Flask), 계층형 CLAUDE.md | 로컬 실행 (Python) |
| 4주차 | [단계별 프롬프트 활용](./week04-step-prompts-todo) | PRD → 5단계 프롬프트로 만든 할 일 관리 앱 | [열기](https://minwest02.github.io/ai-practice-vibecoding/week04-step-prompts-todo/) |
| 5주차 | [작업 재개와 효율성](./week05-resume-efficiency) | 키워드 기반 자동 카테고리 분류 추가 (`--resume`, 자동 승인, `/compact`) | [열기](https://minwest02.github.io/ai-practice-vibecoding/week05-resume-efficiency/) |
| 6주차 | [프로젝트 개선과 작업 관리](./week06-project-management) | 캡처 이미지로 데스크톱 UI 개선, `@` 참조 코드 점검 | [열기](https://minwest02.github.io/ai-practice-vibecoding/week06-project-management/web_version/) |
| 7주차 | [할루시네이션 없는 AI 콘텐츠](./week07-hallucination-quiz) | 상식 퀴즈 1단계 + CLAUDE.md 교차 검증 가이드라인 | [열기](https://minwest02.github.io/ai-practice-vibecoding/week07-hallucination-quiz/) |
| 8주차 | [자동화로 개발 효율 높이기](./week08-automation-custom-commands) | 퀴즈 2단계(점수·모드·힌트·순위) + 커스텀 명령어 3종 | [열기](https://minwest02.github.io/ai-practice-vibecoding/week08-automation-custom-commands/) |

각 주차 폴더의 `README.md`에 학습 내용, 사용한 프롬프트, 실행 방법, 핵심 키워드를 정리했습니다.

## 진행 흐름
```
1~2주차  클로드 웹 (아티팩트)        프롬프트 작성법, PRD, 웹페이지 제작
3주차    클로드 코드 설치·첫 프로젝트  Study-01 손글씨 인식, CLAUDE.md, /init, #
4~6주차  Study-02 할 일 관리 앱       단계별 프롬프트 → 세션 재개·컨텍스트 관리 → 이미지·@ 참조
7~8주차  Study-03 상식 퀴즈 게임      할루시네이션 검증(/memory, /clear) → 커스텀 명령어 자동화
```

## 클로드 코드 명령어 정리
| 명령어 | 주차 | 설명 |
|---|---|---|
| `/init` | 3, 4 | 프로젝트를 분석해 CLAUDE.md 생성 |
| `#` | 3 | 대화 중 규칙을 CLAUDE.md에 바로 추가 |
| `/status` · `/model` · `/help` | 4 | 상태 확인 · 모델 변경 · 명령어 목록 |
| `claude --resume` · `-c` | 5 | 이전 세션 선택 복원 · 최근 세션 이어하기 |
| `Shift + Tab` | 5 | 자동 승인 모드 전환 |
| `/context` · `/compact` | 5 | 컨텍스트 사용량 확인 · 대화 요약 |
| `@파일`, `@폴더` | 6 | 파일·폴더 참조 |
| `/config` · `/doctor` · `/export` | 6 | 설정 · 진단 · 대화 내보내기 |
| `/memory` · `/clear` | 7 | 프로젝트 메모리 편집 · 컨텍스트 초기화 |
| `.claude/commands/*.md` | 8 | 커스텀 명령어 (`$ARGUMENTS`, `$1`, `$2`) |

## 실행 환경
- 웹 결과물(1, 2, 4~8주차): 설치 없이 각 폴더의 `index.html`을 브라우저로 열면 됩니다.
- 3주차: Python 3.10+ 필요 → `pip install -r week03-handwriting-recognition/requirements.txt`
- 8주차 점검 스크립트: Node.js 필요 → `node week08-automation-custom-commands/tools/quiz-check.js summary`

> 🔒 수업용 팩트챗 API 키(`ANTHROPIC_AUTH_TOKEN`)는 개인 `settings.json`에만 저장하고 이 저장소에는 올리지 않았습니다.
