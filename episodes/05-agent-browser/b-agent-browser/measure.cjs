// Run in the active Foood session, or pass --offline to recount the saved strings.
const {execFileSync}=require('node:child_process')
const fs=require('node:fs')
const {getEncoding}=require('js-tiktoken')
const enc=getEncoding('o200k_base')
process.chdir(__dirname)
const offline=process.argv.includes('--offline')
function run(...args) {
  return execFileSync(process.env.AB || 'agent-browser', args, {encoding:'utf8',windowsHide:true}).trimEnd()
}
const samples={
  'html':()=>JSON.parse(run('eval','document.documentElement.outerHTML','--json')).data.result,
  'full':()=>run('snapshot'),
  'interactive':()=>run('snapshot','-i'),
  'list':()=>run('get','text','#reviewList')
}
const results={}
for (const [key,get] of Object.entries(samples)) {
  const file=key+'.txt'
  const str=(offline?fs.readFileSync(file,'utf8'):get()).replace(/\r\n/g,'\n').trimEnd()
  if (!offline) fs.writeFileSync(file,str)
  results[key]={tokens:enc.encode(str).length,quantities:['4모','15구','2팩'].filter(s=>str.includes(s))}
}
results.combined=results.interactive.tokens+results.list.tokens
console.log(JSON.stringify(results,null,2))
if (!offline) fs.writeFileSync('tokens.json',JSON.stringify(results,null,2)+'\n')
