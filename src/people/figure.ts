/** One animated person as a scene object: the rigged avatar when loaded, a simple jointed stand-in before that. */
import * as THREE from 'three';

export type Clip = 'idle' | 'idle2' | 'idle3' | 'walk' | 'run' | 'sprint' | 'jump' | 'fall' | 'sit' | 'drive' | 'ride' | 'scooter' | 'swim' | 'tread' | 'punch' | 'punch2' | 'hit' | 'knock' | 'lie' | 'getup' | 'talk' | 'talk2' | 'phone' | 'photo' | 'umbrella' | 'aim' | 'shoot' | 'hands' | 'wait' | 'cower';
export interface Figure {
  object: THREE.Group;
  /** Hand socket (weapon, phone); may be null on stand-ins. */
  hand: THREE.Object3D | null;
  play(c: Clip, o?: { fade?: number; rate?: number; restart?: boolean }): void;
  readonly clip: Clip; duration(c: Clip): number;
  /** Extra pitch for the upper body when aiming, radians. */
  aimPitch: number;
  update(dt: number): void; dispose(): void;
}
/** Ground speed (m/s) at which each gait clip was made; playback rate = speed / this. */
export const GAIT: Partial<Record<Clip, number>> = { walk: 1.4, run: 3.4, sprint: 6 };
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
