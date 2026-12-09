# 16주차 · MCP를 활용한 완전 자동화 개발 환경 (Study-06)

**Context7**(최신 문서), **Playwright**(브라우저 자동 테스트), **GitHub**(버전 관리) MCP로 "만들기 → 테스트 → 보관"을 자동화했습니다. 실습 앱은 쇼핑 리스트입니다.

![자동 테스트 스크린샷](./docs/shopping-list-test.png)

## 학습 내용
- **테스트**: 코드가 의도대로 동작하는지, 새 코드가 기존 기능을 망가뜨리지 않는지 확인. Playwright 같은 도구로 반복 검증을 자동화
- **버전 관리**: 모든 변경을 기록하고 이전 상태로 되돌릴 수 있게. 깃허브로 협업 이력 관리
- MCP 서버는 대부분 오픈소스라 **구글 검색 + 깃허브 README**의 설치 안내(Install in Claude Code)를 따르면 된다
- **Context7**: 클로드 코드가 항상 최신 라이브러리 문서를 참고하도록 연결 · **Playwright**: 웹사이트를 자동 조작해 UI 검증 · **GitHub**: 저장소 생성·커밋·푸시를 AI가 대신

## MCP 설치
```bash
# Context7 (원격) — context7.com에서 API 키 발급
claude mcp add --transport http context7 https://mcp.context7.com/mcp --header "CONTEXT7_API_KEY: <내 키>"

# Playwright (로컬)
claude mcp add playwright npx @playwright/mcp@latest

# GitHub (원격, 토큰 인증) — .env 의 GITHUB_PAT 값을 꺼내 헤더에 넣는다
claude mcp add --transport http github https://api.githubcopilot.com/mcp -H "Authorization: Bearer $(grep GITHUB_PAT .env | cut -d '=' -f2)"

claude mcp list
```
- `-H`는 `--header`의 축약형: HTTP 요청에 인증 정보를 담은 헤더를 붙인다
- `Authorization: Bearer <토큰>`: "토큰 방식으로 인증한다"는 표준 형식
- `$(grep GITHUB_PAT .env | cut -d '=' -f2)`: `.env`에서 `GITHUB_PAT` 줄을 찾아 `=` 뒤의 값만 명령어에 끼워 넣음 → 명령어 기록에 토큰을 직접 쓰지 않아도 됨
- 깃허브 토큰: Settings → Developer settings → Personal access tokens → **Tokens (classic)**, 유효 기간 30일, 범위 `repo`·`user`·`project`
- 팀과 공유할 때의 설정은 [`.mcp.json`](./.mcp.json) — 토큰 대신 `${GITHUB_PAT}` 환경 변수 자리만 적었습니다

## 실습 1: 쇼핑 리스트 앱
프롬프트: "쇼핑 리스트 앱을 만들어 줘. 아이템 추가, 삭제, 체크 기능이 있는 간단한 웹 UI로 브라우저에서 실행되게 해 줘."
→ [`shopping-list.html`](./shopping-list.html) — 추가(Enter 가능), 체크하면 삭선, 삭제, 빈 입력·중복 안내, 구매한 항목 한꺼번에 지우기, 새로고침해도 유지(localStorage)

## 실습 2: Playwright로 자동 테스트
프롬프트: "Playwright MCP를 사용해서 이 쇼핑 리스트 앱의 모든 기능을 자동으로 테스트해 줘. 아이템 추가, 삭제, 체크 기능이 제대로 작동하는지 확인해 줘."

강의에서 Playwright MCP가 진행한 순서(사과·우유·빵 추가 → 사과 체크·해제 → 우유·빵 삭제 → 스크린샷)를 다시 돌릴 수 있도록 [`tests/test_shopping_list.py`](./tests/test_shopping_list.py)로 저장했습니다.
```
$ python3 tests/test_shopping_list.py
[아이템 추가]  ✓ 사과·우유·빵 추가 ✓ 입력창 비움 ✓ 빈 입력 안내 ✓ 중복 방지
[체크]        ✓ 삭선 표시 ✓ 구매 완료 1개 ✓ 해제하면 삭선 해제
[삭제]        ✓ 우유·빵 삭제 후 사과만 남음
[저장]        ✓ 새로고침 후 유지 ✓ 콘솔 오류 없음
스크린샷: .playwright-mcp/shopping-list-test.png
10 / 10 통과
```

## 실습 3: 깃허브에 영구 보관
깃허브 MCP를 연결하면 "이 프로젝트를 깃허브 저장소에 올려 줘"만으로 커밋·푸시까지 클로드 코드가 처리합니다. 이 저장소(ai-practice-vibecoding)에 9~16주차 결과물을 올리는 것으로 버전 관리 실습을 마무리했습니다.

> 토큰이 필요한 Context7·GitHub MCP 연결은 각자의 계정으로 해야 하므로, 이 저장소에는 키 없이 설정 형식만 담았습니다.
