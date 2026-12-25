/** The line between players: the artifact page's own room when claude.ai hosts the game, or other tabs of this browser with ?net=local (development and tests). */
export interface Sender { peer: string; by: string | null; isMe: boolean; sameTab: boolean; kind: 'viewer' | 'agent'; guest: boolean }
export interface Peer extends Sender { presence: Readonly<Record<string, unknown>>; updatedAt: number }
export interface Change { peers: readonly Peer[]; joined: readonly Peer[]; left: readonly Peer[]; updated: readonly Peer[] }
type Err = (e: { code: string; message: string }) => void;
export interface Room { peers(): readonly Peer[]; presence(patch: Record<string, unknown>): Promise<void>; onPeers(f: (c: Change) => void, e?: Err): () => void; connected(): boolean }
interface User { me(): Promise<{ id: string | null; name: string; color: string }>; profiles(ids: string[]): Promise<Record<string, { name: string }>> }
export interface Line { room: Room; me: { id: string | null; name: string; color: string }; names(ids: string[]): Promise<Record<string, string>> }

export const hosted = () => typeof (globalThis as any).claude?.use === 'function';
export async function connect(local: boolean): Promise<Line | null> {
  if (local) return { room: new LocalRoom(), me: { id: null, name: '', color: '' }, names: async () => ({}) };
  if (!hosted()) return null; const use = (n: string) => (globalThis as any).claude.use(n).catch(() => null) as Promise<any>, [room, user] = await Promise.all([use('room') as Promise<Room | null>, use('user') as Promise<User | null>]); if (!room) return null;
  const me = await user?.me().catch(() => null) ?? null;
  return { room, me: { id: me?.id ?? null, name: me?.name ?? '', color: me?.color ?? '' }, names: async ids => { const p = ids.length ? await user?.profiles(ids).catch(() => null) : null, o: Record<string, string> = {}; for (const i of ids) o[i] = p?.[i]?.name ?? ''; return o; } };
}
/** Same calls as the hosted room, over BroadcastChannel. */
export class LocalRoom implements Room {
  private ch: BroadcastChannel; private me: string; private all = new Map<string, Peer>(); private f: ((c: Change) => void)[] = []; private seen = new Map<string, number>(); private gone = false;
  constructor(name = 'bergen-room') {
    this.me = Math.random().toString(36).slice(2, 12); this.set(this.me, {}); this.ch = new BroadcastChannel(name);
    this.ch.onmessage = e => { const { from, p, bye } = e.data ?? {}; if (typeof from !== 'string' || from === this.me) return; if (bye) return this.drop(from); const fresh = !this.all.has(from); this.set(from, p ?? {}); if (fresh) this.post(); };
    addEventListener('pagehide', () => { if (this.gone) return; this.ch.postMessage({ from: this.me, bye: true }); this.ch.close(); this.gone = true; }); this.post(); setInterval(() => { this.post(); for (const [k, t] of this.seen) if (k !== this.me && Date.now() - t > 40000) this.drop(k); }, 3000);
  }
  private post() { if (!this.gone) this.ch.postMessage({ from: this.me, p: this.all.get(this.me)!.presence }); }
  private set(k: string, p: Record<string, unknown>) { const was = this.all.get(k), q: Peer = { peer: k, by: null, isMe: k === this.me, sameTab: k === this.me, kind: 'viewer', guest: false, presence: p, updatedAt: Date.now() }; this.all.set(k, q); this.seen.set(k, Date.now()); this.tell(was ? [] : [q], [], was ? [q] : []); }
  private drop(k: string) { const q = this.all.get(k); this.seen.delete(k); if (q && this.all.delete(k)) this.tell([], [q], []); }
  private tell(joined: Peer[], left: Peer[], updated: Peer[]) { const c: Change = { peers: this.peers(), joined, left, updated }; for (const f of this.f) f(c); }
  peers() { return [...this.all.values()]; }
  connected() { return true; }
  async presence(patch: Record<string, unknown>) { const p = { ...this.all.get(this.me)!.presence, ...patch }; for (const k in p) if (p[k] === null) delete p[k]; const s = JSON.stringify(p); if (new TextEncoder().encode(s).length > 4096) throw { code: 'invalid_argument', message: 'over 4 KiB' }; this.set(this.me, JSON.parse(s)); this.post(); }
  onPeers(f: (c: Change) => void) { queueMicrotask(() => f({ peers: this.peers(), joined: this.peers(), left: [], updated: [] })); this.f.push(f); return () => { this.f = this.f.filter(g => g !== f); }; }
}
