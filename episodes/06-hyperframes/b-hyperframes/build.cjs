// Generate five editable vector scenes. Set the release cue to 11 or 12 seconds.
const fs=require('fs'),glyphs=require('./glyphs.json')
process.chdir(__dirname)
const release=Number(process.argv[2]||12)
if(![11,12].includes(release)) throw Error('Use 11 or 12')
const D='#15152d',B='#3d32e5',P='#fff9e9',L='#deff55',R='#ff513d'
const starts=[0,3,6,8,release,15],names=['metro','keys','pause','stack','home']
const rect=(x,y,w,h,c,r=0)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+r+'" fill="'+c+'"/>'
const circle=(x,y,r,c)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+c+'"/>'
const path=(d,c,w)=>'<path d="'+d+'" stroke="'+c+'" stroke-width="'+w+'" fill="none"/>'
const rep=(n,fn)=>Array.from({length:n},(_,i)=>fn(i)).join('')
const T=(x=0,y=0,w=1,h=1,a=0)=>'translate('+x+' '+y+') rotate('+a+') scale('+w+' '+h+')'
function outline(ch,c){
 const [d,[x,y,r,t]]=glyphs[ch]
 return '<path fill="'+c+'" transform="scale('+(1/(r-x))+' '+(-1/(t-y))+') translate('+(-(x+r)/2)+' '+(-(y+t)/2)+')" d="'+d+'"/>'
}
function scene(n){
 const name=names[n],duration=starts[n+1]-starts[n]
 let body='',script=''
 function group(id,inside,from,points=[]){
  id=name+'-'+id
  body+='<g id="'+id+'" transform="'+from+'">'+inside+'</g>\n'
  let prev=from
  for(const [start,len,to,ease='power2.inOut'] of points){
    script+='tl.fromTo("#'+id+'",{attr:{transform:"'+prev+'"}},{attr:{transform:"'+to+'"},duration:'+len+',ease:"'+ease+'",immediateRender:false},'+start+');\n'
    prev=to
  }
 }
 function type(char,c,x,y,w,h,moves=[]){group(char==='퇴'?'off':'work',outline(char,c),T(x,y,w,h),moves)}
 const base=[B,P,L,R,L][n],fg=[P,B,D,D,D][n]
 body+=rect(0,0,360,640,base)
 const track=rep(8,i=>path('M 7 '+(184+i*22)+' l 65 -65',B,5))
 const door=rect(0,0,79,640,D)+rect(7,130,65,262,B,25)+rep(6,i=>path('M 7 '+(209+i*24)+' l 65 -65',D,5))+rect(18,438,43,8,L,4)+circle(39,488,5,R)
 const ending=duration-.8
 if(n===0){
   for(let i=0;i<2;i++){
    const pos=x=>T(i?360-x:x,0,i?-1:1,1)
    group('door'+i,door,pos(-49),[[.12,.58,pos(-19),'power4.out'],[.94,.44,pos(-27)],[1.59,.73,pos(7),'back.out(1.2)'],[2.65,.34,pos(-230),'power2.in']])
   }
   for(const [ch,y,sign] of [['퇴',228,1],['근',427,-1]]){
    type(ch,P,180,y,189,177,[[.1,.67,T(180,y,163,184,sign*2),'back.out(1.5)'],[.94,.46,T(180,y,184,170,-sign*2)],[1.59,.7,T(180,y,139,189),'back.out(1.4)'],[2.31,.24,T(180,y+sign*5,135,181)],[2.64,.36,T(180-sign*40,y,151,161)]])
   }
 }else if(n===1){
   body+=rep(9,i=>rect(i*42+12,121,1,421,'#bab8ee'))+rep(11,i=>rect(12,i*42+121,337,1,'#bab8ee'))+rect(12,118,337,9,B)
   for(const [ch,y,s] of [['퇴',228,-1],['근',427,1]]){
    const steps=[42,0,-42,0,42,63,42,0].map((x,j)=>[.12+.344*j,.22,T(180+s*x,y+(j%2?7:-7),j===5?132:157,158),'back.out(1.9)'])
    type(ch,B,180+40*s,y,151,161,steps)
   }
   group('caret',rect(0,0,11,137,R),T(308,363),repPoints())
   function repPoints(){return [[.31,.1,T(308,500,1,0)],[.65,.12,T(304,361)],[1.12,.12,T(304,500,1,0)],[1.53,.15,T(329,361)],[2.21,.12,T(329,500,1,0)],[2.55,.38,T(174,314,1,.09)]]}
 }else if(n===2){
   group('plate',circle(0,0,164,P)+circle(0,0,140,R),T(180,320,.03,.03),[[0,.7,T(180,320),'back.out(1.1)'],[1.42,.57,T(180,320,3,3),'power2.in']])
   type('퇴',D,180,235,157,158,[[0,.64,T(180,250,107,122)],[1.45,.53,T(180,222,173,182)]])
   type('근',D,180,434,157,158,[[0,.64,T(180,389,112,113)],[1.45,.53,T(180,433,173,182)]])
   group('rest',rect(-150,0,300,3,D)+rect(-14,14,9,26,D)+rect(5,14,9,26,D),T(180,518,0,1),[[.1,.48,T(180,518)],[1.4,.35,T(180,518,0,1)]])
 }else if(n===3){
   const beat=duration/10
   const pressure=fn=>Array.from({length:10},(_,i)=>[beat*(i+.09),beat*.84,fn(i+1),'power2.out'])
   for(let i=0;i<10;i++){
     const sheet=rect(0,0,294,30,D)+rect(3,3,288,24,P)+rect(13,10,87+i*6,4,D)+circle(269,13,6,R)
     const target=106+22*i
     group('paper'+i,sheet,T(i%2?-350:400,target-14),[[i*beat,beat*.88,T(29+(i%2)*8,target),'power3.out']])
   }
   group('press',rect(25,0,310,6,D),T(0,113),pressure(i=>T(0,113+22*i)))
   type('퇴',D,180,222,173,182,pressure(i=>T(180,222+16.5*i,173+i*6,182-10.9*i)))
   type('근',D,180,433,173,182,pressure(i=>T(180,433+5.5*i,173+i*6,182-10.9*i)))
   body+=rect(25,539,310,6,D)
 }else{
   group('wipe',rect(0,0,360,640,R),T(),[[0,.32,T(0,-660),'power3.out']])
   for(const [ch,sign,y] of [['퇴',-1,387],['근',1,488]]){
     type(ch,D,180,y,233,73,[[0,.22,T(180+sign*76,y-98,115,86),'power3.out'],[.22,.37,T(180+sign*73,321,132,166),'back.out(1.56)'],[ending,.45,T(180,sign<0?228:427,129,82)]])
   }
   for(let j=0;j<3;j++)group('go'+j,path('M -20 9 L 0 -10 L 20 9',D,6),T(93+87*j,207,0,0),[[.2+.07*j,.33,T(93+87*j,178),'back.out(2)'],[ending,.26,T(93+87*j,130,0,0)]])
   group('arrow',path('M 45 464 H 311 M 281 434 L 311 464 L 281 494',D,7),T(0,0,0,1),[[.17,.45,T(),'power2.out'],[ending,.35,T(370,0)]])
   group('loop',rect(0,0,360,640,B),T(0,640),[[ending+.13,.55,T(),'power3.inOut']])
   for(const [c,y] of [['퇴',228],['근',427]])group('loop'+y,outline(c,P),T(180,y+640,189,177),[[ending+.13,.55,T(180,y,189,177),'power3.inOut']])
   for(let i=0;i<2;i++)group('return'+i,door,T(i?409:-49,640,i?-1:1,1),[[ending+.13,.55,T(i?409:-49,0,i?-1:1,1),'power3.inOut']])
 }
 const face=(c,h,idx)=>circle(180,64,32,c)+circle(180,64,28,idx===0?B:base)+rep(12,i=>'<g transform="rotate('+30*i+' 180 64)">'+rect(179,39,2,4,c)+'</g>')+path('M180 42 V64',c,3)+'<g transform="rotate('+h*30+' 180 64)">'+rect(177,47,6,19,c,2)+'</g>'+circle(180,64,4,c)+rep(5,i=>circle(140+i*20,589,i===idx?6:2.5,c))
 const dial=face(fg,[8,10,12,17,18][n],n)
 if(n!==4)body+=dial
 else{
  group('out',dial,T(),[[ending,.2,T(360,0)]])
  group('in',face(P,8,0),T(0,640),[[ending+.13,.55,T(),'power3.inOut']])
 }
 const html='<template>\n<style>#root{position:absolute;inset:0;overflow:hidden}</style>\n<div id="root" data-composition-id="'+name+'" data-width="1080" data-height="1920"><svg id="'+name+'-poster" viewBox="0 0 360 640" width="1080" height="1920" data-layout-allow-overlap data-layout-allow-overflow>'+body+'</svg></div>\n<script>\nconst tl=gsap.timeline({paused:true});\n'+script+'tl.to({},{duration:'+duration+'},0);window.__timelines["'+name+'"]=tl;\n</script></template>'
 fs.writeFileSync('compositions/'+name+'.html',html)
 return '<div class="clip" id="'+name+'" data-composition-id="'+name+'" data-composition-src="compositions/'+name+'.html" data-width="1080" data-height="1920" data-start="'+starts[n]+'" data-duration="'+duration+'" data-track-index="1" data-track-kind="graphics"></div>'
}
const hosts=names.map((_,i)=>scene(i)).join('\n')
fs.writeFileSync('index.html','<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>퇴근</title><script src="assets/gsap.min.js"></script><style>*{margin:0}html,body,#root{width:1080px;height:1920px;overflow:hidden}.clip{position:absolute;inset:0}</style></head><body><div id="root" data-composition-id="main" data-start="0" data-duration="15" data-fps="30" data-width="1080" data-height="1920">\n'+hosts+'\n</div><script>window.__timelines=window.__timelines||{};window.__timelines.main=gsap.timeline({paused:true});</script></body></html>')

