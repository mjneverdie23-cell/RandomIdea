import type { Ctx, System } from '../core/types.ts';
export function create(): System { return { name: 'city', init(_ctx: Ctx) {} }; }
