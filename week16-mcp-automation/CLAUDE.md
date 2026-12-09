# CLAUDE.md — Study-06 완전 자동화 개발 환경

## Project Overview
쇼핑 리스트 웹앱(`shopping-list.html`)을 만들고, Playwright로 자동 테스트하고, 깃허브로 버전 관리한다.

## Commands
- 앱 실행: `shopping-list.html`을 브라우저로 열기
- 자동 테스트: `python3 tests/test_shopping_list.py` → 스크린샷 `.playwright-mcp/shopping-list-test.png`
- MCP 확인: `claude mcp list` (context7, playwright, github)

## Rules
- 토큰·API 키는 `.env`에만 둔다. `.mcp.json`에는 `${GITHUB_PAT}`, `${CONTEXT7_API_KEY}` 같은 환경 변수 자리만 쓴다
- 라이브러리 사용법이 헷갈리면 Context7으로 최신 문서를 먼저 확인한다 ("use context7")
- 기능을 바꾼 뒤에는 자동 테스트를 다시 돌리고, 통과하면 깃허브 MCP로 커밋·푸시한다
- 깃허브 토큰 권한은 필요한 만큼만(repo 등), 유효 기간은 짧게(30일)
