import type { Ctx, System } from '../core/types.ts';
export function create(): System { return { name: 'env', init(_ctx: Ctx) {} }; }
