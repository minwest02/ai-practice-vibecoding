---
description: 학생들이 내보낸 결과 파일(data/results/*.json)의 점수를 집계해 리더보드를 갱신합니다.
argument-hint: "[결과 폴더 — 기본 data/results]"
allowed-tools: Bash(node tools/quiz-check.js:*), Read
---

# 리더보드 집계

1. `node tools/quiz-check.js leaderboard $ARGUMENTS`를 실행한다.
2. 순위표를 표로 정리한다: 순위, 이름, 최고 점수, 정답률, 플레이 수.
3. 동점이면 정답률이 높은 학생이 앞선다는 기준을 함께 밝힌다.
