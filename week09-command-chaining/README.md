# 9주차 · 명령어 체이닝을 통한 유지보수 전략 (Study-03 계속)

8주차 퀴즈 게임에 **3단계(데이터 저장 · 순위 · 통계)** 를 더하고, 커스텀 명령어를 **체이닝**하고 **통합 명령어**로 묶어 일일 유지보수를 자동화했습니다. 마지막으로 클로드 코드가 스스로 필요한 명령어를 설계하는 **선생님 모드**를 만들었습니다.

▶ 실행: `index.html`을 브라우저로 열기 · 선생님 보고서 예시: [`teacher_report.html`](./teacher_report.html)

## 학습 내용
- **명령어 체이닝(command chaining)**: 여러 커스텀 명령어를 순서대로 연결해 반복 작업을 한 번에 처리
  - `&&`로 연결하면 **앞 명령이 성공했을 때만** 다음 명령이 실행된다 → 검증이 실패하면 통계·백업이 진행되지 않음
  - 예: `/quiz-add 한국사 고급 && /quiz-check && /quiz-stats`
- **통합 커스텀 명령어**: 매일 하는 업데이트·검증·백업·리포트를 하나의 명령어(`/quiz-daily`)로 묶기
  - 주의: 할루시네이션을 막기 위해 ① 파일 구조를 먼저 확인 ② 작은 단위로 테스트 ③ 단계별 검증
- **클로드 코드가 스스로 만드는 명령어**: 목표(선생님 모드)만 주고 필요한 명령어를 스스로 판단해 만들게 한 뒤, 하나로 통합
- 명령어를 고칠 때는 **기존 커스텀 명령어만 업데이트**(새로 만들지 않기)

## 실습 1: 3단계 — 데이터 저장 및 순위 시스템
| 기능 | 내용 |
|---|---|
| 상단 메뉴 | 🏠 처음 · 🏆 순위 · 📊 통계 · 👤 프로필 |
| 리더보드 | 모드별 상위 10명 (`quiz.rankings`), 결과 화면의 [순위 확인] 버튼 |
| 게임 기록 | 판마다 점수·정답 수·최고 연속·힌트·카테고리별 정답·틀린 문제 번호를 `quiz.history`에 저장 |
| 📊 통계 대시보드 | 플레이 수·평균·최고·정답률, 카테고리별 정답률 막대, 최근 10판 점수 추이(SVG), 모드별 기록 |
| 👤 프로필 | 닉네임·학번·아바타·자신 있는 분야 저장, 결과 화면 닉네임 자동 입력 |
| 결과 내보내기 | `quiz-results-<학번>.json` 다운로드 → 선생님에게 제출 |

![통계 화면](./docs/stats.png)

## 실습 2: 커스텀 명령어 체이닝
세 명령어를 한 번에 요청해 만들었습니다.

| 명령어 | 하는 일 | 실제 실행 |
|---|---|---|
| `/quiz-check` | 형식·정답 범위·id·중복·최상급 기준 점검, **실패 시 종료 코드 1** | `node tools/quiz-check.js check` |
| `/quiz-stats` | 카테고리 × 난이도 표, 정답 위치 편향, 결손 구간 | `node tools/quiz-check.js stats` |
| `/quiz-leaderboard` | 결과 파일을 모아 리더보드 집계 | `node tools/quiz-check.js leaderboard` |

체이닝 실행: `/quiz-add 한국사 고급 && /quiz-check && /quiz-stats`
→ 한국사 고급 문제(#42 훈민정음 해례본)가 추가되고, 점검 통과 후 통계까지 이어서 실행되었습니다. 통계에서 지리 고급이 부족하다는 결과를 보고 지리 고급 문제(#43 기니만)도 추가했습니다.

```
$ node tools/quiz-check.js check && node tools/quiz-check.js stats
✓ 모든 점검 통과
…
[카테고리 × 난이도]
  카테고리     초급 중급 고급 합계
  한국사         4    5    3   12
  과학          5    4    1   10
  지리          4    6    1   11
  예술과 문화      2    4    4   10

[진단]
  ✓ 정답 위치 편향 없음
```

## 실습 3: 통합 명령어 `/quiz-daily`
[`/quiz-daily`](./.claude/commands/quiz-daily.md) 하나로 아래 8단계를 차례로 실행합니다. 어느 단계든 실패하면 멈추고 보고합니다.

1. 구조 파악 → 2. 문항 수·분포 → 3. 결손 파악 → 4. 중복 체크 → 5. 새 문제 1개 작성 → 6. 검증(`check`) → 7. 백업(`backups/questions-YYYYMMDD-HHMMSS.js`) → 8. 결과 리포트

## 실습 4: 선생님 모드 — 클로드 코드가 스스로 만든 명령어
"여러 학생의 결과를 수집·분석·비교해 성적 보고서를 만드는 선생님 모드"라는 목표만 주고, 필요한 명령어를 스스로 판단해 만들게 했습니다.

| 명령어 | 하는 일 |
|---|---|
| `/collect-results` | `data/results/*.json` 수집·형식 검증 |
| `/analyze-results` | 학생별 평균·최고·정답률·약한 분야, 반 전체 카테고리 정답률, 많이 틀린 문제 Top 5 |
| `/create-report` | 등급을 매겨 `teacher_report.html` 생성 |
| `/export-report` | `report_detailed.csv` 생성 (엑셀용 UTF-8 BOM) |
| `/teacher-dashboard` | 위 4개를 하나로 묶은 **통합 명령어** |

**기존 명령어만 업데이트하기**: 처음 등급은 절대평가(평균 400점 이상 A …)라 가상 학생 8명이 A 0 · B 1 · C 3 · D 4로 아래쪽에 몰려 변별력이 없었습니다. 새 명령어를 만들지 않고 `/create-report`만 수정해 **상대평가**(평균 점수 순위 상위 20% A · 50% B · 80% C · 나머지 D)로 바꿨고, 결과는 A 1 · B 3 · C 2 · D 2가 되었습니다. 절대평가는 `--absolute` 옵션으로 남겨 두었습니다.

> ⚠️ `data/results/`의 학생 8명(가온~아라, 학번 S01~S08)은 `tools/make-sample-results.js`로 만든 **가상 샘플 데이터**입니다. 실제 학생 기록이 아닙니다.

## 파일 구조
```
week09-command-chaining/
├── index.html · style.css · game.js   # 게임 (8주차) + 메뉴·통계·프로필 화면
├── stage3.js                          # 3단계: 기록 저장, 통계, 프로필, 결과 내보내기
├── questions.js                       # 문제 43개
├── tools/quiz-check.js                # lint · summary · check · stats · backup · leaderboard …
├── tools/teacher.js                   # 선생님 모드 collect → analyze → report → export
├── tools/make-sample-results.js       # 가상 학생 샘플 결과 생성
├── data/results/                      # 학생 결과 파일 (샘플)
├── teacher_report.html · report_detailed.csv
└── .claude/commands/                  # 커스텀 명령어 12개
```
