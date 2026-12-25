import type { Ctx, System } from '../core/types.ts';
export function create(): System { return { name: 'traffic', init(_ctx: Ctx) {} }; }
