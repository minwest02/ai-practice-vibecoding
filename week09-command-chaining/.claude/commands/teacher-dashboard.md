---
description: (선생님 모드 통합 명령어) 결과 수집 → 분석 → 보고서 → CSV 내보내기를 차례로 실행합니다.
allowed-tools: Bash(node tools/teacher.js:*), Read
---

# 선생님 대시보드

아래 명령어를 순서대로 실행한다. 앞 단계가 실패하면 멈추고 보고한다.

1. `/collect-results` — `node tools/teacher.js collect`
2. `/analyze-results` — `node tools/teacher.js analyze`
3. `/create-report` — `node tools/teacher.js report`
4. `/export-report` — `node tools/teacher.js export`

(한 번에: `node tools/teacher.js dashboard`)

마지막에 생성된 파일 두 개(`teacher_report.html`, `report_detailed.csv`)와 등급 분포, 도움이 필요한 학생(D 등급, 약한 분야)을 요약한다.
