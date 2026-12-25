/** Poles, heads and glowing lamps for every signal, in three instanced meshes. */
import * as THREE from 'three';
import { applyEnv } from '../core/shading.ts';
import type { Ctx } from '../core/types.ts';
import { Strip } from './railview.ts';
import type { SignalPlan } from './signals.ts';
const ON = { red: [2.2, .08, .04], amber: [2, .85, .04], green: [.05, 1.5, .5] }, OFF = { red: [.09, .012, .01], amber: [.09, .05, .008], green: [.006, .07, .03] };
export class SignalView {
  private plan: SignalPlan; private lamps: THREE.InstancedMesh; private state: string[] = []; private posts: THREE.InstancedMesh; private tick = 0; private c = new THREE.Color(); private ctx: Ctx;
  constructor(ctx: Ctx, plan: SignalPlan) {
    this.ctx = ctx; this.plan = plan; const all = plan.junctions.flatMap(j => j.approaches), S = new Strip(), G = .16; S.box(0, 0, 0, .13, 3.5, .13, 0, .32);
    // the head faces the arriving driver: local +z looks back at them
    S.box(0, 2.42, .1, .44, 1.14, .04, 0, .5); S.box(0, 2.45, .13, .36, 1.08, .16, 0, .05); for (const y of [2.62, 2.96, 3.3]) S.box(0, y + .11, .26, .25, .02, .14, 0, .03); S.box(-.22, 1.95, 0, .2, .52, .2, 0, .05); S.box(.09, 1.02, 0, .1, .2, .13, 0, .95);
    void G; const mat = applyEnv(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .6, metalness: .2, side: THREE.DoubleSide }), ctx, { snow: .3, key: 'signal' }); this.posts = new THREE.InstancedMesh(S.geometry(), mat, all.length); this.posts.castShadow = true; this.posts.frustumCulled = false;
    const disc = new THREE.CircleGeometry(1, 14), lm = new THREE.MeshBasicMaterial({ toneMapped: true, color: 0xffffff }); this.lamps = new THREE.InstancedMesh(disc, lm, all.length * 5); this.lamps.frustumCulled = false; const m = new THREE.Matrix4(), q = new THREE.Matrix4(), W = ctx.world;
    all.forEach((a, i) => {
      const rot = Math.atan2(-a.dx, -a.dz), y = W.groundAt(a.px, a.pz, a.y + 1).y; m.makeRotationY(rot).setPosition(a.px, y - .05, a.pz); this.posts.setMatrixAt(i, m); W.addCollider({ x: a.px, z: a.pz, r: .13, y0: y - 1, y1: y + 3.6, tag: 'signal' });
      [3.3, 2.96, 2.62].forEach((h, k) => { q.makeScale(.112, .112, 1).setPosition(0, h, .215); this.lamps.setMatrixAt(i * 5 + k, q.premultiply(m)); }); [2.35, 2.1].forEach((h, k) => { q.makeRotationY(-Math.PI / 2).scale(new THREE.Vector3(.078, .078, 1)).setPosition(-.325, h, 0); this.lamps.setMatrixAt(i * 5 + 3 + k, q.premultiply(m)); });
    });
    ctx.scene.add(this.posts, this.lamps); this.update(true);
  }
  update(force = false) {
    if (this.tick++ % 6 && !force) return; const c = this.ctx.camera.position; let i = 0, dirty = false;
    for (const j of this.plan.junctions) { const l = [this.plan.phase(j, 0), this.plan.phase(j, 1)], far = !force && Math.hypot(j.approaches[0].x - c.x, j.approaches[0].z - c.z) > 900; for (const a of j.approaches) { const s = l[a.phase], walk = s === 'red' ? 'w' : 's', k = s + walk; if (!far && this.state[i] !== k) { this.state[i] = k; dirty = true; (['red', 'amber', 'green'] as const).forEach((n, h) => this.set(i * 5 + h, s === n ? ON[n] : OFF[n])); this.set(i * 5 + 3, walk === 'w' ? OFF.red : ON.red); this.set(i * 5 + 4, walk === 'w' ? ON.green : OFF.green); } i++; } }
    if (dirty) this.lamps.instanceColor!.needsUpdate = true;
  }
  private set(i: number, c: number[]) { this.lamps.setColorAt(i, this.c.setRGB(c[0], c[1], c[2])); }
}
