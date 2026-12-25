import type { Ctx } from '../core/types.ts';
import { newState, setState } from '../core/state.ts';
import { store } from './dom.ts';
import { districtAt } from './places.ts';
export interface Save { v: 1; t: number; place: string; hour: number; money: number; played: number; state: Record<string, any>; pos: [number, number, number, number] }
export const SLOTS = ['auto', '1', '2', '3'] as const;
const KEYS = ['money', 'health', 'armor', 'hour', 'weather', 'autoWeather', 'stats', 'flags'] as const;
export const readSave = (slot: string): Save | null => { const s = store.json<Save>('save.' + slot); return s?.v === 1 && Array.isArray(s.pos) ? s : null; };
export const latest = () => SLOTS.map(s => ({ slot: s as string, s: readSave(s) })).filter(q => q.s).sort((a, b) => b.s!.t - a.s!.t)[0] ?? null;
export function writeSave(ctx: Ctx, slot: string): boolean {
  if (['dead', 'busted', 'loading'].includes(ctx.state.mode)) return false; const p = ctx.player, state: Record<string, any> = {}; for (const k of KEYS) state[k] = structuredClone(ctx.state[k]); state.health = Math.max(20, state.health);
  store.set('save.' + slot, JSON.stringify({ v: 1, t: Date.now(), place: districtAt(p.pos.x, p.pos.z, false), hour: ctx.state.hour, money: ctx.state.money, played: ctx.state.stats.seconds ?? 0, state, pos: [p.pos.x, p.pos.y, p.pos.z, p.heading].map(v => +v.toFixed(2)) } as Save)); return true;
}
export function applySave(ctx: Ctx, s: Save) {
  const st = { ...s.state }; const base = newState(); for (const k of KEYS) if (st[k] === undefined || typeof st[k] !== typeof base[k]) st[k] = base[k]; setState(ctx, { ...st, wanted: 0, stamina: 100 } as any); ctx.env.setWeather(ctx.state.weather, 0); if (ctx.player.vehicle) ctx.player.exit(); ctx.player.teleport(s.pos[0], s.pos[2], s.pos[3], s.pos[1] + .5);
}
export const START = { x: -12, z: 56, h: .55 };
export function newGame(ctx: Ctx) { const b = newState(); setState(ctx, { money: b.money, health: 100, armor: 0, stamina: 100, wanted: 0, hour: 11, weather: 'cloudy', autoWeather: true, stats: {}, flags: {} }); ctx.env.setWeather('cloudy', 0); if (ctx.player.vehicle) ctx.player.exit(); ctx.player.teleport(START.x, START.z, START.h); }
