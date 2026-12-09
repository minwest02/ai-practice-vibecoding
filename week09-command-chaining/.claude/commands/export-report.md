---
description: (선생님 모드) 보고서 데이터를 report_detailed.csv로 내보냅니다. 엑셀에서 한글이 깨지지 않도록 UTF-8 BOM을 붙입니다.
allowed-tools: Bash(node tools/teacher.js:*), Read
---

# 보고서 내보내기

1. `node tools/teacher.js export`를 실행한다.
2. 생성된 `report_detailed.csv`의 열 이름과 행 수를 보고한다.
3. PDF가 필요하면 `teacher_report.html`을 브라우저에서 열고 인쇄 → PDF로 저장하라고 안내한다.
