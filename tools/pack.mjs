#!/usr/bin/env node
/** Build and package for hosts that only serve text, images and audio: node tools/pack.mjs  -> dist-pack/ plus dist-pack.files.json (publish list). */
import { execSync } from 'node:child_process'; import fs from 'node:fs'; import path from 'node:path';
const root = path.resolve(import.meta.dirname, '..'), out = path.join(root, 'dist-pack'); process.chdir(root);
execSync('npx vite build --outDir dist-pack --emptyOutDir', { stdio: 'inherit' });
const walk = d => fs.readdirSync(d, { withFileTypes: true }).flatMap(e => e.isDirectory() ? walk(path.join(d, e.name)) : [path.join(d, e.name)]);
for (const f of walk(out)) if (/\.(bin|glb|woff2)$/.test(f)) { fs.writeFileSync(f + '.json', JSON.stringify([fs.readFileSync(f).toString('base64')])); fs.rmSync(f); }
const h = path.join(out, 'index.html'); fs.writeFileSync(h, fs.readFileSync(h, 'utf8').replace('<script type="module"', '<script>globalThis.__PACKED=1</script>\n<script type="module"').replaceAll(' crossorigin', ''));
const files = walk(out), size = files.reduce((n, f) => n + fs.statSync(f).size, 0);
fs.writeFileSync(path.join(root, 'dist-pack.files.json'), JSON.stringify(files.map(f => ({ as: path.relative(out, f), path: f })), null, 1));
console.log(`${files.length} files, ${(size / 1e6).toFixed(1)} MB`); for (const f of files) if (fs.statSync(f).size > 32e6) console.error('over 32 MB:', f); if (files.length > 256 || size > 64e6) { console.error('over the host limit (256 files, 64 MB)'); process.exit(1); }
