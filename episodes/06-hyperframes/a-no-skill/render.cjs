const {chromium}=require('playwright-core'),path=require('path'),fs=require('fs'),{pathToFileURL}=require('url')
const start=Date.now()
;(async()=>{
 const dir=path.resolve(process.argv[2]),release=Number(process.argv[3]||360)
 fs.mkdirSync(dir,{recursive:true})
 const browser=await chromium.launch({executablePath:process.env.EDGE,headless:true,args:['--disable-accelerated-2d-canvas']})
 try{
 const page=await browser.newPage()
 await page.goto(pathToFileURL(__dirname+'/index.html').href+'?capture')
 await page.evaluate(()=>window.ready)
 for(const f of [...Array(450).keys(),359,90,204,359]){
  const png=await page.evaluate(([f,r])=>{draw(f,r);return canvas.toDataURL().split(',')[1]},[f,release])
  const file=path.join(dir,String(f).padStart(3,'0')+'.png')
  const bytes=Buffer.from(png,'base64')
  if(fs.existsSync(file)&&!bytes.equals(fs.readFileSync(file)))throw Error('Frame changed '+f)
  fs.writeFileSync(file,bytes)
 }
 console.log('PNG sequence',dir,(Date.now()-start)/1000,'s')
 }finally{await browser.close()}
})()
