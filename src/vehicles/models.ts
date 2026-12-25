/** Procedural models. Road cars here are the distant levels and the fallback until their GLB is loaded; ships, rail and two-wheelers are final. */
import * as THREE from 'three';
import { CH, Geo, M, tint, type Mat, type Parts, type V } from './geo.ts';
import type { VehicleSpec } from '../core/types.ts';

export type WheelStyle = 'alloy' | 'multi' | 'steel' | 'truck' | 'moto' | 'thin' | 'scooter' | 'rail';
export interface Wheel { x: number; y: number; z: number; r: number; w: number; steer: boolean; style: WheelStyle }
export interface ModelDef {
  id: string; lods: Parts[]; wheels: Wheel[];
  /** Light positions for glow sprites. */ head: V[]; tail: V[]; blue?: V[];
  seat: V; pose: 'sit' | 'stand' | 'ride' | 'hidden'; /** the distant level includes its wheels */ whole?: boolean; map?: THREE.Texture; livery?: 'police' | 'ambulance'; /** additions to a loaded model: roof sign, light bar */ extra?: Parts; exhaust?: V;
}
type Out = Omit<ModelDef, 'id' | 'lods'> & { geo: Geo; far?: Geo };

const mir = (v: V): V => [-v[0], v[1], v[2]];
const FLOOR = { c: 0x0d0e10, rough: .95 } as Mat;

/** Wheel geometry with radius 1 and width 1; outer face towards +x. */
export function wheelGeo(style: WheelStyle, far = false): Parts {
  const g = new Geo(), seg = far ? 12 : style === 'moto' || style === 'thin' ? 28 : 26, rim = tint(M.steel, style === 'steel' ? 0x6d7175 : style === 'truck' ? 0xb5babd : 0xa9aeb2), dark = tint(M.dark, 0x0c0d0e);
  if (style === 'rail') { g.lathe([0, 0, 0], [[-.5, .3], [-.5, 1.06], [-.3, 1.06], [-.25, 1], [.5, .97], [.5, .86], [.3, .82], [.3, .3], [.5, .25], [.5, 0.01]], seg, () => tint(M.steel, 0x55585b)); return g.build(35); }
  if (style === 'moto' || style === 'thin' || style === 'scooter') {
    const t = style === 'thin' ? .93 : style === 'moto' ? .8 : .72, k = style === 'scooter' ? .5 : .24;
    g.lathe([0, 0, 0], [[-.32, t - .03], [-.5, t + .04], [-.38, .95], [0, 1], [.38, .95], [.5, t + .04], [.32, t - .03], [0, t - .06], [-.32, t - .03]], seg, i => i < 1 || i > 5 ? rim : M.rubber);
    if (style === 'scooter') g.lathe([0, 0, 0], [[-.3, t], [-.2, .3], [-.5, .2], [.5, .2], [.2, .3], [.3, t]], seg, () => tint(M.plastic, 0x303338));
    else { g.rod([-.5, 0, 0], [.5, 0, 0], .13, M.steel); const n = far ? 0 : style === 'moto' ? 10 : 18; for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2, b = a + (i % 2 ? .35 : -.35), q = style === 'moto' ? .035 : .008; g.rod([i % 2 ? .3 : -.3, Math.cos(a) * .1, Math.sin(a) * .1], [0, Math.cos(b) * t, Math.sin(b) * t], q, style === 'moto' ? tint(M.dark, 0x26282b) : M.steel, 4); } }
    if (style !== 'scooter') g.lathe([0, 0, 0], [[k, .2], [k, .36], [k + .06, .36], [k + .06, .2]], 16, () => M.steel);
    return g.build(35);
  }
  const R = style === 'truck' ? .6 : .7;
  g.lathe([0, 0, 0], [[-.5, .3], [-.5, .9], [-.4, .985], [-.15, 1], [.15, 1], [.4, .985], [.5, .9], [.5, R + .03], [.44, R], [.1, R - .04], [.05, .1]], seg, i => i < 7 ? M.rubber : i < 9 ? rim : dark);
  if (style === 'truck') { g.lathe([0, 0, 0], [[.1, R - .03], [.12, .42], [.42, .34], [.5, .22], [.5, .01]], seg, () => rim); if (!far) for (let i = 0; i < 10; i++) { const a = i / 10 * 6.283; g.rod([.1, Math.cos(a) * .5, Math.sin(a) * .5], [.2, Math.cos(a) * .5, Math.sin(a) * .5], .035, dark, 5); } return g.build(35); }
  g.lathe([0, 0, 0], [[.3, .2], [.44, .17], [.46, .1], [.46, .01]], far ? 8 : 16, () => rim);
  const n = style === 'alloy' ? 5 : style === 'multi' ? 10 : 8, half = style === 'alloy' ? .2 : style === 'multi' ? .085 : .26;
  if (style === 'steel') g.lathe([0, 0, 0], [[.2, R - .02], [.3, .5], [.42, .4], [.44, .15]], seg, () => tint(M.plastic, 0x8b9094));
  else for (let i = 0; i < n; i++) {
    const a = i / n * 6.283185, s = (rr: number, w: number, x: number): V[] => { const c = Math.cos(a), q = Math.sin(a); return [[x, c * rr - q * w, q * rr + c * w], [x, c * rr + q * w, q * rr - c * w], [x - .16, c * rr + q * w * .7, q * rr - c * w * .7], [x - .16, c * rr - q * w * .7, q * rr + c * w * .7]]; };
    g.use(rim); g.loft([s(.14, half * .55, .45), s(.42, half * .6, .42), s(R, half, .38)]);
  }
  if (!far) g.lathe([0, 0, 0], [[.0, .2], [.0, .56], [.06, .56], [.06, .2]], 20, () => tint(M.steel, 0x5b5f63));
  return g.build(35);
}
const four = (s: VehicleSpec, r: number, w: number, style: WheelStyle, dz = 0): Wheel[] => [-1, 1].flatMap(z => [-1, 1].map(x => ({ x: x * (s.size[0] / 2 - w * .5 + .022), y: r, z: z * s.wheelbase / 2 + dz, r, w, steer: z < 0, style })));

interface CarShape { cowl: number; roofF: number; roofR: number; deck: number; hood: number; belt: number; tailY: number; roofW: number; r: number; style: WheelStyle; nose?: number; clear?: number; far?: boolean }
/** Cars from a side profile: a lower body loft and a glasshouse loft. z values are fractions of the length from the nose. */
function car(s: VehicleSpec, c: CarShape, extra?: (g: Geo) => void): Out {
  const g = new Geo(), [W, H, L] = s.size, hw = W / 2, y0 = c.clear ?? .2, zf = (f: number) => (f - .5) * L, nose = c.nose ?? .74;
  const ring = (z: number, lo: number, hi: number, w: number): V[] => { const half: V[] = [[w * .84, lo, z], [w * .97, lo + .07, z], [w, lo + (hi - lo) * .38, z], [w * .985, lo + (hi - lo) * .7, z], [w * .94, hi - .035, z], [w * .84, hi, z], [w * .4, hi + .02, z]]; return [...half, ...half.map(mir).reverse()]; };
  const st: [number, number, number, number][] = [[0, y0 + .12, nose - .16, .8], [.012, y0 + .03, nose - .06, .9], [.05, y0, nose, .965], [.14, y0, nose + (c.hood - nose) * .6, 1], [c.cowl, y0, c.hood, 1], [c.cowl + .1, y0, c.belt, 1], [.62, y0, c.belt + .01, 1], [c.deck, y0, c.belt + .02, .995], [.955, y0 + .03, c.tailY, .965], [.99, y0 + .1, c.tailY - .06, .9], [1, y0 + .2, c.tailY - .16, .84]];
  g.use(M.paint).loft(st.map(([f, lo, hi, w]) => ring(zf(f), lo, hi, w * hw)), { mat: (_i, j) => j === 0 || j === 12 || j === 13 ? FLOOR : j === 1 || j === 11 ? M.plastic : undefined });
  // glasshouse: pillars and roof painted, the rest glass
  const cab = (f: number, y: number, w: number, b: number): V[] => { const z = zf(f), q: V[] = [[w, b, z], [w * .985, b + (y - b) * .5, z], [w * .95, y - .05 * (y > b + .1 ? 1 : 0), z], [w * .82, y, z], [w * .3, y + .012, z]]; return [...q, ...q.map(mir).reverse()]; };
  const rw = c.roofW * hw, bw = hw * .93, mid = (c.roofF + c.roofR) / 2 + .02, B = c.belt - .02, H1 = H;
  const gh: [number, number, number][] = [[c.cowl, c.hood + .005, bw * .95], [c.roofF, H1 - .02, rw], [c.roofF + .035, H1, rw], [mid - .012, H1 + .005, rw], [mid + .012, H1 + .005, rw], [c.roofR - .03, H1 - .01, rw], [c.roofR, H1 - .03, rw], [c.deck, c.tailY + .015 > B ? c.tailY + .02 : B + .02, bw * .94]];
  const roofBand = (j: number) => j >= 2 && j <= 6;
  g.loft(gh.map(([f, y, w]) => cab(f, y, w, f === c.cowl ? c.hood - .03 : B)), { mat: (i, j) => i === 0 || i === 6 ? (j === 1 || j === 2 || j === 6 || j === 7 ? (j === 1 || j === 7 ? M.glass : M.paint) : M.glass) : i === 1 || i === 5 ? (roofBand(j) ? M.paint : M.plastic) : i === 3 ? (roofBand(j) ? M.paint : M.dark) : roofBand(j) ? M.paint : M.glass });
  const zb = -L / 2, zr = L / 2, ly = nose - .13, ty = c.tailY - .2;
  g.box(0, y0 + .1, zb + .03, W * .62, .17, .1, M.dark, .02); g.box(0, nose - .17, zb + .04, W * .4, .07, .1, M.dark, .02); g.box(0, y0 + .22, zb - .005, .52, .11, .02, M.plate); g.box(0, ty - .12, zr - .025, .52, .11, .03, M.plate);
  g.box(0, y0 + .06, zr - .06, W * .66, .16, .09, M.dark, .02);
  for (const x of [-1, 1]) {
    g.box(x * hw * .7, ly, zb + .1, W * .2, .1, .2, M.head, .03); g.box(x * hw * .84, ly + .01, zb + .22, W * .08, .07, .16, x < 0 ? M.left : M.right, .02);
    g.box(x * hw * .74, ty, zr - .1, W * .2, .13, .17, M.tail, .03); g.box(x * hw * .72, ty + .035, zr - .012, W * .14, .05, .02, M.brake); g.box(x * hw * .74, ty - .05, zr - .012, W * .14, .035, .02, x < 0 ? M.left : M.right); g.box(x * hw * .5, ty, zr - .02, W * .07, .06, .03, M.reverse);
    g.box(x * (hw + .07), c.belt + .02, zf(c.cowl) + .42, .17, .12, .09, M.paint, .03); g.box(x * hw * .985, c.belt - .12, .32, .03, .03, .16, M.chrome); g.box(x * hw * .985, c.belt - .12, -.55, .03, .03, .16, M.chrome);
    for (const z of [-1, 1]) g.rod([x * (hw - .3), c.r, z * s.wheelbase / 2], [x * (hw + .004), c.r, z * s.wheelbase / 2], c.r * 1.13, M.dark, 20);
    for (const f of [mid, .36]) g.box(x * hw * .996, y0 + .12, zf(f), .008, c.belt - y0 - .16, .012, M.dark);
  }
  g.box(0, c.belt - .3, zf(c.cowl) + .55, W * .8, .24, .35, M.seat, .05); for (const z of [.05, .95]) for (const x of z > .5 ? [-.4, 0, .4] : [-.37, .37]) { g.box(x, y0 + .14, z, .46, .24, .5, M.seat, .06); g.box(x, y0 + .34, z + .26, .44, .62, .13, M.seat, .05); g.box(x, y0 + .98, z + .29, .24, .16, .09, M.seat, .04); }
  extra?.(g);
  return { geo: g, wheels: four(s, c.r, .215, c.style), head: [[-hw * .7, ly + .05, zb - .03], [hw * .7, ly + .05, zb - .03]], tail: [[-hw * .72, ty + .06, zr + .03], [hw * .72, ty + .06, zr + .03]], seat: [-.37, y0 + .38, .07], pose: 'sit', exhaust: [hw * .6, y0 + .05, zr] };
}

/** Rounded box vehicle body with proud window panels. */
interface BoxShape { y0: number; y1: number; round: number; noseRake?: number; tailRake?: number; noseY?: number; far?: boolean }
function shell(g: Geo, W: number, z0: number, z1: number, o: BoxShape, side: Mat, roof: Mat = side) {
  const hw = W / 2, r = o.round, ring = (z: number, k: number, top = o.y1, inset = 0): V[] => { const w = hw - inset, h: V[] = [[w * .9, o.y0, z], [w, o.y0 + .12, z], [w, (o.y0 + top) / 2, z + k * .5], [w, top - r, z + k], [w - r * .3, top - r * .3, z + k], [w - r, top, z + k]]; return [...h, ...h.map(mir).reverse()]; };
  const a = o.noseRake ?? 0, b = -(o.tailRake ?? 0), rings = [ring(z0, a, o.y1 - .06, .1), ring(z0 + .1, a, o.y1, .02), ring(z0 + .3, a * .9, o.y1), ring(z1 - .3, b * .9, o.y1), ring(z1 - .1, b, o.y1, .02), ring(z1, b, o.y1 - .06, .1)];
  g.use(side).loft(rings, { mat: (_i, j) => j >= 3 && j <= 7 ? roof : j === 11 ? FLOOR : undefined });
}
const pane = (g: Geo, x: number, y0: number, y1: number, z0: number, z1: number, m: Mat = M.glass) => g.box(x, y0, (z0 + z1) / 2, .03, y1 - y0, Math.abs(z1 - z0), m);
/** Windscreen-like quad with thickness, following a rake. */
const screen = (g: Geo, W: number, y0: number, y1: number, z: number, rake: number, m: Mat = M.glass, d = .02) => g.use(m).loft([[[-W / 2, y0, z - d], [W / 2, y0, z - d], [W / 2, y0, z + d], [-W / 2, y0, z + d]], [[-W / 2 * .96, y1, z + rake - d], [W / 2 * .96, y1, z + rake - d], [W / 2 * .96, y1, z + rake + d], [-W / 2 * .96, y1, z + rake + d]]]);
function lamps(g: Geo, hw: number, zb: number, zr: number, ly: number, ty: number, w = .3, h = .16): Pick<Out, 'head' | 'tail'> {
  for (const x of [-1, 1]) { const b = x < 0 ? M.left : M.right; g.box(x * (hw - w * .62), ly, zb + .04, w, h, .1, M.head, .02); g.box(x * (hw - .07), ly + .02, zb + .09, .1, h * .7, .1, b, .02); g.box(x * (hw - .12), ty, zr - .02, .16, .2, .06, M.tail); g.box(x * (hw - .12), ty + .2, zr - .02, .16, .12, .06, M.brake); g.box(x * (hw - .12), ty - .12, zr - .02, .16, .12, .06, b); g.box(x * (hw - .12), ty - .22, zr - .02, .16, .09, .06, M.reverse); }
  return { head: [[-hw + w * .62, ly + h / 2, zb - .04], [hw - w * .62, ly + h / 2, zb - .04]], tail: [[-hw + .12, ty + .15, zr + .04], [hw - .12, ty + .15, zr + .04]] };
}
const mirrors = (g: Geo, hw: number, y: number, z: number, h = .3) => { for (const x of [-1, 1]) { g.rod([x * hw, y + h * .4, z + .05], [x * (hw + .16), y + h * .4, z], .02, M.dark, 5); g.box(x * (hw + .18), y, z, .1, h, .16, M.dark, .03); } };

function van(s: VehicleSpec, o: { hood: number; wind: number; r: number; windows?: boolean; stripe?: (g: Geo) => void }): Out {
  const g = new Geo(), [W, H, L] = s.size, hw = W / 2, zb = -L / 2, y0 = .26, zc = zb + o.hood, belt = Math.min(1.25, H * .56), rake = o.wind;
  const half = (z: number, lo: number, hi: number, w: number, rr: number): V[] => { const q: V[] = [[w * .88, lo, z], [w, lo + .1, z], [w, lo + (hi - lo) * .45, z], [w * .985, hi - rr, z], [w * .93, hi - rr * .3, z], [w * .82, hi, z]]; return [...q, ...q.map(mir).reverse()]; };
  g.use(M.paint).loft([half(zb, y0 + .14, .72, hw * .84, .08), half(zb + .05, y0, .9, hw * .95, .1), half(zb + .3, y0, belt - .12, hw, .1), half(zc, y0, belt, hw, .06), half(zc + rake, y0, H - .06, hw, .22), half(zc + rake + .35, y0, H, hw, .22), half(L / 2 - .08, y0, H, hw, .2), half(L / 2, y0 + .05, H - .06, hw * .97, .18)], { mat: (i, j) => i === 3 && j >= 5 && j <= 5 ? M.glass : j === 11 ? FLOOR : j === 0 || j === 10 ? M.plastic : undefined });
  screen(g, W * .82, belt + .04, H - .2, zc + .06, rake * .84, M.glass, .025);
  const dz = zc + rake * .55; for (const x of [-1, 1]) {
    g.use(M.glass).loft([[[x * hw * 1.004, belt + .04, zc + .18], [x * hw * 1.004, belt + .04, zc + rake + .85], [x * hw * 1.0, H > 2.3 ? belt + .72 : H - .28, zc + rake + .85], [x * hw * 1.0, H > 2.3 ? belt + .72 : H - .28, zc + rake * .75]], [[x * hw * .97, belt + .04, zc + .18], [x * hw * .97, belt + .04, zc + rake + .85], [x * hw * .97, belt + .5, zc + rake + .85], [x * hw * .97, belt + .5, zc + rake * .75]]]);
    for (const z of [zc + .1, zc + rake + .92, zc + rake + 2.0]) g.box(x * hw * 1.0, y0 + .2, z, .012, belt - y0 + (z > zc + 1 ? .5 : -.2), .015, M.dark);
    for (const z of [-1, 1]) g.rod([x * (hw - .3), o.r, z * s.wheelbase / 2], [x * (hw + .006), o.r, z * s.wheelbase / 2], o.r * 1.12, M.dark, 20);
    if (o.windows) pane(g, x * hw, belt + .06, belt + .6, zc + rake + 1.05, L / 2 - .4);
  }
  g.box(0, .74, zb + .06, W * .5, .16, .1, M.dark, .02); g.box(0, y0 + .02, zb + .02, W * .9, .24, .16, M.plastic, .04); g.box(0, y0 + .2, L / 2 + .01, W * .9, .14, .12, M.plastic, .03); g.box(0, y0 + .36, zb - .07, .52, .11, .02, M.plate); g.box(0, .8, L / 2 + .01, .52, .11, .02, M.plate); g.box(0, y0 + .4, L / 2, .02, H - y0 - .6, .012, M.dark);
  for (const x of [-.24, .24]) g.box(x * W, belt + .1, L / 2 + .005, W * .36, .5, .02, M.glass);
  g.box(0, belt - .32, zc + .5, W * .86, .3, .4, M.seat, .05); for (const x of [-.45, .45]) { g.box(x, y0 + .3, dz + .75, .5, .3, .5, M.seat, .05); g.box(x, y0 + .55, dz + 1.02, .48, .75, .14, M.seat, .05); }
  mirrors(g, hw, belt + .02, zc + .3, .26); o.stripe?.(g);
  const l = lamps(g, hw * .96, zb + .06, L / 2, .8, 1.0, .3, .17); return { geo: g, ...l, wheels: four(s, o.r, .22, 'steel', -.02), seat: [-.45, y0 + .6, dz + .72], pose: 'sit', exhaust: [-.5, .3, L / 2] };
}
/** Blue light bar + battenburg-like panels. */
const bar = (g: Geo, y: number, z: number, w: number) => { g.box(0, y, z, w, .05, .28, M.dark, .02); g.box(-w * .27, y + .04, z, w * .42, .1, .25, { c: 0x2458e8, rough: .15, ch: CH.blueA }, .03); g.box(w * .27, y + .04, z, w * .42, .1, .25, { c: 0x2458e8, rough: .15, ch: CH.blueB }, .03); };

function truck(s: VehicleSpec): Out {
  const g = new Geo(), [W, H, L] = s.size, hw = W / 2, zb = -L / 2, r = .5;
  shell(g, W * .97, zb, zb + 2.15, { y0: .55, y1: 2.95, round: .16, noseRake: .12 }, M.paint); screen(g, W * .84, 1.75, 2.6, zb + .06, .05); for (const x of [-1, 1]) { pane(g, x * hw * .97, 1.75, 2.5, zb + .35, zb + 1.35); g.box(x * hw * .9, .45, zb + .75, .3, .5, 1.1, M.plastic, .05); g.box(x * hw * .6, .7, .9, .5, .5, 1.4, M.steel, .1); }
  g.box(0, .95, zb + .01, W * .7, .5, .06, M.dark, .02); g.box(0, .32, zb + .12, W * .94, .34, .3, M.plastic, .06); g.box(0, .5, zb - .05, .52, .11, .03, M.plate);
  g.box(0, .72, .6, .8, .24, L - 1.6, M.dark); g.box(0, 1.02, zb + 2.35 + (L - 2.35) / 2, W, H - 1.02, L - 2.4, M.white, .04); g.box(0, 1.4, L / 2 - .02, .04, H - 1.6, .03, M.steel); g.box(0, 1.9, zb + 2.35 + (L - 2.35) / 2, W + .012, .55, L - 3.2, M.paint); g.box(0, .45, L / 2 - .1, W * .9, .14, .12, M.steel);
  for (const x of [-1, 1]) g.box(x * hw * .96, .5, .55, .04, .42, 2.2, M.steel); mirrors(g, hw, 1.9, zb + .1, .6);
  const l = lamps(g, hw * .95, zb - .03, L / 2, .62, .72, .34, .18), z1 = zb + 1.35, z2 = z1 + s.wheelbase; return { geo: g, ...l, wheels: [z1, z2].flatMap(z => [-1, 1].map(x => ({ x: x * (hw - .2), y: r, z, r, w: z === z1 ? .3 : .55, steer: z === z1, style: 'truck' as const }))), seat: [-.62, 1.5, zb + 1.15], pose: 'sit', exhaust: [-.9, .5, 0] };
}
function bus(s: VehicleSpec): Out {
  const g = new Geo(), [W, H, L] = s.size, hw = W / 2, zb = -L / 2, r = .48, grey = tint(M.white, 0xe6e8e8);
  shell(g, W, zb, L / 2, { y0: .3, y1: H - .12, round: .14, noseRake: .1 }, M.paint, grey); g.box(0, H - .16, .8, W * .8, .2, L * .55, grey, .06);
  screen(g, W * .9, .95, 2.5, zb - .015, .085); screen(g, W * .7, 1.5, 2.4, L / 2 + .012, 0); g.box(0, 2.52, zb + .1, W * .86, .27, .12, M.dark, .02); g.box(-.12, 2.57, zb + .03, W * .6, .17, .02, M.sign);
  for (const x of [-1, 1]) {
    g.box(x * hw, 1.12, .1, .025, 1.36, L - 1.0, M.dark); const n = 8, w = (L - 1.3) / n; for (let i = 0; i < n; i++) { const a = zb + .7 + i * w; pane(g, x * (hw + .008), 1.2, 2.4, a + .04, a + w - .04); }
    if (x > 0) for (const z of [zb + 1.05, -.2, 3.6]) { g.box(hw + .012, .42, z, .03, 2.05, 1.25, M.dark); for (const q of [-.3, .3]) pane(g, hw + .024, .55, 2.36, z + q - .26, z + q + .26); g.box(hw + .005, .3, z, .02, .1, 1.3, tint(M.plastic, 0xe0b020)); }
    for (const z of [zb + 2.75, zb + 2.75 + s.wheelbase]) g.rod([x * (hw - .3), r, z], [x * (hw + .012), r, z], r * 1.14, M.dark, 20);
  }
  for (let z = zb + 2.2; z < L / 2 - 1; z += .85) for (const x of [-.85, .85]) { g.box(x, .85, z, .85, .12, .42, tint(M.seat, 0x31506b), .03); g.box(x, .95, z + .22, .85, .6, .08, tint(M.seat, 0x31506b), .03); }
  g.box(0, .34, 0, W * .96, .04, L * .96, tint(M.seat, 0x4a4d50)); g.box(-.6, .5, zb + .45, .9, .75, .3, M.dark, .05); g.box(-.7, .9, zb + 1.25, .5, .6, .12, M.seat, .04); g.box(0, .24, zb + .05, W * .92, .3, .16, M.plastic, .05); mirrors(g, hw, 1.95, zb - .05, .42);
  for (const z of [-3, 0, 3]) g.box(0, H - .26, z, .3, .03, 1.6, { c: 0xfff4dc, rough: .5, ch: CH.cabin });
  const l = lamps(g, hw * .96, zb - .01, L / 2 + .01, .56, .9, .34, .16), z1 = zb + 2.75; return { geo: g, ...l, wheels: [z1, z1 + s.wheelbase].flatMap(z => [-1, 1].map(x => ({ x: x * (hw - .17), y: r, z, r, w: .3, steer: z === z1, style: 'truck' as const }))), seat: [-.7, 1.0, zb + 1.05], pose: 'sit' };
}

function motorcycle(s: VehicleSpec): Out {
  const g = new Geo(), wb = s.wheelbase / 2, r = .31, blk = tint(M.dark, 0x1a1b1d), ring = (z: number, y: number, w: number, h: number): V[] => Array.from({ length: 10 }, (_, i) => { const a = i / 10 * 6.283; return [Math.sin(a) * w, y + Math.cos(a) * h, z] as V; });
  g.use(M.paint).loft([ring(-.42, .84, .06, .05), ring(-.34, .86, .13, .1), ring(-.15, .88, .16, .13), ring(.08, .82, .11, .09), ring(.16, .78, .08, .05)]);
  g.use(tint(M.seat, 0x1b1c1e)).loft([ring(.08, .8, .1, .04), ring(.3, .79, .14, .055), ring(.62, .85, .12, .05), ring(.82, .9, .08, .03)]); g.use(M.paint).loft([ring(.5, .76, .1, .05), ring(.8, .85, .09, .05), ring(1.0, .92, .03, .02)]);
  g.box(0, .36, -.02, .34, .34, .5, tint(M.steel, 0x4a4d50), .08); g.box(0, .62, .02, .26, .16, .4, blk, .05); for (let i = 0; i < 4; i++) g.box(0, .5 + i * .035, -.2, .36, .015, .22, M.steel);
  for (const x of [-1, 1]) { g.rod([x * .09, r, -wb], [x * .1, .98, -wb + .24], .025, M.chrome); g.rod([x * .1, 1.0, -wb + .22], [x * .36, 1.02, -wb + .34], .013, blk); g.rod([x * .26, 1.02, -wb + .31], [x * .38, 1.02, -wb + .35], .019, M.rubber); g.rod([x * .08, r, wb], [x * .11, .5, .1], .028, blk); g.rod([x * .2, .36, .16], [x * .3, .36, .16], .015, M.steel); g.rod([x * .22, 1.03, -wb + .3], [x * .3, 1.2, -wb + .32], .007, blk, 5); g.box(x * .33, 1.17, -wb + .3, .12, .07, .03, blk, .015); g.box(x * .14, .78, -wb + .05, .05, .04, .05, x < 0 ? M.left : M.right); g.box(x * .11, .86, .9, .05, .04, .05, x < 0 ? M.left : M.right); g.rod([x * .1, .6, .1], [x * .06, .84, -wb + .28], .02, blk); }
  g.rod([.12, .3, -.1], [.16, .32, .5], .03, M.chrome); g.rod([.16, .32, .45], [.2, .48, .95], .05, M.steel, 10); g.rod([0, .86, -wb + .06], [0, .87, -wb - .05], .1, M.chrome, 14, .09); g.rod([0, .87, -wb - .05], [0, .87, -wb - .07], .085, M.head, 14); g.box(0, .62, -wb, .13, .02, .42, M.paint, .01); g.box(0, .9, .99, .12, .05, .03, M.tail); g.box(0, .9, 1.005, .06, .03, .02, M.brake); g.box(0, .66, 1.04, .18, .14, .01, M.plate);
  return { geo: g, wheels: [{ x: 0, y: r, z: -wb, r, w: .13, steer: true, style: 'moto' }, { x: 0, y: r, z: wb, r, w: .18, steer: false, style: 'moto' }], head: [[0, .87, -wb - .1]], tail: [[0, .92, 1.03]], seat: [0, .84, .34], pose: 'ride', exhaust: [.2, .48, .97] };
}
/** Rental scooter: wide deck, thick stem with the operator colour, basket-free, kick stand. */
function escooter(s: VehicleSpec): Out {
  const g = new Geo(), wb = s.wheelbase / 2, r = .125, blk = tint(M.dark, 0x1d1f22), z0 = -wb + .06;
  g.box(0, .13, .06, .19, .07, .64, blk, .03); g.box(0, .2, .06, .16, .008, .56, M.rubber); g.box(0, .15, .06, .2, .025, .6, M.paint, .01);
  g.use(M.paint).loft([0, 1].map(k => { const y = k ? 1.08 : .22, z = k ? z0 + .13 : z0 - .02, w = k ? .024 : .034; return [[-w, y, z - w], [w, y, z - w], [w, y, z + w], [-w, y, z + w]] as V[]; }));
  g.box(0, .16, -wb + .14, .08, .12, .2, M.paint, .03); g.rod([0, .2, z0 - .02], [0, .3, z0], .042, blk, 10); for (const x of [-1, 1]) { g.rod([x * .055, r, -wb], [x * .05, .28, -wb + .03], .012, blk, 6); g.rod([x * .04, r, wb], [x * .06, .17, wb - .2], .014, blk, 6); g.rod([0, 1.1, z0 + .14], [x * .25, 1.12, z0 + .17], .013, blk, 6); g.rod([x * .15, 1.115, z0 + .158], [x * .26, 1.12, z0 + .17], .019, M.rubber, 8); g.rod([x * .13, 1.12, z0 + .13], [x * .22, 1.1, z0 + .1], .006, blk, 4); g.box(x * .275, 1.105, z0 + .17, .025, .03, .03, x < 0 ? M.left : M.right); }
  g.box(0, 1.08, z0 + .14, .09, .05, .1, blk, .015); g.box(0, 1.131, z0 + .14, .05, .004, .06, { c: 0x39d98a, rough: .2, ch: CH.unlock }); g.box(0, .98, z0 + .085, .05, .05, .04, M.head, .01); g.box(0, .85, z0 + .07, .012, .1, .012, M.white); g.box(0, .27, wb - .02, .1, .02, .22, blk, .01); g.box(0, .245, wb + .1, .07, .04, .02, M.tail); g.box(0, .2, wb + .1, .05, .02, .02, M.brake); g.rod([.05, .13, .02], [.14, .01, .1], .009, M.steel, 5);
  g.box(0, .62, z0 + .008, .075, .22, .005, M.white);
  const far = new Geo(); far.box(0, .1, .06, .19, .1, .7, blk); far.box(0, .15, z0 + .05, .06, .95, .07, M.paint); far.box(0, 1.08, z0 + .15, .52, .05, .05, blk); for (const z of [-wb, wb]) far.box(0, 0, z, .05, .25, .25, blk);
  return { geo: g, far, wheels: [{ x: 0, y: r, z: -wb, r, w: .05, steer: true, style: 'scooter' }, { x: 0, y: r, z: wb, r, w: .05, steer: false, style: 'scooter' }], head: [[0, 1.0, z0 + .05]], tail: [[0, .26, wb + .12]], seat: [0, .21, .08], pose: 'stand' };
}
function bicycle(s: VehicleSpec): Out {
  const g = new Geo(), wb = s.wheelbase / 2, r = .345, f = M.paint, blk = M.rubber, bb: V = [0, .29, .08], st: V = [0, .82, .24], hd: V = [0, .84, -wb + .2], t = .017;
  g.rod(bb, st, t, f); g.rod(st, hd, t, f); g.rod(bb, [0, .74, -wb + .17], .021, f); g.rod([0, .7, -wb + .15], [0, 1.0, -wb + .25], .018, f); g.rod(st, [0, .95, .28], .013, M.steel); g.box(0, .95, .3, .15, .06, .26, blk, .03);
  for (const x of [-1, 1]) { g.rod([x * .05, r, wb], [0, .8, .24], .009, f, 6); g.rod([x * .05, r, wb], [x * .03, .29, .08], .009, f, 6); g.rod([x * .05, r, -wb], [x * .045, .7, -wb + .14], .011, f, 6); g.rod([0, 1.0, -wb + .25], [x * .27, 1.04, -wb + .3], .012, M.steel, 6); g.rod([x * .17, 1.03, -wb + .28], [x * .28, 1.04, -wb + .34], .017, blk, 6); g.box(x * .12, x > 0 ? .1 : .44, .08 + x * .02, .09, .02, .07, blk); g.rod([x * .06, .29, .08], [x * .07, x > 0 ? .12 : .45, .08 + x * .02], .009, M.steel, 5); }
  g.rod([.045, .29, .08], [.052, .29, .08], .095, M.steel, 18); g.rod([.05, .385, .08], [.05, .39, wb - .02], .004, blk, 4); g.rod([.05, .195, .08], [.05, .3, wb], .004, blk, 4); g.box(0, .9, -wb + .16, .05, .05, .05, M.head, .01); g.box(0, .74, wb + .04, .05, .05, .03, M.tail);
  return { geo: g, wheels: [{ x: 0, y: r, z: -wb, r, w: .04, steer: true, style: 'thin' }, { x: 0, y: r, z: wb, r, w: .04, steer: false, style: 'thin' }], head: [[0, .92, -wb + .1]], tail: [[0, .76, wb + .08]], seat: [0, 1.0, .3], pose: 'ride' };
}

/** Hull stations: [z fraction from the bow, half beam, deck y, keel y]. */
function hull(g: Geo, L: number, B: number, st: [number, number, number, number][], side: Mat, o: { deck?: Mat; boot?: Mat; flare?: number; bootY?: number; rake?: number } = {}) {
  const fl = o.flare ?? .82, by = o.bootY ?? .1, rake = o.rake ?? 0;
  const ring = ([f, b, d, k]: [number, number, number, number]): V[] => { const z = (f - .5) * L, w = b * B / 2, bow = Math.max(0, 1 - f * 7) * rake, zy = (y: number) => z - bow * (y - by) / Math.max(.3, d); const h: V[] = [[0, k, z + Math.max(0, .12 - f) * L * .55], [w * .62, k + (by - k) * .3, zy(k * .3)], [w * fl, by, zy(by)], [w * (fl + 1) / 2, (by + d) / 2, zy((by + d) / 2)], [w, d, zy(d)], [w * .93, d + .001, zy(d)]]; return [...h, ...h.slice(1).map(mir).reverse()]; };
  g.use(side).loft(st.map(ring), { mat: (_i, j) => j < 2 || j > 8 ? o.boot ?? tint(M.white, 0x7a2320) : j === 5 ? o.deck ?? tint(M.wood, 0xa98a63) : j === 4 || j === 6 ? M.white : undefined });
}
const boatHull: [number, number, number, number][] = [[0, .03, 1, 0], [.06, .32, .97, -.2], [.18, .66, .92, -.35], [.36, .92, .86, -.4], [.6, 1, .82, -.4], [.85, .98, .8, -.36], [1, .92, .8, -.3]];
const scaleH = (h: [number, number, number, number][], d: number, k: number) => h.map(([a, b, c, e]) => [a, b, c * d, e * k] as [number, number, number, number]);
const outboard = (g: Geo, x: number, y: number, z: number, k = 1) => { g.box(x, y, z + .22 * k, .34 * k, .46 * k, .5 * k, tint(M.dark, 0x24272a), .08); g.box(x, y - .75 * k, z + .22 * k, .12 * k, .78 * k, .22 * k, tint(M.dark, 0x33373b), .02); g.box(x, y + .18 * k, z + .22 * k, .345 * k, .06, .505 * k, M.steel); };
function motorboat(s: VehicleSpec): Out {
  const g = new Geo(), [W, , L] = s.size, z = L / 2; hull(g, L, W, scaleH(boatHull, .95, .9), M.paint, { boot: tint(M.white, 0x232b38), deck: tint(M.white, 0xdedbd2), rake: .5 });
  g.box(0, .78, .9, W * .72, .05, 3.2, tint(M.wood, 0x7a5a3b)); screen(g, W * .74, .8, 1.45, -.75, .38); for (const x of [-1, 1]) { g.use(M.glass).loft([[[x * W * .4, .82, -.72], [x * W * .42, .82, .5], [x * W * .4, 1.18, .42], [x * W * .36, 1.42, -.38]], [[x * W * .385, .82, -.72], [x * W * .405, .82, .5], [x * W * .385, 1.18, .42], [x * W * .345, 1.42, -.38]]]); g.box(x * .5, .8, .35, .5, .42, .5, tint(M.seat, 0xc9c2b4), .07); g.box(x * .5, 1.15, .6, .5, .5, .12, tint(M.seat, 0xc9c2b4), .05); g.rod([x * W * .3, .8, -z + 1.0], [x * W * .18, 1.15, -z + .55], .016, M.chrome, 5); g.rod([x * W * .18, 1.15, -z + .55], [0, 1.18, -z + .2], .016, M.chrome, 5); }
  g.box(-.5, .8, -.55, .7, .42, .3, M.dark, .05); g.rod([-.5, 1.15, -.36], [-.5, 1.17, -.32], .17, M.dark, 14); g.box(0, .8, 1.9, W * .74, .42, .55, tint(M.seat, 0xc9c2b4), .07); g.rod([-W * .32, .85, 1.2], [-W * .3, 1.95, 1.3], .02, M.chrome); g.rod([W * .32, .85, 1.2], [W * .3, 1.95, 1.3], .02, M.chrome); g.rod([-W * .3, 1.95, 1.3], [W * .3, 1.95, 1.3], .02, M.chrome); g.box(0, 1.95, 1.3, .08, .1, .08, M.head); outboard(g, 0, .8, z);
  return { geo: g, wheels: [], head: [[0, 2.0, 1.25]], tail: [[-W * .4, .9, -z + .6]], seat: [-.5, 1.22, .3], pose: 'sit', exhaust: [0, .1, z + .4] };
}
function rib(s: VehicleSpec): Out {
  const g = new Geo(), [W, , L] = s.size, z = L / 2, tube = M.paint, r = .27, y = .62; hull(g, L * .95, W * .74, scaleH(boatHull, .5, 1), tint(M.white, 0xd5d9da), { boot: tint(M.white, 0xc7cbcd), deck: tint(M.plastic, 0x4a4f54), rake: .4 });
  const path: V[] = [[W / 2 - r, y, z - .1], [W / 2 - r, y, -z * .35], [W / 2 - r - .12, y + .05, -z * .62], [W * .22, y + .14, -z * .86], [0, y + .2, -z + r]], full = [...path, ...path.slice(0, -1).map(mir).reverse()];
  g.use(tube).loft(full.map((c, i) => { const a = full[Math.max(0, i - 1)], b = full[Math.min(full.length - 1, i + 1)], dx = b[0] - a[0], dz = b[2] - a[2], l = Math.hypot(dx, dz), e = i === 0 || i === full.length - 1 ? r * .7 : r; return Array.from({ length: 12 }, (_, k) => { const t = k / 12 * 6.283; return [c[0] + -dz / l * Math.cos(t) * e, c[1] + Math.sin(t) * e, c[2] + dx / l * Math.cos(t) * e] as V; }); }));
  g.box(0, .5, .1, .9, .85, .7, tint(M.white, 0xe4e7e8), .1); screen(g, .84, 1.34, 1.85, -.2, .2); g.rod([-.18, 1.3, .5], [-.18, 1.32, .55], .18, M.dark, 14); for (const q of [1.1, 2.0]) { g.box(0, .5, q, .5, .5, .75, M.seat, .08); g.box(0, 1.0, q + .36, .48, .42, .08, M.seat, .04); }
  for (const x of [-1, 1]) { g.rod([x * .75, .7, z - .9], [x * .7, 2.0, z - .7], .03, M.steel); g.box(x * (W / 2 + .001), y - .03, .4, .02, .06, L * .55, tint(M.rubber, 0x101112)); } g.rod([-.7, 2.0, z - .7], [.7, 2.0, z - .7], .03, M.steel); g.box(0, 2.0, z - .7, .3, .1, .2, M.head, .03); for (const x of [-.32, .32]) outboard(g, x, .85, z - .1);
  return { geo: g, wheels: [], head: [[0, 2.05, z - .85]], tail: [[-.7, 2.05, z - .7]], seat: [0, 1.05, 1.05], pose: 'sit', exhaust: [0, .1, z + .4] };
}
function sailboat(s: VehicleSpec): Out {
  const g = new Geo(), [W, H, L] = s.size, z = L / 2; hull(g, L, W, scaleH(boatHull, 1.05, 1.4).map(([a, b, c, d]) => [a, b * (a > .8 ? .82 : 1), c, d]), M.paint, { boot: tint(M.white, 0x1c2b45), rake: 1.1, deck: tint(M.wood, 0xb08d60) });
  g.box(0, .88, -.6, W * .55, .42, 4.2, M.white, .14, .86); for (const x of [-1, 1]) { pane(g, x * W * .268, 1.0, 1.16, -2.2, 1.0); for (let i = 0; i < 6; i++) { const q = -z * .62 + i * 1.5, w = W * .47 * (i === 0 ? .72 : 1); g.rod([x * w, .85, q], [x * w, 1.5, q], .012, M.chrome, 4); } g.rod([x * W * .34, 1.48, -z * .62], [x * W * .47, 1.48, z * .8], .006, M.steel, 3); g.rod([x * W * .46, .9, -.8], [0, H * .8, -.8], .008, M.steel, 3); }
  g.rod([0, .9, -.8], [0, H, -.8], .075, M.steel, 8, .05); g.rod([0, 1.9, -.75], [0, 1.95, 3.2], .06, M.steel); g.rod([0, 2.05, -.6], [0, 2.08, 3.1], .15, tint(M.seat, 0x20406b), 8, .1); g.rod([0, 1.1, -z + .2], [0, H * .96, -.85], .045, tint(M.white, 0xe6e6e0), 6); g.rod([0, .95, z - .1], [0, H, -.8], .007, M.steel, 3); g.rod([0, .8, 2.6], [0, 1.6, 2.6], .04, M.steel); g.rod([0, 1.5, 2.52], [0, 1.5, 2.56], .42, M.chrome, 16); g.box(0, H, -.8, .1, .1, .1, M.head); g.box(0, .7, 3.2, W * .5, .3, 1.6, tint(M.wood, 0x8a6844), .05);
  return { geo: g, wheels: [], head: [[0, H + .05, -.8]], tail: [[-W * .3, 1.1, -z + .9]], seat: [0, 1.35, 3.1], pose: 'stand' };
}
function fishingboat(s: VehicleSpec): Out {
  const g = new Geo(), [W, H, L] = s.size, z = L / 2; hull(g, L, W, scaleH([[0, .04, 1.45, 0], [.06, .42, 1.38, -.4], [.18, .78, 1.22, -.8], [.36, .97, 1.05, -1], [.65, 1, .98, -1], [.9, .9, 1.05, -.8], [1, .74, 1.12, -.5]], 1.2, 1.1), M.paint, { rake: 1, deck: tint(M.wood, 0x7d7a70), bootY: .2 });
  g.box(0, 1.2, -1.6, W * .62, 2.2, 3, M.white, .14); g.box(0, 3.4, -1.6, W * .68, .12, 3.3, tint(M.white, 0xc9cdce), .05); screen(g, W * .52, 2.35, 3.1, -3.13, .05); for (const x of [-1, 1]) { for (const q of [-2.5, -1.5]) pane(g, x * W * .314, 2.35, 3.05, q - .38, q + .38); g.rod([x * W * .46, 1.4, z * .15], [x * W * .42, 1.95, z * .9], .02, M.steel, 5); g.box(x * W * .5, 1.0, 1, .1, .4, .4, tint(M.rubber, 0xd9541e), .1); }
  g.rod([0, 3.5, -.9], [0, H, -.7], .07, tint(M.white, 0xd9b23a)); g.rod([0, H * .75, -.75], [0, 3.1, 3.4], .05, tint(M.white, 0xd9b23a)); g.rod([-.5, H * .82, -.75], [.5, H * .82, -.75], .02, M.steel); g.rod([-.6, 1.65, 2.2], [.6, 1.65, 2.2], .42, tint(M.rubber, 0x2f7a5a), 14); for (const q of [3.6, 4.4]) for (const x of [-.7, .1, .8]) g.box(x, 1.2, q, .6, .45, .6, tint(M.plastic, x > .5 ? 0x2458a6 : 0xd97a22), .04); g.box(0, H - .1, -.7, .16, .14, .16, M.head); g.box(0, H * .84, -.78, .3, .1, .1, M.head);
  return { geo: g, wheels: [], head: [[0, H, -.7]], tail: [[-W * .3, 3.2, -2.4]], seat: [0, 1.9, -1.9], pose: 'stand' };
}
/** Bergen's little orange-topped harbour ferry. */
function beffen(s: VehicleSpec): Out {
  const g = new Geo(), [W, H, L] = s.size, z = L / 2, or = M.paint, wood = tint(M.wood, 0x8d5a30); hull(g, L, W, scaleH([[0, .08, 1.5, 0], [.06, .5, 1.35, -.4], [.18, .84, 1.15, -.8], [.4, 1, 1.02, -.9], [.7, 1, 1.02, -.9], [.92, .84, 1.12, -.7], [1, .6, 1.2, -.4]], 1, 1), M.white, { rake: .7, bootY: .2, boot: tint(M.white, 0x1d3b2e), deck: wood });
  g.box(0, .95, 0, W * 1.0, .12, L * .8, or, .05); g.box(0, 1.05, .9, W * .74, 1.85, 6.4, M.white, .1); g.box(0, 2.88, .9, W * .86, .12, 7.0, or, .05); g.box(0, 1.05, -3.2, W * .52, 2.65, 1.7, wood, .1); g.box(0, 3.68, -3.2, W * .6, .12, 2.0, or, .05); screen(g, W * .44, 2.75, 3.5, -4.06, .04); g.rod([0, 2.95, -1.6], [0, 4.3, -1.5], .32, or, 14, .28); g.rod([0, 4.1, -1.51], [0, 4.4, -1.5], .3, M.dark, 14);
  for (const x of [-1, 1]) { for (let i = 0; i < 6; i++) pane(g, x * W * .374, 1.75, 2.55, -1.95 + i * 1.03, -1.95 + i * 1.03 + .8); pane(g, x * W * .264, 2.75, 3.45, -3.8, -2.6); for (let i = 0; i < 5; i++) g.box(x * W * .49, .55, -3 + i * 1.7, .18, .5, .5, M.rubber, .08); for (const q of [-4.9, 5.2]) g.rod([x * W * .3, 1.1, q], [x * W * .3, 1.95, q], .02, M.white, 4); }
  g.rod([0, 3.8, -2.9], [0, H, -2.8], .035, M.white); g.box(0, H - .1, -2.8, .12, .12, .12, M.head); g.box(0, 1.0, 1, W * .6, .5, 5.5, tint(M.wood, 0x9d7347)); g.box(0, 2.7, .9, .3, .03, 4, { c: 0xffe7bd, rough: .5, ch: CH.cabin });
  return { geo: g, wheels: [], head: [[0, H, -2.8]], tail: [[-W * .3, 3.6, -3.6]], seat: [0, 1.9, -3], pose: 'hidden' };
}
/** Rows of windows on both sides (and optionally the ends) of a ship deck. */
function windows(g: Geo, hw: number, y: number, h: number, z0: number, z1: number, pitch: number, w: number, m = tint(M.glass, 0x18222b, { glass: false, ch: CH.cabin })) { const n = Math.max(1, Math.floor((z1 - z0) / pitch)); for (const x of [-1, 1]) for (let i = 0; i < n; i++) { const z = z0 + (i + .5) * pitch; const a: V = [x * hw, y, z - w / 2], b: V = [x * hw, y, z + w / 2], c: V = [x * hw, y + h, z + w / 2], d: V = [x * hw, y + h, z - w / 2]; x > 0 ? g.quad(a, d, c, b, m) : g.quad(a, b, c, d, m); } }
const strip = (g: Geo, w: number, y: number, h: number, z: number, m = tint(M.glass, 0x10181f, { glass: false })) => g.box(0, y, z, w, h, .08, m);
function expressboat(s: VehicleSpec): Out {
  const g = new Geo(), [W, H, L] = s.size, z = L / 2, red = tint(M.white, 0xc3262b); for (const x of [-1, 1]) g.at(new THREE.Matrix4().makeTranslation(x * W * .37, 0, 0), () => hull(g, L, W * .25, scaleH([[0, .05, 2.5, .1], [.08, .6, 2.4, -.8], [.25, 1, 2.3, -1.3], [.6, 1, 2.2, -1.3], [1, .95, 2.1, -1]], 1, 1), M.paint, { boot: tint(M.white, 0x20303f), rake: 2, deck: tint(M.white, 0xb9bec2) }));
  g.box(0, 1.9, 1, W * .96, .9, L * .84, M.paint, .2); g.box(0, 2.7, .6, W * .92, 2.4, L * .74, M.paint, .5, .97); g.box(0, 5.0, 2.5, W * .8, 2.0, L * .5, M.paint, .5, .95); g.box(0, 7.0, -4.5, W * .58, 1.9, 6.5, M.paint, .45, .9); g.box(0, 2.35, 1, W * .965, .22, L * .842, red);
  windows(g, W * .462, 3.5, 1.0, -L * .33, L * .36, 1.5, 1.32); windows(g, W * .402, 5.6, .95, -L * .15, L * .3, 1.5, 1.32); strip(g, W * .82, 3.6, .9, .6 - L * .37); strip(g, W * .66, 5.7, .9, 2.5 - L * .25); strip(g, W * .5, 7.75, .85, -7.7); windows(g, W * .285, 7.75, .85, -7.2, -1.6, 1.4, 1.2);
  g.rod([0, 8.8, -3.5], [0, H, -2.6], .16, M.white, 8, .06); g.box(0, 9.6, -3.2, 2.6, .14, .3, M.white); g.box(0, 10.4, -2.8, .3, .2, .3, M.head); for (const x of [-1, 1]) g.box(x * 2.6, 6.9, 9, 1.4, 1.4, 2.4, red, .3, .85);
  return { geo: g, wheels: [], head: [[0, 10.6, -2.9], [0, 6, -z * .5]], tail: [[-W * .45, 7.6, -5]], seat: [0, 8, -6], pose: 'hidden' };
}
function carferry(s: VehicleSpec): Out {
  const g = new Geo(), [W, H, L] = s.size, z = L / 2, grn = tint(M.white, 0x1f6f63), dk = tint(M.plastic, 0x5a5f61);
  hull(g, L, W, [[0, .55, 4.6, .2], [.05, .78, 4.4, -1.5], [.14, 1, 4.2, -3], [.5, 1, 4.2, -3.4], [.86, 1, 4.2, -3], [.95, .78, 4.4, -1.5], [1, .55, 4.6, .2]], tint(M.white, 0x1d2f45), { flare: .95, boot: tint(M.white, 0x6d2120), deck: dk });
  for (const x of [-1, 1]) { g.box(x * W * .44, 4.2, 0, W * .1, 5.0, L * .78, M.paint, .2); windows(g, W * .491, 6.4, 1.1, -L * .37, L * .37, 3.1, 1.7); } g.box(0, 9.2, 0, W * .98, .5, L * .8, M.paint, .2); g.box(0, 9.7, 0, W * .8, 2.8, L * .55, M.paint, .4); g.box(0, 12.5, 0, W * .84, .2, L * .57, grn, .1); g.box(0, 12.7, 0, W * .62, 2.6, 11, M.paint, .4); g.box(0, 15.3, 0, W * .66, .2, 12, grn, .05); windows(g, W * .402, 10.4, 1.2, -L * .26, L * .26, 2.6, 2.0);
  for (const e of [-1, 1]) { strip(g, W * .56, 13.7, 1.0, e * 5.5); strip(g, W * .66, 10.4, 1.2, e * L * .275); g.box(0, 3.6, e * (z - 2.5), W * .62, .4, 6, dk, .1); g.box(0, 4.4, e * L * .395, W * .78, 4.7, .3, M.dark); g.box(e * 3.2, 12.6, e * 9.5, 2, 3.4, 2.6, grn, .3, .85); } windows(g, W * .312, 13.7, 1.0, -5, 5, 1.7, 1.4);
  g.box(0, 8.9, 0, W * .8, .1, L * .7, { c: 0xfff1d6, rough: .5, ch: CH.cabin }); g.rod([0, 15.4, 0], [0, H, 0], .2, M.white, 8, .08); g.box(0, 17.2, 0, 3, .15, .3, M.white); g.box(0, H - .2, 0, .4, .3, .4, M.head); for (let i = -4; i < 5; i++) g.box(W * .43 * (i % 2 ? 1 : -1), 9.7, i * 5.5 + (i > 0 ? 14 : -14), .9, .9, 3, tint(M.plastic, 0xe8641f), .3);
  return { geo: g, wheels: [], head: [[0, H, 0], [0, 15, -6]], tail: [[-W * .3, 14, 0]], seat: [0, 13, -4], pose: 'hidden' };
}
function cruise(s: VehicleSpec): Out {
  const g = new Geo(), [W, H, L] = s.size, z = L / 2, wh = M.white, red = tint(M.white, 0xb8232a), blk = M.paint;
  hull(g, L, W, [[0, .04, 11.5, 0], [.05, .4, 11, -3], [.13, .78, 10.4, -4.5], [.25, 1, 9.8, -5], [.6, 1, 9.6, -5], [.9, 1, 9.6, -4.5], [1, .9, 9.6, -1]], blk, { flare: .9, rake: 5, boot: tint(M.white, 0x7a2320), bootY: .6, deck: tint(M.wood, 0x86735a) }); g.box(0, 8.9, 5, W * 1.004, .5, L * .84, red); windows(g, W * .503, 5.6, .9, -L * .26, L * .44, 2.4, 1.0); windows(g, W * .503, 7.6, .8, -L * .28, L * .45, 2.4, 1.0);
  for (let d = 0; d < 5; d++) { const y = 9.8 + d * 2.75, l = L * (.72 - d * .055), c = 5 + d * 1.2, w = W * (.96 - d * .035); g.box(0, y, c, w, 2.5, l, wh, .6, .995); g.box(0, y + 2.45, c + .4, w + .7, .2, l + 1.6, wh, .1); windows(g, w / 2 + .02, y + .8, 1.15, c - l / 2 + 2, c + l / 2 - 2, d === 1 ? 5 : 2.6, d === 1 ? 4 : 1.5); strip(g, w * .86, y + .8, 1.1, c - l / 2 - .01); if (d === 1) for (const x of [-1, 1]) for (let i = 0; i < 6; i++) g.box(x * (W / 2 + .3), y + .2, c - 24 + i * 9.6, 2.2, 1.7, 6.2, tint(M.plastic, 0xe8641f), .7); }
  g.box(0, 23.5, -19, W * 1.05, 2.6, 7, wh, .4); strip(g, W * .98, 24.4, 1.2, -22.52); windows(g, W * .527, 24.4, 1.2, -22, -16, 1.8, 1.5); g.box(0, 23.5, 22, 7.5, 6.5, 9, red, 1.4, .85); g.box(0, 29.8, 22, 6.6, 1.0, 8, blk, .8); g.box(0, 26.2, 22, 7.6, 1.2, 9.05, wh, 1.2); g.rod([0, 26, -17], [0, H + 4, -16], .4, wh, 8, .15); g.box(0, H, -16.4, 5, .25, .5, wh); g.box(0, H + 3.8, -16, .5, .4, .5, M.head); g.rod([-3, 11.5, -z * .72], [-5, 18, -z * .6], .3, wh); g.rod([3, 11.5, -z * .72], [5, 18, -z * .6], .3, wh);
  return { geo: g, wheels: [], head: [[0, H + 4, -16], [0, 26, -23]], tail: [[-W * .5, 25, -20]], seat: [0, 24, -20], pose: 'hidden' };
}
/** Three-masted white barque with furled sails. */
function tallship(s: VehicleSpec): Out {
  const g = new Geo(), [W, H, L0] = s.size, L = L0 * .75, z = L / 2, y = 5.2, wood = tint(M.wood, 0xb08a56), spar = tint(M.white, 0xd8b46a), rig = tint(M.dark, 0x2b2622), sail = tint(M.white, 0xe9e4d3);
  hull(g, L, W, [[0, .05, 6.6, -.5], [.06, .4, 6.2, -2.5], [.17, .78, 5.6, -4], [.35, 1, 5.2, -4.6], [.65, 1, 5.1, -4.6], [.85, .84, 5.5, -3.6], [.95, .6, 5.9, -1.6], [1, .42, 6.2, .8]], M.paint, { flare: .93, rake: 4, boot: tint(M.white, 0x2f5a45), deck: wood }); g.box(0, 3.6, 0, W * .985, .18, L * .5, tint(M.white, 0xc9a13f));
  windows(g, W * .487, 2.6, .5, -L * .22, L * .25, 2.6, .5); g.box(0, y, -6, W * .42, 2.2, 10, M.white, .2); g.box(0, y, 13, W * .5, 2.3, 9, tint(M.wood, 0x9a6d3f), .2); g.box(0, y + 2.3, 13, W * .56, .15, 10, wood); g.rod([0, 6.5, -z + 2], [0, 12, -z - 13], .42, M.white, 10, .16); for (const x of [-1, 1]) for (const q of [-3, 6]) g.box(x * W * .4, y + 1.4, q, 1.6, .9, 5.5, M.white, .4);
  const mast = (zm: number, h: number, sq: boolean) => {
    g.rod([0, y, zm], [0, h * .62, zm + h * .02], .42, spar, 10, .32); g.rod([0, h * .55, zm + h * .02], [0, h, zm + h * .045], .26, spar, 8, .08); const yd = sq ? [.3, .43, .54, .65, .76, .87] : [];
    yd.forEach((f, i) => { const w = 12.5 - i * 1.5, q = zm + h * f * .04 - .45, yy = h * f; g.rod([-w, yy, q], [0, yy + .05, q], .13, spar, 6, .22); g.rod([0, yy + .05, q], [w, yy, q], .22, spar, 6, .13); g.rod([-w * .92, yy + .26, q], [w * .92, yy + .26, q], .24, sail, 6); });
    for (const x of [-1, 1]) { for (let i = 0; i < 6; i++) g.rod([x * W * .49, y + .6, zm + i * .7 - .6], [x * .3, h * .6, zm + h * .02], .035, rig, 3); for (let i = 0; i < 3; i++) g.rod([x * W * .49, y + .6, zm + 3.4 + i * .7], [0, h * (.8 + i * .08), zm + h * .04], .025, rig, 3); for (let i = 1; i < 11; i++) { const f = i / 12, yy = y + .6 + (h * .6 - y) * f, xx = W * .49 * (1 - f) + .3 * f; g.rod([x * xx, yy, zm - .6 * (1 - f)], [x * xx, yy, zm + 2.9 * (1 - f)], .02, rig, 3); } }
    if (!sq) { g.rod([0, y + 3, zm + .3], [0, y + 3.6, zm + 13], .2, spar, 8, .12); g.rod([0, h * .62, zm + 1], [0, h * .74, zm + 9], .14, spar, 6, .08); g.rod([0, y + 3.5, zm + .8], [0, y + 4, zm + 12], .34, sail, 7); }
  };
  mast(-z + 13, H * .93, true); mast(1, H, true); mast(z - 14, H * .88, false); for (const [zz, h] of [[-z - 13, .9], [-z - 8, .72], [-z - 4, .55]] as [number, number][]) { g.rod([0, 6.5 + (-z + 2 - zz) * .37, zz], [0, H * h * .93, -z + 14], .03, rig, 3); } g.rod([0, H * .9, -z + 15], [0, H * .62, 1.4], .025, rig, 3); g.rod([0, H * .97, 2.6], [0, H * .55, z - 13], .025, rig, 3); g.rod([0, H * .85, z - 12], [0, 7, z - 1], .025, rig, 3); g.rod([0, 6, z - 1], [0, 10.5, z + 1.5], .06, M.white, 5); g.box(0, 8.8, z + 1.2, .05, 1.4, 2.2, tint(M.white, 0xba0c2f));
  g.box(0, H - .4, 2.8, .3, .3, .3, M.head); return { geo: g, wheels: [], head: [[0, H, 2.8]], tail: [[-W * .3, 7, -z + 6]], seat: [0, 8, 14], pose: 'hidden' };
}

/** Modern low-floor light rail module: white with dark glazing band and orange accents like the Bergen trams. */
function tram(s: VehicleSpec, end: -1 | 0 | 1): Out {
  const g = new Geo(), [W, H, L] = s.size, hw = W / 2, z = L / 2, dk = tint(M.dark, 0x16191c), or = tint(M.paint, 0xe2671f, { paint: 0 }), top = H - .35, body = M.paint;
  if (end) g.at(new THREE.Matrix4().makeScale(1, 1, end === -1 ? 1 : -1), () => {
    const ring = (zz: number, w: number, y0: number, y1: number, dy = 0): V[] => { const h: V[] = [[w * .92, y0, zz], [w, y0 + .15, zz], [w, 1.1, zz + dy * .2], [w * .995, 2.6, zz + dy * .85], [w * .93, y1 - .1, zz + dy], [w * .8, y1, zz + dy]]; return [...h, ...h.map(mir).reverse()]; };
    g.use(body).loft([ring(-z, hw * .62, .42, 1.6, .9), ring(-z + .12, hw * .8, .32, top - .5, .95), ring(-z + .55, hw * .95, .28, top - .12, .7), ring(-z + 1.3, hw, .28, top, .25), ring(z, hw, .28, top)], { mat: (i, j) => j === 11 ? FLOOR : i < 2 && (j === 5 || j === 4 || j === 6) ? dk : undefined });
    g.use(M.glass).loft([[[-hw * .66, 1.12, -z - .02], [hw * .66, 1.12, -z - .02], [hw * .6, 1.12, -z + .2], [-hw * .6, 1.12, -z + .2]], [[-hw * .74, 2.2, -z + .34], [hw * .74, 2.2, -z + .34], [hw * .7, 2.2, -z + .5], [-hw * .7, 2.2, -z + .5]], [[-hw * .76, 2.85, -z + .72], [hw * .76, 2.85, -z + .72], [hw * .7, 2.85, -z + .9], [-hw * .7, 2.85, -z + .9]]]);
    g.box(0, 2.88, -z + .78, hw * 1.1, .2, .14, dk); g.box(0, 2.91, -z + .7, hw * .9, .14, .02, M.sign); for (const x of [-1, 1]) { const m = end === -1 ? M.head : M.tail; g.box(x * hw * .6, .74, -z + .06, .3, .1, .16, m, .03); g.box(x * hw * .66, .6, -z + .1, .22, .07, .16, end === -1 ? (x < 0 ? M.left : M.right) : M.brake, .02); g.use(M.glass).loft([[[x * hw * .97, 1.2, -z + .62], [x * hw * 1.004, 1.2, -z + 1.7], [x * hw * 1.0, 2.6, -z + 1.7], [x * hw * .97, 2.6, -z + 1.15]], [[x * hw * .94, 1.2, -z + .62], [x * hw * .97, 1.2, -z + 1.7], [x * hw * .97, 2.6, -z + 1.7], [x * hw * .94, 2.6, -z + 1.15]]]); } g.box(0, .45, -z + .02, hw * 1.1, .22, .2, or, .05); g.box(-.0, .6, -z + 1.15, 1.6, .7, .3, dk, .05); g.box(0, .75, -z + 1.85, .5, .9, .14, M.seat, .05);
  }); else { const ring = (zz: number, i = 0): V[] => { const w = hw - i, h: V[] = [[w * .92, .28, zz], [w, .43, zz], [w, 2.6, zz], [w * .93, top - .1, zz], [w * .8, top, zz]]; return [...h, ...h.map(mir).reverse()]; }; g.use(body).loft([ring(-z), ring(z)], { mat: (_i, j) => j === 9 ? FLOOR : undefined }); }
  const a = end === -1 ? -z + 1.95 : -z + .35, b = end === 1 ? z - 1.95 : z - .35, doors = end === 0 ? [-1.55, 1.55] : [end * -.25 + (end === -1 ? 1.4 : -1.4) * .9];
  for (const x of [-1, 1]) { g.box(x * hw, 1.1, (a + b) / 2, .02, 1.6, b - a, dk); g.box(x * hw, .5, (a + b) / 2, .014, .09, b - a, or); let p = a + .06; const seg = 1.32; while (p + .5 < b) { const e = Math.min(b - .06, p + seg); if (!doors.some(d => Math.abs((p + e) / 2 - d) < .95)) pane(g, x * (hw + .006), 1.18, 2.6, p + .03, e - .03); p = e; } for (const d of doors) { g.box(x * (hw + .008), .4, d, .03, 2.25, 1.42, dk); for (const q of [-.34, .34]) pane(g, x * (hw + .02), .62, 2.56, d + q - .28, d + q + .28); g.box(x * (hw + .015), 2.68, d, .03, .05, 1.3, tint(M.sign, 0xffffff, { ch: CH.cabin })); } }
  g.box(0, top - .03, 0, hw * 1.45, .3, L * .82, tint(M.white, 0xb9bec1), .08); g.box(0, .36, 0, W * .92, .04, L * .92, tint(M.seat, 0x54585c)); g.box(0, top - .08, 0, .5, .03, L * .85, { c: 0xfff6e6, rough: .5, ch: CH.cabin });
  for (let q = a + .5; q < b - .4; q += .9) if (!doors.some(d => Math.abs(d - q) < .9)) for (const x of [-.82, .82]) { g.box(x, .78, q, .85, .1, .42, tint(M.seat, 0xb7502a), .03); g.box(x, .86, q + .2, .85, .62, .07, tint(M.seat, 0xb7502a), .03); } for (const d of doors) for (const x of [-.7, .7]) g.rod([x, .4, d], [x, 2.95, d], .018, tint(M.steel, 0xe3b23a), 6);
  if (end !== 1) for (const x of [-1, 1]) g.box(x * .05, .4, z + .16, W * .86, top - .5, .34, tint(M.rubber, 0x1e2022), .05);
  if (end === 0) { for (const e of [-1, 1]) { g.rod([e * .5, top + .28, -.7], [e * .35, top + .72, .25], .025, M.steel, 5); g.rod([e * .35, top + .72, .25], [e * .4, top + 1.12, -.6], .02, M.steel, 5); } g.rod([-.75, top + 1.13, -.6], [.75, top + 1.13, -.6], .03, dk, 6); g.box(0, top + .2, 0, 1.2, .1, 1.7, dk); }
  const wheels: Wheel[] = [-1, 1].flatMap(q => [-1, 1].map(x => ({ x: x * .75, y: .3, z: q * .92 + (end ? -end * .3 : 0), r: .3, w: .12, steer: false, style: 'rail' as const }))); for (const x of [-1, 1]) g.box(x * (hw - .12), .14, end ? -end * .3 : 0, .1, .32, 2.7, tint(M.plastic, 0x6a6f73), .04);
  return { geo: g, wheels, head: end === -1 ? [[-hw * .6, .8, -z - .02], [hw * .6, .8, -z - .02]] : [], tail: end === 1 ? [[-hw * .6, .8, z + .02], [hw * .6, .8, z + .02]] : [], seat: [0, .9, -z + 1.6], pose: 'hidden' };
}
function railcar(s: VehicleSpec, kind: 'loco' | 'coach' | 'emu'): Out {
  const g = new Geo(), [W, H, L] = s.size, hw = W / 2, z = L / 2, y0 = .95, top = H - .25, dk = tint(M.dark, 0x1b1d20), grey = tint(M.white, 0xc9cdd0), roof = tint(M.white, 0x6f7477);
  if (kind === 'emu') shell(g, W, -z, z, { y0, y1: top, round: .4, noseRake: .75 }, M.paint, roof); else shell(g, W, -z, z, { y0, y1: top, round: .35, noseRake: kind === 'loco' ? .55 : 0, tailRake: kind === 'loco' ? .55 : 0 }, M.paint, roof);
  for (const x of [-1, 1]) {
    if (kind === 'loco') { g.box(x * hw, 1.5, 0, .02, 1.0, L * .62, grey); for (let i = 0; i < 7; i++) g.box(x * (hw + .01), 2.75, -4.2 + i * 1.4, .03, .55, 1.1, dk); for (const e of [-1, 1]) { pane(g, x * (hw + .006), 2.35, 3.15, e * (z - 1.9) - .4, e * (z - 1.9) + .4); g.box(x * (hw + .004), 1.2, e * (z - 2.9), .02, 2.0, .7, tint(M.paint, 0xdddddd)); } }
    else { const n = kind === 'emu' ? 9 : 12, a = -z + (kind === 'emu' ? 3.6 : 2.6), b = z - 2.6, p = (b - a) / n; g.box(x * hw, 2.0, 0, .016, 1.05, L - (kind === 'emu' ? 3.4 : 1.2), kind === 'emu' ? dk : tint(M.white, 0x35383c)); g.box(x * hw, 1.25, 0, .014, .16, L - (kind === 'emu' ? 3 : .8), kind === 'emu' ? tint(M.white, 0xc4242b) : grey); for (let i = 0; i < n; i++) pane(g, x * (hw + .012), 2.1, 2.95, a + i * p + .12, a + (i + 1) * p - .12); for (const d of [-z + (kind === 'emu' ? 2.9 : 1.4), z - 1.4]) { g.box(x * (hw + .012), 1.05, d, .03, 2.15, 1.1, kind === 'emu' ? tint(M.white, 0xc4242b) : dk); pane(g, x * (hw + .025), 2.05, 2.95, d - .38, d + .38); } }
    for (const e of [-1, 1]) g.box(x * .95, .42, e * s.wheelbase / 2, .2, .4, 3.2, dk, .06);
  }
  g.box(0, .5, 0, W * .8, .5, L * .4, dk, .06); for (const e of [-1, 1]) for (const x of [-.85, .85]) g.rod([x, 1.05, e * (z - .05)], [x, 1.05, e * (z + .5)], .2, dk, 12);
  const ends = kind === 'loco' ? [-1, 1] : kind === 'emu' ? [-1] : [];
  for (const e of ends) { screen(g, W * .82, 2.25, 3.35, e * (z - .02) + (e < 0 ? .22 : -.22), -e * .3, M.glass, .05); for (const x of [-1, 1]) { g.box(x * W * .34, 1.55, e * (z - .02), .3, .22, .14, M.head, .04); g.box(x * W * .34, 1.38, e * (z - .02), .2, .12, .14, M.tail, .02); } g.box(0, 3.45, e * (z - .5), .3, .16, .2, M.head, .03); g.box(0, 1.15, e * z, W * .8, .26, .1, tint(M.white, 0xe0b020)); }
  if (kind !== 'coach') { const y = top; g.box(0, y, 0, 1.6, .22, L * .5, dk, .05); for (const e of [-1, 1]) { g.rod([e * .6, y + .2, 3], [e * .5, y + .6, 4.2], .03, M.steel, 5); g.rod([e * .5, y + .6, 4.2], [e * .5, y + 1.1, 3], .025, M.steel, 5); } g.rod([-.8, y + 1.12, 3], [.8, y + 1.12, 3], .035, dk, 6); } if (kind !== 'loco') { g.box(0, 1.0, 0, W * .9, .05, L * .94, tint(M.seat, 0x5b5f63)); g.box(0, top - .3, 0, .4, .04, L * .85, { c: 0xfff6e6, rough: .5, ch: CH.cabin }); for (let q = -z + 4.4; q < z - 3; q += 1) for (const x of [-.85, .85]) { g.box(x, 1.4, q, .95, .12, .45, tint(M.seat, 0x7a1f26), .03); g.box(x, 1.5, q + .22, .95, .7, .1, tint(M.seat, 0x7a1f26), .03); } }
  const ax = kind === 'loco' ? 1.45 : 1.25; return { geo: g, wheels: [-1, 1].flatMap(b => [-1, 1].flatMap(q => [-1, 1].map(x => ({ x: x * .75, y: .48, z: b * s.wheelbase / 2 + q * ax, r: .48, w: .13, steer: false, style: 'rail' as const })))), head: ends.length ? [[-W * .34, 1.65, -z - .06], [W * .34, 1.65, -z - .06], [0, 3.5, -z + .35]] : [], tail: [[-W * .34, 1.45, z + .05], [W * .34, 1.45, z + .05]], seat: [0, 1.6, -z + 1.6], pose: 'hidden' };
}
/** Funicular car: five level compartments stepping up a 26 degree slope. The object frame follows the track, so the cabin floor steps are built in that frame. */
function funicular(s: VehicleSpec): Out {
  const g = new Geo(), [W, , L] = s.size, hw = W / 2, sl = 26 * Math.PI / 180, n = 5, l = L * Math.cos(sl) / n;
  g.box(0, .3, 0, W * .8, .28, L * .97, tint(M.dark, 0x26292c)); for (const e of [-1, 1]) g.box(0, .3, e * L / 2.02, W * .9, .4, .3, M.dark, .08);
  g.at(new THREE.Matrix4().makeRotationX(-sl), () => { for (let i = 0; i < n; i++) { const c = (i - (n - 1) / 2) * l, y = -c * Math.tan(sl) + .75, e = l / 2; g.use(M.paint).loft([-e, e].map(q => { const h: V[] = [[hw, y, c + q], [hw, y + 1.0, c + q], [hw * .985, y + 2.1, c + q], [hw * .86, y + 2.45, c + q]]; return [...h, ...h.map(mir).reverse()]; }), { mat: (_i, j) => j === 3 ? tint(M.white, 0xd9dcdd) : j === 7 ? FLOOR : undefined }); for (const x of [-1, 1]) { g.box(x * hw, y + .95, c, .02, 1.12, l * .94, M.dark); pane(g, x * (hw + .008), y + 1.0, y + 2.02, c - e + .12, c - .04); g.box(x * (hw + .01), y + .06, c + e * .5, .03, 2.05, e * .86, tint(M.dark, 0x2a2d30)); pane(g, x * (hw + .02), y + .3, y + 2.0, c + e * .15, c + e * .85); g.box(x * hw, y + .3, c - e * .5, .014, .08, l * .42, tint(M.white, 0xf0e6c8)); } g.box(0, y + .05, c, W * .9, .04, l * .96, M.seat); g.box(0, y + 2.38, c, .5, .03, l * .6, { c: 0xfff1d6, rough: .5, ch: CH.cabin }); if (i === 0) { screen(g, W * .82, y + .95, y + 2.05, c - e - .01, 0); for (const x of [-1, 1]) g.box(x * hw * .7, y + .5, c - e - .03, .26, .2, .08, M.head, .03); } if (i === n - 1) { screen(g, W * .82, y + .95, y + 2.05, c + e + .01, 0); for (const x of [-1, 1]) g.box(x * hw * .7, y + .5, c + e + .03, .26, .2, .08, M.tail, .03); } } });
  return { geo: g, wheels: [-1, 1].flatMap(b => [-1, 1].map(x => ({ x: x * .5, y: .28, z: b * s.wheelbase / 2, r: .28, w: .12, steer: false, style: 'rail' as const }))), head: [], tail: [], seat: [0, 1.2, -L / 2 + 1], pose: 'hidden' };
}
/** Cable car cabin; origin at the cabin floor, hanger arm above. */
function gondola(s: VehicleSpec): Out {
  const g = new Geo(), [W, H, L] = s.size, hw = W / 2, hl = L / 2, ring = (y: number, k: number): V[] => { const w = hw * k, l = hl * k, b = .45 * k; return [[w, y, -l + b], [w, y, l - b], [w - b, y, l], [-w + b, y, l], [-w, y, l - b], [-w, y, -l + b], [-w + b, y, -l], [w - b, y, -l]]; };
  g.use(M.paint).loft([ring(0, .82), ring(.18, .95), ring(.95, 1), ring(2.15, .99), ring(2.35, .93), ring(2.5, .7)], { mat: i => i === 2 ? M.glass : undefined }); g.box(0, .16, 0, W * .86, .04, L * .86, M.seat); for (const x of [-1, 1]) for (const q of [-1, 1]) { g.rod([x * (hw - .02), .9, q * (hl - .45)], [x * (hw - .03), 2.2, q * (hl - .45)], .04, M.paint, 6); g.rod([x * (hw - .45), .9, q * (hl - .02)], [x * (hw - .45), 2.2, q * (hl - .03)], .04, M.paint, 6); } for (const x of [-1, 1]) g.rod([x * hw, .9, 0], [x * hw * .99, 2.2, 0], .035, M.paint, 6);
  g.box(0, .6, 0, W + .02, .12, L * .72, M.white); g.rod([0, 2.45, 0], [0, H - .35, .12], .11, tint(M.steel, 0x5e6468), 8); g.box(0, H - .4, .1, .4, .3, 2.6, tint(M.steel, 0x4a4f53), .08); for (const q of [-1, -.4, .4, 1]) g.rod([-.14, H - .05, q + .1], [.14, H - .05, q + .1], .17, M.dark, 12); g.box(0, 2.42, 0, .5, .03, 1.6, { c: 0xfff1d6, rough: .5, ch: CH.cabin });
  return { geo: g, wheels: [], head: [], tail: [], seat: [0, .2, 0], pose: 'hidden' };
}

const CARS: Record<string, CarShape> = {
  hatchback: { cowl: .27, roofF: .44, roofR: .87, deck: .965, hood: .93, belt: .97, tailY: .98, roofW: .76, r: .305, style: 'steel', nose: .74 },
  sedan: { cowl: .28, roofF: .43, roofR: .7, deck: .85, hood: .93, belt: .95, tailY: .99, roofW: .74, r: .325, style: 'multi', nose: .74 },
  estate: { cowl: .27, roofF: .41, roofR: .89, deck: .975, hood: .94, belt: .97, tailY: 1.0, roofW: .75, r: .33, style: 'alloy', nose: .75 },
  suv: { cowl: .27, roofF: .42, roofR: .88, deck: .97, hood: 1.08, belt: 1.12, tailY: 1.12, roofW: .78, r: .37, style: 'alloy', nose: .9, clear: .27 },
  ev: { cowl: .23, roofF: .42, roofR: .8, deck: .965, hood: .98, belt: 1.03, tailY: 1.08, roofW: .74, r: .35, style: 'multi', nose: .78 },
  sports: { cowl: .33, roofF: .48, roofR: .64, deck: .88, hood: .8, belt: .84, tailY: .9, roofW: .7, r: .34, style: 'multi', nose: .58, clear: .13 },
};
const BUILD: Record<string, (s: VehicleSpec) => Out> = {
  hatchback: s => car(s, CARS.hatchback), sedan: s => car(s, CARS.sedan), estate: s => car(s, CARS.estate), suv: s => car(s, CARS.suv), ev: s => car(s, CARS.ev), sports: s => car(s, CARS.sports),
  taxi: s => car({ ...s, size: [s.size[0], 1.47, s.size[2]] }, CARS.sedan, g => { g.box(0, 1.47, .05, .62, .15, .2, { c: 0xffd76a, rough: .4, ch: CH.sign }, .04); }),
  police: s => { const o = car(s, { ...CARS.suv, belt: 1.1 }, g => { const [W, , L] = s.size; for (const x of [-1, 1]) { for (let i = 0; i < 6; i++) for (let k = 0; k < 2; k++) g.box(x * W * .4995, .62 + k * .2, -L * .3 + i * .48 + .24, .012, .2, .48, (i + k) % 2 ? tint(M.white, 0xffd400) : tint(M.white, 0x111418)); g.box(x * W * .4995, .52, -.1, .012, .08, L * .6, tint(M.white, 0x1746a2)); } bar(g, s.size[1] + .02, .05, 1.2); }); o.blue = [[-.33, s.size[1] + .14, .05], [.33, s.size[1] + .14, .05]]; return o; },
  ambulance: s => { const [W, H, L] = s.size, o = van(s, { hood: .95, wind: .75, r: .36, stripe: g => { for (const x of [-1, 1]) { g.box(x * W * .5, .95, .7, .016, .26, L * .68, tint(M.white, 0x1d7a3a)); g.box(x * W * .5, 1.6, 1.3, .02, .5, 1.6, tint(M.glass, 0x1a2126, { glass: false })); g.box(x * W * .5, 2.2, .8, .016, .16, L * .5, tint(M.white, 0xc4242b)); } bar(g, H, -1.35, 1.5); bar(g, H - .02, L / 2 - .3, 1.3); } }); o.blue = [[-.4, H + .1, -1.35], [.4, H + .1, -1.35], [-.35, H + .1, L / 2 - .3], [.35, H + .1, L / 2 - .3]]; return o; },
  van: s => van(s, { hood: .85, wind: .72, r: .335 }), delivery: s => van(s, { hood: .9, wind: .75, r: .36, stripe: g => { for (const x of [-1, 1]) g.box(x * s.size[0] * .5, 1.35, .9, .014, .5, 2.8, tint(M.white, 0xf2f2f2)); } }),
  truck, bus, motorcycle, escooter, bicycle, motorboat, rib, sailboat, fishingboat, beffen, expressboat, carferry, cruise, tallship,
  tram_front: s => tram(s, -1), tram_mid: s => tram(s, 0), tram_rear: s => tram(s, 1), train_loco: s => railcar(s, 'loco'), train_coach: s => railcar(s, 'coach'), train_emu: s => railcar(s, 'emu'), funicular, gondola,
};
export function buildModel(s: VehicleSpec): ModelDef {
  const f = BUILD[s.id]; if (!f) throw new Error(`no vehicle model ${s.id}`); const { geo, far, ...o } = f(s), near = geo.build(42); return { id: s.id, lods: [near, (far ?? geo).build(42, false)], whole: !!far, ...o };
}
