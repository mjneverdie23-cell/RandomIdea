/** Layer tables shared by the texture script (tools/assets/city/textures.py), the shader and the builder, plus colour palettes. */
export const WALL = { clap: 0, vert: 1, plaster: 2, brick: 3, concrete: 4, steel: 5, rubble: 6, ashlar: 7, pantile: 8, slate: 9, membrane: 10, seam: 11, planks: 12 } as const;
/** Metres per texture repeat, and roughness, by wall layer. */
export const TILE = [2.4, 2.4, 4, 1.5, 3, 1.92, 3, 3, 3, 2.8, 8, 2.4, 2.4, 4, 4, 4];
export const ROUGH = [.62, .66, .88, .85, .82, .45, .9, .85, .72, .55, .9, .42, .85, .8, .8, .8];
export const W = { cross: 0, sash: 1, modern: 2, town: 3, ribbon: 4, curtain: 5, gothic: 6, steel: 7, door: 8, shop: 9, entrance: 10, garage: 11, balcony: 12, hatch: 13, arch: 14, grille: 15 } as const;
/** Window layers: width, height, sill height, recess (m). Width 99 = fills the bay. */
export const WIN: [number, number, number, number][] = [[1.25, 1.65, .75, .05], [1.2, 1.5, .8, .05], [1.5, 1.35, .9, .05], [1.5, 2.35, .5, .12], [99, 1.7, .95, .12], [99, 3.4, 0, .05], [1.6, 4.2, 1, .25], [2.4, 1.6, 1.3, .12], [1.3, 2.55, 0, .1], [3.2, 2.9, 0, .1], [2, 2.7, 0, .1], [2.5, 2.2, 0, .08], [2.4, 2.15, .08, .08], [1.5, 2.1, .3, .06], [1.4, 2.6, .5, .16], [1.2, 1.2, 1, .05]];

type P = [number, number][];                                                 // [colour, weight]
export const WOOD: P = [[0xeeece4, 34], [0xe6e2d4, 14], [0xf2f0ea, 12], [0xd9b45c, 6], [0xe3cb8b, 6], [0xc98f3a, 3], [0x7a2b22, 7], [0x93392b, 4], [0x9db4c4, 5], [0x6f8ca3, 2], [0x8fa78a, 4], [0x5f7a62, 2], [0x9a9c9a, 5], [0x6d7173, 3], [0xcbbfa6, 4], [0xd8a99a, 1]];
export const TOWN: P = [[0xe9e3d3, 20], [0xe2d3ad, 13], [0xf0ede4, 16], [0xd6b67c, 9], [0xcfcac0, 9], [0xb9b7b1, 6], [0xc7a08a, 5], [0xa8543f, 6], [0xb3c0b4, 5], [0xa9b9c4, 4], [0xd9c8b4, 7], [0x8a8379, 3]];
export const BRICKS: P = [[0x8f4a37, 5], [0x7c3b2d, 4], [0xa35c42, 3], [0xb98a5e, 2], [0x6a3a30, 2]];
export const BLOCK: P = [[0xd9d6cd, 10], [0xc9c3b4, 6], [0xe7e4dc, 8], [0xb6b2a8, 5], [0xcdb48a, 3], [0xa7604a, 3], [0x9aa5a8, 3], [0xc9a66b, 2]];
export const OFFICE: P = [[0xb9bab8, 8], [0x8f9496, 6], [0xd9d8d3, 7], [0x6b6f72, 4], [0xa59b8b, 4], [0x4d5256, 3], [0x9a5b45, 3]];
export const SHED: P = [[0xe6e2d8, 8], [0x7a2b22, 6], [0x8b8d8b, 5], [0x6a4a35, 5], [0xb9a98a, 3], [0x4f5a55, 2], [0xd2b26a, 2]];
export const HALL: P = [[0xa9adae, 6], [0x7f8a92, 4], [0xc9c9c4, 6], [0x54646f, 3], [0x8d3a2e, 2], [0x5d6a5c, 2]];
export const TILES: P = [[0xa84e2c, 10], [0xb35a35, 8], [0x9a4527, 7], [0xbb6640, 4], [0x8d3f28, 4]];
export const SLATES: P = [[0x3e4246, 6], [0x4a4d50, 5], [0x353739, 4], [0x565a5c, 2]];
export const DOORS = [0x3f2a1c, 0x5b1d18, 0x1f3a33, 0x22314a, 0x6b4a2a, 0x2b2b2b, 0xe4e0d6, 0x7d5a1f];
export const pick = (p: P, r: number): number => { let s = 0; for (const x of p) s += x[1]; r *= s; for (const x of p) if ((r -= x[1]) <= 0) return x[0]; return p[0][0]; };
/** Fast deterministic random stream. */
export const rng = (seed: number) => { let s = (seed * 2654435761 ^ 0x9e3779b9) >>> 0; return () => { s = s + 0x6d2b79f5 >>> 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; };
export const shade = (c: number, k: number) => { const f = (s: number) => Math.max(0, Math.min(255, Math.round((c >> s & 255) * k))) << s; return f(16) | f(8) | f(0); };
