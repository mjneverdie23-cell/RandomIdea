/** Keyboard, mouse, gamepad and virtual (touch) input merged into named actions. Read state in update(); never add window listeners elsewhere for gameplay keys. */
export type Action = 'jump' | 'sprint' | 'enter' | 'interact' | 'handbrake' | 'horn' | 'attack' | 'aim' | 'camera' | 'lights' | 'map' | 'phone' | 'pause' | 'crouch' | 'radio' | 'lookback' | 'siren' | 'zoomin' | 'zoomout' | 'speedlock';
const KEYS: Record<string, Action> = {
  Space: 'jump', ShiftLeft: 'sprint', ShiftRight: 'sprint', KeyF: 'enter', KeyE: 'interact', KeyH: 'horn', KeyV: 'camera', KeyL: 'lights', KeyM: 'map', KeyP: 'phone', ArrowUp: 'phone',
  Escape: 'pause', KeyC: 'lookback', ControlLeft: 'crouch', KeyR: 'radio', KeyG: 'siren', KeyT: 'speedlock', Equal: 'zoomin', Minus: 'zoomout',
};
const PAD: Partial<Record<number, Action>> = { 0: 'jump', 1: 'interact', 2: 'attack', 3: 'enter', 4: 'lookback', 5: 'handbrake', 8: 'map', 9: 'pause', 10: 'horn', 11: 'camera', 12: 'phone', 13: 'lights' };
export class Input {
  /** -1..1; x = right, y = forward. In vehicles: x = steer, y = throttle/brake. */
  move = { x: 0, y: 0 };
  /** Look delta this frame, radians-ish (already scaled by pixels); consumed by the camera. */
  look = { x: 0, y: 0 };
  wheel = 0; keys = new Set<string>(); locked = false;
  /** Touch UI and tests write here: axes persist until changed. */
  virtual = { x: 0, y: 0, lookX: 0, lookY: 0, down: new Set<Action>() };
  enabled = true;
  private down = new Set<Action>(); private prev = new Set<Action>(); private mdx = 0; private mdy = 0; private wh = 0; private mouse = new Set<number>(); private taps = new Set<Action>();
  el: HTMLElement;
  constructor(el: HTMLElement) {
    this.el = el;
    addEventListener('keydown', e => { if ((e.target as HTMLElement)?.closest?.('input,textarea,select')) return; if (['Space', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'Tab'].includes(e.code)) e.preventDefault(); if (!e.repeat) { this.keys.add(e.code); const a = KEYS[e.code]; if (a) this.taps.add(a); } });
    addEventListener('keyup', e => this.keys.delete(e.code));
    addEventListener('blur', () => { this.keys.clear(); this.mouse.clear(); });
    el.addEventListener('mousedown', e => { this.mouse.add(e.button); });
    addEventListener('mouseup', e => this.mouse.delete(e.button));
    el.addEventListener('contextmenu', e => e.preventDefault());
    document.addEventListener('pointerlockchange', () => { this.locked = document.pointerLockElement === el; });
    document.addEventListener('mousemove', e => { if (this.locked || (this.mouse.size && e.buttons)) { this.mdx += e.movementX; this.mdy += e.movementY; } });
    el.addEventListener('wheel', e => { this.wh += Math.sign(e.deltaY); }, { passive: true });
  }
  lock() { try { (this.el.requestPointerLock as any)?.()?.catch?.(() => {}); } catch { /* sandboxed */ } }
  unlock() { if (document.pointerLockElement) document.exitPointerLock(); }
  /** Called once per frame by the engine, before systems update. */
  poll() {
    this.prev = this.down; const d = this.down = new Set<Action>(this.taps); this.taps.clear(); const k = this.keys, v = this.virtual;
    for (const c of k) { const a = KEYS[c]; if (a) d.add(a); }
    if (k.has('Space')) d.add('handbrake'); if (this.mouse.has(0) && this.locked) d.add('attack'); if (this.mouse.has(2)) d.add('aim');
    let x = (k.has('KeyD') || k.has('ArrowRight') ? 1 : 0) - (k.has('KeyA') || k.has('ArrowLeft') ? 1 : 0), y = (k.has('KeyW') ? 1 : 0) - (k.has('KeyS') || k.has('ArrowDown') ? 1 : 0);
    let lx = this.mdx * 0.0022, ly = this.mdy * 0.0022;
    for (const g of navigator.getGamepads?.() ?? []) if (g?.connected) {
      const dz = (n: number) => Math.abs(n) < .16 ? 0 : n; x += dz(g.axes[0] ?? 0); y -= dz(g.axes[1] ?? 0); y += (g.buttons[7]?.value ?? 0) - (g.buttons[6]?.value ?? 0);
      lx += dz(g.axes[2] ?? 0) * .045; ly += dz(g.axes[3] ?? 0) * .03; g.buttons.forEach((b, i) => { const a = PAD[i]; if (b.pressed && a) d.add(a); }); if (g.buttons[10]?.pressed) d.add('sprint'); break;
    }
    x += v.x; y += v.y; lx += v.lookX; ly += v.lookY; v.lookX = v.lookY = 0; for (const a of v.down) d.add(a);
    const c = (n: number) => Math.max(-1, Math.min(1, n)); this.move.x = c(x); this.move.y = c(y); this.look.x = lx; this.look.y = ly; this.wheel = this.wh; this.mdx = this.mdy = this.wh = 0;
    if (!this.enabled) { this.move.x = this.move.y = this.look.x = this.look.y = 0; for (const a of [...d]) if (!['pause', 'map', 'phone'].includes(a)) d.delete(a); }
  }
  held(a: Action) { return this.down.has(a); }
  pressed(a: Action) { return this.down.has(a) && !this.prev.has(a); }
  released(a: Action) { return !this.down.has(a) && this.prev.has(a); }
}
