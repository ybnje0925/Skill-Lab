# A · Canvas

[poster.js](poster.js)의 draw(frame,release)가 모든 도형과 두 글자를 시간에 맞춰 직접 그린다. [index.html](index.html)은 반복 재생용이다. ‘?early’로 열면 수정본이 된다. 비교용 캡처는 [render.cjs](render.cjs)에서 Edge와 playwright-core를 이용한다. 부모 폴더의 assets/shift.woff2가 필요하다. Windows PowerShell에서 이 폴더를 기준으로 새 출력 경로를 지정한다.

```powershell
$env:EDGE = 'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
$env:NODE_PATH = "$env:TEMP/skill-lab-ep05/node_modules"
node render.cjs "$env:TEMP/new-poster/a-v2" 360
node render.cjs "$env:TEMP/new-poster/a11-v2" 330
```

처음에는 퇴근 직후 글자 두 개가 겹쳤다. 높이를 회복하는 타이밍을 늦췄다. 첫 실행의 프레임 재방문에서 PNG가 달라져 Canvas 읽기 설정과 하드웨어 가속을 바꿨다. 최종 두 버전 모두 프레임 재방문 검사를 통과했다.
