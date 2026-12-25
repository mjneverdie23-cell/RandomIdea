/** Every generated building stays on its footprint: no roof spikes, no runaway heights, no broken numbers. */
import assert from 'node:assert/strict';
import { test } from 'node:test';
import fs from 'node:fs'; import zlib from 'node:zlib';
import { World, decodeBuildings, decodeTerrain } from '../src/core/world.ts';
import { base, detail, plan } from '../src/city/building.ts';
import { setLooks } from '../src/city/landmarks.ts';
import { Mesh } from '../src/city/mesh.ts';

const read = (n: string) => { const b = zlib.inflateRawSync(fs.readFileSync(new URL(`../public/data/${n}.bin`, import.meta.url))); return b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength) as ArrayBuffer; };
export function cityWorld(): World { const w = new World(); w.heights = decodeTerrain(read('terrain')); w.sdf = new Uint8Array(read('watersdf')); w.surface = new Uint8Array(read('surface')); w.setBuildings(decodeBuildings(read('buildings'), JSON.parse(new TextDecoder().decode(read('buildings_meta'))).names)); setLooks(w); return w; }
const gap = (r: ArrayLike<number>, x: number, z: number) => { let d = 1e9, c = false; for (let i = 0, n = r.length, j = n - 2; i < n; j = i, i += 2) { const ex = r[i] - r[j], ez = r[i + 1] - r[j + 1], t = Math.max(0, Math.min(1, ((x - r[j]) * ex + (z - r[j + 1]) * ez) / (ex * ex + ez * ez || 1))); d = Math.min(d, Math.hypot(x - r[j] - ex * t, z - r[j + 1] - ez * t)); if (r[i + 1] > z !== r[j + 1] > z && x < ex * (z - r[j + 1]) / ez + r[j]) c = !c; } return c ? 0 : d; };

test('all buildings stay on their footprint', () => {
  const w = cityWorld(), m = new Mesh(), bad: string[] = [];
  for (const b of w.buildings) { if (b.hidden) continue; m.reset(); const p = plan(b, w); base(p, m, w); const nb = m.nv; detail(p, m, w); let far = 0, top = -1e9;
    for (let i = 0; i < m.nv; i++) { const x = m.pos[i * 3], y = m.pos[i * 3 + 1], z = m.pos[i * 3 + 2]; if (!Number.isFinite(x + y + z)) { far = 99; break; } if (y > top) top = y; if (i < nb) far = Math.max(far, gap(b.rings[0], x, z)); }
    if (far > 2.6 || top > b.base + p.top + 4) bad.push(`${b.id} ${b.name} ${p.st}/${p.roof} out ${far.toFixed(1)} m, top +${(top - b.base - p.top).toFixed(1)} at ${b.minX.toFixed(0)},${b.minZ.toFixed(0)}`); }
  if (process.env.CITY_LIST) { const c: Record<string, number[]> = {}; for (const l of bad) { const k = l.match(/(\w+\/\w+) out/)![1]; (c[k] ??= []).push(+l.match(/out ([\d.]+)/)![1]); } for (const k in c) console.log(k, c[k].length, c[k].sort((a, b) => b - a).slice(0, 6).join(' ')); }
  assert.equal(bad.length, 0, `${bad.length} buildings:\n${bad.slice(0, 25).join('\n')}`);
});
