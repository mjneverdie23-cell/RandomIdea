import { fetchAsset } from '../core/assets.ts';
import css from './style.css?inline';
import { ICONS } from './icons.ts';
import { langVersion, tr } from './i18n.ts';

export function h<K extends keyof HTMLElementTagNameMap>(tag: K, cls = '', parent?: Element | null, text?: string): HTMLElementTagNameMap[K] {
  const e = document.createElement(tag); if (cls) e.className = cls; if (text !== undefined) { e.textContent = tr(text); if (text) (e as any).src0 = text; } parent?.appendChild(e); return e;
}
/** Attribute text that follows the language. */
export function attr(e: Element, name: 'aria-label' | 'title' | 'placeholder', text: string) { e.setAttribute(name, tr(text)); ((e as any).srcA ??= {})[name] = text; }
/** Redo every fixed text after a language change. */
export function retranslate(root: Element) { for (const e of root.querySelectorAll('*') as any) { if (e.src0 && e.firstChild?.nodeType === 3) e.firstChild.nodeValue = tr(e.src0); if (e.srcA) for (const k in e.srcA) e.setAttribute(k, tr(e.srcA[k])); } }
export function icon(name: string, parent?: Element | null, cls = 'ic'): SVGSVGElement {
  const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'), p = document.createElementNS('http://www.w3.org/2000/svg', 'path'); s.setAttribute('viewBox', '0 0 24 24'); s.setAttribute('class', cls); s.setAttribute('aria-hidden', 'true'); p.setAttribute('fill-rule', 'evenodd'); p.setAttribute('d', ICONS[name] ?? ICONS.pin); s.appendChild(p); parent?.appendChild(s); return s;
}
export const setIcon = (s: SVGSVGElement, name: string) => { if (s.dataset.i !== name) { s.dataset.i = name; s.firstElementChild!.setAttribute('d', ICONS[name] ?? ICONS.pin); } };
/** Text node wrapper that touches the DOM only when the value changes. */
export class Txt { private v = '\0'; private l = 0; el: HTMLElement; constructor(el: HTMLElement) { this.el = el; } set(v: string) { if (v !== this.v || this.l !== langVersion()) { this.v = v; this.l = langVersion(); this.el.textContent = tr(v); } } }
/** Class toggle that touches the DOM only on change. */
export class Flag { private v: boolean | null = null; el: Element; cls: string; constructor(el: Element, cls = 'on') { this.el = el; this.cls = cls; } set(v: boolean) { if (v !== this.v) { this.v = v; this.el.classList.toggle(this.cls, v); } } get on() { return !!this.v; } }
export class Num { private v = NaN; el: HTMLElement | SVGElement; prop: string; unit: string; q: number; constructor(el: HTMLElement | SVGElement, prop: string, unit = '', q = 1) { this.el = el; this.prop = prop; this.unit = unit; this.q = q; } set(v: number) { const r = Math.round(v / this.q) * this.q; if (r !== this.v) { this.v = r; this.el.style.setProperty(this.prop, +r.toFixed(3) + this.unit); } } }

export function button(label: string, parent: Element | null, run: () => void, cls = 'btn', ic?: string): HTMLButtonElement {
  const b = h('button', cls, parent); b.type = 'button'; if (ic) icon(ic, b); h('span', '', b, label); b.addEventListener('click', e => { e.stopPropagation(); run(); }); return b;
}
export const kr = (n: number) => 'kr ' + Math.round(n).toLocaleString('nb-NO').replace(/[\u00a0\u202f]/g, '\u2009');
export const clock = (hr: number) => { const m = Math.floor((hr % 24 + 24) % 24 * 60); return String(m / 60 | 0).padStart(2, '0') + ':' + String(m % 60).padStart(2, '0'); };
export const dist = (m: number) => m < 1000 ? `${m < 100 ? Math.round(m) : Math.round(m / 10) * 10} m` : `${(m / 1000).toFixed(1)} km`;
export const mmss = (s: number) => { s = Math.max(0, Math.ceil(s)); return `${s / 60 | 0}:${String(s % 60).padStart(2, '0')}`; };

/** localStorage that never throws (sandboxed frames) and falls back to memory. */
const mem = new Map<string, string>();
export const store = {
  ok: true,
  get(k: string): string | null { try { return localStorage.getItem('bergen.' + k) ?? mem.get(k) ?? null; } catch { this.ok = false; return mem.get(k) ?? null; } },
  set(k: string, v: string) { mem.set(k, v); try { localStorage.setItem('bergen.' + k, v); } catch { this.ok = false; } },
  del(k: string) { mem.delete(k); try { localStorage.removeItem('bergen.' + k); } catch { this.ok = false; } },
  json<T>(k: string): T | null { try { return JSON.parse(this.get(k) ?? 'null'); } catch { return null; } },
};
export function initStyle() {
  const s = document.createElement('style'); s.textContent = css; document.head.appendChild(s);
  fetchAsset('textures/ui/archivo.woff2').then(b => new FontFace('Archivo', b, { weight: '100 900', stretch: '62% 125%' }).load()).then(f => { (document.fonts as any).add(f); }).catch(() => { /* system font fallback */ });
}
