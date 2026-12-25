#!/usr/bin/env node
/**
 * Two (or more) players in one browser: node tools/duo.mjs scenario.mjs [--players 2] [--params "a=b"] [--size 960x540] [--timeout 170]
 * The scenario's default export gets { P: pages, check(name, ok, ...info), run(i, js), wait(s), shot(i, file, frames) }. Pages talk through ?net=local.
 * The games are stepped 60 times a second without drawing; shot() draws a few frames of one of them.
 */
import { createRequire } from 'node:module'; import { execSync, spawn } from 'node:child_process'; import net from 'node:net'; import path from 'node:path';
const need = n => { try { return createRequire(import.meta.url)(n); } catch { return createRequire(execSync('npm root -g').toString().trim() + '/x.js')(n); } }, { chromium } = need('playwright');
const a = process.argv.slice(2), arg = (k, d) => { const i = a.indexOf(k); return i < 0 ? d : a[i + 1]; }, [W, H] = arg('--size', '960x540').split('x').map(Number), n = +arg('--players', 2), PORT = 5173, sleep = ms => new Promise(r => setTimeout(r, ms));
const up = () => new Promise(r => { const s = net.connect(PORT, '127.0.0.1', () => { s.end(); r(true); }); s.on('error', () => r(false)); });
if (!await up()) { spawn('npx', ['vite', '--port', String(PORT), '--strictPort'], { cwd: path.resolve(import.meta.dirname, '..'), detached: true, stdio: 'ignore' }).unref(); for (let i = 0; i < 60 && !await up(); i++) await sleep(300); }
const scenario = (await import(path.resolve(a[0]))).default, b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows', '--autoplay-policy=no-user-gesture-required'] }), ctx = await b.newContext({ viewport: { width: W, height: H } });
let code = 0; const T0 = Date.now(), kill = setTimeout(() => { console.error('TIMEOUT'); b.close().finally(() => process.exit(2)); }, +arg('--timeout', 170) * 1000);
try {
  const P = await Promise.all(Array.from({ length: n }, async (_, i) => {
    const p = await ctx.newPage(), seen = new Set(); p.on('console', m => { const t = m.text(); if ((m.type() === 'error' || m.type() === 'warning') && !seen.has(t) && !/GPU stall|swiftshader|GL Driver/i.test(t)) { seen.add(t); console.log(`[${i}] ${m.type()}: ${t.slice(0, 700)}`); if (m.type() === 'error') code = 1; } }); p.on('pageerror', e => { code = 1; console.log(`[${i}] PAGE ERROR`, e.stack?.slice(0, 900)); });
    await p.addInitScript('window.__hold=true'); await p.goto(`http://127.0.0.1:${PORT}/?net=local&nomenu=1&q=low&${arg('--params', '')}`, { waitUntil: 'domcontentloaded' }); await p.waitForFunction('window.__ready', null, { timeout: 90000 }); return p;
  }));
  for (const p of P) { await p.evaluate('window.__run=true;window.__late=0;{let t=performance.now();setInterval(()=>{if(!window.__run){t=performance.now();return}const n=Math.min(12,Math.round((performance.now()-t)/16.667));if(n>0){t+=n*16.667;if(performance.now()-t>200){window.__late++;t=performance.now()}window.__sim(n)}},16)}'); await sleep(900); }      // the first player runs the city
  console.log(`ready in ${((Date.now() - T0) / 1000).toFixed(0)} s`);
  const check = (name, ok, ...x) => { console.log(ok ? 'ok  ' : 'FAIL', name, ...x.map(v => typeof v === 'string' ? v : JSON.stringify(v))); if (!ok) code = 1; }, run = (i, js) => P[i].evaluate(`(async()=>{const c=__game,N=__net;${/\breturn\b/.test(js) ? js : `return (${js})`}})()`), wait = s => sleep(s * 1000);
  const shot = async (i, file, frames = 3) => { await P[i].bringToFront(); const f = await P[i].evaluate('window.__run=false;window.__hold=false;window.__frames||0'); await P[i].waitForFunction(`(window.__frames||0)>=${f + frames}`, null, { timeout: 90000 }); await P[i].evaluate('window.__hold=true'); await P[i].screenshot({ path: file, timeout: 60000 }); await P[i].evaluate('window.__run=true'); console.log('picture', file); };
  await scenario({ P, check, run, wait, shot, log: (...x) => console.log(...x.map(v => typeof v === 'string' ? v : JSON.stringify(v))) }); console.log('late steps', await Promise.all(P.map(p => p.evaluate('window.__late'))));
} catch (e) { code = 1; console.error(String(e.stack ?? e).slice(0, 1200)); } finally { clearTimeout(kill); await b.close(); }
process.exit(code);
