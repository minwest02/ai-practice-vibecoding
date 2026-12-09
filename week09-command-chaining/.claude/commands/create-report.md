---
description: (선생님 모드) 학생 등급을 매기고 teacher_report.html 성적 보고서를 만듭니다. 기본은 상대평가입니다.
argument-hint: "[--absolute]  (절대평가로 보고 싶을 때만)"
allowed-tools: Bash(node tools/teacher.js:*), Read
---

# 보고서 생성

1. `node tools/teacher.js report $ARGUMENTS`를 실행한다.
2. 등급 기준을 함께 설명한다.
   - **상대평가(기본)**: 평균 점수 순위 백분위 — 상위 20% A, 50%까지 B, 80%까지 C, 나머지 D. 동점은 같은 등급.
   - 절대평가(`--absolute`): 평균 400점 이상 A, 300 B, 200 C, 그 밖 D.
3. 변경 이력: 처음에는 절대평가라 대부분 같은 등급(C 이하)에 몰려 변별력이 없었다 → 이 명령어 파일만 수정해 상대평가로 바꿨다.
