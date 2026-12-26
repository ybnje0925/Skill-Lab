// Re-check the six criteria in a fresh local browser. No write to Foood or the published evidence.
const {execFileSync}=require('node:child_process')
const {readFileSync}=require('node:fs')
const assert=require('node:assert/strict')
const path=require('node:path')
const session='skill-lab-'+process.pid
const receipt=readFileSync(path.join(__dirname,'../receipt.txt'),'utf8').trim()
const run=(...args)=>execFileSync(process.env.AB||'agent-browser',['--session',session,...args],{encoding:'utf8',windowsHide:true,timeout:40000}).trim()
function findRef(needle) {
  const row=run('snapshot','-i').split('\n').find(s=>s.includes(needle))
  assert(row,'Missing ref for '+needle)
  const ref='@'+row.match(/ref=(e\d+)/)[1]
  console.log(needle,ref)
  return ref
}
function click(needle){run('click',findRef(needle))}
function wait(text){run('wait','--text',text)}
function evaluate(js){return JSON.parse(run('eval',js,'--json')).data.result}
try {
  run('open','http://127.0.0.1:18755/')
  run('set','viewport','390','844','2')
  wait('먼저 챙겨야 할 재료')
  click('➕ 입고')
  click('붙여넣기')
  run('fill',findRef('textbox'),receipt)
  click('품목 자동 추출')
  wait('빠른 일괄 검수')
  const lines=run('get','text','#reviewList').split(/\r?\n/)
  console.log('Review',lines.filter(x=>/^\d+(모|구|팩|개)$/.test(x)))
  for(const q of ['4모','15구','2팩']) assert(lines.includes(q))
  const checks=evaluate("Array.from(document.querySelectorAll('#reviewList input[type=checkbox]'),e=>e.checked)")
  assert.deepEqual(checks,[true,true,true,false])
  run('set','viewport','320','740','2')
  const widths=evaluate('[innerWidth,document.documentElement.scrollWidth]')
  console.log('Widths',widths)
  assert.deepEqual(widths,[320,320])
  run('set','viewport','390','844','2')
  click('선택 3개 한 번에')
  wait('보유 재료 3개')
  const stock=run('snapshot','-i')
  assert(!stock.includes('종량제봉투'))
  for (const [name,amount] of [['두부','4모'],['우유','2팩'],['달걀','15구']])
    assert(stock.split('\n').some(s=>s.includes(name)&&s.includes(amount)))
  click('generic "두부')
  click('button "-1"')
  wait('3모')
  run('reload')
  wait('먼저 챙겨야 할 재료')
  click('🧊 냉장고')
  wait('보유 재료 3개')
  assert(run('snapshot','-i').split('\n').some(s=>s.includes('두부')&&s.includes('3모')))
  console.log('6/6. Reloaded tofu: 3모')
  run('focus',findRef('30초 정리'))
  const before=evaluate('document.activeElement.innerText')
  run('press','Tab')
  console.log('Extra Tab observation',before,'->',evaluate('document.activeElement.innerText').replace(/\s+/g,' '))
} finally {run('close')}
