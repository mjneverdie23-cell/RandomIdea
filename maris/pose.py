"""Puts all parts together. The joints only turn, nothing is stretched. Writes out/posed.glb and out/holes.pts (holes of the stand) and lists what runs into what."""
import sys, numpy as np, trimesh, manifold3d as mf, itertools
from trimesh.transformations import rotation_matrix as Rm, translation_matrix as T
from check import load
X, Y, Z = [1, 0, 0], [0, 1, 0], [0, 0, 1]; r = lambda a, ax: Rm(np.radians(a), ax); I = np.eye(4); S = np.diag([-1, 1, 1, 1.])
import re; Q = {k: float(v) for k, v in re.findall(r'^([A-Z]{3}) = ([\d.]+)', open('dims.sculta').read(), re.M)}; NECK, SHOULDER = [0, .5, Q['NKZ']], [9.6, 0, Q['SHZ']]
P = {}
def part(n, *pre):
    if n not in P: P[n] = load(n)
    return [p for p in P[n] if not pre or p[0] in pre]
obj = []                                                                                     # name, bodies, matrix
def put(name, bodies, M): obj.append((name, bodies, M))
SM = {'peg_m': 0, 'peg_l': 15, 'peg_neck': 30, 'peg_s': 45, 'pin': 60}; peg = lambda n, M: put(n, part('12_pegs', n), M @ T([-SM[n], 0, 0]))
def build(yaw=-7, nod=1, tilt=2):
    obj.clear(); head = T(NECK) @ r(yaw, Z) @ r(nod, X) @ r(tilt, Y); put('head', part('01_head'), head); put('hair_L', part('03_hair', 'hair_L'), head); put('hair_R', part('03_hair', 'hair_R'), head); eye = T([7.9, -14.4, 29.4]); ey = ('white_', 'iris', 'ringd', 'pupil'); put('eye_L', part('02_eyes', *ey, 'glint_L'), head @ eye); put('eye_R', part('02_eyes', *ey, 'glint_R'), head @ S @ eye); peg('peg_neck', T(NECK))
    put('torso', part('04_torso'), I); put('cape', part('11_cape'), I)
    def arm(side, abd, fwd, bend, twist, hand, wrist=None):
        s = side == 'R'; M0 = T(SHOULDER) @ r(-abd, Y) @ r(-fwd, X); A = M0 @ T([11.4, 0, 0]); E = A @ T([0, 0, -Q['UAL']]) @ r(twist, Z) @ r(-bend, X); W = E @ T([0, 0, -Q['FAL']]); m = (lambda M: S @ M) if s else (lambda M: M)
        if wrist is None:                                                                    # turn the wrist until the grip stands as wanted
            y = W[:3, :3] @ [0, -1., 0]; u = np.array(LEAN); u /= np.linalg.norm(u); v = np.cross(y, u); a = np.degrees(np.arctan2(np.linalg.norm(v), y @ u)); R = np.eye(4); R[:3, :3] = Rm(np.radians(a), v)[:3, :3] @ W[:3, :3]; R[:3, 3] = W[:3, 3]; print(f'wrist of the sword hand turns {a:.0f} degrees'); H = R
        else: H = W @ r(wrist[0], X) @ r(wrist[1], Y)
        put('upper_arm_' + side, part('05_upper_arm'), m(A)); put('forearm_' + side, part('06_forearm'), m(E)); put('hand_' + side, part('07_hands', hand), m(H)); peg('peg_m', m(M0 @ r(-90, Y))); peg('peg_m', m(E)); peg('peg_s', m(H)); return m(H)
    def leg(side, abd, fwd, yaw):
        s = side == 'R'; m = (lambda M: S @ M) if s else (lambda M: M); H = T([7.6, 0, 42]) @ r(-abd, Y) @ r(-fwd, X); K = H @ T([0, 0, -Q['THL']]); B = np.eye(4); B[:3, 3] = K[:3, 3]; B = B @ r(yaw, Z); put('thigh_' + side, part('08_thigh'), m(H)); put('boot_' + side, part('09_boot'), m(B)); peg('peg_l', m(H)); peg('peg_m', m(B)); F = m(B) @ T([0, 0, -Q['SHL']]); peg('pin', F); return F[:3, 3]
    feet = [leg('R', 13, 1, 16), leg('L', 13, 1, 20)]; z0 = feet[0][2]; H = arm('R', *ARM_R, 'grip'); arm('L', *ARM_L, 'open', (-4, -6)); print('soles at', np.round([f[2] for f in feet], 2))
    c = (H @ [-3.9, -.3, -11.3, 1])[:3]; ax = H[:3, :3] @ [0, -1., 0]; ax *= np.sign(ax[2]); k = (c[2] - z0 + 1.6) / ax[2]; print('grip held %.1f mm above the tip (%.1f to %.1f fits)' % (k, 54.5 + Q['SWL'], 56.5 + Q['SWL'])); x = H[:3, :3] @ [-1., 0, 0]; x -= (x @ ax) * ax; x /= np.linalg.norm(x); M = np.eye(4); M[:3, 0] = x; M[:3, 1] = np.cross(ax, x); M[:3, 2] = ax; M = M @ r(BLADE, Z); M[:3, 3] = c - ax * k; put('sword', part('10_sword', 'blade', 'guard', 'leather', 'wire'), M); put('pommel', part('10_sword', 'pommel'), M)
    C = T([-1.5, -1.5, z0]); e = M[:3, 0]; tip = M[:3, 3] - C[:3, 3]
    if '--holes' in sys.argv: open('out/holes.pts', 'w').write('[' + ', '.join(f'cyl(2.1, 12, segs=40) | move({f[0] + 1.5:.3f}, {f[1] + 1.5:.3f}, 0)' for f in feet) + f', box(4.3, 2.5, 8) | rot(0, 0, {np.degrees(np.arctan2(e[1], e[0])):.2f}) | move({tip[0] + ax[0] * 1.5:.3f}, {tip[1] + ax[1] * 1.5:.3f}, 1.9)]')
    else: put('stand', part('13_stand'), C)
    return z0
ARM_R, ARM_L, BLADE, LEAN = (18, 6, 60, 5), (17, -6, 24, 12), 90, (0, -.26, 1.)
def world(m, M):
    w = m.copy(); w.apply_transform(M); w.invert() if w.volume < 0 else 0; return w
def man(w): return mf.Manifold(mf.Mesh(w.vertices.astype(np.float32), w.faces.astype(np.uint32)))
if __name__ == '__main__':
    z0 = build(); 
    if '--holes' in sys.argv: sys.exit()
    sc = trimesh.Scene(); sol = []
    for k, (n, bs, M) in enumerate(obj):
        u = []
        for name, m, c in bs:
            w = world(m, M); u.append(man(w)); q = w; q.apply_transform(Rm(-np.pi / 2, X)); q.apply_scale(.001); q.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(name=c)); sc.add_geometry(q, node_name=f'{n}_{name}_{k}', geom_name=f'{n}_{name}_{k}')
        u = mf.Manifold.batch_boolean(u, mf.OpType.Add); sol.append((n, u, u.bounding_box()))
    sc.export('out/posed.glb'); hit = []
    for (a, u, p), (b, v, q) in itertools.combinations(sol, 2):
        if all(p[i] < q[i + 3] and q[i] < p[i + 3] for i in range(3)):
            x = u ^ v; o = x.volume()
            if o > .3: hit.append((round(o, 1), a, b, [round((x.bounding_box()[i] + x.bounding_box()[i + 3]) / 2, 1) for i in range(3)]))
    print('overlaps in mm3:'); [print('  ', *h) for h in sorted(hit, reverse=True)]; z = [b for _, _, b in sol]; print('height', round(max(b[5] for b in z) - z0, 1), 'mm')
