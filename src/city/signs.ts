/** Fictional shop signs, painted into one atlas at start-up: long boards (about 10:1) and a square blade sign for each. */
import * as THREE from 'three';
export const SIGNS: [string, string, string, string][] = [   // name, letter colour, board colour, font
  ['Fjellheim Kaffe', '#f3e7cf', '#1f3a33', 'serif'], ['Nordnes Bakeri', '#fff', '#7a2b22', 'serif'], ['Regn & Sønn Paraplyer', '#f6d98a', '#16263f', 'serif'], ['Vågen Fisk', '#fff', '#1d4f73', 'sans-serif'], ['Skostredet Skomaker', '#e9dcc0', '#3a2417', 'serif'], ['Sju Fjell Sport', '#fff', '#c14a1e', 'sans-serif'], ['Kjøttbasaren Vin', '#efe2c6', '#4a1420', 'serif'], ['Ulla & Ull Garn', '#5b1d3a', '#efd9c8', 'serif'], ['Bybok', '#222', '#e8c44a', 'sans-serif'], ['Hansa Antikk', '#e8d6a8', '#20301f', 'serif'], ['Drops Kolonial', '#fff', '#2f6b4a', 'sans-serif'], ['Smau Bar', '#ffcf7a', '#17171a', 'sans-serif'], ['Fløyen Frisør', '#222', '#eef0ee', 'sans-serif'], ['Tårnet Apotek', '#fff', '#1e6a58', 'sans-serif'],
  ['Klippfisk & Co', '#13324a', '#dfe7ea', 'serif'], ['Lyskroken Interiør', '#333', '#efe6d6', 'serif'], ['Skillingsbollen', '#5a2e10', '#f0c98d', 'serif'], ['Sydvest Regntøy', '#1b1b1b', '#f0c419', 'sans-serif'], ['Pus & Pels', '#fff', '#5b4a7a', 'sans-serif'], ['Elektro Vest', '#fff', '#222f5b', 'sans-serif'], ['Nøstet Vinyl', '#f05a3c', '#151515', 'sans-serif'], ['Dram Vinbar', '#f1d9b0', '#2c1218', 'serif'], ['Blomster fra Ulriken', '#fff', '#3f7a43', 'serif'], ['Kalfaret Klær', '#1f1f1f', '#d8d2c4', 'sans-serif'], ['Nudelhuset Nord', '#fff', '#b3261e', 'sans-serif'], ['Sju Sorter Is', '#c2356b', '#fbe9ef', 'sans-serif'], ['Optiker Klarsyn', '#0f3d5c', '#e6f0f4', 'sans-serif'], ['Tide Reiser', '#fff', '#0e6f7c', 'sans-serif'],
];
/** Names of real places, used only by landmarks.ts. */
export const PLACES = ['BERGEN STASJON', 'FLØIBANEN', 'FISKETORGET', 'DEN NATIONALE SCENE', 'GRIEGHALLEN', 'BRYGGEN', 'FLØIEN', 'ULRIKEN 643'];
const S = 1024, CW = 512, CH = 48, SQ = 73;
export const signUv = (k: number, blade = false): [number, number, number, number] => { let x: number, y: number, w: number, h: number; if (blade) { x = k % 14 * SQ; y = 18 * CH + 4 + (k / 14 | 0) * SQ; w = h = SQ; } else { x = k % 2 * CW; y = (k >> 1) * CH; w = CW; h = CH; } return [(x + 1) / S, 1 - (y + h - 1) / S, (x + w - 1) / S, 1 - (y + 1) / S]; };
export function signTexture(): THREE.Texture {
  const c = document.createElement('canvas'); c.width = c.height = S; const g = c.getContext('2d')!; g.textAlign = 'center'; g.textBaseline = 'middle';
  SIGNS.forEach(([t, ink, bg, font], k) => {
    let x = k % 2 * CW, y = (k >> 1) * CH; g.fillStyle = bg; g.fillRect(x, y, CW, CH); g.strokeStyle = ink; g.globalAlpha = .55; g.strokeRect(x + 5, y + 5, CW - 10, CH - 10); g.globalAlpha = 1; g.fillStyle = ink; g.font = `${font === 'serif' ? 'bold ' : '600 '}30px ${font === 'serif' ? 'Georgia, "Times New Roman", serif' : 'Arial, Helvetica, sans-serif'}`; g.fillText(t, x + CW / 2, y + CH / 2 + 2, CW - 36);
    x = k % 14 * SQ; y = 18 * CH + 4 + (k / 14 | 0) * SQ; g.fillStyle = bg; g.fillRect(x, y, SQ, SQ); g.fillStyle = ink; g.beginPath(); g.arc(x + SQ / 2, y + SQ / 2, SQ * .42, 0, 7); g.lineWidth = 3; g.stroke(); g.font = `bold 40px ${font === 'serif' ? 'Georgia, serif' : 'Arial, sans-serif'}`; g.fillText(t[0], x + SQ / 2, y + SQ / 2 + 3); g.lineWidth = 1;
  });
  PLACES.forEach((t, i) => { const k = i + SIGNS.length, x = k % 2 * CW, y = (k >> 1) * CH; g.fillStyle = i === 5 ? '#5a1a14' : '#1d2b33'; g.fillRect(x, y, CW, CH); g.fillStyle = i === 5 ? '#e8c26a' : '#f3efe4'; g.font = '600 32px Arial, Helvetica, sans-serif'; g.fillText(t, x + CW / 2, y + CH / 2 + 2, CW - 30); });
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
