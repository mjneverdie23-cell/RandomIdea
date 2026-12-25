/** One animated person as a scene object: the rigged avatar when loaded, a simple jointed stand-in before that. */
import * as THREE from 'three';
import type { Ctx } from '../core/types.ts';
import { applyEnv } from '../core/shading.ts';
import { NB, type Avatar, type Library } from './avatars.ts';

export type Clip = 'idle' | 'idle2' | 'idle3' | 'walk' | 'run' | 'sprint' | 'jump' | 'fall' | 'sit' | 'drive' | 'ride' | 'scooter' | 'swim' | 'tread' | 'punch' | 'punch2' | 'hit' | 'knock' | 'lie' | 'getup' | 'talk' | 'talk2' | 'phone' | 'photo' | 'umbrella' | 'aim' | 'shoot' | 'hands' | 'wait' | 'cower';
export interface Figure {
  object: THREE.Group;
  /** Hand socket (weapon, phone); may be null on stand-ins. */
  hand: THREE.Object3D | null;
  play(c: Clip, o?: { fade?: number; rate?: number; restart?: boolean }): void;
  /** Clip for the arms and chest only, on top of the main one; null fades it out. */
  layer(c: Clip | null): void;
  readonly clip: Clip; duration(c: Clip): number;
  /** Extra pitch for the upper body when aiming, radians. */
  aimPitch: number;
  update(dt: number): void; dispose(): void;
}
/** Ground speed (m/s) at which each gait clip was made; playback rate = speed / this. */
export const GAIT: Partial<Record<Clip, number>> = { walk: 1.4, run: 3.075, sprint: 5.84 };
export const ONCE = new Set<Clip>(['jump', 'punch', 'punch2', 'hit', 'knock', 'getup', 'shoot']);

export function standIn(shirt = 0xc8402c, trousers = 0x2b3140, skin = 0xd9a583): Figure {
  const g = new THREE.Group(), mat = (c: number) => new THREE.MeshStandardMaterial({ color: c, roughness: .85 }), S = mat(shirt), T = mat(trousers), K = mat(skin), H = mat(0x3a2a1c);
  const part = (r: number, l: number, m: THREE.Material, parent: THREE.Object3D, x: number, y: number, down = true) => { const j = new THREE.Group(); j.position.set(x, y, 0); const me = new THREE.Mesh(new THREE.CapsuleGeometry(r, l, 3, 8), m); me.position.y = down ? -(l / 2 + r * .4) : l / 2; me.castShadow = true; j.add(me); parent.add(j); return j; };
  const body = new THREE.Group(); g.add(body); const hip = new THREE.Group(); hip.position.y = .94; body.add(hip);
  const chest = part(.165, .38, S, hip, 0, .05, false), head = new THREE.Mesh(new THREE.SphereGeometry(.115, 14, 10), K); head.position.y = .72; head.scale.y = 1.2; head.castShadow = true; chest.add(head);
  const hair = new THREE.Mesh(new THREE.SphereGeometry(.122, 14, 8, 0, 6.3, 0, 1.7), H); hair.position.set(0, .745, .015); chest.add(hair);
  const armL = part(.052, .24, S, chest, -.225, .46), armR = part(.052, .24, S, chest, .225, .46), foreL = part(.043, .22, K, armL, 0, -.28), foreR = part(.043, .22, K, armR, 0, -.28);
  const legL = part(.078, .34, T, hip, -.095, 0), legR = part(.078, .34, T, hip, .095, 0), shinL = part(.058, .36, T, legL, 0, -.42), shinR = part(.058, .36, T, legR, 0, -.42);
  for (const s of [shinL, shinR]) { const f = new THREE.Mesh(new THREE.BoxGeometry(.09, .07, .26), H); f.position.set(0, -.47, -.06); f.castShadow = true; s.add(f); }
  const hand = new THREE.Group(); hand.position.y = -.28; foreR.add(hand); let t = 0, clip: Clip = 'idle', rate = 1;
  const f: Figure = {
    object: g, hand, aimPitch: 0, get clip() { return clip; }, duration: c => (c === 'getup' ? 1.2 : c === 'knock' ? 1 : .6),
    play(c, o = {}) { if (c !== clip || o.restart) t = 0; clip = c; rate = o.rate ?? 1; },
    layer() {},
    update(dt) {
      t += dt * rate; const k = 1 - Math.exp(-dt * 14), to = (o: THREE.Object3D, x: number, z = 0) => { o.rotation.x += (x - o.rotation.x) * k; o.rotation.z += (z - o.rotation.z) * k; };
      let by = 0, bx = 0, al = .05, ar = .05, fl = .15, fr = .15, ll = 0, lr = 0, sl = 0, sr = 0, cx = 0; const s = Math.sin(t * 6.2), gait = (a: number, kn: number, arm: number) => { ll = s * a; lr = -s * a; sl = -Math.max(0, -Math.cos(t * 6.2)) * kn; sr = -Math.max(0, Math.cos(t * 6.2)) * kn; al = -s * arm; ar = s * arm; by = -Math.abs(s) * .03; };
      if (clip === 'walk' || clip === 'umbrella') gait(.45, .7, .35); else if (clip === 'run') { gait(.8, 1.4, .8); fl = fr = 1.4; cx = -.12; } else if (clip === 'sprint') { gait(1, 1.7, 1.1); fl = fr = 1.5; cx = -.25; }
      else if (clip === 'jump' || clip === 'fall') { ll = .5; lr = -.2; sl = -.9; sr = -.5; al = ar = .8; } else if (clip === 'sit' || clip === 'drive' || clip === 'ride') { ll = lr = 1.45; sl = sr = -1.35; by = -.5; al = ar = clip === 'sit' ? .3 : .9; fl = fr = .5; }
      else if (clip === 'scooter') { al = ar = .7; fl = fr = .7; ll = .15; lr = -.15; } else if (clip === 'swim') { bx = -1.35; by = .3; gait(.4, .4, 1.8); al += 1.5; ar += 1.5; } else if (clip === 'aim' || clip === 'shoot') { ar = al = 1.5 + f.aimPitch; fl = fr = .05; }
      else if (clip === 'punch') { ar = 1.5; fr = .1; al = .7; fl = 1.8; } else if (clip === 'punch2') { al = 1.5; fl = .1; ar = .7; fr = 1.8; } else if (clip === 'phone') { ar = .5; fr = 2.2; } else if (clip === 'photo') { ar = al = 1.3; fr = fl = .6; } else if (clip === 'knock' || clip === 'lie') { bx = 1.5; by = -.75; } else if (clip === 'hands') { al = ar = 2.6; } else if (clip === 'hit') { cx = .35; }
      to(armL, al, -.08); to(armR, ar, .08); to(foreL, fl); to(foreR, fr); to(legL, ll); to(legR, lr); to(shinL, sl); to(shinR, sr); to(chest, cx); body.rotation.x += (bx - body.rotation.x) * k; body.position.y += (by - body.position.y) * k;
    },
    dispose() { g.removeFromParent(); },
  };
  return f;
}

const FCLIP: Partial<Record<Clip, string>> = { idle3: 'wait', talk2: 'talk' }, UPPER_FROM = 2, UPPER_TO = 15;
/** Rigged avatar as an ordinary skinned mesh with cross-fades, an upper-body layer and aim pitch. Used for the player and single figures. */
export function rigged(lib: Library, a: Avatar, ctx: Ctx, o: { lod?: number; map?: THREE.Texture; normal?: THREE.Texture } = {}): Figure {
  const g = new THREE.Group(), bones = a.off.map(() => new THREE.Bone()); bones.forEach((b, i) => { b.position.copy(a.off[i]); if (a.parent[i] >= 0) bones[a.parent[i]].add(b); else g.add(b); });
  const mat = new THREE.MeshStandardMaterial({ roughness: .8, alphaTest: .45, side: THREE.DoubleSide }); applyEnv(mat, ctx, { wet: .7, snow: .25, key: 'avatar' }); const mesh = new THREE.SkinnedMesh(a.lods[o.lod ?? 0].geo, mat); mesh.castShadow = mesh.receiveShadow = true; mesh.frustumCulled = false; mesh.bind(new THREE.Skeleton(bones, a.inv), new THREE.Matrix4()); mesh.visible = false; g.add(mesh);
  a.map.then(t => { mat.map = t; mat.needsUpdate = true; mesh.visible = true; }).catch(() => { mesh.visible = true; });
  const q = new Float32Array(NB * 4), q2 = new Float32Array(NB * 4), from = new Float32Array(NB * 4), p = new Float32Array(3), p2 = new Float32Array(3), fromP = new Float32Array(3); let clip: Clip = 'idle', t = Math.random() * 3, rate = 1, w = 1, fade = .2, prev: string | null = null, prevT = 0, prevRate = 1, up: string | null = null, upT = 0, upW = 0, last: string | null = null;
  const name = (c: Clip) => { const n = FCLIP[c] ?? c; return a.sex === 'f' && lib.clips.has(n + 'F') ? n + 'F' : n; }, Q = new THREE.Quaternion(), P = new THREE.Quaternion(), X = new THREE.Vector3(1, 0, 0), R = new THREE.Quaternion();
  const mix = (A: Float32Array, B: Float32Array, k: number, a0 = 0, b0 = NB) => { for (let i = a0 * 4; i < b0 * 4; i += 4) { const s = A[i] * B[i] + A[i + 1] * B[i + 1] + A[i + 2] * B[i + 2] + A[i + 3] * B[i + 3] < 0 ? -k : k, h = 1 - k, x = A[i] * h + B[i] * s, y = A[i + 1] * h + B[i + 1] * s, z = A[i + 2] * h + B[i + 2] * s, v = A[i + 3] * h + B[i + 3] * s, l = 1 / Math.hypot(x, y, z, v); A[i] = x * l; A[i + 1] = y * l; A[i + 2] = z * l; A[i + 3] = v * l; } };
  // the hand socket is lined up so that a thing held in it points forward (-z) in the aim pose
  const hand = new THREE.Group(); lib.sample('aim', 0, a, q, p); R.identity(); for (let b = 14, c: number[] = []; ; b = a.parent[b]) { c.unshift(b); if (a.parent[b] < 0) { for (const i of c) R.multiply(Q.set(q[i * 4], q[i * 4 + 1], q[i * 4 + 2], q[i * 4 + 3])); break; } } hand.quaternion.copy(R).invert(); hand.position.set(.09, 0, 0); bones[14].add(hand);
  const f: Figure = {
    object: g, hand, aimPitch: 0, get clip() { return clip; }, duration: c => { const d = lib.clips.get(name(c))!; return d.f / d.fps; },
    layer(c) { const n = c ? name(c) : null; if (n && n !== last) { upT = 0; last = n; } if (!n) last = null; if (n) up = n; upW = n ? Math.max(upW, .001) : -Math.abs(upW); },
    play(c, o = {}) {
      rate = o.rate ?? 1; if (c === clip && !o.restart) return; const n0 = name(clip), n1 = name(c), gait = (GAIT[clip] && GAIT[c]) ? t * lib.clips.get(n0)!.fps / lib.clips.get(n0)!.f : -1;
      if (w < 1) { from.set(q); fromP.set(p); prev = null; } else { prev = n0; prevT = t; prevRate = prevRate0; } clip = c; w = 0; fade = Math.max(.01, o.fade ?? .2); const d = lib.clips.get(n1)!; t = gait >= 0 ? (gait % 1) * d.f / d.fps : d.loop ? 0 : 0;
    },
    update(dt) {
      t += dt * rate; prevRate0 = rate; lib.sample(name(clip), t, a, q2, p2);
      if (w < 1) { w = Math.min(1, w + dt / fade); const k = w * w * (3 - 2 * w); if (prev) { prevT += dt * prevRate; lib.sample(prev, prevT, a, q, p); } else { q.set(from); p.set(fromP); } mix(q, q2, k); if (!prev) { /* frozen source stays */ } for (let i = 0; i < 3; i++) p[i] += (p2[i] - p[i]) * k; } else { q.set(q2); p.set(p2); }
      if (upW) { if (upW > 0) upW = Math.min(1, upW + dt * 9); else upW = Math.min(0, upW + dt * 7); if (up && upW) { upT += dt; lib.sample(up, upT, a, q2, p2); mix(q, q2, Math.abs(upW), UPPER_FROM, UPPER_TO + 1); } }
      if (f.aimPitch) for (const b of [2, 3]) { P.identity(); for (let c = a.parent[b], l: number[] = []; c >= 0; c = a.parent[c]) { l.unshift(c); if (a.parent[c] < 0) for (const i of l) P.multiply(Q.set(q[i * 4], q[i * 4 + 1], q[i * 4 + 2], q[i * 4 + 3])); } R.setFromAxisAngle(X, f.aimPitch * .5); Q.set(q[b * 4], q[b * 4 + 1], q[b * 4 + 2], q[b * 4 + 3]).premultiply(P).premultiply(R).premultiply(P.invert()); q[b * 4] = Q.x; q[b * 4 + 1] = Q.y; q[b * 4 + 2] = Q.z; q[b * 4 + 3] = Q.w; }
      for (let b = 0; b < NB; b++) bones[b].quaternion.set(q[b * 4], q[b * 4 + 1], q[b * 4 + 2], q[b * 4 + 3]); bones[0].position.set(p[0], p[1], p[2]);
    },
    dispose() { g.removeFromParent(); mat.dispose(); mesh.skeleton.dispose(); },
  };
  let prevRate0 = 1; f.update(0); return f;
}
/** People are a little shorter in cars so that heads stay under the roof: returns scale and how far to sink into the seat. */
export function seatFit(kind: string, height: number, seatY: number): number { return kind === 'car' || kind === 'van' ? Math.max(.78, Math.min(1, height - seatY + .03)) : 1; }
