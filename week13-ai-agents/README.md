# 13주차 · AI 에이전트 — 서브에이전트 팀으로 '냉장고를 부탁해' 개선하기

12주차 앱을 클로드 코드의 **서브에이전트** 3개로 검토·최적화·UX 개선했습니다. 코드 리뷰어가 찾은 문제는 재현 스크립트로 확인한 뒤, 최적화 에이전트가 테스트를 먼저 쓰고 고치고, UX 에이전트가 화면을 다듬는 **직렬 협업**으로 진행했습니다.

| 12주차 (전) | 13주차 (후) |
|---|---|
| ![전](./docs/before_main.png) | ![후](./docs/after_main.png) |

## 학습 내용
- **에이전트**: 목표·규칙·도구·맥락을 주면 "어떻게 할지"를 스스로 정해 일하는 대리인
- **서브에이전트**: 특정 작업 전문 도우미. 에이전트마다 **모델·도구 권한·색**을 따로 설정 (`/agents` → Create new agent → Project → Generate with Claude)
- **커스텀 명령어 vs 에이전트**: 명령어는 반복 작업 단축키, 에이전트는 독립된 AI 전문가 (모델·권한 분리, 협업 가능)
- 리뷰어는 **읽기 전용**으로 두면 직접 고칠 수 없어 역할이 분명해진다
- **직렬 처리**(순서대로) vs **병렬 처리**(동시에): 같은 파일을 고치는 작업은 충돌을 피하려고 직렬로
- 작업 전후 **백업**: "현재 상태를 백업해 줘" / "백업으로 복원해 줘"

## 만든 서브에이전트 ([`.claude/agents/`](./.claude/agents))
| 에이전트 | 역할 | 도구 권한 | 모델 | 색 |
|---|---|---|---|---|
| [`code-bug-analyzer`](./.claude/agents/code-bug-analyzer.md) | 버그·규칙·보안·성능 검토, 보고서만 작성 | **읽기 전용** (Read, Grep, Glob) | Opus | 🔵 Blue |
| [`performance-optimizer`](./.claude/agents/performance-optimizer.md) | 측정 → 테스트 먼저 → 수정 → 재측정 | 모든 도구 | Inherit from parent | 🟢 Green |
| [`ux-design-advisor`](./.claude/agents/ux-design-advisor.md) | 화면 구성·버튼 배치·로딩·에러 메시지 | 모든 도구 (템플릿·CSS만 수정) | Inherit from parent | 🟠 Orange |

협업 프롬프트:
```
code-bug-analyzer로 '냉장고를 부탁해' 애플리케이션 코드 전체를 리뷰한 뒤, 발견한 문제를
performance-optimizer가 수정해서 성능 최적화한 다음, ux-design-advisor가 사용자 경험을 개선하게 해 줘.
```

## 결과 요약 — 자세한 내용은 [`REVIEW.md`](./REVIEW.md)
**리뷰에서 찾고 재현으로 확인한 버그**
- `count=abc` 입력 시 **500 오류**
- 로그인 `?next=https://…` **오픈 리다이렉트**
- 레시피를 세션 쿠키에 넣어 **4KB 한도 초과** 시 레시피와 로그인이 함께 사라짐 (재현: 쿠키 4,474바이트)
- 확장자만 바꾼 가짜 사진도 API로 전송, 업로드 크기 제한 없음

**최적화 (전 → 후)**
| 지표 | 전 | 후 |
|---|---|---|
| 휴대폰 크기 사진 1장 API 요청 크기 | 3,617KB | 71KB (긴 변 1024px로 축소, 합성 테스트 이미지 기준) |
| 같은 사진 2번 업로드 시 API 호출 | 2회 | 1회 (사진 해시 캐시) |
| 긴 레시피 3개일 때 세션 쿠키 | 4,474바이트 (한도 초과) | 300바이트 미만 (서버 작업 공간) |
| 테스트 | 9개 | 20개 통과 |

**UX**: 단계 표시, 한국어 끌어다 놓기 업로드, AI 처리 중 버튼 잠금·스피너, 해결 방법이 담긴 오류 문구, 저장 상태 표시, 따뜻한 색 톤, 휴대폰 화면 대응

| 휴대폰 (390px) |
|---|
| <img src="./docs/after_mobile.png" width="300" alt="휴대폰 화면"> |

## 실행
```bash
pip install -r requirements.txt     # flask, requests, python-dotenv (+ Pillow)
cp .env.example .env                # OPENROUTER_API_KEY (없으면 체험 모드)
python app.py                       # http://localhost:5000 — 로그인 없이 바로 체험 가능
python -m pytest -q                 # 20 passed
python backup.py                    # 현재 상태 백업 → backup/날짜-시간/
python backup.py restore            # 가장 최근 백업으로 복원
```

> 스크린샷은 API 키 없이 **체험 모드**로 찍은 화면입니다 (`sample_fridge.png`는 직접 그린 그림).
> 이 작업 환경에서는 클로드 코드의 `/agents` 대화형 화면을 띄울 수 없어, 에이전트 정의 파일을 직접 작성하고 각 에이전트의 역할·권한 규칙에 따라 순서대로 작업했습니다.
