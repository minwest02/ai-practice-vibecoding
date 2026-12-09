---
description: 매일 할 퀴즈 업데이트(구조 파악 → 분포 확인 → 결손 파악 → 중복 체크 → 새 문제 → 검증 → 백업 → 리포트)를 한 번에 진행합니다.
allowed-tools: Bash(node tools/quiz-check.js:*), Read, Edit
---

# 일일 업데이트 (통합 명령어)

각 단계가 끝날 때마다 결과를 확인하고, **실패하면 즉시 멈추고 무엇이 실패했는지 보고한다.**
할루시네이션을 막기 위해 ① 파일 구조를 먼저 확인하고 ② 작은 단위로 테스트하며 ③ 복잡한 작업은 단계별로 검증한다.

1. **구조 파악** — `questions.js`의 필드(id, category, difficulty, question, options, answer, hint, explanation, basis)를 확인한다.
2. **문항 수·분포** — `node tools/quiz-check.js summary`
3. **결손 파악** — `node tools/quiz-check.js stats`의 "결손" 경고에서 오늘 채울 카테고리·난이도를 하나 고른다. 결손이 없으면 문제 수가 가장 적은 카테고리를 고른다.
4. **중복 체크** — 같은 카테고리의 기존 문제를 모두 읽고 겹치지 않는 주제를 정한다.
5. **새 문제 1개 작성** — `/quiz-add`의 템플릿과 CLAUDE.md 교차 검증 가이드라인 1~6번을 지킨다. 정답 위치는 가장 적게 쓰인 보기로 한다.
6. **검증** — `node tools/quiz-check.js check`. 실패하면 방금 추가한 문제를 되돌리고 멈춘다.
7. **백업** — `node tools/quiz-check.js backup`
8. **결과 리포트** — 추가한 문제, 검증 결과, 백업 파일 이름, 변경 전후 문항 수를 표로 보고한다.
