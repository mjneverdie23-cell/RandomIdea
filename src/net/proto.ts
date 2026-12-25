/** What players tell each other, as short arrays inside one presence object, and the checks on everything that comes in. Pure logic. */
import type { Weather } from '../core/types.ts';
import type { Clip } from '../people/figure.ts';

export const VERSION = 1, /** the host refuses presence over 4 KiB */ LIMIT = 4000, MAX_CARS = 4, MAX_TRAFFIC = 26, MAX_NAME = 20;
export const CLIPS = ['idle', 'idle2', 'idle3', 'walk', 'run', 'sprint', 'jump', 'fall', 'sit', 'drive', 'ride', 'scooter', 'swim', 'tread', 'punch', 'punch2', 'hit', 'knock', 'lie', 'getup', 'talk', 'talk2', 'phone', 'photo', 'umbrella', 'aim', 'shoot', 'hands', 'wait', 'cower'] as const satisfies readonly Clip[];
export const WEATHERS = ['clear', 'cloudy', 'overcast', 'rain', 'storm', 'fog', 'snow'] as const satisfies readonly Weather[];
/** Vehicles that drive by themselves, by index. Append only: the index travels. */
export const TRAFFIC = ['ev', 'estate', 'suv', 'hatchback', 'sedan', 'taxi', 'van', 'delivery', 'truck', 'motorcycle', 'bus'];

export interface Body { t: number; x: number; y: number; z: number; h: number; vx: number; vy: number; vz: number; clip: Clip; rate: number; aim: number; /** goes up when a clip starts again */ again: number; armed: boolean; /** in a menu or another window */ away: boolean; dead: boolean }
export interface Car { id: string; /** the higher number owns the vehicle when two players claim it */ epoch: number; spec: string; color: number; x: number; y: number; z: number; h: number; pitch: number; roll: number; speed: number; vx: number; vz: number; driven: boolean; lights: boolean; braking: boolean; horn: boolean; siren: boolean; wreck: boolean; blinker: number; health: number }
export interface Shared { id: number; spec: string; color: number; x: number; y: number; z: number; h: number; pitch: number; speed: number; braking: boolean; lights: boolean; /** nobody at the wheel */ empty: boolean; blinker: number }
export interface Clock { /** place in the queue to run the city, given when a player starts playing; 0 = not playing now */ rank: number; hour: number; weather: Weather; auto: boolean }
export interface State { name: string; look: number; user: string | null; color: string | null; body: Body | null; cars: Car[]; /** vehicle id and seat number when riding along */ ride: { id: string; seat: number } | null; clock: Clock; goal: { x: number; z: number } | null; /** null: not sharing traffic */ traffic: Shared[] | null; table: number[] | null }

type Wire = Record<string, unknown>;
const r = (v: number, d: number) => { const k = 10 ** d; return Math.round((isFinite(v) ? v : 0) * k) / k || 0; };
const bit = (...b: unknown[]) => b.reduce<number>((s, v, i) => s | (v ? 1 << i : 0), 0);
const num = (v: unknown, lo: number, hi: number, d = 0) => typeof v === 'number' && isFinite(v) ? Math.max(lo, Math.min(hi, v)) : d;
const int = (v: unknown, lo: number, hi: number, d = 0) => Math.round(num(v, lo, hi, d));
const arr = (v: unknown): unknown[] => Array.isArray(v) ? v : [];
const ID = /^[\w.-]{1,64}(:[\w.-]{1,24}){0,2}$/, SPEC = /^[a-z][a-z0-9_]{1,23}$/, COLOR = /^(#[0-9a-f]{3,8}|(rgb|hsl|oklch|oklab)a?\([\d\s.,%/a-z-]{1,60}\))$/i;
const id = (v: unknown) => typeof v === 'string' && ID.test(v) ? v : null, spec = (v: unknown) => typeof v === 'string' && SPEC.test(v) ? v : null;
/** One line of plain text: no control, bidirectional or other invisible characters. */
export const clean = (v: unknown, max: number) => typeof v === 'string' ? [...v.slice(0, max * 4).replace(/[\u0000-\u001f\u007f-\u009f\u00ad\u061c\u200b-\u200f\u2028-\u202e\u2060-\u206f\ufeff\ufff9-\ufffb]/g, ' ').replace(/\p{Co}|\p{Cs}/gu, '').replace(/\s+/g, ' ').trim()].slice(0, max).join('') : '';

// ---- out
export const packBody = (b: Body) => [Math.round(b.t), r(b.x, 2), r(b.y, 2), r(b.z, 2), r(b.h, 3), r(b.vx, 2), r(b.vy, 1), r(b.vz, 2), CLIPS.indexOf(b.clip as any), r(b.rate, 2), r(b.aim, 2), b.again % 1000, bit(b.armed, b.away, b.dead)];
export const packCar = (c: Car) => [c.id, c.epoch, c.spec, c.color, r(c.x, 2), r(c.y, 2), r(c.z, 2), r(c.h, 3), r(c.pitch, 3), r(c.roll, 3), r(c.speed, 2), r(c.vx, 2), r(c.vz, 2), bit(c.driven, c.lights, c.braking, c.horn, c.siren, c.wreck), c.blinker, Math.round(c.health)];
export const packShared = (c: Shared) => [c.id, TRAFFIC.indexOf(c.spec), c.color, r(c.x, 1), r(c.y, 1), r(c.z, 1), r(c.h, 2), r(c.pitch, 2), r(c.speed, 1), bit(c.braking, c.lights, c.empty), c.blinker];
export const packClock = (c: Clock) => [c.rank, r(c.hour, 4), WEATHERS.indexOf(c.weather), c.auto ? 1 : 0];
/** Drops shared traffic, farthest first, until the whole object fits. */
export function fit(w: Wire): Wire { while (new TextEncoder().encode(JSON.stringify(w)).length > LIMIT) { const c = w.c as unknown[]; if (!Array.isArray(c) || !c.length) { w.k = null; break; } c.length = Math.max(0, c.length - 3); } return w; }

// ---- in: every field may be missing, wrong or hostile
export function readBody(v: unknown): Body | null {
  const a = arr(v); if (a.length < 13 || typeof a[0] !== 'number' || !isFinite(a[0])) return null; const f = int(a[12], 0, 255);
  return { t: a[0], x: num(a[1], -6000, 6000), y: num(a[2], -200, 1500), z: num(a[3], -6000, 6000), h: num(a[4], -100, 100), vx: num(a[5], -90, 90), vy: num(a[6], -90, 90), vz: num(a[7], -90, 90), clip: CLIPS[int(a[8], 0, CLIPS.length - 1)], rate: num(a[9], 0, 4, 1), aim: num(a[10], -1.6, 1.6), again: int(a[11], 0, 999), armed: !!(f & 1), away: !!(f & 2), dead: !!(f & 4) };
}
export function readCar(v: unknown): Car | null {
  const a = arr(v), i = id(a[0]), s = spec(a[2]); if (!i || !s) return null; const f = int(a[13], 0, 255);
  return { id: i, epoch: int(a[1], 0, 1e6), spec: s, color: int(a[3], 0, 0xffffff), x: num(a[4], -6000, 6000), y: num(a[5], -200, 1500), z: num(a[6], -6000, 6000), h: num(a[7], -100, 100), pitch: num(a[8], -4, 4), roll: num(a[9], -4, 4), speed: num(a[10], -90, 90), vx: num(a[11], -90, 90), vz: num(a[12], -90, 90), driven: !!(f & 1), lights: !!(f & 2), braking: !!(f & 4), horn: !!(f & 8), siren: !!(f & 16), wreck: !!(f & 32), blinker: int(a[14], -1, 2), health: num(a[15], 0, 100, 100) };
}
export function readShared(v: unknown): Shared | null {
  const a = arr(v), s = TRAFFIC[int(a[1], -1, TRAFFIC.length, -1)]; if (!s || typeof a[0] !== 'number') return null; const f = int(a[9], 0, 255);
  return { id: int(a[0], 0, 1e9), spec: s, color: int(a[2], 0, 0xffffff), x: num(a[3], -6000, 6000), y: num(a[4], -200, 1500), z: num(a[5], -6000, 6000), h: num(a[6], -100, 100), pitch: num(a[7], -1.5, 1.5), speed: num(a[8], -60, 60), braking: !!(f & 1), lights: !!(f & 2), empty: !!(f & 4), blinker: int(a[10], -1, 2) };
}
export function read(p: Readonly<Wire>): State {
  const k = arr(p.k), g = arr(p.g), q = arr(p.p), w = (typeof p.who === 'object' && p.who ? (p.who as Wire).c : null), rid = id(q[0]), list = <T>(v: unknown, f: (x: unknown) => T | null, n: number) => arr(v).slice(0, n).map(f).filter((x): x is T & {} => !!x);
  return {
    name: clean(p.n, MAX_NAME), look: int(p.a, 0, 99), user: typeof p.u === 'string' && p.u.length < 200 ? p.u : null, color: typeof w === 'string' && COLOR.test(w) ? w : null, body: p.v === VERSION ? readBody(p.s) : null, cars: list(p.v === VERSION ? p.r : null, readCar, MAX_CARS),
    ride: rid ? { id: rid, seat: int(q[1], 0, 60) } : null, clock: { rank: int(k[0], 0, 1e9), hour: num(k[1], 0, 24), weather: WEATHERS[int(k[2], 0, WEATHERS.length - 1, 1)], auto: !!k[3] },
    goal: g.length === 2 && typeof g[0] === 'number' ? { x: num(g[0], -4096, 4096), z: num(g[1], -4096, 4096) } : null, traffic: Array.isArray(p.c) ? list(p.c, readShared, MAX_TRAFFIC) : null, table: Array.isArray(p.o) ? p.o.slice(0, 160).map(v => num(v, -1e7, 1e7)) : null,
  };
}
/** Who sets the clock, the weather and the traffic: whoever has been playing longest. Ranks are whole numbers that travel, so everyone gets the same answer; peer names break ties. */
export function leader(list: { peer: string; rank: number }[]): string | null { let b: { peer: string; rank: number } | null = null; for (const p of list) if (p.rank > 0 && (!b || p.rank < b.rank || p.rank === b.rank && p.peer < b.peer)) b = p; return b?.peer ?? null; }
/** Does a claim on a vehicle beat the one we know? */
export const beats = (e1: number, p1: string, e2: number, p2: string) => e1 > e2 || e1 === e2 && p1 < p2;
