const one=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)]
const videos=all('video'),images=all('.pair img'),slider=one('input'),btn=one('#toggle')
let early=false,frame=0,playing=false,loop=0,version=0
const url=(i,rev)=>['a','b'][i]+(rev?'-early':'')
const still=(i,f,rev)=>'screenshots/frames/'+url(i,rev)+'-'+f+'.png'
for(const i of [0,1])for(const rev of [false,true]){
  const fig=document.createElement('figure')
  fig.innerHTML='<img loading="lazy" alt="11.5초 비교" src="'+still(i,345,rev)+'"><figcaption>'+['A','B'][i]+' · '+(rev?'수정':'원본')+'</figcaption>'
  one('.strip').append(fig)
}
const marks=[['출근',0],['점심',204],['퇴근 직전',359],['퇴근',360],['11.5초',345],['끝',449]]
const cueButtons=marks.map(([label,num])=>{
 const el=document.createElement('button')
 el.textContent=label
 el.onclick=()=>seek(cueFrame(num),true)
 one('#markers').append(el)
 return el
})
function cueFrame(num){return early&&(num===359||num===360)?num-30:num}
function paint(k,exact=false){
 frame=Math.max(0,Math.min(449,k))
 slider.value=frame
 one('output').textContent=String(frame).padStart(3,'0')
 one('#mode').textContent=(exact?'PNG':'MP4')+'　'+(frame/30).toFixed(2)+'초'
 cueButtons.forEach((b,i)=>b.setAttribute('aria-pressed',String(exact&&frame===cueFrame(marks[i][1]))))
}
function stop(){
 version++
 cancelAnimationFrame(loop)
 playing=false
 videos.forEach(v=>v.pause())
 btn.textContent='▶ 재생'
}
function seek(k,exact=false){
 stop()
 paint(k,exact)
 videos.forEach((v,i)=>{
   const time=(frame+.2)/30
   if(v.readyState)v.currentTime=time
   else v.onloadedmetadata=()=>{if(!playing)v.currentTime=(frame+.2)/30}
   if(exact)images[i].src=still(i,frame,early)
   else images[i].removeAttribute('src')
 })
}
function tick(){
 if(!playing)return
 const [a,b]=videos
 if(a.ended||b.ended){seek(449,true);return}
 if(!b.seeking&&Math.abs(b.currentTime-a.currentTime)>.055)b.currentTime=a.currentTime
 paint(Math.floor(a.currentTime*30))
 loop=requestAnimationFrame(tick)
}
async function play(){
 if(playing){seek(Math.floor(videos[0].currentTime*30));return}
 seek(frame===449?0:frame)
 const serial=version
 playing=true;btn.textContent='Ⅱ 정지'
 one('#error').textContent=''
 try{
   await Promise.all(videos.map(v=>v.play()))
   if(serial===version)tick()
 }catch(err){
   if(serial!==version)return
   stop()
   one('#error').textContent='재생할 수 없습니다. 하단 보관함에서 MP4를 열어 주세요.'
 }
}
btn.onclick=play
one('#back').onclick=()=>seek(frame-1)
one('#forward').onclick=()=>seek(frame+1)
slider.oninput=()=>seek(+slider.value)
all('.tabs button').forEach((el,i)=>el.onclick=()=>{
 if(early===!!i)return
 stop();early=!!i
 all('.tabs button').forEach((b,k)=>b.setAttribute('aria-pressed',String(i===k)))
 videos.forEach((v,k)=>{v.src='media/'+url(k,early)+'.mp4';v.load()})
 seek(frame,[0,72,141,204,240,300,329,330,345,359,360,363,375,396,425,426,449].includes(frame))
})
one('#reveal').onclick=function(){
 const show=this.getAttribute('aria-pressed')!=='true'
 this.setAttribute('aria-pressed',String(show))
 this.textContent=show?'제작 방식 숨기기　−':'제작 방식 공개　＋'
 all('.pair figcaption').forEach((el,i)=>el.textContent=(show?['A · Canvas','B · HyperFrames']:['01','02'])[i])
}
seek(0,true)
let alt=false
function compareDetail(){
 one('#diff img').src=still(1,one('select').value,alt)
 one('#flip').textContent=alt?'원본 보기':'수정본 보기'
 one('#which').textContent=alt?'현재 수정본':'현재 원본'
}
one('#flip').onclick=()=>{alt=!alt;compareDetail()}
one('select').onchange=compareDetail
compareDetail()
