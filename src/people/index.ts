import type { Ctx, System } from '../core/types.ts';
export function create(): System { return { name: 'people', init(_ctx: Ctx) {} }; }
