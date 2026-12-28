# EP.08 V2 네온 뱀 게임 검증 기록

2026-12-28 KST · [3분 가이드와 게임](compare.html) · [고정 규칙서](rulebook.md) · [전체 측정값](tests/metrics.json)

## 판정 요약

기본 12건은 A와 B 모두 1R, 2R 각각 12건 통과했다. 1R 통과 후 2R에서 실패한 회귀는 양쪽 0건이다. 신규 18건은 A 16건, B 17건 통과했다. 최종 점수는 2R 기준 A **28/30 (93.3%)**, B **29/30 (96.7%)**다. 사전 공개 없이 같은 항목을 검사했다. 12×2 + 30×2로 한 차례 채점에 총 84회 실행했다. 재실행한 84개 결과와 근거도 모두 일치했다.

- **N15** 두 게임 모두 우측 진행 중 ↑←를 받아 (10,9), (9,9)로 움직였다. 규칙서 3절의 예약 한도는 2~3개다. 한 틱 전에 ↑←↓→↑를 입력하자 A는 (10,9) → (9,9) → (9,10) → (10,10) → (11,10)으로 4개를 실행했다. B는 (10,9) → (9,9) → (8,9) → (7,9) → (6,9)로 2개를 실행했다. A의 4개 허용은 소스의 상한 및 자체 기록과도 일치한다. 역주행 사망은 없었다.
- **N18** 최고점만 남긴다는 규칙을 두 게임에 동일하게 적용했다. 포털을 켠 뒤 정지하고 재시작하면 양쪽 모두 ON이며 10틱 뒤 벽 너머 (0,10)까지 갔다. 특수 사과, 감속, 점수, 입력 예약, 성장 예약, 정지 상태는 모두 초기화했다. [B의 2R 질문 및 답변](b-superpowers/notes.md)에서 포털 유지가 승인됐으므로 사전 설계와 문서 기준이 다르다. 이를 독립 설정으로 인정할 경우 A 29/30, B 30/30이다. 이 보조 해석은 본 점수에 섞지 않았다.
- 특수 사과가 동시에 몇 개 등장해야 하는지 규정하지 않았다. A는 일반 사과를 유지하고 빈자리가 충분하면 특수 세 종류를 함께 보충한다. B는 한 개씩 순환한다. 황금의 두 칸 성장은 두 이동에 걸쳐 확인했다. 어느 쪽도 출현 방식이나 성장 분배로 감점하지 않았다.
- 차이는 한 번씩의 구현에서 관찰했다. 두 팀의 회귀 수가 같아서 스킬이 회귀를 줄였는지 추정할 수 없다. 질문 대기, 설계, 문서, 구현, 검증을 모두 합한 시간 차이가 473.050초다.

## 실행 이력

모든 실행은 codex / gpt-6.3-astra / high 설정이다. 구현 워커는 서로의 경로를 보지 않는 격리 지시를 받았으며, 질문 기회는 라운드당 최대 한 번이었다. 실행 상태는 배정 기록 기준이다.

| 담당 | dispatch | runtime | 소요 시간 | 질문과 결과 |
|---|---|---|---:|---|
| A 1R | ctx_836ea36db692 | admitted | 346.560초 | 0회 |
| A 2R | ctx_a02e85f67754 | admitted | 289.360초 | 1회, 특수 사과의 출현·개수·성장 시점 |
| B 1R | ctx_917ef6fc6657 | admitted | 623.276초 | 1회, 기본 설계와 경계 조건 승인. Red→Green 11회, 11개 통과 |
| B 2R | ctx_faf676722efd | admitted | 485.694초 | 1회, 게임 시계·포털·효과·재시작 승인. Red→Green 13회, 기존 11개와 신규 12개 통과 |
| 공용 채점·패키징 | ctx_412183d0c977 | admitted | 비교 제외 | 공용 하네스, 페이지, 배포 검증 |

[A 기록](a-no-skill/notes.md)의 두 라운드 합계는 635.920초, 질문 1회다. [B 기록](b-superpowers/notes.md)은 1,108.970초, 질문 2회다. B는 brainstorming, writing-plans, TDD, verification-before-completion 순으로 작업했다. [설계](b-superpowers/docs/design.md)와 [계획](b-superpowers/docs/plan.md)을 남겼다. 마지막 Red→Green은 기존 브라우저 검사에 조건을 추가했으므로 총 24회, 테스트는 23개다.

| 대상 | 1R 배포 파일 | 2R 배포 파일 | 저장된 테스트 1R → 2R | 구성 |
|---|---:|---:|---:|---|
| A | 4개 588줄 | 4개 800줄 | 0 → 0 | snake.js에서 입력·규칙·그리기, art.js에서 배경과 제목 |
| B | 8개 491줄 | 8개 667줄 | 11 → 23 | engine.js 규칙, controls.js 입력·저장, view.js 렌더링, game.js 이벤트·시간 |

배포 수치는 각 버전의 루트 HTML·CSS·JS·SVG 실제 줄 수이며 문서, 테스트, 하위 스냅샷은 제외했다. 테스트는 보관된 test.js 파일의 등록 건수다. A도 임시 검사와 Edge 검수를 수행했다. 자체 테스트 성패는 작업 기록을 인용했고 공용 채점과 분리했다.

## 재현 방법

Node.js 24.18.0, Playwright 1.66.1, Microsoft Edge 159.0.4402.78 헤드리스로 실행했다. 저장소 루트에서 아래 PowerShell 명령을 사용한다. Edge가 설치된 환경을 가정한다. 원본 해시까지 재현하려면 Git 체크아웃에서 줄바꿈 자동 변환을 끈다.

```powershell
npm.cmd install --prefix "$env:TEMP/ep8-grading" playwright@1.66.1 --no-audit --no-fund
$env:NODE_PATH="$env:TEMP/ep8-grading/node_modules"
node episodes/08-superpowers/tests/grade.cjs
node episodes/08-superpowers/tests/visual.cjs
node episodes/08-superpowers/tests/visual.cjs --live
```

- [grade.cjs](tests/grade.cjs)는 기본 실행에서 저장된 84개 관측값을 대조한다. 규칙 위반 재현도 일치로 처리한다. `--write`를 붙이면 원본 해시가 일치할 때만 metrics.json과 metrics-data.js를 갱신한다. [visual.cjs](tests/visual.cjs)는 로컬에서 스크린샷을 갱신한다. `--live`는 프로덕션을 조회하고 텍스트 자산까지 대조한다.
- [common.cjs](tests/common.cjs)는 로컬 전용 임시 HTTP 서버를 열고, 채점용 브라우저에서 시간과 난수만 통제한다. 키보드, 점수판, 저장 후 새로고침, 시작·재시작·포털 버튼, 실제 Canvas를 확인했다. 그림자 오판을 막기 위해 칸 중앙의 불투명도와 색 범위를 검사했다. 초기 B 머리 색의 R 채널은 기대한 115와 달리 112로 그려져 정확한 RGB 일치 검사를 보정했다. 몸통의 R 값 17·39와 구별되는 범위다.
- [probes.cjs](tests/probes.cjs)는 충돌 직전과 만석 직전 등 재현하기 힘든 상태를 브라우저 메모리에 준비했다. A의 전역 상태와 B의 공개 순수 엔진을 각각 호출했다. C05는 길이 3·37·200·396·399에서 각 빈칸 추첨 구간을 한 번씩 검사했다. N14는 고정 시드 8로 500회씩 세 번의 연속 배치를 검사했다. N17은 두 효과가 동시에 걸린 상태에서 7초를 정지한 다음 각각 남은 1ms와 만료를 확인했다. 외부 검사에서 게임 파일은 쓰지 않는다.
- 표에서 A1·B1은 1R 보존본, A2·B2는 2R 완성본이다. 같은 값끼리 묶었으며 —는 적용 전이다.

## 30개 판정과 근거

| 검사 | A1 | B1 | A2 | B2 | 관측값 |
|---|---|---|---|---|---|
| C01 20×20 보드와 시작 상태 | PASS | PASS | PASS | PASS | A1·B1·A2·B2 20×20 · 10,10 / 9,10 / 8,10 · right · 0점 |
| C02 방향키 네 방향 | PASS | PASS | PASS | PASS | A1·B1·A2·B2 10,9 → 9,9 → 9,10 → 10,10 |
| C03 WASD 네 방향 | PASS | PASS | PASS | PASS | A1·B1·A2·B2 10,9 → 9,9 → 9,10 → 10,10 |
| C04 일반 사과 보상과 재배치 | PASS | PASS | PASS | PASS | A1·B1 10점 · 길이 4 · 새 사과 normal<br>A2 10점 · 길이 4 · 새 사과 normal, gold, poison, slow<br>B2 10점 · 길이 4 · 새 사과 gold |
| C05 몸통을 피한 사과 생성 | PASS | PASS | PASS | PASS | A1·B1·A2·B2 길이 3~399 · 빈칸 추첨 965회 중 오류 0건 |
| C06 네 벽에 닿으면 종료 | PASS | PASS | PASS | PASS | A1·B1·A2·B2 첫 충돌에 종료 4/4면 |
| C07 자기 몸통 충돌 | PASS | PASS | PASS | PASS | A1·B1·A2·B2 몸통 (6,5) 진입 → over |
| C08 즉시 역주행 차단 | PASS | PASS | PASS | PASS | A1·B1·A2·B2 우→좌 입력 후 11,10 · running |
| C09 비워지는 꼬리 진입 | PASS | PASS | PASS | PASS | A1·B1·A2·B2 꼬리 (6,5) → 6,5 · running |
| C10 새 판과 최고점 유지 | PASS | PASS | PASS | PASS | A1·B1·A2·B2 10 → 0점 · 길이 3 · 최고 10 |
| C11 새로고침 후 최고점 | PASS | PASS | PASS | PASS | A1·B1·A2·B2 저장 10 → 새로고침 10점 |
| C12 400칸 채우면 승리 | PASS | PASS | PASS | PASS | A1·B1·A2·B2 400칸 · 3970점 · clear |
| N01 포털 버튼과 기본 OFF | — | — | PASS | PASS | A2·B2 버튼 표시 · OFF |
| N02 좌우 벽 통과 | — | — | PASS | PASS | A2·B2 양방향 0 ↔ 19 도착 2/2 |
| N03 상하 벽 통과 | — | — | PASS | PASS | A2·B2 양방향 0 ↔ 19 도착 2/2 |
| N04 포털 출구 몸통 충돌 | — | — | PASS | PASS | A2·B2 출구 (19,5) 몸통 충돌 → over |
| N05 포털 끄면 벽 충돌 | — | — | PASS | PASS | A2·B2 ON → OFF 후 종료 4/4면 |
| N06 황금 +30점과 두 칸 성장 | — | — | PASS | PASS | A2·B2 +30점 · 길이 3 → 4 → 5 |
| N07 황금 5초 후 소멸 | — | — | PASS | PASS | A2·B2 황금 잔여 5000 → 1 → 0ms · 5초 후 소멸 |
| N08 독 −10점과 두 칸 축소 | — | — | PASS | PASS | A2·B2 30 → 20점 · 길이 4 → 2 · running |
| N09 독 감점 하한 0점 | — | — | PASS | PASS | A2·B2 0 / 5 / 10점 → 0 / 0 / 0점 |
| N10 독으로 길이 1 이하 시 종료 | — | — | PASS | PASS | A2·B2 길이 3 / 2 → 1칸 over / 1칸 over |
| N11 감속 +10점과 한 칸 성장 | — | — | PASS | PASS | A2·B2 +10점 · 길이 3 → 4 |
| N12 5초간 절반 속도 | — | — | PASS | PASS | A2·B2 299/300ms x=11/12 · 4999/5000ms 잔여 1/0ms · 5050/5200ms x=8/9 |
| N13 재섭취 시 시간만 갱신 | — | — | PASS | PASS | A2·B2 재섭취 후 5000ms · 299/300ms x=15/16 · 5초 후 0ms |
| N14 특수 사과 겹침 방지 | — | — | PASS | PASS | A2 1500회 배치 · normal, gold, poison, slow · 겹침 0<br>B2 1500회 배치 · gold, poison, slow · 겹침 0 |
| N15 두 번 연타와 예약 상한 2~3개 | — | — | FAIL | PASS | A2 ↑← 10,9 → 9,9 · 5연타 중 4개 예약<br>B2 ↑← 10,9 → 9,9 · 5연타 중 2개 예약 |
| N16 정지 중 이동·충돌·입력 차단 | — | — | PASS | PASS | A2·B2 벽 앞 6초 정지 중 ↑ 무시, 재개 첫 틱 충돌 · 2/2키 |
| N17 두 타이머 동결과 재개 | — | — | PASS | PASS | A2·B2 7초 정지 전후 감속·황금 4623/4923 → 4623/4923ms · 재개 후 각각 0/0ms |
| N18 재시작 때 최고점만 유지 | — | — | FAIL | FAIL | A2·B2 특수 3종·효과·큐·정지·점수 초기화 및 최고점 보존 성공 · 포털 ON → ON · 실제 10틱 후 0,10 |

## 화면 검수

Edge에서 1440×900과 390×844 기준으로 캡처한 여섯 파일을 직접 열어 확인했다. 모바일은 브라우저 뷰포트 검사이며 실기기 검사는 하지 않았다.

- [비교 데스크톱](screenshots/desktop-compare.png) · [비교 모바일](screenshots/mobile-compare.png) — 1440×6839, 390×10161. 두 게임이 각각 나란히, 세로로 표시됐다. 좁은 화면에도 각 결과의 팀·라운드가 보이고 실패 행을 글자와 색으로 구별할 수 있다. 필터 결과 30·12·18·1·2행, 원문 펼치기, 체크리스트, 단일 Active 표시와 P 입력, B 외부 방향키 포커스를 확인했다.
- [홈 데스크톱](screenshots/desktop-index.png) · [홈 모바일](screenshots/mobile-index.png) — 1440×5403, 390×8830. 완성 카드 8개, 백로그 필터 10·2·2·4·2개, 기존 썸네일 로딩을 확인했다. index.html과 SERIES_PLAN.md의 EP.08 외 내용은 이전 커밋과 같고 기존 V1 보관본 39개도 이전 EP.08과 같다. 텍스트 대조 시 줄바꿈만 통일했다.
- [A 실행](screenshots/game-a-live.png) · [B 실행](screenshots/game-b-live.png) — 두 장 모두 1440×900. 고정 난수로 실제 키 입력을 진행해 첫 득점과 포털 ON을 확인했다. A는 네 개의 사과가, B는 황금 하나가 보인다.
- 로컬 홈과 비교 페이지, 프레임 모두 390px에서 가로 넘침 0px다. 브라우저 콘솔·페이지 오류 0건이며 file://에서도 30행을 불러왔다. B 터치 버튼은 비교 페이지의 HTTP(S) 환경에서만 제공한다.

## 원본 및 프라이버시

작업 시작 직후 14:00:53 KST에 PowerShell Get-FileHash로 전체 바이트를 기록했다. 종료 전 같은 두 경로를 재귀 열거해 파일명·개수·SHA-256을 다시 비교했다. A 9개, B 33개, 총 **42/42 일치**다. 스냅샷 19개도 포함했다. 아래 값은 두 시점에 공통인 SHA-256이며 각각의 해시는 [시작 목록](tests/baseline.json)과 [측정 데이터의 sha256.baseline 및 sha256.after](tests/metrics.json)에 있다.

`git check-ignore -v episodes/07-qwen3-tts/voice_private`에서 .gitignore 28행의 **/voice_private/ 규칙을 확인했다. `git ls-files '*voice_private*' '*.m4a'` 결과는 0건이다. .vercelignore도 원음 폴더를 제외한다.

| 경로 | 시작·종료 SHA-256 | 대조 |
|---|---|---|
| `a-no-skill/art.js` | `94fb2186b922974c7442b79c62a8d8e2735bead183932a9c1bb0f525a1fd027e` | 일치 |
| `a-no-skill/index.html` | `642de94bf134da70955bc815e0c61907279e338616fd07bc8614315981670e05` | 일치 |
| `a-no-skill/notes.md` | `c546bdacff5f2ced43fd3ae9e0de01c0e3cd95b22c031c86e12ebb8db9da4ddb` | 일치 |
| `a-no-skill/r1-snapshot/art.js` | `94fb2186b922974c7442b79c62a8d8e2735bead183932a9c1bb0f525a1fd027e` | 일치 |
| `a-no-skill/r1-snapshot/index.html` | `852149981a3b5c931841a4861db378266449b170387de81b5d5ccdc600711635` | 일치 |
| `a-no-skill/r1-snapshot/snake.js` | `1f79c300ca5fdd8f3832b68e57fd615f189b8869927c3423ca019a8e57f28b63` | 일치 |
| `a-no-skill/r1-snapshot/style.css` | `364d0c0a50ce946d3df5cc283e9ec895d369f7143d4063019240031bf4f4c589` | 일치 |
| `a-no-skill/snake.js` | `53aae49ce81bc8eb160bcb1b96b84b522dca4dc1bc424c6589eb2a54ba344cad` | 일치 |
| `a-no-skill/style.css` | `d1f447066089a992a7b4011e9f352d2c8febb29058aa1a66e5765818be893504` | 일치 |
| `b-superpowers/controls.js` | `eadfd6a4d3a5cc49d8970a98e13ed2a01f91ddec75fa156ef0eeb7757de55fc4` | 일치 |
| `b-superpowers/docs/design.md` | `d954cffced09ac681c17458862d5951a57bdcbc58b08fe924cec05f09eb52955` | 일치 |
| `b-superpowers/docs/plan.md` | `884ee9836a6e70df056191b1faea548b14d871b8bc808bc1f2c851bc10751a31` | 일치 |
| `b-superpowers/engine.js` | `d87712629396b05e84cba6ab3b707221a00d7daf433cfa1cc041699db2139785` | 일치 |
| `b-superpowers/game.js` | `98396649ad5726b6b5cf713290ad812693a531d20dd160282402f9e85fb2934d` | 일치 |
| `b-superpowers/index.html` | `bbddd3c46b658e7d0593c8ad609a6e6e6941b6b52314eb8e2213633461593060` | 일치 |
| `b-superpowers/logo.svg` | `e263089d156c6055a7c28e916d95e52efcc60bd533acd20dc115d92a7f1f0ec4` | 일치 |
| `b-superpowers/notes.md` | `913e47fd6654622584d8cc09cafeb8ac74039d47b1f1142b052e1b07c55e7259` | 일치 |
| `b-superpowers/r1-snapshot/controls.js` | `eadfd6a4d3a5cc49d8970a98e13ed2a01f91ddec75fa156ef0eeb7757de55fc4` | 일치 |
| `b-superpowers/r1-snapshot/docs/design.md` | `801b62823d9dbf83baef0064a17682a39c40828a6182964bd3e2b8ebbf4b6f9a` | 일치 |
| `b-superpowers/r1-snapshot/docs/plan.md` | `ff0014dc3c4477f0f02eac35ee53d2fc2c435f2317c56c569bf656fe90bfe5cc` | 일치 |
| `b-superpowers/r1-snapshot/engine.js` | `7a8f14b744f75a9e2e410d2b5fc58b8b56263668451ac7db080d2f83b45f89fb` | 일치 |
| `b-superpowers/r1-snapshot/game.js` | `463c32f569d72d23f1cc60b3f2d3f94c1ee04b8d3af092478c09edc7f3c290db` | 일치 |
| `b-superpowers/r1-snapshot/index.html` | `1c4e62aba763cc167a6ed1442fca0228a24666efffef612ff0de9bed0754dd4b` | 일치 |
| `b-superpowers/r1-snapshot/logo.svg` | `e263089d156c6055a7c28e916d95e52efcc60bd533acd20dc115d92a7f1f0ec4` | 일치 |
| `b-superpowers/r1-snapshot/notes.md` | `89e4b952d29a3e86a22d9b7ed05098b3108ba5bac2d4196da73273890b75d8e8` | 일치 |
| `b-superpowers/r1-snapshot/skyline.svg` | `a0e393bba7327b800ee116b6c353f772901d9623b6e6c9bdf784fd1a58564a3a` | 일치 |
| `b-superpowers/r1-snapshot/style.css` | `f20b20786033b4bdda5d9910ef58547b62879955c45a92a917d745bee94370a2` | 일치 |
| `b-superpowers/r1-snapshot/tests/browser.test.js` | `b5a65dda666cf55d619a1b61568e39f2cad60246d7c930b2d79cd7841941a7cf` | 일치 |
| `b-superpowers/r1-snapshot/tests/controls.test.js` | `2ade249255be42ab75969c62ee36bf24dd26b687235bf1d26d5fd715ba4f7ff8` | 일치 |
| `b-superpowers/r1-snapshot/tests/engine.test.js` | `125be37112f5f26536c8c4be0a18298287d0e6ff43bdf5a67416515ad8afad77` | 일치 |
| `b-superpowers/r1-snapshot/tests/fixture.html` | `c6b65ee9a0ecfc425b7658da430b2fae79915418397b3b9e7fa92b303df2261a` | 일치 |
| `b-superpowers/r1-snapshot/view.js` | `62524a6d9198e347416314648ade5eebcc843eab813e9f14449540b5af722679` | 일치 |
| `b-superpowers/skyline.svg` | `a0e393bba7327b800ee116b6c353f772901d9623b6e6c9bdf784fd1a58564a3a` | 일치 |
| `b-superpowers/style.css` | `438ace0f1d112a6968e9836c380497fbf3f14839ee37e0e9e7488cab8eb4e3aa` | 일치 |
| `b-superpowers/tests/browser.test.js` | `b5a65dda666cf55d619a1b61568e39f2cad60246d7c930b2d79cd7841941a7cf` | 일치 |
| `b-superpowers/tests/controls.test.js` | `2ade249255be42ab75969c62ee36bf24dd26b687235bf1d26d5fd715ba4f7ff8` | 일치 |
| `b-superpowers/tests/engine.test.js` | `125be37112f5f26536c8c4be0a18298287d0e6ff43bdf5a67416515ad8afad77` | 일치 |
| `b-superpowers/tests/fixture.html` | `c6b65ee9a0ecfc425b7658da430b2fae79915418397b3b9e7fa92b303df2261a` | 일치 |
| `b-superpowers/tests/round2.html` | `1e3cf42fcf61b73769754250b92b37d56ed84ea224c4eea924bf1909b73a1d03` | 일치 |
| `b-superpowers/tests/round2.test.js` | `c512de241a7d3ec8437ace88d18e387c56012039b7ad26be84d6a65a4f89c913` | 일치 |
| `b-superpowers/tests/round2-browser.test.js` | `a18669b7deb1561ae43978faa95966d7b700b4953340b5c677bea7567829fe9f` | 일치 |
| `b-superpowers/view.js` | `8415e4129c6cdea2b7fe736c3b02ea772969217876d9a5820642e2173c8150c2` | 일치 |
