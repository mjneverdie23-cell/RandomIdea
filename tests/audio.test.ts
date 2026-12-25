import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { NAMES, resolve, sound } from '../src/ui/audio/synth.ts';

const files = (d: string): string[] => fs.readdirSync(d, { withFileTypes: true }).flatMap(e => e.isDirectory() ? files(path.join(d, e.name)) : e.name.endsWith('.ts') ? [path.join(d, e.name)] : []);
test('every sound the game plays is in the bank', () => {
  const missing: string[] = []; let n = 0;
  for (const f of files('src')) { const s = fs.readFileSync(f, 'utf8'); for (const [, fn, args] of s.matchAll(/audio\??\.(play|loop)\(([^{;)]*)/g)) for (const [, name] of args.split(/,\s*\{/)[0].matchAll(/'([a-z][\w-]*)'/g)) { if (name === 'f') continue; n++; if (!resolve(name, fn === 'loop')) missing.push(`${path.basename(f)}: ${name}`); } }
  assert.ok(n > 15, `only ${n} calls found`); assert.deepEqual(missing, []);
});
test('all sounds render: finite, loud enough, quick', () => {
  const ac: any = { createBuffer: (_c: number, n: number) => ({ n, d: new Float32Array(0), copyToChannel(a: Float32Array<ArrayBuffer>) { this.d = a; } }) };
  for (const n of NAMES) { const a: Float32Array = (sound(ac, n) as any).d; let m = 0; for (const v of a) { assert.ok(Number.isFinite(v), n); m = Math.max(m, Math.abs(v)); } assert.ok(m > .5 && m <= 1, `${n} peak ${m}`); if (!n.startsWith('loop-')) assert.ok(Math.abs(a[a.length - 1]) < .12, `${n} ends with a click`); }
});
