#!/usr/bin/env node
/** Runs dist-pack the way a strict host would: sandboxed frame, tight CSP, only text/image/audio files. node tools/hosttest.mjs out.png [--opaque] [--size WxH] [--params "a=b"] [--eval js]
 * --opaque leaves out allow-same-origin, so storage throws. Prints every console error, CSP violation and failed request. */
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module'; import { execSync } from 'node:child_process';
const need = n => { try { return createRequire(import.meta.url)(n); } catch { return createRequire(execSync('npm root -g').toString().trim() + '/x.js')(n); } }, { chromium } = need('playwright');
const a = process.argv.slice(2), arg = (k, d) => { const i = a.indexOf(k); return i < 0 ? d : a[i + 1]; }, opaque = a.includes('--opaque'), out = a[0], [W, H] = arg('--size', '960x540').split('x').map(Number), root = path.resolve(import.meta.dirname, '../dist-pack');
const MIME = { html: 'text/html', js: 'text/javascript', css: 'text/css', json: 'application/json', jpg: 'image/jpeg', png: 'image/png', webp: 'image/webp', mp3: 'audio/mpeg', wav: 'audio/wav', svg: 'image/svg+xml' };
const CSP = "default-src 'none'; script-src 'self' 'unsafe-inline' 'unsafe-eval' 'wasm-unsafe-eval' blob:; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; media-src 'self' data: blob:; font-src 'self' data:; connect-src 'self'; worker-src 'self' blob:";
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]); if (u === '/outer') { r.setHeader('content-type', 'text/html'); return r.end(`<body style="margin:0"><iframe style="border:0;width:100vw;height:100vh" allow="fullscreen;autoplay" sandbox="allow-scripts allow-pointer-lock ${opaque ? '' : 'allow-same-origin'}" src="/g/index.html?${arg('--params', '')}"></iframe>`); }
  const f = path.join(root, u.replace(/^\/g\//, '')), t = MIME[f.split('.').pop()]; if (!f.startsWith(root) || !fs.existsSync(f) || !t) { r.statusCode = 404; return r.end(); }
  r.writeHead(200, { 'content-type': t, 'content-security-policy': CSP.replaceAll("'self'", opaque ? `http://127.0.0.1:${srv.address().port}` : "'self'"), 'access-control-allow-origin': '*' }); fs.createReadStream(f).pipe(r);
}).listen(0, '127.0.0.1', async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage({ viewport: { width: W, height: H } }), bad = new Map(), note = s => bad.set(s, (bad.get(s) ?? 0) + 1); let code = 0;
  p.on('console', m => { if (m.type() === 'error') note(m.text().slice(0, 300)); }); p.on('pageerror', e => note('page: ' + e.message)); p.on('response', r => { if (r.status() >= 400 && !r.url().includes('favicon')) note(`${r.status()} ${r.url()}`); });
  try {
    const t0 = Date.now(); await p.goto(`http://127.0.0.1:${srv.address().port}/outer`); const f = p.frames()[1]; await f.waitForFunction('window.__ready||/Could not/.test(document.body.textContent)', null, { timeout: 70000 }); console.log('ready', ((Date.now() - t0) / 1000).toFixed(1), 's', opaque ? '(no storage)' : '(storage)');
    const e = arg('--eval'); if (e) console.log('eval →', JSON.stringify(await f.evaluate(`(async()=>{${e}})()`))); await p.screenshot({ path: out, timeout: 60000 });
  } catch (e) { console.log('FAILED', e.message.slice(0, 300)); code = 1; }
  for (const [s, n] of bad) console.log(`${n}x ${s}`); console.log(bad.size ? `${bad.size} kinds of errors` : 'no errors'); await b.close(); srv.close(); process.exit(code || (bad.size ? 1 : 0));
});
