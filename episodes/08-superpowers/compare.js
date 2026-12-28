'use strict';
const {workers,cases}=window.EP08;
const $=q=>document.querySelector(q);
const all=q=>[...document.querySelectorAll(q)];
const sides=['A','B'];
const columns=[['A','r1'],['B','r1'],['A','r2'],['B','r2']];
const kpis=[
  ['1R 핵심 12건',s=>s.r1+'/12'],
  ['2R 후 회귀 버그',s=>s.regressions+'건'],
  ['2R 신규·경계 18건',s=>s.new+'/18'],
  ['최종 30건 통과율',s=>s.percent+'% · '+s.passed+'/30']
];
$('#kpis').innerHTML=kpis.map(([label,value])=>`<div><strong>${label}</strong>${sides.map(side=>
  `<span>${side} <small>${value(workers[side].summary)}</small></span>`).join('')}</div>`).join('');
const filters=[
  ()=>true,r=>!!r.A.r1,r=>!r.A.r1,
  r=>r.A.r2.pass!==r.B.r2.pass||r.A.r1?.pass!==r.B.r1?.pass,
  r=>columns.some(([side,round])=>r[side][round]?.pass===false)
];
function render(index){
  all('.filters button').forEach((el,i)=>el.setAttribute('aria-pressed',i===index));
  const selected=cases.filter(filters[index]);
  $('#count').textContent=selected.length+'건 표시 · 항목을 열면 실측값이 나옵니다. 대시(–)는 해당 라운드에 없던 검사입니다.';
  $('#scores tbody').innerHTML=selected.map(row=>{
    const values=columns.map(([s,r])=>[s+' '+r[1]+'R',row[s][r]]);
    const evidence=values.filter(([,v])=>v).map(([k,v])=>`<p><b>${k}</b>　${v.evidence}</p>`).join('');
    const cells=values.map(([k,v])=>`<td data-label="${k}"><span class="${!v?'na':v.pass?'good':'bad'}">${!v?'–':v.pass?'PASS':'FAIL'}</span></td>`).join('');
    return `<tr><th scope="row"><details><summary><i>${row.id}</i>${row.title}</summary>${evidence}</details></th>${cells}</tr>`;
  }).join('');
}
all('.filters button').forEach((btn,i)=>btn.addEventListener('click',()=>render(i)));
render(0);

const costs=[
  ['1R 시간 · 질문',w=>w.seconds[0].toFixed(3)+'초 · '+w.questions[0]+'회'],
  ['2R 시간 · 질문',w=>w.seconds[1].toFixed(3)+'초 · '+w.questions[1]+'회'],
  ['합계',w=>w.total.toLocaleString('ko-KR',{minimumFractionDigits:3})+'초 · '+(w.questions[0]+w.questions[1])+'회'],
  ['배포 파일 1R → 2R',w=>[w.r1,w.r2].map(r=>r.fileCount+'개 '+r.lines+'줄').join(' → ')],
  ['코드 구성',w=>w.architecture],
  ['저장한 자체 테스트',w=>w.r1.selfTests+'개 → '+w.r2.selfTests+'개'],
  ['실패 → 통과 기록',w=>w.cycles?'1R 11회 + 2R 13회':'기록 없음']
];
$('#costs').innerHTML=costs.map(([label,format])=>`<tr><th scope="row">${label}</th>${sides.map(s=>'<td>'+format(workers[s])+'</td>').join('')}</tr>`).join('');
const initial=$('#advice').textContent;
$('.checklist').addEventListener('change',()=>{
  const n=all('.checklist input:checked').length;
  $('#advice').textContent=n?'선택한 '+n+'개 조건에는 B의 설계 기록과 반복 검사가 도움이 됩니다. 승인 내용과 채점 기준도 함께 갱신하세요.':initial;
});

const frames=all('iframe');
function mark(frame){
  frames.forEach(f=>f.closest('article').classList.toggle('playing',f===frame));
}
for(const frame of frames){
  frame.addEventListener('focus',()=>mark(frame));
  const bind=()=>{
    const doc=frame.contentDocument;
    if(!doc) return;
    for(const type of ['pointerdown','focusin','keydown']) doc.addEventListener(type,()=>mark(frame),true);
  };
  frame.addEventListener('load',bind);
  bind();
}
window.addEventListener('blur',()=>setTimeout(()=>mark(document.activeElement),0));
for(const type of ['pointerdown','focusin']) document.addEventListener(type,e=>{
  if(!e.target.closest('.pad')) mark(e.target);
});
if(location.protocol==='file:'){
  $('.pad').remove();
  $('.games + .hint').textContent='A는 화면을 쓸어도 움직입니다. 로컬 파일로 열면 B는 키보드로 조작하세요.';
}else{
  all('.pad button').forEach((btn,i)=>{
    btn.addEventListener('click',()=>{
      const key='Arrow'+['Left','Up','Down','Right'][i];
      const target=frames[1].contentWindow;
      frames[1].focus({preventScroll:true});
      mark(frames[1]);
      target.dispatchEvent(new target.KeyboardEvent('keydown',{key,code:key,bubbles:true,cancelable:true}));
    });
  });
}
