const {run,root,ep,clock,slug}=require('./common.cjs');
const {pathToFileURL}=require('node:url');
const path=require('node:path');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const prod=process.argv.includes('--live');
run(async(browser,local)=>{
  const base=prod?'https://skill-lab-woad.vercel.app':local;
  const errors=[];
  const shot=async(page,name)=>{
    const overflow=await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth);
    console.log(name, 'overflow',overflow, 'height',await page.evaluate(()=>document.documentElement.scrollHeight));
    assert.equal(overflow,0);
    if(!prod) await page.screenshot({path:path.join(ep,'screenshots',name+'.png'),fullPage:true});
  };
  const open=async(url,width=1440,game=false)=>{
    const page=await browser.newPage({viewport:{width,height:width===390?844:900}});
    page.setDefaultTimeout(8000);
    page.on('pageerror',e=>errors.push(String(e)));
    page.on('console',m=>{if(m.type()==='error') errors.push(m.text())});
    page.on('response',r=>{if(r.status()>=400) errors.push([r.status(),r.url()])});
    if(game) await page.addInitScript(clock);
    const response=await page.goto(url);
    console.log(response.status(),url);
    assert.equal(response.status(),200);
    return page;
  };
  for(const width of [1440,390]){
    const mode=width===390?'mobile':'desktop';
    const page=await open(base+slug+'compare.html',width);
    assert.equal(await page.locator('#scores tbody tr').count(),30);
    assert.equal(page.frames().length,3);
    for(const frame of page.frames().slice(1)){
      assert.equal(await frame.locator('#score').textContent(),'0000');
      assert.equal(await frame.evaluate(()=>document.documentElement.scrollWidth-innerWidth),0);
    }
    await shot(page,mode+'-compare');
    for(const d of await page.locator('#guide summary').all()){
      await d.click();
      assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth),0);
      await d.click();
    }
    for(const [i,n] of [30,12,18,1,2].entries()){
      await page.locator('.filters button').nth(i).click();
      assert.equal(await page.locator('#scores tbody tr').count(),n);
    }
    await page.locator('#scores summary').last().click();
    assert.equal(await page.locator('#scores details[open] p').count(),2);
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth),0);
    await page.locator('input').first().check();
    assert.match(await page.locator('#advice').innerText(),/선택한 1/);
    for(const [i,f] of page.frames().slice(1).entries()){
      await f.locator('#action').click();
      await page.locator('.playing').waitFor();
      assert.equal(await page.locator('.playing').count(),1);
      assert.ok(await page.locator('.games article').nth(i).evaluate(el=>el.classList.contains('playing')));
      await page.keyboard.press('p');
      assert.equal(await f.locator(i?'#result':'#status').innerText().then(x=>x.toUpperCase()),'PAUSED');
    }
    if(width===390){
      const b=page.frames()[2];
      await b.locator('#action').click();
      await page.locator('.pad button').nth(1).click();
      assert.equal(await page.evaluate(()=>document.activeElement===document.querySelectorAll('iframe')[1]),true);
    }
    await page.close();
    const home=await open(base+'/',width);
    assert.equal(await home.locator('.grid article').count(),8);
    assert.match(await home.locator('#ep08').innerText(),/네온 뱀/);
    assert.equal(await home.locator('img').evaluateAll(imgs=>imgs.filter(i=>!i.naturalWidth).length),0);
    await shot(home,mode+'-index');
    for(const [i,n] of [10,2,2,4,2].entries()){
      await home.locator('.backlog-tab').nth(i).click();
      assert.equal(await home.locator('.backlog-card:visible').count(),n);
    }
    await home.close();
  }
  for(const [i,folder] of ['a-no-skill','b-superpowers'].entries()){
    const page=await open(base+slug+folder+'/index.html',1440,true);
    await page.evaluate(()=>document.getElementById('portal').click());
    await page.keyboard.press('ArrowRight');
    const advance=n=>page.evaluate(n=>{for(let j=0;j<n;j++) frameBy(150)},n);
    await advance(i?5:4);
    await page.keyboard.press('ArrowUp');
    await advance(i?4:2);
    await page.keyboard.press('ArrowLeft');
    await advance(2);
    assert.equal(await page.locator('#score').innerText(),'0010');
    await shot(page,i?'game-b-live':'game-a-live');
    await page.close();
  }
  if(!prod){
    const offline=await open(pathToFileURL(path.join(ep,'compare.html')).href,390);
    assert.equal(await offline.locator('#scores tbody tr').count(),30);
    await offline.close();
  }else{
    const files=['index.html','episodes/series.css','backlog.js',...['compare.html','compare.css','compare.js','metrics-data.js','board.svg','tests/metrics.json','audit.md','rulebook.md',
      ...['a-no-skill','b-superpowers'].flatMap(d=>fs.readdirSync(path.join(ep,d)).filter(f=>/\.(html|css|js|svg)$/.test(f)).map(f=>d+'/'+f))].map(f=>slug.slice(1)+f)];
    const api=await browser.newContext();
    await Promise.all(files.map(async f=>{
      const res=await api.request.get(base+'/'+f);
      assert.equal(res.status(),200,f);
      const normalize=s=>s.replace(/\r\n/g,'\n');
      assert.ok(normalize(await res.text())===normalize(fs.readFileSync(path.join(root,f),'utf8')),f);
    }));
    console.log('Matched production assets',files.length);
    await api.close();
  }
  console.log('errors',errors);
  assert.deepEqual(errors,[]);
});
