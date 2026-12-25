/** The menu page "Play together": who is here, how to invite, your name and look. */
import * as THREE from 'three';
import type { Ctx } from '../core/types.ts';
import type { Figure } from '../people/figure.ts';
import { attr, button, h } from '../ui/dom.ts';
import { tr } from '../ui/i18n.ts';
import type { Friend } from './friend.ts';
import { MAX_NAME } from './proto.ts';

export interface Host { ctx: Ctx; status: 'off' | 'connecting' | 'on'; friends(): Friend[]; describe(f: Friend): string; action(f: Friend): { label: string; run(): void } | null; name: string; hint: string; setName(n: string): void; look: number; setLook(n: number): void; online: boolean; setOnline(on: boolean): void }
export function page(body: HTMLElement, H: Host) {
  const lead = h('p', 'lead', body), list = h('div', 'nfr', body); let key = '\0', t = 0;
  const draw = () => {
    const L = H.friends(), text = !H.online ? 'You are hidden from others. Turn this on again to play together.' : H.status === 'off' ? 'Playing together works when the game is open on its claude.ai page and you are signed in.' : H.status === 'connecting' ? 'Looking for your friends…' : L.length ? 'You share the city, the weather, the traffic and the trams. Passers-by are your own.' : 'Nobody else is here yet. Press Share above the game, invite your friend, and ask them to open the link. You meet in the city as soon as you both play.';
    const rows = L.map(f => ({ f, name: f.name, s: H.describe(f), a: H.action(f) })), k = JSON.stringify([text, rows.map(r => [r.f.peer, r.name, r.s, r.a?.label, r.f.color])]); if (k === key) return; key = k; lead.textContent = tr(text);
    list.replaceChildren(...rows.map(r => { const e = h('div', 'nrow'), i = h('i', '', e), d = h('div', '', e), b = document.createElement('b'), s = document.createElement('span'); i.style.setProperty('--c', r.f.color); b.textContent = r.name; s.textContent = r.s; d.append(b, s); if (r.a) button(r.a.label, e, r.a.run, 'btn main'); return e; }));
  };
  draw(); h('h3', '', body, 'You'); const me = h('div', 'nme', body), left = h('div', '', me), cv = h('canvas', '', left), nl = h('div', 'nl', left), nf = h('div', 'nf', me), lab = h('label', '', nf, 'Name your friends see'), inp = h('input', 'nin', lab); inp.type = 'text'; inp.maxLength = MAX_NAME; inp.value = H.name; inp.placeholder = H.hint; inp.autocomplete = 'off'; inp.addEventListener('change', () => { H.setName(inp.value); inp.value = H.name; }); inp.addEventListener('blur', () => { if (inp.value !== H.name) { H.setName(inp.value); inp.value = H.name; } });
  const looks = H.ctx.people.looks ?? [], pv = looks.length ? new Preview(H.ctx, cv) : null; if (!pv) left.remove(); const step = (d: number) => { const i = Math.max(0, looks.indexOf(H.look)); H.setLook(looks[(i + d + looks.length) % looks.length]); pv!.set(H.look); }; if (pv) { pv.set(H.look); attr(button('Previous', nl, () => step(-1)), 'aria-label', 'Previous look'); attr(button('Next', nl, () => step(1)), 'aria-label', 'Next look'); }
  const on = h('button', 'btn', nf); on.type = 'button'; const lbl = h('span', '', on), show = () => { lbl.textContent = tr(H.online ? 'Others can see me: on' : 'Others can see me: off'); on.setAttribute('aria-pressed', String(H.online)); }; show(); on.addEventListener('click', () => { H.setOnline(!H.online); show(); draw(); });
  h('p', 'note', body, 'Press F at a friend\'s car to ride along.');
  const live = setInterval(() => { if (!body.contains(list)) { clearInterval(live); pv?.dispose(); return; } if (t++ % 4 === 0) draw(); pv?.draw(); }, 90);
}
/** A small turning figure, drawn with the game's own renderer. */
class Preview {
  private ctx: Ctx; private g: CanvasRenderingContext2D; private rt = new THREE.WebGLRenderTarget(152, 240, { samples: 4 }); private scene = new THREE.Scene(); private cam = new THREE.PerspectiveCamera(26, 152 / 240, .1, 20); private o: THREE.Object3D | null = null; private px = new Uint8Array(152 * 240 * 4); private img: ImageData; private lut = Uint8ClampedArray.from({ length: 256 }, (_, i) => 255 * Math.min(1, 1.25 * i / 255) ** (1 / 2.2)); private last = performance.now();
  constructor(ctx: Ctx, cv: HTMLCanvasElement) { this.ctx = ctx; cv.width = 152; cv.height = 240; this.g = cv.getContext('2d')!; this.img = this.g.createImageData(152, 240); const s = new THREE.DirectionalLight(0xfff0dc, 2.6); s.position.set(-2, 3, -4); this.scene.add(s, new THREE.HemisphereLight(0xcfe0ea, 0x4a4238, 1.7)); this.cam.position.set(0, 1.12, -4.4); this.cam.lookAt(0, .92, 0); }
  set(look: number) { this.clear(); const o = this.o = this.ctx.people.createFigure(look); o.rotation.y = .35; this.scene.add(o); (o.userData.figure as Figure | undefined)?.play('idle'); }
  draw() {
    const o = this.o, R = this.ctx.renderer; if (!o) return; const now = performance.now(), dt = Math.min(.2, (now - this.last) / 1000); this.last = now; o.rotation.y += dt * .5; (o.userData.figure as Figure | undefined)?.update(dt); const col = R.getClearColor(new THREE.Color()), a = R.getClearAlpha(), rt = R.getRenderTarget(), sh = R.shadowMap.autoUpdate;
    R.shadowMap.autoUpdate = false; R.setRenderTarget(this.rt); R.setClearColor(0, 0); R.clear(); R.render(this.scene, this.cam); R.readRenderTargetPixels(this.rt, 0, 0, 152, 240, this.px); R.setRenderTarget(rt); R.setClearColor(col, a); R.shadowMap.autoUpdate = sh; const D = this.img.data, P = this.px, W = 152 * 4; for (let y = 0; y < 240; y++) for (let x = 0; x < W; x += 4) { const i = (239 - y) * W + x, j = y * W + x; D[i] = this.lut[P[j]]; D[i + 1] = this.lut[P[j + 1]]; D[i + 2] = this.lut[P[j + 2]]; D[i + 3] = P[j + 3]; } this.g.putImageData(this.img, 0, 0);
  }
  private clear() { if (this.o) { (this.o.userData.figure as Figure | undefined)?.dispose(); this.o.removeFromParent(); this.o = null; } }
  dispose() { this.clear(); this.rt.dispose(); }
}
