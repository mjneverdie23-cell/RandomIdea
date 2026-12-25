import type { Ctx, GameState, Quality, Settings } from './types.ts';
export function newState(): GameState {
  return { money: 500, health: 100, armor: 0, stamina: 100, wanted: 0, hour: 14, dayLength: 48 * 60, weather: 'cloudy', autoWeather: true, paused: false, mode: 'loading', stats: {}, flags: {} };
}
export const PRESETS: Record<Quality, Partial<Settings>> = {
  low: { shadows: false, postfx: false, drawDistance: 900, pixelRatio: 0.75, density: 0.4 },
  medium: { shadows: true, postfx: false, drawDistance: 1600, pixelRatio: 1, density: 0.7 },
  high: { shadows: true, postfx: true, drawDistance: 2600, pixelRatio: 1.25, density: 1 },
  ultra: { shadows: true, postfx: true, drawDistance: 4500, pixelRatio: 2, density: 1.4 },
};
export function newSettings(q: Quality): Settings {
  return { quality: q, shadows: true, postfx: true, drawDistance: 2600, pixelRatio: 1, sfx: 0.8, music: 0.5, mouseSens: 1, invertY: false, touch: matchMedia('(pointer: coarse)').matches, fov: 62, density: 1, ...PRESETS[q] };
}
/** Set one or more state fields and tell listeners. */
export function setState(ctx: Ctx, p: Partial<GameState>) {
  for (const k of Object.keys(p) as (keyof GameState)[]) { if (ctx.state[k] === p[k]) continue; (ctx.state as any)[k] = p[k]; ctx.bus.emit('state', { key: k }); if (k === 'mode') ctx.bus.emit('mode', { mode: ctx.state.mode }); }
}
export function addMoney(ctx: Ctx, n: number) { setState(ctx, { money: Math.max(0, Math.round(ctx.state.money + n)) }); }
export function stat(ctx: Ctx, k: string, n = 1) { ctx.state.stats[k] = (ctx.state.stats[k] ?? 0) + n; }
