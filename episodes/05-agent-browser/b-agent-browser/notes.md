# B · 브라우저 조작 기록

[vercel-labs/agent-browser](https://github.com/vercel-labs/agent-browser) npm 0.45.1에 포함된 `skills/agent-browser/SKILL.md`와 `agent-browser skills get core`를 사용했다. 기존 inference.sh 동명 스킬은 그대로 두었다. 브라우저는 Windows의 Edge 159 헤드리스, 별도 임시 세션, 기본 화면 390×844, DPR 2다.

## 첫 실행의 주요 명령

아래는 출력과 대기, 일부 탐색을 줄인 기록이다. @e 번호는 해당 세션의 예시다. 실제 재현에는 매번 스냅샷을 다시 읽는 [replay.cjs](replay.cjs)를 쓴다.

```text
open http://127.0.0.1:18755/
set viewport 390 844 2
snapshot -i
click @e6
snapshot -i
click @e58
snapshot -i
fill @e90 <receipt.txt의 네 줄>
press Tab
click @e91
snapshot -i
snapshot
get text #reviewList
scroll down 700
set viewport 320 740 2
scroll up 2000
eval "[innerWidth,document.documentElement.scrollWidth]"
set viewport 390 844 2
snapshot -i
click @e126
snapshot -i
click @e162
snapshot -i
click @e170
reload
snapshot -i
click @e230
snapshot -i
close
```

전체 스냅샷은 [4모를 StaticText로 보존했다](full.txt). 검수의 짧은 스냅샷은 [두부 행의 −와 +만 포함했다](interactive.txt). [목록의 일반 텍스트](list.txt)를 함께 읽어 수량을 확인했다. 검수 화면 전체는 [긴 캡처](../screenshots/review-full.png)에 담았다. 키보드 재현은 [판정표](../audit.md)에서 확인할 수 있다.

## Windows에서 다시 확인

Foood와 Skill-Lab이 같은 상위 폴더에 있고 두 터미널 모두 Skill-Lab 루트에서 시작하는 경우다. 첫 터미널에서 정적 빌드만 제공한다.

```powershell
python -m http.server 18755 --bind 127.0.0.1 --directory ../Foood/web-output
```

두 번째 터미널에서 아래 명령을 실행한다. 새 세션에서만 입고와 차감을 수행하고 마지막에 닫는다. 사전에 다른 프로그램이 같은 포트를 사용하고 있지 않은지 확인한다.

```powershell
$tools = Join-Path $env:TEMP 'skill-lab-ep05'
npm.cmd install --prefix $tools agent-browser@0.45.1 js-tiktoken@1.0.21
$env:AB = "$tools\node_modules\agent-browser\bin\agent-browser-win32-x64.exe"
$env:AGENT_BROWSER_EXECUTABLE_PATH = "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
$env:NODE_PATH = "$tools\node_modules"
node episodes/05-agent-browser/b-agent-browser/replay.cjs
node episodes/05-agent-browser/b-agent-browser/measure.cjs --offline
```

마지막 줄은 저장된 네 문자열의 토큰을 다시 센다. --offline을 빼면 열린 세션의 검수 자료를 덮어쓰므로 기존 기록 재계산 시에는 유지한다. 서버는 첫 터미널에서 Ctrl+C로 닫는다.
