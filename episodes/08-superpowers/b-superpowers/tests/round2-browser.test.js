const test = require('node:test');
const assert = require('node:assert/strict');
const { existsSync, mkdtempSync, rmSync, readFileSync } = require('node:fs');
const { join, resolve } = require('node:path');
const { createServer } = require('node:http');
const { once } = require('node:events');
const { promisify } = require('node:util');
const run = promisify(require('node:child_process').execFile);
const browser = process.env.CHROMIUM_PATH ||
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const root = resolve(__dirname, '..');

test('portal, queued turns, pause and apple timer work through browser controls', {
  skip: !existsSync(browser) && 'Set CHROMIUM_PATH to a Chromium executable'
}, async t => {
  assert.ok(existsSync(join(root, 'index.html')), 'missing game page');
  const types = { html: 'text/html', css: 'text/css', js: 'text/javascript', svg: 'image/svg+xml' };
  const server = createServer((req, res) => {
    const file = req.url === '/' ? 'tests/round2.html' : req.url.slice(1);
    if ((file === 'tests/round2.html' || /^[\w-]+\.(html|css|js|svg)$/.test(file)) &&
        existsSync(join(root, file))) {
      res.setHeader('Content-Type', types[file.split('.').at(-1)] + '; charset=utf-8');
      res.end(readFileSync(join(root, file)));
    } else {
      res.writeHead(404).end();
    }
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  t.after(() => server.close());
  const profile = mkdtempSync(join(root, '.edge-test-'));
  t.after(() => rmSync(profile, { recursive: true, force: true, maxRetries: 5 }));
  const { stdout } = await run(browser, [
    '--headless=new', '--disable-gpu', '--no-first-run', '--disable-background-networking',
    '--user-data-dir=' + profile, '--virtual-time-budget=10000', '--dump-dom',
    'http://127.0.0.1:' + server.address().port + '/'
  ], { timeout: 70000, windowsHide: true });
  assert.equal(stdout.match(/<output>(.*?)<\/output>/)?.[1], 'PASS');
});
