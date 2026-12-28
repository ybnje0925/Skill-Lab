const {ep,slug,run,clock}=require('./common.cjs');
const probes=require('./probes.cjs');
const fs=require('node:fs');
const crypto=require('node:crypto');
const assert=require('node:assert/strict');
const path=require('node:path');
const dirs={A:'a-no-skill',B:'b-superpowers'};
const titles=[
  '20×20 보드와 시작 상태','방향키 네 방향','WASD 네 방향','일반 사과 보상과 재배치',
  '몸통을 피한 사과 생성','네 벽에 닿으면 종료','자기 몸통 충돌','즉시 역주행 차단',
  '비워지는 꼬리 진입','새 판과 최고점 유지','새로고침 후 최고점','400칸 채우면 승리',
  '포털 버튼과 기본 OFF','좌우 벽 통과','상하 벽 통과','포털 출구 몸통 충돌','포털 끄면 벽 충돌',
  '황금 +30점과 두 칸 성장','황금 5초 후 소멸','독 −10점과 두 칸 축소','독 감점 하한 0점','독으로 길이 1 이하 시 종료',
  '감속 +10점과 한 칸 성장','5초간 절반 속도','재섭취 시 시간만 갱신','특수 사과 겹침 방지',
  '두 번 연타와 예약 상한 2~3개','정지 중 이동·충돌·입력 차단','두 타이머 동결과 재개','재시작 때 최고점만 유지'
];
const cases=titles.map((title,i)=>({id:(i<12?'C':'N')+String(i<12?i+1:i-11).padStart(2,'0'),title,A:{r1:null},B:{r1:null}}));
const read=f=>fs.readFileSync(path.join(ep,f),'utf8');
const list=d=>fs.readdirSync(path.join(ep,d),{recursive:true,withFileTypes:true})
  .filter(f=>f.isFile()).map(f=>path.relative(ep,path.join(f.parentPath,f.name)).replaceAll('\\','/')).sort();
function hashes(){
  return Object.fromEntries(Object.values(dirs).flatMap(list).map(f=>[f,crypto.createHash('sha256').update(fs.readFileSync(path.join(ep,f))).digest('hex')]));
}
function structure(dir){
  const files=Object.fromEntries(list(dir).filter(f=>!f.slice(dir.length+1).includes('/')&&/\.(js|css|html|svg)$/.test(f))
    .map(f=>[path.basename(f),read(f).replace(/\r?\n$/,'').split('\n').length]));
  const tests=list(dir).filter(f=>f.startsWith(dir+'/tests/')&&f.endsWith('.test.js'));
  return {files,fileCount:Object.keys(files).length,lines:Object.values(files).reduce((x,y)=>x+y,0),
    selfTests:tests.reduce((n,f)=>n+(read(f).match(/^test\(/gm)||[]).length,0)};
}
async function ui(page,a,r2){
  const out={};
  const check=(id,pass,evidence)=>{out[id]={pass,evidence}};
  const key=k=>page.keyboard.press(k);
  const advance=async n=>{for(let i=0;i<n;i++) await page.evaluate(()=>frameBy(150))};
  const click=id=>page.evaluate(id=>document.getElementById(id).click(),id);
  const restart=()=>a?key('r'):click('action');
  const state=()=>page.evaluate(a=>{
    const $=id=>document.getElementById(id);
    const canvas=$('board'), c=canvas.getContext('2d'), unit=canvas.width/20;
    const pixels=c.getImageData(0,0,canvas.width,canvas.height).data;
    let head='',length=0;
    for(let y=0;y<20;y++)for(let x=0;x<20;x++){
      const i=4*(Math.floor((y+.5)*unit)*canvas.width+Math.floor((x+.5)*unit));
      const [r,g,b,alpha]=pixels.slice(i,i+4);
      if(alpha>240&&g>190&&g>r&&g>b){
        length++;
        // Fractional Canvas scale blends nearby pixels. Check the head tint
        // within a tolerance, well outside either body segment's red range.
        if(Math.abs(r-(a?190:115))<18 && Math.abs(b-(a?86:207))<18) head=x+','+y;
      }
    }
    return {head,length,score:+$('score').textContent,best:+$('best').textContent,
      status:a?mode:document.body.dataset.status,
      portal:$('portal')?.getAttribute(a?'aria-checked':'aria-pressed')};
  },a);
  if(r2){
    const ui=page.locator('#portal'), s=await state();
    check('N01',await ui.isVisible()&&await ui.isEnabled()&&s.portal==='false','버튼 표시 · '+(s.portal==='false'?'OFF':s.portal));
  }
  for(const [id,keys] of [['C02',['ArrowUp','ArrowLeft','ArrowDown','ArrowRight']],['C03',['w','a','s','d']]]){
    await restart();
    const route=[];
    for(const k of keys){await key(k);await advance(1);route.push((await state()).head)}
    check(id,route.join('/')==='10,9/9,9/9,10/10,10',route.join(' → '));
  }
  await restart();
  await advance(a?4:5);
  if(!a){await key('ArrowUp');await advance(4)}
  const earned=await state();
  await advance(8);
  await restart();
  const start=await state();
  await advance(1);
  check('C10',earned.score===10&&start.score===0&&start.head==='10,10'&&start.length===3&&start.best===10&&(await state()).head==='11,10',
    earned.score+' → '+start.score+'점 · 길이 '+start.length+' · 최고 '+start.best);
  const saved=await page.evaluate(a=>localStorage.getItem(a?'neonSnake.best':'neon-snake-b.best'),a);
  await page.reload();
  const loaded=await state();
  check('C11',saved==='10'&&loaded.best===10,'저장 '+saved+' → 새로고침 '+loaded.best+'점');
  if(!r2) return out;
  await restart();
  await key('ArrowUp');await key('ArrowLeft');
  await advance(1);const first=await state();
  await advance(1);const second=await state();
  await restart();
  for(const k of ['ArrowUp','ArrowLeft','ArrowDown','ArrowRight','ArrowUp']) await key(k);
  const route=[];
  for(let i=0;i<5;i++){await advance(1);route.push((await state()).head)}
  const count=route.findIndex((h,i)=>h!==['10,9','9,9','9,10','10,10','10,9'][i]);
  check('N15',first.head==='10,9'&&second.head==='9,9'&&[2,3].includes(count),
    '↑← '+first.head+' → '+second.head+' · 5연타 중 '+(count===-1?'5 이상':count)+'개 예약');
  out.N15.twoTurns=first.head==='10,9'&&second.head==='9,9';
  out.N15.route=route;
  const pauses=[];
  for(const k of ['Space','p']){
    await restart();
    await advance(9);await key(k);await key('ArrowUp');await advance(40);
    const still=await state();
    await key(k);await advance(1);
    const resumed=await state();
    pauses.push(still.head==='19,10'&&still.status==='paused'&&['lost','over'].includes(resumed.status));
  }
  check('N16',pauses.every(Boolean),'벽 앞 6초 정지 중 ↑ 무시, 재개 첫 틱 충돌 · '+pauses.filter(Boolean).length+'/2키');
  await click('portal');await restart();await key('p');await restart();
  const portal=(await state()).portal;
  await advance(10);
  out.portal={portal,head:(await state()).head};
  return out;
}
run(async(browser,base)=>{
  const baseline=JSON.parse(read('tests/baseline.json'));
  const before=hashes();
  const workers={
    A:{seconds:[346.560,289.360],total:635.920,questions:[0,1],cycles:null,architecture:'snake.js에 규칙·입력·화면, art.js에 배경·로고'},
    B:{seconds:[623.276,485.694],total:1108.970,questions:[1,1],cycles:[11,13],architecture:'engine.js 규칙, controls.js 키·저장, view.js 그림, game.js 화면 연결'}
  };
  for(const [side,dir] of Object.entries(dirs)){
    const a=side==='A',w=workers[side];
    for(const r2 of [false,true]){
      const round=r2?'r2':'r1',folder=dir+(r2?'':'/r1-snapshot');
      w[round]=structure(folder);
      const page=await browser.newPage();
      const errors=[];
      page.on('pageerror',e=>errors.push(String(e)));
      await page.addInitScript(clock);
      await page.goto(base+slug+folder+'/index.html');
      const observations=await ui(page,a,r2);
      await page.reload();
      const results=await page.evaluate(probes,{a,r2});
      if(r2){
        const {portal,head}=observations.portal;
        assert.equal(portal==='true',head==='0,10');
        results.N18.evidence+=' · 실제 10틱 후 '+head;
        results.N18.pass &&= portal==='false';
        delete observations.portal;
      }
      Object.assign(results,observations);
      assert.deepEqual(errors,[]);
      assert.equal(Object.keys(results).length,r2?30:12);
      for(const row of cases.slice(0,r2?30:12)){
        const result=results[row.id];
        assert.equal(typeof result.pass,'boolean');
        row[side][round]=result;
        if(!result.pass) console.log(side,round,row.id,result);
      }
      await page.close();
    }
    const rows=cases.map(c=>c[side]);
    const passed=rows.filter(r=>r.r2.pass).length;
    w.summary={r1:rows.filter(r=>r.r1?.pass).length,core:rows.filter(r=>r.r1&&r.r2.pass).length,
      regressions:rows.filter(r=>r.r1?.pass&&!r.r2.pass).length,new:rows.filter(r=>!r.r1&&r.r2.pass).length,
      passed,percent:+(100*passed/30).toFixed(1)};
    console.log(side,w);
  }
  const after=hashes();
  assert.deepEqual(after,before);
  const match=JSON.stringify(Object.entries(after).sort())===JSON.stringify(Object.entries(baseline).sort());
  const metrics={engine:browser.version(),workers,cases,sha256:{match,baseline,after}};
  if(process.argv.includes('--write')){
    assert.ok(match,'Original byte hashes differ. Check line endings before publishing.');
    fs.writeFileSync(path.join(__dirname,'metrics.json'),JSON.stringify(metrics,null,2)+'\n');
    fs.writeFileSync(path.join(ep,'metrics-data.js'),'window.EP08 = '+JSON.stringify({workers,cases})+';\n');
  }
  console.log('source bytes unchanged during run, original byte match:',match);
  if(!process.argv.includes('--write')){
    const saved=JSON.parse(read('tests/metrics.json'));
    assert.deepEqual(cases,saved.cases);
    assert.deepEqual(workers,saved.workers);
    console.log('All 84 observations and summaries match the published run.');
  }
});
