---
description: (선생님 모드) 학생별 평균·최고 점수, 카테고리별 정답률, 약한 분야, 많이 틀린 문제를 분석합니다.
allowed-tools: Bash(node tools/teacher.js:*), Read
---

# 결과 분석

1. `node tools/teacher.js analyze`를 실행한다.
2. 반 전체에서 정답률이 가장 낮은 분야와, 가장 많이 틀린 문제 Top 5를 짚어 준다.
3. 많이 틀린 문제는 `questions.js`에서 찾아 문제 자체에 모호함이 없는지(가이드라인 3·4번) 함께 확인한다.
