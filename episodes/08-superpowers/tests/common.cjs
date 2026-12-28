const fs = require('node:fs');
const path = require('node:path');
const http = require('node:http');
const {chromium} = require('playwright');
const root = path.resolve(__dirname, '../../..');
const ep = path.dirname(__dirname);
const slug = '/episodes/08-superpowers/';
async function run(test) {
  const server = http.createServer((req,res) => {
    const url = new URL(req.url,'http://localhost').pathname;
    const name = path.resolve(root, '.' + decodeURIComponent(url === '/' ? '/index.html' : url));
    const mime = {js:'text/javascript',css:'text/css',html:'text/html',svg:'image/svg+xml',png:'image/png',jpg:'image/jpeg',webp:'image/webp',md:'text/plain'}[name.split('.').pop()];
    if (!name.startsWith(root+path.sep) || !mime || !fs.existsSync(name) || name.includes('voice_private')) return res.writeHead(404).end();
    res.setHeader('Content-Type',mime);
    fs.createReadStream(name).pipe(res);
  });
  await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
  let browser;
  try {
    browser = await chromium.launch({channel:process.env.CHANNEL || 'msedge'});
    await test(browser,'http://127.0.0.1:'+server.address().port);
  } finally {
    await browser?.close();
    server.close();
  }
}

// Hold browser time still between real input events. Flush each scheduled game
// callback once per supplied frame. Both R1 games use a 150 ms interval.
function clock() {
  let now=0, id=0;
  const timers=new Map();
  performance.now=()=>now;
  window.requestAnimationFrame=fn=>{timers.set(++id,{fn});return id};
  window.setTimeout=(fn,delay)=>{timers.set(++id,{fn,due:now+delay});return id};
  window.setInterval=(fn,delay)=>{timers.set(++id,{fn,due:now+delay,delay});return id};
  window.clearTimeout=window.clearInterval=window.cancelAnimationFrame=i=>timers.delete(i);
  window.frameBy=ms=>{
    now+=ms;
    for(const [i,t] of [...timers]){
      if(!timers.has(i)||t.due>now) continue;
      if(t.delay) t.due+=t.delay;
      else timers.delete(i);
      t.fn();
    }
  };
  Math.random=()=>0.22;
}
module.exports={run,ep,root,slug,clock};
