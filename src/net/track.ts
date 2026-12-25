/** Smooth motion from a few updates a second: a short delay, curves between known poses, a careful guess when one is late. Pure logic. */
export interface Pose { x: number; y: number; z: number; vx: number; vy: number; vz: number; h: number; pitch: number; roll: number; speed: number }
interface Key extends Pose { t: number }
const turn = (a: number, b: number, k: number) => a + Math.atan2(Math.sin(b - a), Math.cos(b - a)) * k;
export const pose = (): Pose => ({ x: 0, y: 0, z: 0, vx: 0, vy: 0, vz: 0, h: 0, pitch: 0, roll: 0, speed: 0 });

/** Maps the sender's clock to ours. The quickest arrivals show the true offset; the rest show how much delay is needed. */
export class Sync {
  private off = NaN; private late = .05; private last = -1; private gap = .08; /** seconds behind the sender */ delay = .15;
  hear(sent: number, now: number) {
    const o = now - sent / 1000; if (!isFinite(this.off) || Math.abs(o - this.off) > 5) { this.off = o; this.late = .05; } else if (o < this.off) this.off += (o - this.off) * .5; else this.off += Math.min(o - this.off, .0004);
    this.late = Math.max(o - this.off, this.late * .985); if (this.last > 0) { const g = sent / 1000 - this.last; if (g > 0 && g < .6) this.gap += (g - this.gap) * .1; } this.last = sent / 1000;
    const want = Math.max(.1, Math.min(.5, this.gap * 1.25 + this.late)); this.delay += Math.max(-.004, Math.min(.03, want - this.delay));
  }
  /** The moment on the sender's clock (seconds) to show now. */
  at(now: number) { return now - this.off - this.delay; }
  get ok() { return isFinite(this.off); }
}
export class Track {
  private k: Key[] = []; /** longest guess past the last known pose */ static GUESS = .3;
  get last(): Pose | null { return this.k[this.k.length - 1] ?? null; }
  push(t: number, p: Pose) {
    t /= 1000; const l = this.k[this.k.length - 1]; if (l && t <= l.t) return; if (l && t - l.t > 1.2) this.k.length = 0;      // a long silence: do not glide across it
    this.k.push({ t, x: p.x, y: p.y, z: p.z, vx: p.vx, vy: p.vy, vz: p.vz, h: p.h, pitch: p.pitch, roll: p.roll, speed: p.speed }); if (this.k.length > 24) this.k.shift();
  }
  clear() { this.k.length = 0; }
  /** Pose at time t on the sender's clock. False when nothing is known. */
  at(t: number, o: Pose): boolean {
    const K = this.k, n = K.length; if (!n) return false; let i = n - 1; while (i > 0 && K[i].t > t) i--; const a = K[i], b = K[i + 1];
    if (!b || t <= a.t) {      // before the first or after the last one
      const e = t > a.t ? Math.min(Track.GUESS, t - a.t) : 0; o.x = a.x + a.vx * e; o.y = a.y + (Math.abs(a.vy) < 6 ? a.vy * e : 0); o.z = a.z + a.vz * e; o.vx = a.vx; o.vy = a.vy; o.vz = a.vz; o.h = a.h; o.pitch = a.pitch; o.roll = a.roll; o.speed = a.speed; return true;
    }
    const d = b.t - a.t, u = (t - a.t) / d, gap = Math.hypot(b.x - a.x, b.y - a.y, b.z - a.z), vmax = Math.max(Math.hypot(a.vx, a.vy, a.vz), Math.hypot(b.vx, b.vy, b.vz));
    if (gap > 6 + vmax * d * 3) { const s = u < .5 ? a : b; Object.assign(o, s); return true; }      // teleported
    if (d < .5) { const u2 = u * u, u3 = u2 * u, h1 = 2 * u3 - 3 * u2 + 1, h2 = u3 - 2 * u2 + u, h3 = 1 - h1, h4 = u3 - u2; o.x = h1 * a.x + h2 * d * a.vx + h3 * b.x + h4 * d * b.vx; o.z = h1 * a.z + h2 * d * a.vz + h3 * b.z + h4 * d * b.vz; } else { o.x = a.x + (b.x - a.x) * u; o.z = a.z + (b.z - a.z) * u; }
    o.y = a.y + (b.y - a.y) * u; o.vx = a.vx + (b.vx - a.vx) * u; o.vy = a.vy + (b.vy - a.vy) * u; o.vz = a.vz + (b.vz - a.vz) * u; o.h = turn(a.h, b.h, u); o.pitch = turn(a.pitch, b.pitch, u); o.roll = turn(a.roll, b.roll, u); o.speed = a.speed + (b.speed - a.speed) * u; return true;
  }
}
