/** Sun shadow box that follows the camera, and the small pool of real lamps at night. */
import * as THREE from 'three';
import type { Ctx } from '../core/types.ts';

export class SunShadow {
  light = new THREE.DirectionalLight(0xffffff, 3); radius: number;
  private f = new THREE.Vector3(); private c = new THREE.Vector3(); private x = new THREE.Vector3(); private y = new THREE.Vector3();
  constructor(ctx: Ctx) {
    const q = ctx.settings.quality, L = this.light, s = L.shadow; this.radius = q === 'medium' ? 110 : 160; L.castShadow = ctx.settings.shadows;
    const n = q === 'ultra' ? 4096 : 2048; s.mapSize.set(n, n); s.camera.left = s.camera.bottom = -this.radius; s.camera.right = s.camera.top = this.radius; s.camera.near = 1; s.camera.far = 1100; s.bias = -.0004; s.normalBias = .06; s.radius = 1.6; s.camera.updateProjectionMatrix();
    ctx.scene.add(L, L.target); L.name = 'sun';
  }
  /** Centre the box ahead of the camera and snap it to whole texels so edges do not crawl. */
  fit(ctx: Ctx, dir: THREE.Vector3) {
    const cam = ctx.camera, L = this.light, r = this.radius; this.f.set(0, 0, -1).applyQuaternion(cam.quaternion); this.f.y = 0; if (this.f.lengthSq() > 1e-4) this.f.normalize();
    const gy = ctx.world.heightAt(cam.position.x, cam.position.z), hi = Math.max(0, Math.min(1, (cam.position.y - gy - 30) / 200)); this.c.copy(cam.position).addScaledVector(this.f, r * (.55 + hi * .4)); this.c.y = Math.min(cam.position.y, Math.max(gy, ctx.world.heightAt(this.c.x, this.c.z)) + 20);
    const up = Math.abs(dir.y) > .99 ? this.y.set(1, 0, 0) : this.y.set(0, 1, 0); this.x.crossVectors(up, dir).normalize(); this.y.crossVectors(dir, this.x).normalize();
    const tx = 2 * r / L.shadow.mapSize.x, px = this.c.dot(this.x), py = this.c.dot(this.y); this.c.addScaledVector(this.x, Math.round(px / tx) * tx - px).addScaledVector(this.y, Math.round(py / tx) * tx - py);
    L.target.position.copy(this.c); L.position.copy(this.c).addScaledVector(dir, 550); L.updateMatrixWorld(); L.target.updateMatrixWorld();
  }
}

interface Lamp { x: number; y: number; z: number; c: THREE.Color; r: number }
/** Static lamps in a grid; the nearest few get a real point light after dark. The number of lights never changes, so no shader is rebuilt. */
export class Lamps {
  private grid = new Map<number, Lamp[]>(); private pool: { l: THREE.PointLight; lamp: Lamp | null; k: number }[] = []; private wait = 0; private best: { l: Lamp; d: number }[] = []; count = 0;
  constructor(ctx: Ctx) { const n = { low: 0, medium: 4, high: 8, ultra: 10 }[ctx.settings.quality]; for (let i = 0; i < n; i++) { const l = new THREE.PointLight(0xffffff, 0, 20, 1.6); l.name = 'lamp'; l.position.set(0, -500, 0); ctx.scene.add(l); this.pool.push({ l, lamp: null, k: 0 }); } }
  private key(x: number, z: number) { return Math.floor(x / 40) * 4096 + Math.floor(z / 40); }
  add(x: number, y: number, z: number, color = 0xffc98a, radius = 16) { const k = this.key(x, z), a = this.grid.get(k); const l = { x, y, z, c: new THREE.Color(color), r: radius }; a ? a.push(l) : this.grid.set(k, [l]); this.count++; }
  update(dt: number, ctx: Ctx, night: number) {
    if (!this.pool.length) return; const on = Math.max(0, Math.min(1, (night - .25) * 2)), c = ctx.camera.position;
    if (on > 0 && (this.wait -= dt) < 0) {
      this.wait = .3; const B = this.best; B.length = 0; const fx = -ctx.camera.matrixWorld.elements[8], fz = -ctx.camera.matrixWorld.elements[10], px = c.x + fx * 10, pz = c.z + fz * 10;
      for (let i = -2; i <= 2; i++) for (let j = -2; j <= 2; j++) for (const l of this.grid.get(this.key(px + i * 40, pz + j * 40)) ?? []) { const d = (l.x - px) ** 2 + (l.z - pz) ** 2 + (l.y - c.y) ** 2 * .5; if (d < 6400) B.push({ l, d }); }
      B.sort((a, b) => a.d - b.d); B.length = Math.min(B.length, this.pool.length); const want = new Set(B.map(b => b.l)); for (const p of this.pool) if (p.lamp && want.has(p.lamp)) want.delete(p.lamp); else if (p.lamp && p.k <= 0) p.lamp = null; const rest = [...want];
      for (const p of this.pool) { const keep = p.lamp && B.some(b => b.l === p.lamp); if (!keep && p.k <= .01) { p.lamp = rest.pop() ?? null; } p.l.userData.on = p.lamp && B.some(b => b.l === p.lamp); }
    }
    for (const p of this.pool) { const t = on > 0 && p.lamp && p.l.userData.on ? 1 : 0; p.k += Math.max(-dt * 3, Math.min(dt * 3, t - p.k)); if (p.lamp) { p.l.position.set(p.lamp.x, p.lamp.y, p.lamp.z); p.l.color.copy(p.lamp.c); p.l.distance = p.lamp.r * 1.6; } p.l.intensity = p.lamp ? p.k * on * p.lamp.r * 1.1 : 0; }
  }
}
