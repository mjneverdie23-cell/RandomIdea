/** Automatic quality: while the player has not picked a level, step down when the game cannot hold about 40 frames per second. */
import type { Quality, Settings } from './types.ts';
import { PRESETS } from './state.ts';
export const STEPS: { name: string; set: Partial<Settings> }[] = [
  { name: 'high', set: { quality: 'high', ...PRESETS.high } },
  { name: 'high, softer', set: { quality: 'high', ...PRESETS.high, pixelRatio: .8 } },
  { name: 'medium', set: { quality: 'medium', ...PRESETS.medium } },
  { name: 'medium, softer', set: { quality: 'medium', ...PRESETS.medium, pixelRatio: .75, density: .5 } },
  { name: 'low', set: { quality: 'low', ...PRESETS.low } },
  { name: 'low, softer', set: { quality: 'low', ...PRESETS.low, pixelRatio: .5 } },
];
const WARM = 4, WINDOW = 4, SETTLE = 2, MIN_FPS = 38;
export class AutoQuality {
  step: number; private wait = WARM; private t = 0; private n = 0;
  constructor(step: number) { this.step = Math.max(0, Math.min(STEPS.length - 1, step | 0)); }
  /** Call once per drawn frame of real play. Returns the next step's settings when it is time to go down. */
  frame(real: number): Partial<Settings> | null {
    if (this.step >= STEPS.length - 1) return null; if (this.wait > 0) { this.wait -= Math.min(real, .5); return null; }
    this.t += real; this.n++; if (this.t < WINDOW) return null; const fps = this.n / this.t; this.t = this.n = 0; if (fps >= MIN_FPS) return null;
    this.wait = SETTLE; this.step += fps < 18 && this.step < STEPS.length - 2 ? 2 : 1; return STEPS[this.step].set;
  }
  /** Tab was hidden or the game paused: that window says nothing about speed. */
  reset() { this.t = this.n = 0; this.wait = Math.max(this.wait, 1); }
}
export const startStep = (saved: string | null, phone: boolean) => saved !== null && saved !== '' && Number.isFinite(+saved) ? +saved : phone ? 4 : 0;
export const isLevel = (q: string | null | undefined): q is Quality => q === 'low' || q === 'medium' || q === 'high' || q === 'ultra';
