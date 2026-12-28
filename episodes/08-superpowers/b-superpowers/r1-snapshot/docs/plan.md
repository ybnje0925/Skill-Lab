# Neon Snake Implementation Plan

> 지정된 1인 실행 방식으로 각 단계의 실패와 통과를 확인한다. 커밋과 배포는 하지 않는다.

**Goal:** 정적 서버에서 즉시 실행되는 Neon Snake를 만든다.

**Architecture:** 순수 엔진을 Node와 브라우저에서 같이 사용한다. 별도 렌더러와 브라우저 이벤트가 엔진 상태를 소비한다.

**Tech Stack:** HTML, CSS, Canvas 2D, JavaScript, Node 내장 테스트 러너

**Spec:** [설계안](design.md)

## Global Constraints

20×20, 0..19, 길이 3, 오른쪽 시작, 틱 150ms, 방향 큐 2, 사과 +10과 길이 +1, 최고점 localStorage. 모든 파일은 B 디렉터리 안에서 상대 경로로 참조한다.

## Review Focus

- 연속 입력에서 예약한 방향의 정반대는 무시한다.
- 꼬리 칸이 비면 이동할 수 있다.
- 만석이면 사과 재추첨 없이 종료한다.
- 저장소가 막혀도 플레이할 수 있다.
- 작은 화면과 재시작 연타에서도 보드와 이동 속도를 유지한다.

## 파일과 실행 순서

테스트는 tests 아래에 둔다. 각 단계에서 실패 확인 후 필요한 만큼 구현하고 전체 회귀 검사를 거쳐 정리한다. 7단계는 실제 브라우저로도 점검한다.

### 1. 엔진 초기화와 이동

engine.js · createGame(best=0), start(state), step(state, sample=0) → State
- [x] tests/engine.test.js에 검사를 추가한다. ready는 그대로, start 후 머리 (10,10)→(11,10), 길이 3, 원본 불변
- [x] `node --test tests/engine.test.js` 실행 후 새 검사의 실패를 확인한다.
- [x] 좌표 배열 snake와 apple, direction, queue, status, score, best 필드를 반환한다.
- [x] `node --test tests/*.test.js`에서 fail 0을 확인한다.
- [x] 중복을 검토하고 정리 후 재검사한다.

### 2. 연속 입력

engine.js · turn(state, direction) → State
- [x] tests/engine.test.js에 검사를 추가한다. left 무시, up/down/left/down 입력에서 [up,left]만 남고 2틱 뒤 (9,9)
- [x] `node --test tests/engine.test.js` 실행 후 새 검사의 실패를 확인한다.
- [x] 마지막 방향과 같은 축은 무시하고 대기 중 유효 입력은 출발시킨다.
- [x] `node --test tests/*.test.js`에서 fail 0을 확인한다.
- [x] 중복을 검토하고 정리 후 재검사한다.

### 3. 성장과 배치

engine.js · step, placeApple(snake, sample) → Point | null
- [x] tests/engine.test.js에 검사를 추가한다. 사과 (11,10)을 먹으면 [길이,점수,최고] = [4,10,10], 빈칸 첫째와 끝 추첨
- [x] `node --test tests/engine.test.js` 실행 후 새 검사의 실패를 확인한다.
- [x] 먹을 때만 꼬리를 유지하고 새 몸을 제외한 좌표에서 추첨한다.
- [x] `node --test tests/*.test.js`에서 fail 0을 확인한다.
- [x] 중복을 검토하고 정리 후 재검사한다.

### 4. 충돌과 종료

engine.js · step, turn
- [x] tests/engine.test.js에 검사를 추가한다. 네 벽과 몸통은 over, 종료 후 고정, 꼬리 끝 진입은 running
- [x] `node --test tests/engine.test.js` 실행 후 새 검사의 실패를 확인한다.
- [x] 성장 여부에 따라 남을 몸통으로 충돌 검사한다.
- [x] `node --test tests/*.test.js`에서 fail 0을 확인한다.
- [x] 중복을 검토하고 정리 후 재검사한다.

### 5. 완주와 재시작

engine.js · step, createGame(best)
- [x] tests/engine.test.js에 검사를 추가한다. 마지막 한 칸에서 clear, 3970점, 사과 null, 새 판 [점수,큐,최고] = [0,[],3970]
- [x] `node --test tests/engine.test.js` 실행 후 새 검사의 실패를 확인한다.
- [x] 빈칸이 없으면 clear로 바꾼다.
- [x] `node --test tests/*.test.js`에서 fail 0을 확인한다.
- [x] 중복을 검토하고 정리 후 재검사한다.

### 6. 입력과 영속성

controls.js · directionFor(key), readBest(storage), saveBest(storage, best)
- [x] tests/controls.test.js에 검사를 추가한다. 대소문자 WASD와 네 화살표 일치, 손상 값과 예외는 0, 저장 후 복원
- [x] `node --test tests/controls.test.js` 실행 후 새 검사의 실패를 확인한다.
- [x] 키 매핑과 안전한 읽기·쓰기를 분리하고 메모리 최고는 엔진이 유지한다.
- [x] `node --test tests/*.test.js`에서 fail 0을 확인한다.
- [x] 중복을 검토하고 정리 후 재검사한다.

### 7. 화면과 실행

index.html, style.css, view.js, game.js · draw(canvas, state), 브라우저 이벤트 → 엔진 호출
- [x] tests/browser.test.js에 검사를 추가한다. 좁은 화면에서 가로 넘침 없음, 시작 전 정지, 150ms 틱, 종료·재시작, 재시작 연타에도 한 타이머
- [x] `node --test tests/browser.test.js` 실행 후 새 검사의 실패를 확인한다.
- [x] 고해상도 Canvas와 DOM 점수·버튼을 연결한다.
- [x] `node --test tests/*.test.js`에서 fail 0을 확인한다.
- [x] 중복을 검토하고 정리 후 재검사한다.

### 8. 보존
- [x] node --check 및 정적 서버 HTTP 응답을 확인한다.
- [x] notes.md에 측정값과 테스트 기록을 정리한다.
- [x] r1-snapshot에 복사 후 파일 해시, 테스트와 독립 경로를 검증한다.
