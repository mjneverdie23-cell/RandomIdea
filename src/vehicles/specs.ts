import type { VehicleSpec } from '../core/types.ts';

/** Colours seen on Norwegian streets: lots of white, grey and black, some blue and red. */
const CAR = [0xe9ebec, 0xe9ebec, 0x2a2c30, 0x15171a, 0x6d7278, 0x9a9fa5, 0x3d4650, 0x1f3a5f, 0x8c1c1c, 0x2f4a43, 0x7f8f9c, 0xb9b3a4];
const s = (id: string, name: string, kind: VehicleSpec['kind'], size: [number, number, number], wheelbase: number, track: number, mass: number, topSpeed: number, accel: number, brake: number, grip: number, steer: number, seats: number, o: Partial<VehicleSpec> = {}): VehicleSpec =>
  ({ id, name, kind, size, wheelbase, track, mass, topSpeed, accel, brake, grip, steer, seats, ...o });

/** Names are fictional; Norwegian weather, sea and mountain words. */
export const SPECS: VehicleSpec[] = [
  s('hatchback', 'Skarv City', 'car', [1.78, 1.47, 4.05], 2.52, 1.5, 1180, 48, 4.6, 9.5, 1.0, .62, 5, { colors: CAR, tags: ['traffic', 'parked'], price: 14000, sound: 'petrol' }),
  s('sedan', 'Havbris 40', 'car', [1.83, 1.45, 4.72], 2.76, 1.57, 1480, 56, 5.2, 9.5, 1.02, .6, 5, { colors: CAR, tags: ['traffic', 'parked'], price: 26000, sound: 'petrol' }),
  s('estate', 'Fjellheim Tur', 'car', [1.85, 1.49, 4.78], 2.78, 1.58, 1560, 54, 4.9, 9.4, 1.0, .6, 5, { colors: CAR, tags: ['traffic', 'parked'], price: 24000, sound: 'diesel' }),
  s('suv', 'Fjellheim Storm', 'car', [1.92, 1.72, 4.68], 2.72, 1.63, 1890, 52, 4.8, 9.2, .98, .6, 5, { colors: CAR, tags: ['traffic', 'parked'], price: 38000, sound: 'diesel' }),
  s('ev', 'Nordlys E', 'car', [1.86, 1.57, 4.5], 2.8, 1.6, 1950, 50, 7.4, 9.8, 1.05, .62, 5, { colors: CAR, tags: ['traffic', 'parked', 'electric'], price: 42000, sound: 'electric' }),
  s('sports', 'Lynvinge GT', 'car', [1.92, 1.27, 4.45], 2.58, 1.64, 1380, 78, 9.6, 11.5, 1.32, .58, 2, { colors: [0xb3161b, 0xe8b90f, 0x1147a0, 0x101214, 0xf0f1f2, 0x1f6b4a], tags: ['special'], price: 120000, sound: 'petrol' }),
  s('taxi', 'Havbris Taxi', 'car', [1.85, 1.62, 4.72], 2.76, 1.57, 1600, 54, 5.2, 9.5, 1.02, .6, 5, { colors: [0x15171a, 0xe9ebec, 0x15171a], tags: ['traffic', 'taxi'], price: 28000, sound: 'electric' }),
  s('police', 'Politi Patrulje', 'car', [1.92, 1.72, 4.8], 2.8, 1.62, 1850, 64, 7.8, 10.5, 1.18, .6, 5, { colors: [0xf2f4f5], tags: ['police', 'siren'], sound: 'diesel' }),
  s('ambulance', 'Ambulanse', 'van', [2.02, 2.7, 6.1], 3.75, 1.74, 3300, 46, 4.4, 8.6, .95, .6, 4, { colors: [0xf4c80a], tags: ['ambulance', 'siren'], sound: 'diesel' }),
  s('van', 'Fraktmann 2', 'van', [1.98, 2.0, 5.1], 3.1, 1.68, 1950, 46, 4.0, 8.6, .92, .6, 3, { colors: [0xf0f1f1, 0xf0f1f1, 0xdadcdd, 0x33373b, 0x1f3a5f, 0xc9a227], tags: ['traffic', 'parked'], price: 21000, sound: 'diesel' }),
  s('delivery', 'Fraktmann Høy', 'van', [2.05, 2.65, 6.0], 3.66, 1.74, 2600, 42, 3.4, 8.2, .9, .6, 3, { colors: [0xf0f1f1, 0xb51f24, 0x1c6e4a, 0x2458a6], tags: ['traffic', 'delivery'], price: 27000, sound: 'diesel' }),
  s('truck', 'Tungdrag 18', 'truck', [2.5, 3.6, 8.6], 4.9, 2.05, 9800, 30, 2.3, 6.6, .82, .6, 2, { colors: [0xe9ebec, 0xb3161b, 0x1f5a9c, 0xe07c1a], tags: ['traffic', 'delivery'], price: 60000, sound: 'diesel' }),
  s('bus', 'Bybuss', 'bus', [2.55, 3.1, 12.2], 6.1, 2.1, 12500, 25, 2.3, 6.2, .82, .72, 36, { colors: [0xe8611a, 0xe8611a, 0x1e6e8c], tags: ['traffic', 'bus'], price: 90000, sound: 'electric' }),
  s('motorcycle', 'Tordenskrall 700', 'motorcycle', [.8, 1.15, 2.15], 1.45, 0, 215, 66, 9.8, 10.5, 1.15, .5, 2, { colors: [0x15171a, 0xb3161b, 0x1f5a9c, 0xe07c1a], tags: ['traffic', 'parked', 'two'], price: 12000, sound: 'petrol' }),
  s('escooter', 'Elsparkesykkel', 'escooter', [.5, 1.2, 1.2], .92, 0, 28, 13.89, 4.2, 7.0, .92, .62, 1, { colors: [0x18c7a0, 0xffc21a, 0xff4f7b], tags: ['two', 'rental'], sound: 'electric' }),
  s('bicycle', 'Bysykkel', 'bicycle', [.6, 1.1, 1.75], 1.05, 0, 17, 9.5, 2.4, 5.5, .85, .6, 1, { colors: [0x2f7f4f, 0x1f5a9c, 0x222428, 0xc23b22], tags: ['two'], price: 400 }),
  s('motorboat', 'Skjærgård 21', 'boat', [2.35, 1.9, 6.4], 4, 0, 1250, 17, 3.8, 1.6, 1, .6, 5, { colors: [0xf2f3f1, 0xf2f3f1, 0x1f3a5f, 0x7d2a22], tags: ['boat'], price: 32000, sound: 'boat' }),
  s('rib', 'Brottsjø RIB', 'boat', [2.7, 1.9, 7.6], 4.6, 0, 1500, 25, 6.0, 1.8, 1, .62, 8, { colors: [0x2b2f34, 0xd9541e, 0x515a63], tags: ['boat'], price: 54000, sound: 'boat' }),
  s('sailboat', 'Seilbåt 34', 'boat', [3.3, 14.5, 10.4], 6, 0, 5200, 4.6, .7, .5, 1, .45, 6, { colors: [0xf2f3f1, 0xf2f3f1, 0x1c2f4a], tags: ['boat', 'moored'], price: 70000, sound: 'boat' }),
  s('fishingboat', 'Sjark', 'boat', [4.2, 6.5, 12.5], 7, 0, 21000, 6.2, .8, .5, 1, .45, 4, { colors: [0xf2f3f1, 0x1f5a9c, 0x2f6b4a, 0xa32a22], tags: ['boat', 'moored'], price: 85000, sound: 'boat' }),
  s('beffen', 'MF Fjordpus', 'ferry', [4.2, 5.2, 13.6], 8, 0, 26000, 5.2, .7, .6, 1, .5, 38, { colors: [0xd8451f], tags: ['ferry'], sound: 'boat' }),
  s('expressboat', 'MS Fjordpil', 'ferry', [10.4, 11.5, 38], 24, 0, 150000, 17.5, .8, .5, 1, .3, 290, { colors: [0xf2f3f1], tags: ['ferry'], sound: 'ship' }),
  s('carferry', 'MF Hjeltefjord', 'ferry', [17, 19, 106], 70, 0, 3000000, 8, .25, .2, 1, .2, 399, { colors: [0xf2f3f1], tags: ['ferry'], sound: 'ship' }),
  s('cruise', 'MS Nordkyn', 'ferry', [20, 32, 125], 80, 0, 11000000, 8, .2, .15, 1, .2, 600, { colors: [0x16181c], tags: ['ferry'], sound: 'ship' }),
  s('tallship', 'Barken Vestavind', 'ferry', [12.6, 48, 98], 60, 0, 1700000, 6, .15, .1, 1, .2, 150, { colors: [0xf4f4f0], tags: ['ferry', 'moored'], sound: 'ship' }),
  s('tram_front', 'Bybane, front', 'tram', [2.65, 3.6, 7], 1.85, 1.435, 11000, 22, 1.2, 1.8, 1, 0, 22, { colors: [0xe9edee], tags: ['rail'], sound: 'rail' }),
  s('tram_mid', 'Bybane, vogn', 'tram', [2.65, 3.6, 6.2], 1.85, 1.435, 9000, 22, 1.2, 1.8, 1, 0, 32, { colors: [0xe9edee], tags: ['rail'], sound: 'rail' }),
  s('tram_rear', 'Bybane, bak', 'tram', [2.65, 3.6, 7], 1.85, 1.435, 11000, 22, 1.2, 1.8, 1, 0, 22, { colors: [0xe9edee], tags: ['rail'], sound: 'rail' }),
  s('train_loco', 'Lok El 18', 'train', [2.95, 4.3, 18.5], 11, 1.435, 83000, 42, .8, 1, 1, 0, 1, { colors: [0xa91f24], tags: ['rail'], sound: 'rail' }),
  s('train_coach', 'Personvogn', 'train', [2.95, 4.1, 26], 18, 1.435, 45000, 42, .8, 1, 1, 0, 70, { colors: [0xa91f24], tags: ['rail'], sound: 'rail' }),
  s('train_emu', 'Lokaltog', 'train', [3.1, 4.2, 22], 15, 1.435, 55000, 44, 1, 1.2, 1, 0, 70, { colors: [0xd9dcde], tags: ['rail'], sound: 'rail' }),
  s('funicular', 'Fjellbanen', 'funicular', [2.5, 3.4, 13.2], 9, 1, 14000, 5, .5, .8, 1, 0, 90, { colors: [0xb3161b, 0x1b57a6], tags: ['rail'], sound: 'rail' }),
  s('gondola', 'Fjellheis', 'gondola', [2.5, 5.6, 4], 0, 0, 3500, 6.5, .5, .8, 1, 0, 45, { colors: [0xc6282b, 0x1b57a6], tags: ['cable'], sound: 'rail' }),
];
