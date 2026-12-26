# B · HyperFrames

5개 SVG 장면으로 구성했다. GSAP 3.14.2를 로컬에 두고 Noto Sans KR 글리프 두 개를 벡터로 변환했다. [build.cjs](build.cjs)는 숫자 인자를 받아 index.html과 compositions의 장면을 생성한다. 12초 원본은 현재 폴더, 11초 버전은 옆 b-early 폴더다. 생성기를 실행하면 직접 편집한 장면을 다시 쓰므로 별도 사본에서 사용한다.

HyperFrames 0.10.74, Chrome Headless Shell 158, Node 24.18.0. 로컬 스킬의 CLI 런처로 실행했다. 다음은 이 폴더에서 원본을 재현하는 예다. 수정본은 b-early 폴더에서 11과 soft11을 사용한다.

```powershell
$cli="$HOME/.agents/skills/hyperframes/scripts/plugin-cli.mjs"
node build.cjs 12
node $cli --cli-version 0.10.74 check --json
node $cli --cli-version 0.10.74 snapshot --review
node $cli --cli-version 0.10.74 preview --background --no-open
node $cli --cli-version 0.10.74 render --no-browser-gpu --format png-sequence --workers 2 --quality delivery --fps 30 -o "$env:TEMP/new-poster/soft"
```

클립 진입 직전에 사라지는 서류가 글자 외곽에 닿는 문제를 보정했다. 점심은 정확히 18장 정지한다. 작업자 수를 바꾼 추가 실험과 최종 결과는 [판정표](../audit.md)에 남겼다.
