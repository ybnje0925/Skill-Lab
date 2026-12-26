const $=s=>document.querySelector(s)
const modes=[
  ['- textbox [ref=e95]: 두부\n- button "냉장" [ref=e96]\n- button "냉동" [ref=e97]\n- button "실온" [ref=e98]\n- button "−" [ref=e99]\n- button "+" [ref=e100]', '수량이 빠짐','975'],
  ['$ get text #reviewList\n✓ 규격(×2) × 수량(2) = <mark>4모</mark> 검산됨\n원문: 풀)국산콩두부300G*2\n…\n−\n<mark>4모</mark>\n+', '목록에서 확인','1,206'],
  ['- button "냉장" [ref=e96]\n- button "냉동" [ref=e97]\n- button "실온" [ref=e98]\n- button "−" [ref=e99]\n- StaticText "<mark>4모</mark>"\n- button "+" [ref=e100]', '일반 텍스트 포함','1,646']
]
const switches=[...document.querySelectorAll('.switches button')]
function read(index){
  switches.forEach((button,i)=>button.setAttribute('aria-pressed',String(i===index)))
  const [sample,result,tokens]=modes[index]
  $('#out').innerHTML=sample
  $('#status').textContent=result
  $('#status').style.color=index?'#b1f5d6':''
  $('#n').textContent='총 '+tokens+' 토큰'
}
switches.forEach((b,i)=>b.onclick=()=>read(i))
read(0)
const shots=[
 ['01-home','빈 냉장고','개인 재고와 분리한 새 브라우저입니다. 모바일 폭 390px에서 시작했습니다.','open http://127.0.0.1:18755/\nset viewport 390 844 2\nsnapshot -i'],
 ['02-paste','영수증 붙여넣기','입력창 예시 네 줄을 그대로 넣었습니다. 외부 사진 분석은 쓰지 않았습니다.','click @e6\nclick @e58\nfill @e90 <영수증 네 줄>\npress Tab'],
 ['03-review','두부와 달걀','검수 화면의 버튼 사이에 4모와 15구가 보입니다. 입력란과 버튼만 읽으면 이 값이 빠집니다.','click @e91\nsnapshot -i\nget text #reviewList'],
 ['04-exclude','우유와 봉투','1+1 우유는 2팩입니다. 종량제봉투는 체크가 풀려 있어 선택한 식품은 세 종류입니다.','scroll down 700\nsnapshot -i\n# checkbox [checked=false, ref=e118]'],
 ['05-narrow','320px 너비','수량 조절 줄이 보관 방법 아래로 내려갑니다. 문서 너비와 창 너비가 모두 320px였습니다.','set viewport 320 740 2\nscroll up 2000\neval "[innerWidth,document.documentElement.scrollWidth]"'],
 ['06-stock','세 품목 입고','기본 선택대로 입고했습니다. 검수 단계와 달리 이 화면에서는 재료 카드에 수량이 포함돼 짧은 스냅샷으로도 보입니다.','set viewport 390 844 2\nsnapshot -i\nclick @e126'],
 ['07-detail','두부 상세','냉장고의 두부 카드를 눌렀습니다. 상단에 현재 4모가 표시되고 그 아래에 수량 조절 버튼이 있습니다.','snapshot -i\nclick @e162\nsnapshot -i'],
 ['08-used','한 모 사용','−1 버튼을 누른 직후 상세 화면이 현재 3모로 바뀌었습니다.','click @e170'],
 ['09-reload','새로고침','새로고침 후 냉장고 탭을 다시 열었습니다. 두부는 그대로 3모입니다. 새 문서라 탭 번호도 바뀌었습니다.','reload\nsnapshot -i\nclick @e230\nsnapshot -i'],
 ['10-focus','Tab 누르기 전','키보드 포커스가 오른쪽 위 30초 정리 버튼에 있습니다. 검은 외곽선을 보세요.','press Tab\npress Shift+Tab  # 3회\neval document.activeElement.innerText'],
 ['11-skip','Tab 누른 뒤','검은 외곽선이 왼쪽 아래 홈으로 건너갔습니다. 재료 카드 세 개는 모두 tabIndex가 −1이었습니다.','press Tab\neval document.activeElement.innerText']
]
let current=0
const entries=shots.map((s,i)=>{
  const b=document.createElement('button')
  b.textContent=s[0].slice(0,2)+'　'+s[1]
  b.onclick=()=>show(i)
  $('.shots').append(b)
  return b
})
function show(i) {
  current=i
  const [file,name,info,cmd]=shots[i]
  entries.forEach((b,k)=>b.setAttribute('aria-pressed',String(i===k)))
  $('#shot').src='screenshots/'+file+'.png'
  $('#shot').alt='Foood · '+name
  $('#step').textContent='CAPTURE '+file.slice(0,2)+' / '+shots.length
  $('#title').textContent=name
  $('#info').textContent=info
  $('#cmd').textContent=cmd
  $('#prev').disabled=!i
  $('#next').disabled=i===shots.length-1
}
$('#prev').onclick=()=>show(current-1)
$('#next').onclick=()=>show(current+1)
document.querySelectorAll('[data-i]').forEach(b=>b.onclick=()=>{
  show(Number(b.dataset.i))
  $('#zoom').focus({preventScroll:true})
  $('.pic').scrollIntoView({block:'center'})
})
$('#zoom').onclick=()=>{
  const img=$('dialog img')
  img.src=$('#shot').src
  img.alt=$('#shot').alt
  $('dialog').showModal()
}
show(2)
