// Exercise the five local scene timelines without editing the project.
const path=require('path'),fs=require('fs'),{chromium}=require('playwright-core')
const {pathToFileURL}=require('url')
const shots=[359,90,204,359]
;(async()=>{
 const browser=await chromium.launch({executablePath:process.env.EDGE,headless:true,args:['--disable-gpu']})
 try{
 const page=await browser.newPage({viewport:{width:1080,height:1920}})
 const root=path.resolve(__dirname,'b-hyperframes')
 await page.goto(pathToFileURL(root+'/index.html').href)
 const docs=await page.locator('.clip').evaluateAll(nodes=>nodes.map(n=>({...n.dataset})))
 for(const d of docs) {
  const html=fs.readFileSync(path.join(root,d.compositionSrc),'utf8')
  await page.evaluate(({id,html})=>{
    const t=document.createElement('div')
    t.innerHTML=html
    const content=t.querySelector('template').content.cloneNode(true)
    const code=content.querySelector('script').textContent
    const host=document.getElementById(id)
    host.append(content)
    Function(code)()
  },{id:d.compositionId,html})
 }
 let first
 for(const f of shots){
  await page.evaluate(f=>{
    document.querySelectorAll('.clip').forEach(el=>{
     const t=f/30-Number(el.dataset.start),active=t>=0&&t<+el.dataset.duration
     el.style.visibility=active?'visible':'hidden'
     if(active)window.__timelines[el.id].seek(t)
    })
  },f)
  const png=await page.screenshot()
  if(f===359){
    if(first&&!first.equals(png))throw Error('different pixels after seeking')
    first=png
  }
 }
 console.log('B scene seek 359,90,204,359 identical')
 }finally{await browser.close()}
})()
