import type { Events } from './types.ts';
type H<K extends keyof Events> = (e: Events[K]) => void;
export class Bus {
  private m = new Map<string, Set<Function>>();
  on<K extends keyof Events>(k: K, h: H<K>): () => void { let s = this.m.get(k); if (!s) this.m.set(k, s = new Set()); s.add(h); return () => s!.delete(h); }
  emit<K extends keyof Events>(k: K, e: Events[K]) { const s = this.m.get(k); if (s) for (const h of [...s]) try { h(e); } catch (err) { console.error(`bus handler for ${k}`, err); } }
}
