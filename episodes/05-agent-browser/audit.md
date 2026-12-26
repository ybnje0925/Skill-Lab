# EP.05 · Foood QA 판정표

[공통 요청](mission.md) · [입력](receipt.txt) · [A의 사전 기록](a-no-skill/notes.md) · [B 재현 절차](b-agent-browser/notes.md)

2026-12-26, 로컬 웹 빌드 `e8a383a7091656d9`. 운영 배포와 버전이 동일한지는 확인하지 않았다. 소스는 이 빌드의 정적 파일과 `runtime/foood.zip`을 기준으로 삼았다. 프로젝트 원본은 수정하지 않았다. 브라우저에 예시 영수증을 입력했고, 로그인·사진 분석·클라우드 전송은 하지 않았다.

## 비교 범위

시리즈의 독립 워커 실험과 달리 한 세션에서 스킬 없이 할 수 있는 소스 검토 내용을 먼저 적은 후 Vercel Labs의 스킬과 CLI로 동작을 검증했다. A는 스킬이나 브라우저를 동원한 실행 결과가 아니라 코드 경로의 수기 예측이다. 진행자는 스킬 가이드를 이미 읽었고 B 단계에서 A의 예상도 알고 있었다. 독립 블라인드 실험도, 스킬 문서만의 효과를 분리한 실험도 아니다. 버그는 심지 않았다.

| 조건 | A 소스에서 본 근거 | B 관찰과 캡처 | 판정 |
|---|---|---|---|
| 두부 | 포장 배수 × 주문 수량 | [두부 4모](screenshots/03-review.png) | 통과 |
| 달걀 | 달걀의 구 수를 별도로 처리 | [15구](screenshots/03-review.png) | 통과 |
| 우유 | 1+1 수량 1이면 두 개 | [2팩](screenshots/04-exclude.png) | 통과 |
| 종량제봉투 | 비식품을 선택에서 해제 | [미선택](screenshots/04-exclude.png) 후 [세 식품만 입고](screenshots/06-stock.png) | 통과 |
| 부분 사용과 저장 | 부분 차감 후 DB를 브라우저에 기록하는 경로 | [4모](screenshots/07-detail.png) → [3모](screenshots/08-used.png) → [새로고침 후 3모](screenshots/09-reload.png) | 통과 |
| 좁은 폭 | 359px 이하에서 검수 그리드 한 열 | [320px](screenshots/05-narrow.png)에서 innerWidth와 문서 scrollWidth 모두 320 | 통과 |

새 세션의 [재실행 스크립트](b-agent-browser/replay.cjs)에서도 6/6을 확인했다. 한 번의 새로고침과 데스크톱 Edge의 좁은 창에서 본 결과다. 기기 재부팅, 장기 보관, 실제 휴대전화, 오프라인 전환까지 검증한 것은 아니다.

## 추가 발견 한 건

재료 카드는 `static/app.js` 273, 369–373행의 클릭 이벤트를 받는 div다. 냉장고 화면에서 [30초 정리에 포커스](screenshots/10-focus.png)를 두고 Tab을 한 번 누르자 [홈으로 이동](screenshots/11-skip.png)했다. 세 카드 모두 tabIndex −1, role 없음, 내부 포커스 요소 0개였다. 이 순서로는 재료 상세에 도달할 수 없다. 새 세션에서도 재현됐다. 수정 후보는 각 카드의 조작 영역을 실제 버튼으로 만드는 것이다. 수정 후 Tab 순서, Enter와 Space로 열기, 닫은 후 포커스 복귀를 확인한다. Foood에는 패치를 적용하지 않았다.

## 출력량과 의미

첫 실행의 390×844 검수 상태를 고정했다. [HTML](b-agent-browser/html.txt)은 document.documentElement.outerHTML, [전체 스냅샷](b-agent-browser/full.txt)은 snapshot, [조작 요소](b-agent-browser/interactive.txt)는 snapshot -i, [목록](b-agent-browser/list.txt)은 get text #reviewList다. 각 문자열의 줄바꿈을 LF로 맞추고 끝 공백을 없앤 뒤 js-tiktoken 1.0.21의 o200k_base로 계산했다.

| 출력 | 토큰 | 4모·15구·2팩 | HTML 대비 감소 |
|---|---:|---|---:|
| HTML | 2,873 | 모두 포함 | 기준 |
| 전체 snapshot | 1,646 | 모두 포함 | 42.7% |
| snapshot -i | 975 | 모두 누락 | 66.1% |
| -i와 목록을 각각 읽은 합 | 1,206 | 모두 포함 | 58.0% |

목록만 읽으면 231토큰이지만 클릭할 요소 번호와 체크 상태가 빠진다. 어떤 화면을 읽는지에 따라서도 달라진다. [입고 후 카드](b-agent-browser/reloaded.txt)에는 수량이 조작 요소 설명에 들어 있어 -i로 볼 수 있었다. 이번 출력의 ref 번호와 날짜는 세션에 따라 달라질 수 있다. 전체 대화 비용, 속도, 스킬의 일반적인 절감률은 측정하지 않았다.
