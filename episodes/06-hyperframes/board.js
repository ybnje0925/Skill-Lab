const scenes=[
 [0,3,'출근길','양쪽 문이 안으로 들어오면서 세로로 쌓인 퇴와 근의 폭이 좁아진다. 전동차가 멈출 때 두 글자도 살짝 흔들린다.','마지막 0.4초에 두 글자를 가장 좁게 조인다. ㅚ의 세로획과 ㅌ이 붙지 않아야 한다.'],
 [3,6,'오전 업무','문이 사라지고 표의 칸이 생긴다. 두 글자가 타자 박자에 맞춰 한 칸씩 움직인다. 커서는 글자가 멈출 때만 깜빡인다.','3초의 첫 프레임에서 문과 표의 세로선을 잇는다. 6초 직전에는 커서가 사라진다.'],
 [6,8,'점심','커서가 놓였던 자리에 둥근 해가 커진다. 어긋난 두 글자는 가운데로 모이고 0.6초 동안 아무것도 움직이지 않는다.','6.8초부터 7.4초 직전까지 18프레임이 같은지 확인한다. 시계도 그동안 멈춘다.'],
 [8,12,'마감 직전','결재 서류를 닮은 선이 위에서 한 장씩 내려온다. 글자는 아래쪽 기준선을 지키며 납작해진다.','359번 프레임에서 글자가 가장 낮아진다. 종이의 아래 모서리가 퇴의 윗획을 가리지 않아야 한다.'],
 [12,15,'퇴근','시계가 여섯 시를 가리킨다. 서류가 걷히고 두 글자가 본래 높이를 되찾아 한 줄에 선다. 마지막에 다시 세로로 포갠다.','360번에서 처음 풀린다. 12.6초부터 14.2초까지 두 글자를 읽게 두고, 449번은 첫 장면과 같은 구도로 닫는다.']
]
const ink='#15152d',blue='#3d32e5',paper='#fff9e9',lime='#deff55',red='#ff513d'
function box(x,y,w,h,fill){return '<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+fill+'"/>'}
function dot(x,y,r,c){return '<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+c+'"/>'}
function line(x,y,u,v,c,w=2){return '<path d="M'+x+' '+y+' L'+u+' '+v+'" stroke="'+c+'" stroke-width="'+w+'" />'}
function word(t,x,y,w,h,c){
  return '<text transform="translate('+x+' '+y+') scale('+w/100+' '+h/100+')" font-family="Noto Sans KR,Malgun Gothic,sans-serif" font-size="100" font-weight="900" text-anchor="middle" fill="'+c+'" y="37">'+t+'</text>'
}
function clockFace(hour,c,bg){
  let s=dot(180,65,31,c)+dot(180,65,27,bg)
  for(let i=0;i<12;i++)s+='<g transform="rotate('+i*30+' 180 65)">'+line(180,41,180,44,c,2)+'</g>'
  return s+'<g transform="rotate('+hour*30+' 180 65)">'+line(180,65,180,49,c,5)+'</g>'+line(180,65,180,43,c,3)+dot(180,65,3.5,c)
}
function art(i){
  const fg=[paper,blue,ink,ink,ink][i],bg=[blue,paper,lime,red,lime][i]
  let s=box(0,0,360,640,bg)
  if(i===0){
    for(const x of [0,275]){
      s+=box(x,0,85,640,ink)+box(x+8,126,69,240,blue)
      for(let j=0;j<6;j++)s+=line(x+8,215+22*j,x+77,146+22*j,ink,6)
      s+=box(x+19,469,47,7,lime)
    }
    s+=word('퇴',180,224,154,226,paper)+word('근',180,434,154,226,paper)
  }else if(i===1){
    for(let x=12;x<360;x+=42)s+=line(x,124,x,544,'#b9b4ea',1)
    for(let y=124;y<=544;y+=42)s+=line(12,y,348,y,'#b9b4ea',1)
    s+=box(12,124,336,13,blue)+word('퇴',133,233,195,195,blue)+word('근',214,424,195,195,blue)+box(310,350,14,165,red)
  }else if(i===2){
    s+=dot(180,323,164,paper)+dot(180,323,140,red)+word('퇴',180,249,148,148,ink)+word('근',180,388,148,148,ink)
    s+=line(28,515,332,515,ink,3)+box(168,531,8,22,ink)+box(184,531,8,22,ink)
  }else if(i===3){
    for(let j=0;j<10;j++){
      const y=122+j*22
      s+=box(28+(j%2)*7,y,298,30,ink)+box(31+(j%2)*7,y+3,292,24,paper)
      s+=box(43+(j%2)*7,y+9,97,4,ink)
    }
    s+=box(28,352,305,7,ink)+word('퇴',180,407,259,92,ink)+word('근',180,495,259,92,ink)+box(28,548,305,7,ink)
  }else{
    s+=box(0,0,17,640,ink)+box(343,0,17,640,ink)
    s+=word('퇴',109,320,153,178,ink)+word('근',251,320,153,178,ink)
    for(const x of [90,180,270])s+=line(x-19,191,x,171,ink,6)+line(x,171,x+19,191,ink,6)
    s+=line(50,460,307,460,ink,7)+line(277,431,307,460,ink,7)+line(277,489,307,460,ink,7)
  }
  s+=clockFace([8,10,12,17,18][i],fg,bg)
  for(let j=0;j<5;j++)s+=dot(140+j*20,591,i===j?7:3,fg)
  return '<svg viewBox="0 0 360 640" role="img" aria-label="'+scenes[i][2]+' 퇴근 타이포그래피">'+s+'</svg>'
}
const $=s=>document.querySelector(s)
let active=0
const buttons=scenes.map(([a,b,name],i)=>{
 const button=document.createElement('button')
 button.innerHTML=art(i)+'<span>'+name+'<time>'+a+'–'+b+'초</time></span>'
 button.onclick=()=>selectScene(i)
 $('#film').append(button)
 return button
})
function selectScene(i,initial=false){
 active=i
 const [a,b,name,motion,check]=scenes[i]
 buttons.forEach((el,j)=>el.setAttribute('aria-pressed',String(i===j)))
 $('#frames').textContent='F '+String(a*30).padStart(3,'0')+' – '+String(b*30-1).padStart(3,'0')
 $('#name').textContent=name
 $('#motion').textContent=motion
 $('#check').textContent=check
 $('#back').disabled=i===0
 $('#next').disabled=i===4
 if(!initial && window.innerWidth<=880) $('.detail').scrollIntoView({block:'nearest'})
}
$('#back').onclick=()=>selectScene(active-1)
$('#next').onclick=()=>selectScene(active+1)
selectScene(0,true)
