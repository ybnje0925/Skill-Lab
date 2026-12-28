# Neon Snake · B 실험군 1라운드

- 시작 2026-12-28T13:40:11.7255369+09:00 (첫 로컬 명령)
- 종료 2026-12-28T13:50:35.0015888+09:00 (스냅샷 검증 후 기록 마감)
- 총 623.276초. 질문 및 응답 대기, 문서 작성, 테스트, UI 확인을 포함한다.
- Node v24.18.0, Windows PowerShell, 로컬 Edge 헤드리스. 빌드, 패키지 설치, 커밋, 배포 없음.

## 1회 질문 원문

> 비어 있는 B 폴더에 빌드 없는 20×20 Neon Snake를 만듭니다. 단축 설계안은 상단 점수·최고점, 중앙 네온 보드, 하단 조작 안내·재시작입니다. DOM 400칸은 개별 셀 검사가 쉽고 Canvas는 광원과 움직임 표현이 쉬워 순수 JS 엔진과 Canvas 렌더러 분리를 추천합니다. 중앙 길이 3, 오른쪽 기본 방향, 첫 방향키/WASD 또는 시작 버튼으로 시작, 150ms 고정 속도, 반대 방향 무시, 빠른 입력은 두 번까지 순서대로 저장해 틱마다 하나만 반영, 비성장 시 빠지는 꼬리 진입 허용, 빈칸에만 사과 생성, 사과당 +10과 길이 +1, 400칸 채우면 승리, 벽·몸통 충돌 시 종료, 재시작 시 점수와 입력 초기화, 최고점은 localStorage에 보존하고 실패 시 메모리에 유지하는 안입니다. 실험에 필요한 경계 조건 수정 사항을 포함해 이 설계안을 승인하시겠습니까?

### 승인된 답변 요약

전안 승인. 0..19 격자에서 길이 3으로 오른쪽을 향해 시작한다. 한 틱에 한 칸씩 이동하고 역방향은 무시한다. 예약 입력은 허용 범위 2~3개 중 2개를 택해 틱마다 하나씩 반영한다. 자라지 않는 틱에는 꼬리 끝 진입을 허용한다. 빈칸에만 사과를 놓고 +10점과 길이 +1을 적용한다. 빈칸이 0개면 Clear, 벽이나 몸통에 닿으면 게임오버다. 재시작은 최고점만 보존한다. localStorage 접근 실패 시 메모리를 사용한다.

## 적용한 스킬과 실행 순서

1. brainstorming으로 설계 선택과 경계 조건을 한 차례 확인하고 docs/design.md에 반영했다.
2. writing-plans로 docs/plan.md에 파일과 단계별 검사를 정했다.
3. test-driven-development와 보조 tdd 지침을 함께 적용했다. 엔진, 키·저장, 실제 브라우저의 세 경계에서 한 동작씩 구현했다.
4. verification-before-completion에 따라 테스트 결과, 구문, 정적 파일 응답과 스냅샷을 확인했다.

작업 지시의 1회 질문, 직접 수행, 지정 문서 경로, 커밋 금지가 우선했다. 승인 후 계획은 직접 검토했다.

## Red → Green 실측 기록

11회, 최종 11/11 통과. 엔진 7개, 입력과 저장 3개, 실제 브라우저 1개다. 각 행은 `node --test --test-reporter=spec <대상>` 출력에서 발췌했다. 종료 코드와 테스트 건수, 전체 duration_ms를 기록했다.

| 단계 | 검증 | 대상 | 종료 코드 | 전체 | 통과 | 실패 | ms | 관측 |
|---|---|---|---:|---:|---:|---:|---:|---|
| 01 RED | 대기와 전진 | tests/engine.test.js | 1 | 1 | 0 | 1 | 116.5275 | createGame undefined |
| 01 GREEN | 대기와 전진 | tests/*.test.js | 0 | 1 | 1 | 0 | 206.0759 | 통과 |
| 02 RED | 입력 큐 | tests/engine.test.js | 1 | 2 | 1 | 1 | 115.9718 | turn undefined |
| 02 GREEN | 입력 큐 | tests/*.test.js | 0 | 2 | 2 | 0 | 121.1533 | 통과 |
| 02 REFACTOR | 입력 큐 | tests/*.test.js | 0 | 2 | 2 | 0 | 123.7359 | 통과 |
| 03 RED | 성장 | tests/engine.test.js | 1 | 3 | 2 | 1 | 128.6901 | 꼬리 [8,10] 누락 |
| 03 GREEN | 성장 | tests/*.test.js | 0 | 3 | 3 | 0 | 119.6384 | 통과 |
| 04 RED | 빈칸 배치 | tests/engine.test.js | 1 | 4 | 3 | 1 | 133.495 | 몸과 사과 겹침 |
| 04 GREEN | 빈칸 배치 | tests/*.test.js | 0 | 4 | 4 | 0 | 124.8954 | 통과 |
| 05 RED | 벽 충돌 | tests/engine.test.js | 1 | 5 | 4 | 1 | 132.2016 | running ≠ over |
| 05 GREEN | 벽 충돌 | tests/*.test.js | 0 | 5 | 5 | 0 | 130.462 | 통과 |
| 06 RED | 몸통과 꼬리 | tests/engine.test.js | 1 | 6 | 5 | 1 | 141.2336 | running ≠ over |
| 06 GREEN | 몸통과 꼬리 | tests/*.test.js | 0 | 6 | 6 | 0 | 130.5523 | 통과 |
| 06 REFACTOR | 몸통과 꼬리 | tests/*.test.js | 0 | 6 | 6 | 0 | 123.2036 | 통과 |
| 07 RED | 승리와 초기화 | tests/engine.test.js | 1 | 7 | 6 | 1 | 129.8025 | running ≠ clear |
| 07 GREEN | 승리와 초기화 | tests/*.test.js | 0 | 7 | 7 | 0 | 126.696 | 통과 |
| 08 RED | 키 매핑 | tests/controls.test.js | 1 | 1 | 0 | 1 | 108.7965 | directionFor undefined |
| 08 GREEN | 키 매핑 | tests/*.test.js | 0 | 8 | 8 | 0 | 162.5931 | 통과 |
| 09 RED | 최고점 저장 | tests/controls.test.js | 1 | 2 | 1 | 1 | 123.2009 | readBest undefined |
| 09 GREEN | 최고점 저장 | tests/*.test.js | 0 | 9 | 9 | 0 | 143.2633 | 통과 |
| 10 RED | 저장 차단 | tests/controls.test.js | 1 | 3 | 2 | 1 | 126.1982 | Storage blocked |
| 10 GREEN | 저장 차단 | tests/*.test.js | 0 | 10 | 10 | 0 | 169.7424 | 통과 |
| 11 RED | Edge 게임 진행 | tests/browser.test.js | 1 | 1 | 0 | 1 | 126.8463 | missing game page |
| 11 GREEN | Edge 게임 진행 | tests/*.test.js | 0 | 11 | 11 | 0 | 16491.3174 | 통과 |
| 11 REFACTOR | Edge 게임 진행 | tests/*.test.js | 1 | 11 | 10 | 1 | 11171.9615 | tick too early |
| 11 CHECK | Edge 게임 진행 | tests/browser.test.js | 1 | 1 | 0 | 1 | 12666.0913 | tick too early |
| 11 RECHECK | Edge 게임 진행 | tests/*.test.js | 0 | 11 | 11 | 0 | 12216.2681 | 통과 |

02에서 방향 판정을 반대 방향 표로 명시하고 06에서 좌표 비교를 분리했다. 11에서 그래픽과 새로고침 검사를 추가한 뒤 99.9ms에 7~11열을 모두 몸통으로 감지했다. 투명한 Canvas에서 네온 그림자의 RGB가 본체와 유사해 생긴 테스트 오판이다. alpha > 240 조건을 더한 뒤 재검사했다. 게임의 150ms 설정은 그대로다.

## 검증 방법과 결과

- 원본은 `node --test tests/*.test.js`로 실행한다. 스냅샷도 별도 테스트를 포함하므로 B 폴더에서 기본 재귀 탐색을 하면 두 사본이 모두 실행된다.
- tests/browser.test.js는 로컬 HTTP와 별도 임시 프로필로 실행한다. Edge가 기본 위치에 없으면 CHROMIUM_PATH로 지정한다. 실행 파일이 없으면 브라우저 검사만 건너뛴다. 이번 실측은 건너뛴 검사 0개다.
- 1440×900, 390×760, 320×600 화면을 확인했다. 자동 브라우저 검사는 폭 320px에서 첫 이동, 사과·점수, 충돌, 네 번 연속 재시작, 새로고침 후 최고점을 검사했다.
- 원본과 스냅샷 모두 JS 7개에 node --check 성공. 로컬 정적 서버에서 실행 파일 8개 전부 HTTP 200 및 원본 바이트 일치. 아래는 r1-snapshot에서 실행한 구문 검사, HTTP 요청 및 `node --test` 출력이다.

```text
Syntax OK controls.js
Syntax OK engine.js
Syntax OK game.js
Syntax OK view.js
Syntax OK browser.test.js
Syntax OK controls.test.js
Syntax OK engine.test.js
index.html 200 text/html 1716
engine.js 200 text/javascript 2262
controls.js 200 text/javascript 751
game.js 200 text/javascript 1937
view.js 200 text/javascript 1849
style.css 200 text/css 3637
logo.svg 200 image/svg+xml 1643
skyline.svg 200 image/svg+xml 4006
✔ play, eat, lose and restart on a narrow screen (25634.3775ms)
✔ arrows and both cases of WASD steer identically (0.9234ms)
✔ the record survives a new read while invalid stored scores are ignored (0.4072ms)
✔ denied storage never prevents a game or restart (0.4006ms)
✔ waits at center then moves one cell right per tick without mutation (1.9932ms)
✔ buffers two legal turns and consumes only one at a time (0.3055ms)
✔ eating grows the snake, credits ten points and replaces the apple (0.3498ms)
✔ every empty cell is selectable and occupied cells are skipped (5.34ms)
✔ all four walls end the game and freeze the last valid board (0.3141ms)
✔ only the departing tail may be crossed, not a remaining segment (0.2044ms)
✔ the final apple awards its points, clears the board and allows a fresh round (0.4095ms)
ℹ tests 11
ℹ suites 0
ℹ pass 11
ℹ fail 0
ℹ cancelled 0
ℹ skipped 0
ℹ todo 0
ℹ duration_ms 25755.368
```

## 생성 파일

원본 기준이며 r1-snapshot/ 아래에 동일한 상대 경로로 한 벌을 더 보존했다. UTF-8 기준 실제 줄 수와 바이트 수다.

| 파일 | 줄 | 바이트 |
|---|---:|---:|
| index.html | 39 | 1716 |
| style.css | 163 | 3637 |
| engine.js | 66 | 2262 |
| controls.js | 32 | 751 |
| view.js | 60 | 1849 |
| game.js | 55 | 1937 |
| logo.svg | 24 | 1643 |
| skyline.svg | 52 | 4006 |
| docs/design.md | 20 | 2277 |
| docs/plan.md | 95 | 5218 |
| tests/engine.test.js | 117 | 4546 |
| tests/controls.test.js | 38 | 1395 |
| tests/browser.test.js | 39 | 1945 |
| tests/fixture.html | 57 | 2383 |
| notes.md | 125 | 8868 |

## 2라운드 실측

- 시작 2026-12-28T13:51:12.8416015+09:00 (2라운드 첫 로컬 명령)
- 종료 2026-12-28T13:59:18.5352526+09:00 (검증 및 기록 마감)
- 총 485.694초. 질문 응답 대기와 검증을 포함한다.
- brainstorming → writing-plans → test-driven-development 및 tdd → verification-before-completion 순서로 진행했다.
- Red → Green 13회. 기존 11개와 신규 12개를 합쳐 23개 통과, 실패 0개, 건너뜀 0개다. 마지막 사이클은 신규 브라우저 테스트에 렌더링 검사를 추가했으므로 별도의 테스트 건수는 늘지 않았다.

### 질문 원문

> 1라운드 엔진과 두 칸 입력 큐는 유지합니다. 개별 실시간 타이머보다 남은 시간을 정확히 동결하는 공통 게임 시계를 추천합니다. 포털 기본 OFF, 실행 중에도 토글 가능, 좌표를 감싼 뒤 일반 몸통·꼬리 규칙 적용, 재시작 시 포털과 최고점만 보존하는 안입니다. 사과는 한 번에 하나, 첫 일반 사과 이후 일반·황금·독·감속 순환, 황금 생성 후 게임 시간 5초에 만료되면 빈칸에 일반 사과 생성, 같은 시각 이동보다 만료 우선으로 제안합니다. 황금 +30은 즉시, 길이 +2는 먹은 틱과 다음 틱에 1칸씩 성장, 독은 -10점(최소 0)과 길이 -2를 적용한 결과가 1 이하이면 즉시 종료, 감속은 +10·길이 +1과 5초간 150→300ms로 중복 시 5초로만 갱신합니다. Space/P는 플레이 중에만 토글하며 정지 중에는 남은 틱·효과 시간과 기존 큐를 동결하고 방향 입력은 무시하며 재시작 시 점수·큐·효과·성장 예약을 지웁니다. 이 설계안을 승인하시거나 실험 기준에 맞게 수정할 내용을 알려주시겠습니까?

### 답변과 결정

제안 전체가 승인됐다. 네 방향 포털을 통과한 뒤 몸통과 다시 충돌 검사한다. 사과 출현 방식과 성장 분배는 자유이며 뱀이나 다른 사과와 겹치지 않아야 한다. 한 번에 하나씩 일반·황금·독·감속 순으로 두고 황금 만료 후에는 일반 사과를 새로 놓는다. 황금 +30과 2틱에 걸친 +2 성장, 독 −10(최소 0)과 −2 후 길이 1 이하 종료, 감속 +10·+1과 5초간 틱 간격 2배를 적용한다. 재섭취 시 감속 시간만 갱신한다. 정지하면 두 효과와 입력·이동·충돌이 멈춘다. 재시작하면 최고점과 별도 포털 설정만 유지한다.

### 실제 테스트 로그

명령은 `node --test --test-reporter=spec` 뒤에 다음 대상을 붙였다. 시간은 Node가 출력한 duration_ms다.

- 신규 엔진은 `tests/round2.test.js`
- 로직은 `tests/engine.test.js tests/controls.test.js tests/round2.test.js`
- 신규 UI는 `tests/round2-browser.test.js`
- 전체는 `tests/*.test.js`

| 단계 | 검증 | 대상 | 종료 코드 | 전체 | 통과 | 실패 | ms | 관측 |
|---|---|---|---:|---:|---:|---:|---:|---|
| 01 RED | 포털·출구 충돌 | 신규 엔진 | 1 | 1 | 0 | 1 | 106.23 | portal undefined |
| 01 GREEN | 포털·출구 충돌 | 로직 | 0 | 11 | 11 | 0 | 134.7616 | 통과 |
| 02 RED | 일반→황금 | 신규 엔진 | 1 | 2 | 1 | 1 | 108.7775 | kind undefined |
| 02 GREEN | 일반→황금 | 로직 | 0 | 12 | 12 | 0 | 136.3426 | 통과 |
| 03 RED | 황금 성장 | 신규 엔진 | 1 | 3 | 2 | 1 | 105.1035 | 10 ≠ 30 |
| 03 GREEN | 황금 성장 | 로직 | 0 | 13 | 13 | 0 | 140.4827 | 통과 |
| 04 RED | 독 감점·축소 | 신규 엔진 | 1 | 4 | 3 | 1 | 108.1302 | 50 ≠ 30 |
| 04 GREEN | 독 감점·축소 | 로직 | 0 | 14 | 14 | 0 | 136.3929 | 통과 |
| 05 RED | 독 종료 | 신규 엔진 | 1 | 5 | 4 | 1 | 106.2855 | running ≠ over |
| 05 GREEN | 독 종료 | 로직 | 0 | 15 | 15 | 0 | 145.8434 | 통과 |
| 06 RED | 감속 갱신 | 신규 엔진 | 1 | 6 | 5 | 1 | 113.4824 | slowMs undefined |
| 06 GREEN | 감속 갱신 | 로직 | 0 | 16 | 16 | 0 | 147.7331 | 통과 |
| 06 REFACTOR | 감속 갱신 | 로직 | 0 | 16 | 16 | 0 | 145.6412 | 통과 |
| 07 RED | 게임 시계 | 신규 엔진 | 1 | 7 | 6 | 1 | 110.6405 | advance undefined |
| 07 GREEN | 게임 시계 | 로직 | 0 | 17 | 17 | 0 | 144.8368 | 통과 |
| 08 RED | 감속 중간 만료 | 신규 엔진 | 1 | 8 | 7 | 1 | 113.718 | 머리 x=10, 기대 11 |
| 08 GREEN | 감속 중간 만료 | 로직 | 0 | 18 | 18 | 0 | 143.7415 | 통과 |
| 09 RED | 황금 만료 | 신규 엔진 | 1 | 9 | 8 | 1 | 114.2603 | 5000 ≠ 1 |
| 09 GREEN | 황금 만료 | 로직 | 0 | 19 | 19 | 0 | 143.856 | 통과 |
| 10 RED | 정지·입력 큐 | 신규 엔진 | 1 | 10 | 9 | 1 | 107.5817 | togglePause undefined |
| 10 GREEN | 정지·입력 큐 | 로직 | 0 | 20 | 20 | 0 | 140.1341 | 통과 |
| 11 RED | 재시작 | 신규 엔진 | 1 | 11 | 10 | 1 | 112.392 | restart undefined |
| 11 GREEN | 재시작 | 로직 | 0 | 21 | 21 | 0 | 143.5393 | 통과 |
| 11 REFACTOR | 재시작 | 로직 | 0 | 21 | 21 | 0 | 147.1243 | 통과 |
| 12 RED | 브라우저 조작 | 신규 UI | 1 | 1 | 0 | 1 | 12209.9048 | missing portal toggle |
| 12 GREEN | 브라우저 조작 | 전체 | 0 | 23 | 23 | 0 | 16994.2893 | 통과 |
| 13 RED | 사과 렌더링 | 신규 UI | 1 | 1 | 0 | 1 | 13922.2786 | apple colors indistinguishable |
| 13 GREEN | 사과 렌더링 | 전체 | 0 | 23 | 23 | 0 | 28542.5013 | 통과 |
| 13 REFACTOR | 사과 렌더링 | 전체 | 0 | 23 | 23 | 0 | 18982.0771 | 통과 |

06에서 사과별 효과와 공통 이동 처리를 분리했다. 11에서 시간 단위와 만료 순서를 명시하고, 13에서 사과별 안내와 좁은 화면의 단축키 표시를 다듬었다. 브라우저는 Edge로 검증했다. 1라운드 테스트 파일 4개가 스냅샷과 동일하고, 스냅샷 15개의 시작·종료 SHA-256도 일치했다. 스냅샷에는 테스트용 임시 프로필도 만들지 않았다.

### 최종 구문, 정적 서버, 회귀 검증

```text
2026-12-28T13:58:24.1288977+09:00
Syntax OK controls.js
Syntax OK engine.js
Syntax OK game.js
Syntax OK view.js
Syntax OK browser.test.js
Syntax OK controls.test.js
Syntax OK engine.test.js
Syntax OK round2-browser.test.js
Syntax OK round2.test.js
index.html 200 text/html 2108
engine.js 200 text/javascript 4626
controls.js 200 text/javascript 751
game.js 200 text/javascript 3377
view.js 200 text/javascript 2386
style.css 200 text/css 4977
logo.svg 200 image/svg+xml 1643
skyline.svg 200 image/svg+xml 4006
R1 regression SHA256 MATCH browser.test.js
R1 regression SHA256 MATCH engine.test.js
R1 regression SHA256 MATCH controls.test.js
R1 regression SHA256 MATCH fixture.html
✔ play, eat, lose and restart on a narrow screen (18729.534ms)
✔ arrows and both cases of WASD steer identically (1.0546ms)
✔ the record survives a new read while invalid stored scores are ignored (0.3229ms)
✔ denied storage never prevents a game or restart (1.6158ms)
✔ waits at center then moves one cell right per tick without mutation (2.3162ms)
✔ buffers two legal turns and consumes only one at a time (0.3711ms)
✔ eating grows the snake, credits ten points and replaces the apple (0.379ms)
✔ every empty cell is selectable and occupied cells are skipped (7.5284ms)
✔ all four walls end the game and freeze the last valid board (0.3332ms)
✔ only the departing tail may be crossed, not a remaining segment (0.2206ms)
✔ the final apple awards its points, clears the board and allows a fresh round (0.5094ms)
✔ portal, queued turns, pause and apple timer work through browser controls (18783.2585ms)
✔ portal is off by default and wraps on all four sides when enabled (2.3074ms)
✔ a normal apple gives way to a gold apple on an unoccupied cell (1.3783ms)
✔ gold grants 30 immediately, retains two tails, then yields poison (0.2445ms)
✔ poison subtracts ten and two segments without reducing the record (0.2669ms)
✔ poison clamps the score at zero and ends play at length one or less (0.2182ms)
✔ slow apple doubles the interval only once and refreshes the five seconds (0.2459ms)
✔ the clock advances one cell per interval and handles delayed frames (0.4312ms)
✔ mid-tick slow expiry preserves the distance already traveled (0.2131ms)
✔ gold expires after 5000 active milliseconds, before a simultaneous move (6.3492ms)
✔ pause freezes both effects, partial motion and two queued turns (0.4594ms)
✔ restart clears motion, effects, fruit, score and queue but retains portal and best (0.3385ms)
ℹ tests 23
ℹ suites 0
ℹ pass 23
ℹ fail 0
ℹ cancelled 0
ℹ skipped 0
ℹ todo 0
ℹ duration_ms 18982.0771
```

### 변경 및 추가 파일

줄과 바이트는 2라운드 종료 시 파일 전체 기준이다. 1라운드 표는 당시 실측치로 남겼다.

| 구분 | 파일 | 줄 | 바이트 |
|---|---|---:|---:|
| 변경 | docs/design.md | 37 | 4716 |
| 변경 | docs/plan.md | 146 | 8416 |
| 변경 | engine.js | 133 | 4626 |
| 변경 | game.js | 89 | 3377 |
| 변경 | index.html | 48 | 2108 |
| 변경 | style.css | 210 | 4977 |
| 변경 | view.js | 79 | 2386 |
| 추가 | tests/round2.test.js | 179 | 7620 |
| 추가 | tests/round2-browser.test.js | 39 | 1971 |
| 추가 | tests/round2.html | 72 | 2900 |
| 변경 | notes.md | 260 | 18077 |
