import type { Ctx, System } from '../core/types.ts';
export function create(): System { return { name: 'ui', init(_ctx: Ctx) {} }; }
