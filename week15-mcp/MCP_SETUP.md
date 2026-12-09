# MCP 설치·인증 기록 (Study-06)

## 1. 노션 MCP — 원격(HTTP) 서버
클로드 코드를 **실행하기 전에** 터미널에서:
```bash
claude mcp add --transport http notion https://mcp.notion.com/mcp
```
| 부분 | 뜻 |
|---|---|
| `claude mcp add` | MCP 서버를 클로드 코드에 등록 |
| `--transport http` | 내 컴퓨터에서 실행하지 않고 **URL로 접속**하는 원격 서버 |
| `notion` | 클로드 코드 안에서 부를 이름 (내가 정함) |
| `https://mcp.notion.com/mcp` | 노션이 운영하는 MCP 서버 주소 |

인증 순서
1. `claude` 실행 → `/mcp` → 목록에 `notion`이 있지만 아직 연결 안 됨
2. `notion` 선택 → **1. Authenticate** → 브라우저 창이 열림
3. 노션에 로그인하고 "이 URL을 알고 신뢰합니다" 확인 → **계속하기** → "Authentication Successful"
4. 다시 `/mcp` → connected 확인 → **View tools**로 노션 도구 목록(페이지 검색·생성·수정 등) 확인

> 원격 MCP는 인터넷으로 다른 사람의 데이터도 다루는 서버에 접속하므로, **인증(OAuth)** 으로 "요청한 사람이 진짜 내 계정의 주인"임을 증명하고 암호화된 통신으로 주고받는다.

## 2. Sequential Thinking MCP — 로컬(stdio) 서버
```bash
# 윈도우
claude mcp add sequential-thinking -s local -- cmd /c npx -y @modelcontextprotocol/server-sequential-thinking@latest
# 맥OS / 리눅스 (cmd /c 생략)
claude mcp add sequential-thinking -s local -- npx -y @modelcontextprotocol/server-sequential-thinking@latest
```
| 부분 | 뜻 |
|---|---|
| `sequential-thinking` | 이 MCP를 구분할 이름 |
| `-s local` | 적용 범위. `local`(기본값, 이 프로젝트·나만) / `project`(`.mcp.json`에 저장, 팀과 공유) / `user`(내 모든 프로젝트) |
| `--` (뒤에 공백) | **구분자**: 앞은 클로드 코드 옵션, 뒤는 MCP 서버를 실행할 명령 |
| `cmd /c` | 윈도우에서 명령을 실행하고 끝내기 (맥·리눅스는 불필요) |
| `npx -y` | Node.js 패키지 실행, 설치 여부 질문(`Ok to proceed?`)에 자동으로 예 |
| `@modelcontextprotocol/server-sequential-thinking@latest` | `@조직명/패키지명@버전` — MCP 공식 팀의 순차적 추론 서버 최신 버전 |

확인: `claude mcp list` → `sequential-thinking` 표시

> `--`의 두 가지 쓰임: `--scope`처럼 **공백 없이** 붙으면 긴 옵션 이름, `-- ` 처럼 **뒤에 공백**이 오면 옵션과 인자를 나누는 구분자.

## 3. 로컬 MCP vs 원격 MCP
| | 로컬 MCP (Sequential Thinking) | 원격 MCP (Notion) |
|---|---|---|
| 실행 위치 | 내 컴퓨터 (명령어로 직접 실행) | 인터넷의 외부 서버 (URL로 접속) |
| 설정 | 실행 명령을 지정해야 함 | 명령어 한 줄 + 로그인 인증 |
| 장점 | 인터넷 없이도 동작, 빠름, 개인정보 보호에 유리 | 설치 없이 바로 사용, 내 계정의 서비스 데이터에 접근 |

## 4. `.mcp.json` (project 범위로 공유할 때)
`-s project`로 추가하면 프로젝트 폴더의 [`.mcp.json`](./.mcp.json)에 저장되어 팀원과 공유된다. 이 저장소에 같은 내용을 넣어 두었다. **토큰·비밀번호는 넣지 않는다** — 노션은 OAuth로 각자 로그인한다.
