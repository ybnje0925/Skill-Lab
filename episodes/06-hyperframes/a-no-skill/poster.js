const canvas=document.querySelector('canvas'),g=canvas.getContext('2d',{willReadFrequently:true})
const navy='#15152d',blue='#3d32e5',cream='#fff9e9',lime='#deff55',red='#ff513d'
const unit=x=>Math.max(0,Math.min(1,x)),smooth=x=>unit(x)**2*(3-2*unit(x)),out=x=>1-(1-unit(x))**3
const rect=(x,y,w,h,c)=>{g.fillStyle=c;g.fillRect(x,y,w,h)}
const disc=(x,y,r,c)=>{g.fillStyle=c;g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.fill()}
function line(x,y,a,b,c,w){g.strokeStyle=c;g.lineWidth=w;g.beginPath();g.moveTo(x,y);g.lineTo(a,b);g.stroke()}
function letter(ch,x,y,w,h,c){
  g.save();g.translate(x,y);g.scale(w/100,h/100);g.fillStyle=c;g.fillText(ch,0,37);g.restore()
}
function clock(hour,c){
  for(let k=0;k<12;k++){g.save();g.translate(180,64);g.rotate(k*Math.PI/6);rect(-1,-31,2,k%3?4:8,c);g.restore()}
  line(180,64,180+17*Math.sin(hour*Math.PI/6),64-17*Math.cos(hour*Math.PI/6),c,5)
  line(180,64,180,41,c,2);disc(180,64,3.5,c)
}
function train(f){
  const pressure=smooth((f-5)/68)
  const side=32+57*pressure,shimmy=3*Math.sin(f*.28)*Math.sin(f/89*Math.PI)
  rect(0,0,360,640,blue)
  for(const x of [side-100,360-side]){
    rect(x,0,100,640,navy);rect(x+10,120,80,274,blue)
    for(let i=0;i<5;i++)line(x+10,220+i*22,x+90,140+i*22,navy,6)
    rect(x+26,460,48,6,lime)
  }
  letter('퇴',180+shimmy,224,221-62*pressure,208,cream)
  letter('근',180-shimmy,434,221-62*pressure,208,cream)
}
function draw(f,release=360){
  g.setTransform(3,0,0,3,0,0);g.font='900 100px Shift';g.textAlign='center'
  const id=f<90?0:f<180?1:f<240?2:f<release?3:4
  let hour=[8,10,12,17,18][id],c=[cream,blue,navy,navy,navy][id],step=id
  if(!id)train(f)
  if(id===1){
    const t=f-90,d=48*Math.sin(t*.085),k=t%12
    rect(0,0,360,640,cream)
    for(let i=0;i<9;i++)rect(12+42*i,126,1,420,'#b3b0e9')
    for(let i=0;i<11;i++)rect(12,126+42*i,336,1,'#b3b0e9')
    rect(12,123,336,9,blue)
    const hit=12*Math.sin(Math.PI*unit(k/6))
    letter('퇴',178-d,232+hit,191,183-hit,blue)
    letter('근',178+d,436-hit,191,183+hit,blue)
    if(t%24<14&&t<84)rect(277+d,358,10,155,red)
  }
  if(id===2){
    const a=out((f-180)/24),b=smooth((f-221)/18)
    rect(0,0,360,640,lime)
    disc(180,320,165*a,cream);disc(180,320,143*a,red)
    letter('퇴',180,246,142,144,navy);letter('근',180,390,142,144,navy)
    rect(30,514,300,3,navy);rect(168,530,8,21,navy);rect(184,530,8,21,navy)
    rect(0,0,360,640*b,red)
    if(b>0){letter('퇴',180,246,142,144,navy);letter('근',180,390,142,144,navy)}
  }
  if(id===3){
    const phase=(f-239)/(release-240)*10
    rect(0,0,360,640,red)
    let p=0
    for(let i=0;i<10;i++){
      const a=smooth(phase-i),x=26+(i%2)*8
      p+=a
      if(a){rect(x,112+i*22-450*(1-a),300,29,navy);rect(x+3,115+i*22-450*(1-a),294,23,cream)}
    }
    rect(26,112+22*p,308,7,navy);rect(26,547,308,7,navy)
    const h=206-11*p
    letter('퇴',180,539-h*1.5,200+5*p,h,navy)
    letter('근',180,539-h*.5,200+5*p,h,navy)
  }
  if(id===4){
    const u=out((f-release+1)/19),end=smooth((f-425)/24)
    rect(0,0,360,640,lime);rect(0,0,360,640*(1-u),red)
    rect(0,0,18,640,navy);rect(342,0,18,640,navy)
    const settle=smooth((u-.87)/.13),h=96+83*settle
    letter('퇴',180-78*u,395-75*u,250-104*u,h,navy)
    letter('근',180+78*u,491-75*u-96*settle,250-104*u,h,navy)
    const x=45+264*settle
    if(settle>0){line(45,458,x,458,navy,6);line(x-25,433,x,458,navy,6);line(x-25,483,x,458,navy,6)}
    if(end){
      g.save();g.beginPath();g.rect(0,0,360,640*end);g.clip();train(0);g.restore()
      if(end>.16){hour=8;c=cream;step=0}
    }
  }
  clock(hour,c)
  for(let i=0;i<5;i++)disc(140+20*i,591,step===i?7:3,c)
}
window.ready=document.fonts.load('900 100px Shift','퇴근').then(()=>{
 draw(0)
 if(!location.search.includes('capture')){
  const start=performance.now()
  function loop(t){draw(Math.floor((t-start)*.03)%450,location.search.includes('early')?330:360);requestAnimationFrame(loop)}
  requestAnimationFrame(loop)
 }
})
