// Executed in Edge, alongside the unmodified scripts. Fixtures use A's global
// bindings or B's exported state transitions. All time values are game ms.
module.exports = ({a, r2}) => {
  const out = {};
  const eq = (x,y) => JSON.stringify(x) === JSON.stringify(y);
  const check = (id,pass,evidence) => {out[id]={pass,evidence}};
  const toXY = ({x,y}) => [x,y];
  const pt = ([x,y]) => ({x,y});
  const line = n => Array.from({length:n},(_,i)=>[10-i,10]);
  const E = a ? null : SnakeEngine;
  let b;
  const initial = a ? {side:size,body:snake.map(toXY),dir:direction,points:score}
    : {side:E.SIZE,body:E.createGame().snake,dir:E.createGame().direction,points:E.createGame().score};
  check('C01',eq(initial,{side:20,body:line(3),dir:'right',points:0}),
    initial.side+'×'+initial.side+' · '+initial.body.join(' / ')+' · '+initial.dir+' · '+initial.points+'점');
  const toggle = () => {if(a) document.querySelector('#portal').click(); else b=E.togglePortal(b)};
  const pause = () => {if(a) toggleKey(); else b=E.togglePause(b)};
  const toggleKey = () => document.dispatchEvent(new KeyboardEvent('keydown',{code:'Space',key:' ',bubbles:true}));
  function setup({body=line(3),dir='right',kind='normal',fruit=[0,0],points=0,wrap=false}={}){
    if(a){
      reset();
      if(r2 && portal!==wrap) toggle();
      snake=body.map(pt); direction=dir; score=points;
      if(r2){
        apples={[kind]:pt(fruit)};
        if(kind!=='normal') apples.normal=pt([2,1]);
        goldLeft=kind==='gold'?5000:0;
      } else apple=pt(fruit);
    } else {
      b={...E.start(E.createGame()),snake:body,direction:dir,score:points,apple:fruit};
      if(r2) Object.assign(b,{portal:wrap,kind,goldMs:kind==='gold'?5000:0});
    }
  }
  function read(){
    if(!a) return {s:b.status,h:b.snake[0],body:b.snake,n:b.snake.length,p:b.score,
      items:b.apple?{[b.kind||'normal']:b.apple}:{},g:b.goldMs,t:b.slowMs,q:b.queue,rem:b.remaining};
    const raw=r2?apples:(apple?{normal:apple}:{});
    return {s:({playing:'running',won:'clear',lost:'over'})[mode]||mode,h:toXY(snake[0]),body:snake.map(toXY),
      n:snake.length,p:score,items:Object.fromEntries(Object.entries(raw).map(([k,v])=>[k,toXY(v)])),
      g:r2?goldLeft:0,t:r2?slowLeft:0,q:[...turns],rem:r2?moveLeft:0};
  }
  function move(ms=150){
    if(a) {if(r2) advance(ms); else step()}
    else b=r2?E.advance(b,ms,Math.random()):E.step(b,Math.random());
    return read();
  }
  function eat(kind='normal',options={}){
    setup({kind,fruit:[11,10],...options});
    return move();
  }
  function free(s) {
    const cells=[...s.body,...Object.values(s.items)];
    return cells.every(p=>p.every(x=>Number.isInteger(x)&&x>=0&&x<20)) && new Set(cells.map(String)).size===cells.length;
  }
  const normal=eat();
  check('C04',normal.n===4&&normal.p===10&&Object.keys(normal.items).length>0&&free(normal),
    normal.p+'점 · 길이 '+normal.n+' · 새 사과 '+Object.keys(normal.items).join(', '));
  const all=Array.from({length:400},(_,i)=>[Math.floor(i/20)%2?19-i%20:i%20,Math.floor(i/20)]);
  let invalid=0;
  const lengths=[3,37,200,396,399];
  for(const n of lengths){
    const body=all.slice(0,n);
    if(a){snake=body.map(pt); if(r2) apples={}}
    for(let i=0;i<400-n;i++){
      const sample=(i+.5)/(400-n);
      Math.random=()=>sample;
      const point=a?toXY(newApple()):E.placeApple(body,sample);
      if(!point||body.some(p=>eq(p,point)) || !point.every(x=>x>=0&&x<20)) invalid++;
    }
  }
  Math.random=()=>.22;
  check('C05',invalid===0,'길이 3~399 · 빈칸 추첨 965회 중 오류 '+invalid+'건');
  const walls=[
    ['left',[0,5],[19,5]], ['right',[19,5],[0,5]],
    ['up',[5,0],[5,19]], ['down',[5,19],[5,0]]
  ];
  function wall([dir,[x,y],target],wrap,disable=false){
    const [dx,dy]={left:[1,0],right:[-1,0],up:[0,1],down:[0,-1]}[dir];
    setup({dir,body:[0,1,2].map(i=>[x+dx*i,y+dy*i]),wrap});
    if(disable) toggle();
    const s=move();
    return wrap&&!disable?s.s==='running'&&eq(s.h,target):s.s==='over';
  }
  const closed=walls.filter(w=>wall(w,false)).length;
  check('C06',closed===4,'첫 충돌에 종료 '+closed+'/4면');
  const loop=[[5,5],[5,6],[6,6],[6,5]];
  setup({body:[...loop,[6,4]],dir:'up'});
  function steer(d){
    if(a) turn(d); else b=E.turn(b,d);
  }
  steer('right');
  const hit=move();
  check('C07',hit.s==='over','몸통 (6,5) 진입 → '+hit.s);
  setup(); steer('left');
  const reverse=move();
  check('C08',reverse.s==='running'&&eq(reverse.h,[11,10]),'우→좌 입력 후 '+reverse.h+' · '+reverse.s);
  setup({body:loop,dir:'up'}); steer('right');
  const tail=move();
  check('C09',tail.s==='running'&&eq(tail.h,[6,5])&&free(tail),'꼬리 (6,5) → '+tail.h+' · '+tail.s);
  setup({body:all.slice(1),dir:'left',fruit:all[0],points:3960});
  const full=move();
  check('C12',full.s==='clear'&&full.n===400&&free(full)&&full.p===3970&&Object.keys(full.items).length===0,
    full.n+'칸 · '+full.p+'점 · '+full.s);
  if(!r2) return out;

  for(const [id,pair] of [['N02',walls.slice(0,2)],['N03',walls.slice(2)]]){
    const count=pair.filter(w=>wall(w,true)).length;
    check(id,count===2,'양방향 0 ↔ 19 도착 '+count+'/2');
  }
  setup({body:[[0,5],[0,6],[19,6],[19,5],[18,5]],dir:'up',wrap:true});
  steer('left');
  const exit=move();
  check('N04',exit.s==='over','출구 (19,5) 몸통 충돌 → '+exit.s);
  const off=walls.filter(w=>wall(w,true,true)).length;
  check('N05',off===4,'ON → OFF 후 종료 '+off+'/4면');
  const g=eat('gold'), next=move();
  check('N06',g.p===30&&next.n===5&&next.p===30,'+'+g.p+'점 · 길이 3 → '+g.n+' → '+next.n);
  // Generated gold is at y=4. The snake travels along y=10.
  const first=eat('normal',{wrap:true}), before=move(4999), after=move(1);
  check('N07',first.g===5000&&before.g===1&&!!before.items.gold&&!after.items.gold&&after.g===0&&after.s==='running',
    '황금 잔여 '+[first.g,before.g,after.g].join(' → ')+'ms · 5초 후 '+(after.items.gold?'잔존':'소멸'));
  const poison=eat('poison',{points:30,body:line(4)});
  check('N08',poison.p===20&&poison.n===2&&poison.s==='running','30 → '+poison.p+'점 · 길이 4 → '+poison.n+' · '+poison.s);
  const low=[0,5,10].map(points=>eat('poison',{points,body:line(5)}).p);
  check('N09',eq(low,[0,0,0]),'0 / 5 / 10점 → '+low.join(' / ')+'점');
  const fatal=[3,2].map(n=>eat('poison',{body:line(n)}));
  check('N10',fatal.every(s=>s.n<=1&&s.s==='over'),'길이 3 / 2 → '+fatal.map(s=>s.n+'칸 '+s.s).join(' / '));
  const slow=eat('slow',{wrap:true});
  check('N11',slow.p===10&&slow.n===4,'+'+slow.p+'점 · 길이 3 → '+slow.n);
  const times=[move(299),move(1),move(4699),move(1),move(49),move(1),move(149),move(1)];
  const xs=times.map(s=>s.h[0]);
  check('N12',slow.t===5000&&times[2].t===1&&times[3].t===0&&eq(xs,[11,12,7,7,7,8,8,9]),
    '299/300ms x='+xs.slice(0,2).join('/')+' · 4999/5000ms 잔여 '+times.slice(2,4).map(s=>s.t).join('/')+'ms · 5050/5200ms x='+xs[5]+'/'+xs[7]);
  eat('slow',{wrap:true});
  const mid=move(900);
  if(a) apples.slow=pt([15,10]); else b={...b,kind:'slow',apple:[15,10]};
  const again=move(300), hold=move(299), go=move(1), last=move(4699), end=move(1);
  check('N13',mid.t===4100&&again.t===5000&&hold.h[0]===15&&go.h[0]===16&&last.t===1&&end.t===0,
    '재섭취 후 '+again.t+'ms · 299/300ms x='+hold.h[0]+'/'+go.h[0]+' · 5초 후 '+end.t+'ms');
  let seed=8, count=0, overlaps=0;
  const kinds=new Set();
  Math.random=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/2**32);
  for(let i=0;i<500;i++){
    setup({wrap:true});
    for(let j=0;j<3;j++){
      const [x,y]=read().h;
      // Reposition only the next target. Never place it on an existing fruit.
      let target=[x+1,y];
      if(a){
        if(Object.entries(apples).some(([k,p])=>k!=='normal'&&eq(toXY(p),target))){
          const vacant=all.find(p=>!read().body.concat(Object.values(read().items)).some(q=>eq(p,q)));
          const key=Object.keys(apples).find(k=>eq(toXY(apples[k]),target));
          apples[key]=pt(vacant);
        }
        apples.normal=pt(target);
      }else b={...b,apple:target};
      const s=move();
      if(!free(s)) overlaps++;
      Object.keys(s.items).forEach(k=>kinds.add(k));
      count++;
    }
  }
  check('N14',overlaps===0&&['gold','slow','poison'].every(k=>kinds.has(k)),
    count+'회 배치 · '+[...kinds].join(', ')+' · 겹침 '+overlaps);
  Math.random=()=>.22;
  eat('slow',{wrap:true});
  if(a) apples.normal=pt([12,10]); else b={...b,apple:[12,10],kind:'normal'};
  move(300); move(77); steer('up'); pause();
  const frozen=read(), later=move(7000);
  pause();
  const thaw=move(frozen.t-1), one=move(1), two=move(299), three=move(1);
  check('N17',frozen.s==='paused'&&eq(frozen,later)&&frozen.t===4623&&frozen.g===4923&&
    thaw.t===1&&one.t===0&&two.g===1&&three.g===0&&!three.items.gold&&three.s==='running',
    '7초 정지 전후 감속·황금 '+frozen.t+'/'+frozen.g+' → '+later.t+'/'+later.g+'ms · 재개 후 각각 '+one.t+'/'+three.g+'ms');
  const resets=[];
  for(const kind of ['gold','poison','slow']){
    setup({wrap:true,kind,points:30,body:line(6)});
    if(a){slowLeft=3100;growth=1;updateScores()}
    else b={...b,slowMs:3100,growth:1,best:30};
    steer('up');steer('left');pause();
    const old=read(), high=a?best:b.best;
    if(a) reset(); else b=E.restart(b);
    const s=read();
    resets.push({clean:old.s==='paused'&&old.q.length===2&&s.s==='running'&&s.n===3&&s.p===0&&
      !s.q.length&&!s.t&&!s.g&&s.rem===150&&eq(Object.keys(s.items),['normal'])&&
      (a?growth:b.growth)===0&&high>0&&(a?best:b.best)===high,portal:a?portal:b.portal});
  }
  const clean=resets.every(r=>r.clean), retained=resets.some(r=>r.portal);
  check('N18',clean&&!retained,'특수 3종·효과·큐·정지·점수 초기화 및 최고점 보존 '+(clean?'성공':'실패')+' · 포털 ON → '+(retained?'ON':'OFF'));
  out.N18.roundStateReset=clean;
  return out;
};
