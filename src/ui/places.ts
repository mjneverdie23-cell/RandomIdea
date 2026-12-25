import type { Ctx } from '../core/types.ts';
import type { Edge } from '../core/roads.ts';

/** District anchors: a point belongs to the nearest one (distance divided by weight). */
export const DISTRICTS: [name: string, x: number, z: number, w?: number][] = [
  ['Bryggen', -20, -500, .8], ['Sentrum', 60, 40, 1.1], ['Vågsbunnen', 260, -130, .8], ['Nordnes', -800, -560, 1.2], ['Strandsiden', -330, -250], ['Nøstet', -520, 60, .8], ['Sydnes', -290, 470], ['Nygårdshøyden', -60, 620], ['Dokken', -780, 420],
  ['Møhlenpris', 130, 1080], ['Nygård', 480, 950], ['Nygårdstangen', 850, 720], ['Marken', 420, 180, .8], ['Skansen', 330, -470, .8], ['Fjellsiden', 520, -430], ['Bergenhus', -290, -740, .8], ['Skuteviken', -70, -960], ['Sandviken', -20, -1700, 1.4], ['Ytre Sandviken', -400, -2700, 1.3],
  ['Fløyen', 1050, -250, 1.2], ['Fløyfjellet', 1500, -500, 1.5], ['Blåmanen', 1900, -1200, 1.8], ['Rundemanen', 1500, -2800, 2], ['Sandviksfjellet', 850, -2200, 1.4], ['Kalfaret', 1250, 650], ['Fløen', 1700, 1150], ['Årstad', 1650, 1850], ['Haukeland', 2050, 1950, .9], ['Møllendal', 1300, 1550], ['Svartediket', 2700, 700, 1.5],
  ['Ulriken', 3300, 1800, 1.8], ['Landås', 2500, 3100, 1.4], ['Nattland', 2600, 3950, 1.2], ['Kronstad', 1300, 2350], ['Danmarks plass', 850, 1950, .8], ['Solheimsviken', 600, 1700], ['Solheim', 400, 2250], ['Minde', 1200, 3400, 1.3], ['Fridalen', 1750, 3250], ['Løvstakken', -250, 3200, 2],
  ['Gyldenpris', -300, 1350], ['Damsgård', -900, 1050], ['Laksevåg', -1700, 750, 1.4], ['Melkeplassen', -1350, 1450], ['Nygårdsvik', -2500, 700, 1.1], ['Lyngbø', -3000, 1500, 1.3], ['Gravdal', -3400, 700, 1.3], ['Fyllingsdalen', -2200, 3000, 1.8], ['Hellen', -1350, -3500, 1.3], ['Breiviken', -900, -3300], ['Eidsvåg', -400, -4000],
  ['Vågen', -120, -330, .7], ['Byfjorden', -2200, -1400, 2.6], ['Puddefjorden', -550, 750, .9], ['Store Lungegårdsvann', 1000, 1300, .9],
];
const WATER = new Set(['Vågen', 'Byfjorden', 'Puddefjorden', 'Store Lungegårdsvann']);
export function districtAt(x: number, z: number, water: boolean): string {
  let b = 1e9, n = ''; for (const [name, dx, dz, w = 1] of DISTRICTS) { if (WATER.has(name) !== water) continue; const d = Math.hypot(x - dx, z - dz) / w; if (d < b) { b = d; n = name; } } return n;
}
export function streetAt(ctx: Ctx, x: number, z: number): string { const n = ctx.roads.nearest(x, z, 28, NAMED); return n ? n.edge.name : ''; }
const NAMED = (e: Edge) => !!e.name && e.cls <= 13 && e.cls !== 11;

/** Real landmarks shown on the map. */
export const LANDMARKS: { n: string; x: number; z: number; i: string }[] = [
  { n: 'Fisketorget', x: 60, z: -120, i: 'fish' }, { n: 'Bryggen', x: -10, z: -480, i: 'home' }, { n: 'Rosenkrantztårnet', x: -313, z: -672, i: 'museum' }, { n: 'Håkonshallen', x: -353, z: -739, i: 'museum' }, { n: 'Mariakirken', x: -33, z: -658, i: 'church' }, { n: 'Domkirken', x: 368, z: -95, i: 'church' }, { n: 'Korskirken', x: 205, z: -212, i: 'church' }, { n: 'Johanneskirken', x: -254, z: 492, i: 'church' }, { n: 'Nykirken', x: -585, z: -462, i: 'church' }, { n: 'Sandvikskirken', x: 82, z: -1378, i: 'church' }, { n: 'Årstad kirke', x: 1562, z: 1992, i: 'church' },
  { n: 'Den Nationale Scene', x: -240, z: 48, i: 'museum' }, { n: 'Grieghallen', x: 235, z: 468, i: 'note' }, { n: 'Kode', x: 193, z: 396, i: 'museum' }, { n: 'Universitetsmuseet', x: -140, z: 595, i: 'museum' }, { n: 'Sjøfartsmuseet', x: -268, z: 676, i: 'museum' }, { n: 'Bergen rådhus', x: 232, z: 98, i: 'museum' }, { n: 'Gamle Bergen', x: -480, z: -2640, i: 'home' }, { n: 'Bergen stasjon', x: 530, z: 330, i: 'train' }, { n: 'AdO arena', x: 790, z: 868, i: 'run' },
  { n: 'Brann stadion', x: 1640, z: 2960, i: 'flag' }, { n: 'Haukeland sykehus', x: 2000, z: 1980, i: 'cross' }, { n: 'Politistasjonen', x: 315, z: 19, i: 'shield' }, { n: 'Fløyen', x: 1039, z: -174, i: 'mountain' }, { n: 'Ulriken', x: 3480, z: 1720, i: 'mountain' }, { n: 'Løvstakken', x: -260, z: 3523, i: 'mountain' }, { n: 'Sandvikspilen', x: 547, z: -2129, i: 'eye' }, { n: 'Akvariet, Nordnes', x: -1190, z: -790, i: 'fish' }, { n: 'VilVite', x: 330, z: 1240, i: 'museum' },
];
export const HOSPITAL = { x: 1960, z: 2070 }, POLICE = { x: 300, z: 40 };
/** Shops the player can use. Fictional names; positions snap to the nearest street at start. */
export const SHOPS: { id: string; n: string; kind: 'food' | 'garage'; x: number; z: number; price: number; what: string }[] = [
  { id: 'f1', n: 'Trekroner Pølser', kind: 'food', x: 215, z: -150, price: 69, what: 'a reindeer sausage' }, { id: 'f2', n: 'Persetorsk & Sønn', kind: 'food', x: 70, z: -150, price: 145, what: 'fish soup' }, { id: 'f3', n: 'Skillingsbollen', kind: 'food', x: -500, z: -430, price: 42, what: 'a cinnamon bun' }, { id: 'f4', n: 'Kaffe Regnfrakk', kind: 'food', x: 150, z: 1100, price: 55, what: 'coffee and a waffle' }, { id: 'f5', n: 'Bodega 5018', kind: 'food', x: -20, z: -1500, price: 89, what: 'a shrimp sandwich' }, { id: 'f6', n: 'Danmarks Plass Grill', kind: 'food', x: 830, z: 1900, price: 95, what: 'a kebab' }, { id: 'f7', n: 'Laksevåg Lefse', kind: 'food', x: -1250, z: 800, price: 48, what: 'a lefse' }, { id: 'f8', n: 'Toppkiosken', kind: 'food', x: 1000, z: -205, price: 79, what: 'cocoa with cream' }, { id: 'f9', n: 'Minde Smørbrød', kind: 'food', x: 1250, z: 3400, price: 85, what: 'an open sandwich' },
  { id: 'g1', n: 'Rust & Regn Verksted', kind: 'garage', x: 900, z: 1720, price: 490, what: '' }, { id: 'g2', n: 'Nøstet Bilpleie', kind: 'garage', x: -540, z: 130, price: 490, what: '' }, { id: 'g3', n: 'Sandviken Dekk', kind: 'garage', x: -60, z: -1850, price: 490, what: '' }, { id: 'g4', n: 'Laksevåg Motor', kind: 'garage', x: -1500, z: 850, price: 490, what: '' }, { id: 'g5', n: 'Minde Motorhotell', kind: 'garage', x: 1150, z: 3100, price: 490, what: '' },
];
