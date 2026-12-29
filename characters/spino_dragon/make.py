"""make.py: clones the light Spinosaurus (dinosaurs/spinosaurus/lowpoly, not changed), pulls the wing arms, hands and fingers out of the faces on its
shoulders, finds the places of the plates and the tail spikes on its back and writes cage.sculta (the skin) and places.sculta (the tables)."""
import numpy as np, re, trimesh
SRC = '../../dinosaurs/spinosaurus/lowpoly/spinosaurus_low.sculta'
unit = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)
def cages(path):                                                         # name -> points, faces, material of every part of the light model
    t = open(path).read(); out = {}
    for m in re.finditer(r'^(\w+) = cage\(', t, re.M): e = t.index(' | mat(', m.end()); V, F = eval('(' + t[m.end():e]); out[m[1]] = np.array(V), [list(f) for f in F], t[e + 3:t.index('\n', e) if '\n' in t[e:] else None]
    return out
# ---- wings: +y side. Points of the arm, then of the fingers (Bezier curves that start on the axis of the hand)
ROOT = (-36.5, 15.6, 72.6)                                               # middle of the six faces that open
ARM = [((-35, 19.5, 76), 7.0), ((-29, 25, 79.5), 7.2), ((-22, 31, 82.5), 6.6), ((-15.5, 37, 85.5), 5.3), ((-12.6, 41, 88), 5.0), ((-14.5, 45, 91.5), 5.6), ((-20, 50, 96.5), 5.8), ((-26.5, 55.5, 102.5), 4.9), ((-33, 61, 108.5), 3.7), ((-37.6, 65, 112.6), 3.4)]
HAND = [((-39.8, 67.4, 115.4), 3.8), ((-41.8, 70.6, 119), 3.9), ((-43.6, 74, 122.6), 3.9), ((-45.2, 77.5, 126), 3.6)]
F1 = [(-46.2, 79.8, 128.2), (-51, 91, 139), (-58, 116, 156), (-66, 142, 164)]
F2 = [(-44.4, 75.7, 124.3), (-24, 91, 139), (-6, 126, 152), (8, 157, 152)]
F3 = [(-42.7, 72.3, 120.8), (-12, 85, 127), (28, 114, 131), (62, 141, 122)]
F4 = [(-40.8, 69, 117.2), (-6, 76, 117), (42, 88, 106), (84, 100, 88)]
def bez(P, u): P = np.array(P, float); u = np.asarray(u)[:, None]; m = 1 - u; return m ** 3 * P[0] + 3 * m * m * u * P[1] + 3 * m * u * u * P[2] + u ** 3 * P[3]
def ring(p, d, x, r, K, phase):                                          # K points round p, first at the angle phase from x, right-handed about d
    x = unit(x - d * (x @ d)); y = np.cross(d, x); a = phase + 2 * np.pi * np.arange(K) / K; g = r / ((4 + 2 * np.cos(2 * np.pi / K)) / 6); return p + g * (np.cos(a)[:, None] * x + np.sin(a)[:, None] * y)
class Skin:
    def __init__(s, V, F): s.charts = []; s.V, s.F = [np.array(v, float) for v in V], {i: list(f) for i, f in enumerate(F)}; s.n = len(F)
    def face(s, f): s.F[s.n] = [int(i) for i in f]; s.n += 1; return s.n - 1
    def loop(s, faces):                                                  # removes faces, returns their outline
        E = {(a, b) for f in faces for a, b in zip(s.F[f], s.F[f][1:] + s.F[f][:1])}; N = {a: b for a, b in E if (b, a) not in E}; [s.F.pop(f) for f in faces]; o = [next(iter(N))]
        while N[o[-1]] != o[0]: o.append(N[o[-1]])
        assert len(o) == len(N); return o
    def tube(s, loop, P, R, cap=True):                                   # pulls the outline along the points P with the radii R; returns the faces row by row
        K = len(loop); P = np.array(P, float); L = np.array([s.V[i] for i in loop]); D = unit(np.gradient(np.r_[[L.mean(0)], P], axis=0))[1:]; c = L.mean(0); d = D[0]; x = unit(L[0] - c - d * ((L[0] - c) @ d)); y = np.cross(d, x)
        a = np.unwrap(np.arctan2((L - c) @ y, (L - c) @ x)); ph = (a - 2 * np.pi * np.arange(K) / K).mean(); rows, old = [], loop
        for p, d, r in zip(P, D, R):
            x = unit(x - d * (x @ d)); q = ring(p, d, x, r, K, ph); new = list(range(len(s.V), len(s.V) + K)); s.V += list(q); rows.append([s.face([old[i], old[(i + 1) % K], new[(i + 1) % K], new[i]]) for i in range(K)]); old = new
        n = len(rows); chart = {f: [(r, i), (r, i + 1), (r + 1, i + 1), (r + 1, i)] for r, row in enumerate(rows) for i, f in enumerate(row)}; s.charts.append(chart)   # place of every face when the tube is unrolled
        if cap and K == 4: s.charts.append({s.face(old): [(0, 0), (0, 1), (1, 1), (1, 0)]})
        elif cap: s.V.append(P[-1] + D[-1] * R[-1] * .9); [chart.update({s.face([len(s.V) - 1, old[i], old[i + 1], old[(i + 2) % K]]): [(n + 1, i + 1), (n, i), (n, i + 1), (n, i + 2)]}) for i in range(0, K, 2)]
        return rows
    def done(s): F = list(s.F.values()); u, q = np.unique(np.concatenate([f for f in F]), return_inverse=True); k = np.cumsum([0] + [len(f) for f in F]); return np.array(s.V)[u], [q[a:b].tolist() for a, b in zip(k[:-1], k[1:])]
def finger(P, r0, r1, n, skip): u = np.linspace(skip, 1, n); r = r0 + (r1 - r0) * u ** .75; r = r * (1 + .30 * np.exp(-((u - .40) / .035) ** 2) + .24 * np.exp(-((u - .72) / .03) ** 2)); return bez(P, u), r
def knots(n, skip): u = np.r_[np.linspace(skip, .34, n), .375, .40, .425, np.linspace(.49, .66, max(2, n - 2)), .70, .72, .74, np.linspace(.80, 1, 4)]; return u
def wing(S, side):
    m = np.array([1, side, 1.]); C = {f: np.mean([S.V[i] for i in v], 0) for f, v in S.F.items()}; near = lambda p: min(C, key=lambda f: np.linalg.norm(C[f] - m * p))
    six = [near(p) for p in ((-41, 13.9, 75.1), (-36.3, 14.1, 74.4), (-31.6, 14.3, 74.1), (-40.6, 17.2, 71.9), (-35.9, 16.7, 70.6), (-31.3, 16.4, 70))]; assert len(set(six)) == 6; loop = S.loop(six)
    def curve(P, r0, r1, n, skip): u = knots(n, skip); r = r0 + (r1 - r0) * u ** .8; r = r * (1 + .32 * np.exp(-((u - .40) / .022) ** 2) + .26 * np.exp(-((u - .72) / .018) ** 2)); r[-1] *= .55; return bez(P, u) * m, r
    p1, r1 = curve(F1, 3.0, .75, 5, .06); P = np.r_[np.array([p for p, _ in ARM + HAND]) * m, p1]; R = np.r_[[r for _, r in ARM + HAND], r1]; rows = S.tube(loop, P, R)
    a = len(ARM)
    for k, (F, r) in enumerate(((F4, 2.2), (F3, 2.1), (F2, 2.1))):       # from the elbow side of the hand to its end
        row = rows[a + 1 + k] if k < 3 else None; c = np.array(HAND[k][0]) * m; to = unit(bez(np.array(F) * m, [.09])[0] - c); f = max(row, key=lambda f: unit(np.mean([S.V[i] for i in S.F[f]], 0) - (np.array(HAND[k][0]) + HAND[k + 1][0]) / 2 * m) @ to); p, rr = curve(F, r, .6, 6, .085); S.tube(S.loop([f]), p, rr)
def section(M, x, s, phi):                                               # point and normal of the skin at x, phi degrees from the top, on side s
    t, b, c = TB(x); o = np.array([[x, c, b + .5 * (t - b)]]); d = np.array([[0, s * np.sin(np.radians(phi)), np.cos(np.radians(phi))]]); P, _, T = M.ray.intersects_location(o, d, multiple_hits=False); return P[0], M.face_normals[T[0]]
def tables():
    t = open('../../dinosaurs/spinosaurus/lib.sculta').read(); g = {k: np.array(eval(re.search(rf'^{k} = (.*)$', t, re.M)[1])) for k in ('TOP', 'BOT')}
    def TB(x): return np.interp(x, *g['TOP'].T), np.interp(x, *g['BOT'].T), -.0017 * max(0, x - 40) ** 2 - .0030 * max(0, -60 - x) ** 2
    return TB
TB = tables()
def smooth(V, F, n=2):                                                   # Catmull-Clark like Sculta's subsurf, only for finding places
    V = np.array(V); F = np.array(F)
    for _ in range(n):
        c = V[F].mean(1); a, b = F.ravel(), np.roll(F, -1, 1).ravel(); fi = np.repeat(np.arange(len(F)), 4); k = np.sort(np.stack([a, b], 1), 1); e, q = np.unique(k, axis=0, return_inverse=True); q = q.ravel(); s = np.zeros((len(e), 3)); np.add.at(s, q, c[fi]); m = V[e].mean(1); E = (V[e].sum(1) + s) / 4
        N = len(V); val = np.bincount(a, minlength=N)[:, None]; fs = np.zeros((N, 3)); np.add.at(fs, a, c[fi]); ms = np.zeros((N, 3)); np.add.at(ms, e[:, 0], m); np.add.at(ms, e[:, 1], m); W = (fs / val + 2 * ms / val + (val - 3) * V) / val; q = q.reshape(-1, 4) + N; r = np.arange(len(F)) + N + len(e); F = np.concatenate([np.stack([F[:, j], q[:, j], r, q[:, j - 1]], 1) for j in range(4)]); V = np.r_[W, E, c]
    return trimesh.Trimesh(V, np.r_[F[:, :3], F[:, [0, 2, 3]]], process=False)
SIZE = [(-94, 6), (-80, 9), (-66, 12), (-48, 15.5), (-28, 19), (-4, 21), (18, 19.5), (38, 17), (58, 14), (80, 11), (100, 8.5), (120, 6)]   # height of the plates along the back
def plates(M):
    out = []
    for s in (-1, 1):
        x = -93. + (3.2 if s > 0 else 0)                                 # left and right take turns, as on a Stegosaurus
        while x < 119:
            h = np.interp(x, *np.array(SIZE).T); w = .92 * h; phi = np.interp(x, [-95, -60, -10, 40, 120], [34, 40, 33, 38, 36]); p, n = section(M, x, s, phi); q, _ = section(M, x + 2, s, phi); o, _ = section(M, x - 2, s, phi); T = unit(q - o); lean = np.radians(np.interp(x, [-95, -40, 40, 120], [26, 27, 27, 30])); U = np.array([.16, s * np.sin(lean), np.cos(lean)]); U = unit(U - T * (U @ T)); out.append((*p, *T, *U, w, h, s)); x += w * 1.0
    return np.array(out)
def thorns(M):                                                           # two pairs near the end of the tail: foot, direction, length, radius
    out = []
    for x, L, r in ((127.5, 31, 2.35), (142, 27, 2.1)):
        for s in (-1, 1): p, n = section(M, x, s, 62); d = unit(np.array([.42, s * .74, .52])); out.append((*p, *d, L, r, s))
    return np.array(out)
def rows():                                                              # rows of keeled scutes: along x, number (U), radius (R) and weight (W)
    k = np.arange(-108, 169, 12.); t = np.linspace(-108, 168, 2000); out = ''
    for i, r0, off in ((1, 2.9, (-52, -20)), (2, 2.5, (-74, 22))): r = lambda x: r0 * np.interp(x, [-95, -60, -20, 30, 80, 122], [.60, .85, 1.15, 1.1, .72, .42]); u = np.r_[0, np.cumsum(np.diff(t) / (3.1 * r(t[1:])))]; w = np.interp(k, [-100, -92, off[0] - 1, off[0], off[1], off[1] + 1, 112, 122], [0, 1, 1, 0, 0, 1, 1, 0]); out += tab(f'U{i}', np.stack([k, np.interp(k, t, u)], 1)) + tab(f'R{i}', np.stack([k, r(k)], 1)) + tab(f'W{i}', np.stack([k, w], 1))
    return out
num = lambda a: '(' + ', '.join(f'{x:.3f}'.rstrip('0').rstrip('.') for x in a) + ')'
def tab(n, A): return f'{n} = [' + ', '.join(num(a) for a in A) + ']\n'
# pentagon of a plate: corners along the back (of the width) and upwards (of the height); the foot sinks into the skin
CORNERS = [(-.30, -.16), (.30, -.16), (.53, .44), (.10, 1), (-.50, .36)]; MID = (.01, .40)
def edges():
    c = np.array(CORNERS) - MID; out = []
    for a, b in zip(c, np.roll(c, -1, 0)): t = b - a; n = unit(np.array([t[1], -t[0]])); out.append((np.arctan2(n[1], n[0]), n @ a))
    return np.array(out)
def poly(P, n): P = np.array(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, d[-1], n); return np.stack([np.interp(t, d, P[:, k]) for k in range(3)], 1)
FLANK = [(-36, 11.5, 73), (-16, 11, 73.5), (8, 11, 73), (30, 9.5, 72)]    # where the wing skin leaves the body, inside the hide
REAR = [(84, 100, 88), (58, 72, 82), (47, 40, 77), (30, 9.5, 72)]         # free edge between the last finger and the hip
FRONT = [(-42.5, 66, 116), (-39, 47, 97), (-41, 28, 82), (-41, 8, 71)]   # free edge from the hand to the neck
def curves():
    arm = poly([F4[0]] + [p for p, _ in ARM[::-1]] + [FLANK[0]], 15); out = tab('ARMLINE', np.c_[np.arange(15), arm]); q = np.r_[bez(F1, np.linspace(0, 1, 9)), bez(F2, np.linspace(0, 1, 9)), bez(F3, np.linspace(0, 1, 9)), bez(F4, np.linspace(0, 1, 9)), arm]; n = np.linalg.svd(q - q.mean(0))[2][2]; n = n * np.sign(-n[1]); out += ''.join(f'N{k} = {x:.4f}\n' for k, x in zip('XYZ', n))
    for n, P in (('F1', F1), ('F2', F2), ('F3', F3), ('F4', F4), ('FLANK', FLANK), ('REAR', REAR), ('FRONT', FRONT)): out += ''.join(f"def {n}{c}(u) = bz({', '.join(str(p[k]) for p in P)}, u)\n" for k, c in enumerate('XYZ'))
    a, b = np.array(HAND[0][0]) - (.7, 1, 1) + (0, 3, 3), np.array(HAND[3][0]) - (0, .5, .5); return out + f"def palmline(x, ay, z) = cap(x, ay, z, {num(np.r_[a, b])[1:-1]}, 0, 0)\n"
def winged(C=None):                                                      # the clone with its wings: points, faces, faces before renumbering, charts
    V, F, _ = (C or cages(SRC))['skin']; S = Skin(V, F); [wing(S, s) for s in (-1, 1)]; return *S.done(), list(S.F), S.charts
if __name__ == '__main__':
    C = cages(SRC); V, F, mat = C['skin']; M0 = smooth(V, F); V, F, _, _ = winged(C); 
    cage = lambda V, F: 'cage([' + ', '.join(map(num, V)) + '], [' + ', '.join(str(tuple(f)) for f in F) + '])'
    open('01_skin.sculta', 'w').write(f'# with: dragonskin places\n# The skin: the light Spinosaurus with wing arms pulled out of its shoulders, {len(F)} four-sided faces, smoothed and covered with dragon scales. Written by make.py.\nskin = {cage(V, F)} | subsurf(LEVEL) | relief("hide", FINE) | mat("skin", color=(.10, .12, .09), roughness=.55)\n')
    open('02_small.sculta', 'w').write('# Teeth, claws, eyes and tongue of the light Spinosaurus, smoothed. Written by make.py.\n' + ''.join(f'{k} = {cage(v, f)} | subsurf(2) | {m}\n' for k, (v, f, m) in C.items() if k != 'skin'))
    pl, th = plates(M0), thorns(M0)
    open('places.sculta', 'w').write('# Places found by make.py on the back of the clone (mm).\n# plates: foot, direction along the back, direction upwards, width, height, side\n' + tab('PLATES', pl) + '# tail spikes: foot, direction, length, radius, side\n' + tab('THORNS', th) + '# rows of keeled scutes on the flanks: number, radius and weight along x\n' + rows() + '# corners of the pentagon as edges round its middle: angle, distance\n' + tab('EDGE', edges()) + f'MA = {MID[0]}\nMB = {MID[1]}\n' + '# the wings: line of the arm, direction across the wing, curves of the fingers and free edges\n' + curves())
    open('03_plates.sculta', 'w').write('# with: plate places dragonskin\n# Two rows of pentagon plates, left and right of the sail. Written by make.py.\n' + ''.join(f'plate_{i + 1:02d} = plate({num(p)[1:-1]})\n' for i, p in enumerate(pl)))
    open('04_spikes.sculta', 'w').write('# with: plate places dragonskin\n# Two pairs of long spikes near the end of the tail. Written by make.py.\n' + ''.join(f'spike_{i + 1} = thorn({num(p)[1:-1]})\n' for i, p in enumerate(th)) + ''.join(f'wing_claw_{n} = thorn({num(np.r_[np.array(HAND[2][0]) * [1, m, 1] + np.array([-2.6, -1.2 * m, .6]), unit(np.array([-.86, -.34 * m, .22])), 13, 1.7, m])[1:-1]}) | mat("claw", color=(.05, .04, .035), roughness=.35)\n' for n, m in (('left', -1), ('right', 1))))
    E = np.sort(np.concatenate([np.stack([f, np.roll(f, -1)], 1) for f in map(np.array, F)]), 1); print(len(V), 'points', len(F), 'faces, open edges:', (np.unique(E, axis=0, return_counts=True)[1] != 2).sum(), '|', len(pl), 'plates', len(th), 'spikes')
