#!/usr/bin/env node
/**
 * Headless play-test + screenshot. Starts its own Vite server if none is running.
 *   node tools/shot.mjs out.png "sys=env,ground,city&fly=1&pos=-60,160&alt=60&yaw=20&pitch=-15&hour=13&weather=clear&q=medium"
 * Options: --size 960x540  --wait 4 (frames drawn before the picture)  --eval "js run in the page after load; may be async; its return value is printed"
 *          --dpr 1  --timeout 150  --keys KeyW (held while waiting)
 * window.__game = ctx, window.__sim(steps, dt) advances the game without drawing, window.THREE is available in --eval.
 * Only two run at once on this machine (lock files); extra calls wait their turn.
 */
import { createRequire } from 'node:module'; import { execSync } from 'node:child_process';
const require = createRequire(import.meta.url); let chromium; try { ({ chromium } = require('playwright')); } catch { ({ chromium } = require(execSync('npm root -g').toString().trim() + '/playwright')); }
import { spawn } from 'node:child_process';
import fs from 'node:fs'; import path from 'node:path'; import net from 'node:net'; import os from 'node:os';
const a = process.argv.slice(2), opt = { size: '960x540', wait: '4', eval: '', dpr: '1', timeout: '150', keys: '' }, pos = [];
for (let i = 0; i < a.length; i++) a[i].startsWith('--') ? opt[a[i].slice(2)] = a[++i] : pos.push(a[i]);
const [out = '.shots/shot.png', query = 'nomenu=1'] = pos, root = path.resolve(import.meta.dirname, '..'), PORT = +(process.env.PORT || 5173), [w, h] = opt.size.split('x').map(Number);
const up = () => new Promise(r => { const s = net.connect(PORT, '127.0.0.1', () => { s.end(); r(true); }); s.on('error', () => r(false)); });
const sleep = ms => new Promise(r => setTimeout(r, ms));
const alive = p => { try { process.kill(p, 0); return true; } catch { return false; } };
let lock = null; for (const t0 = Date.now(); !lock;) { for (const n of [0, 1]) { const f = path.join(os.tmpdir(), `bergen-shot-${n}.lock`); try { fs.writeFileSync(f, String(process.pid), { flag: 'wx' }); lock = f; break; } catch { const p = +fs.readFileSync(f, { encoding: 'utf8', flag: 'a+' }); if (p && !alive(p)) fs.rmSync(f, { force: true }); } } if (!lock) { if (Date.now() - t0 > 6e5) { console.error('no free screenshot slot after 10 min'); process.exit(1); } await sleep(700); } }
process.on('exit', () => fs.rmSync(lock, { force: true }));
if (!await up()) { spawn('npx', ['vite', '--port', String(PORT), '--strictPort'], { cwd: root, detached: true, stdio: 'ignore' }).unref(); for (let i = 0; i < 60 && !await up(); i++) await sleep(300); }
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'] });
let code = 0; const kill = setTimeout(() => { console.error('TIMEOUT'); b.close().finally(() => process.exit(2)); }, +opt.timeout * 1000);
try {
  const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: +opt.dpr }), seen = new Map(), t0 = Date.now();
  p.on('console', m => { const t = m.text(), k = m.type(); if (k === 'error' || k === 'warning' || t.startsWith('[')) { const n = (seen.get(t) ?? 0) + 1; seen.set(t, n); if (n === 1 && !/GPU stall|swiftshader|GL Driver/i.test(t)) console.log(`${k}: ${t.slice(0, 1200)}`); } });
  p.on('pageerror', e => { code = 1; console.log('PAGE ERROR', e.stack?.slice(0, 1500)); });
  await p.goto(`http://127.0.0.1:${PORT}/?${query}`, { waitUntil: 'domcontentloaded' }); await p.waitForFunction('window.__ready', null, { timeout: +opt.timeout * 900 });
  console.log(`ready in ${((Date.now() - t0) / 1000).toFixed(1)} s`); if (opt.keys) for (const k of opt.keys.split(',')) await p.keyboard.down(k);
  if (opt.eval) console.log('eval →', JSON.stringify(await p.evaluate(`(async()=>{${/\breturn\b/.test(opt.eval) ? opt.eval : `return (${opt.eval})`}})()`))?.slice(0, 6000));
  const f0 = await p.evaluate('window.__frames||0'), t1 = Date.now(); await p.waitForFunction(`(window.__frames||0)>=${f0 + +opt.wait}`, null, { timeout: 120000 });
  const info = await p.evaluate('(()=>{const i=__game.renderer.info,c=__game.camera.position;return {calls:i.render.calls,tris:i.render.triangles,geoms:i.memory.geometries,tex:i.memory.textures,programs:i.programs?.length,cam:[c.x,c.y,c.z].map(v=>+v.toFixed(1))}})()');
  await p.evaluate('window.__hold=true'); fs.mkdirSync(path.dirname(path.resolve(out)), { recursive: true }); await p.screenshot({ path: out }); console.log(`${out}  ${((Date.now() - t1) / +opt.wait).toFixed(0)} ms/frame (software GL)`, JSON.stringify(info));
} catch (e) { code = 1; console.error(String(e).slice(0, 800)); } finally { clearTimeout(kill); await b.close(); }
process.exit(code);
