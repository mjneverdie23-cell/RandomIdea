"""motion.py: the two motions, as world rotation Q and place P of every bone in every frame. z up, mm, degrees. Turning about +y lifts the nose, about +z turns it to
the dragon's left, about +x lifts the right wing; the left wing mirrors the right one."""
import numpy as np; from scipy.interpolate import PchipInterpolator; from skeleton import SIDES, N0, LIMB, SKULL, unit, ss
FPS = 25; X, Y, Z = np.eye(3); WX = unit(X - N0 * (N0 @ X)); MIRROR = np.array([-1, 1, -1.])
def rot(a, deg): a = np.asarray(a, float) / np.linalg.norm(a); t = np.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K
def keys(T, k):                                                          # a value that glides through its keys and repeats after T seconds
    k = np.array(k, float); return PchipInterpolator(np.concatenate([k[:, 0] - T, k[:, 0], k[:, 0] + T]), np.tile(k[:, 1], 3))
def wave(T, n, phase=0): return lambda t: np.sin(2 * np.pi * (n * t / T + phase))
def frame3(a, n): a = unit(a); n = unit(n - a * (n @ a)); return np.stack([a, n, np.cross(a, n)], 1)
def between(a, b): a, b = unit(a), unit(b); c = np.cross(a, b); s = np.linalg.norm(c); return np.eye(3) if s < 1e-9 else rot(c, np.degrees(np.arctan2(s, a @ b)))
class Dragon:
    def __init__(s, R, webs): s.R, s.i, s.J, s.webs, s.reach = R, R.i, np.array(R.at), webs, 0; [w.update(rest=s.base(w, lambda e, u: e[0](np.atleast_1d(u))[0])) for w in webs]
    def limb(s, n, Q, P, turn, splay):                                   # knee and hip of a planted leg; turn = how far the foot rolls over its toes, splay = knee outwards
        H, K, A, Fo = LIMB[n]; p = s.i['pelvis']; h = P[p] + Q[p] @ (H - s.J[p]); foot = rot(Y, turn); a = Fo + foot @ (A - Fo); l1, l2 = np.linalg.norm(K - H), np.linalg.norm(A - K); d = a - h; D = np.linalg.norm(d); s.reach = max(s.reach, D / (l1 + l2)); D = min(D, .999 * (l1 + l2)); u = unit(d); n0 = unit(np.cross(K - H, A - K)); n1 = between(A - H, d) @ n0; n1 = rot(u, splay * (1 if 'right' in n else -1)) @ unit(n1 - u * (n1 @ u)); x = (D * D + l1 * l1 - l2 * l2) / (2 * D); b = np.cross(n1, u); side = np.sign((K - H) @ np.cross(n0, unit(A - H))); k = h + u * x + b * side * np.sqrt(max(l1 * l1 - x * x, 0)); return frame3(k - h, n1) @ frame3(K - H, n0).T, frame3(a - k, n1) @ frame3(A - K, n0).T, foot
    def pose(s, t, c):                                                   # c: channels, each a function of time
        R, i = s.R, s.i; D = {}; g = lambda k, t=t: float(c[k](t)) if k in c else 0.
        def turn(b, *r): D[b] = np.linalg.multi_dot([np.eye(3), np.eye(3)] + [rot(a, d) for a, d in r])
        turn('pelvis', (Y, g('pitch')), (Z, g('yaw')), (X, g('roll')))
        for k, b in enumerate(('spine_1', 'spine_2', 'chest')): turn(b, (Y, g('arch') / 3), (Z, g('bend', t - .03 * k) / 3))
        for k, b in enumerate(('neck_1', 'neck_2', 'neck_3')): turn(b, (Z, g('look', t - .02 * k) * .24), (Y, g('neck', t - .03 * k) / 3))
        turn('head', (Z, g('look', t - .06) * .28 + g('shake')), (Y, g('nod', t - .05)), (X, g('tilt'))); jaw = rot(Z, float(SKULL['HY'])) @ Y; turn('jaw', (jaw, float(SKULL['G']) - g('jaw'))); turn('tongue_1', (jaw, g('tongue') * .5)); turn('tongue_2', (jaw, g('tongue')))
        for k in range(1, 9): q = t - .055 * k; turn(f'tail_{k}', (Z, g('tail', q) * (.5 + .11 * k)), (Y, -g('lift', q) / 8 + g('curl', q) * (k - 3) / 8))
        for sd, sg in SIDES:
            m = MIRROR if sg < 0 else np.ones(3); w = lambda a, d: (a * m, d); f = g('fold'); fl = lambda lag: g('flap', t - lag); sp = lambda lag: (fl(lag - .02) - fl(lag + .02)) / .04
            turn(f'wingarm_{sd}', w(X, .62 * fl(0)), w(Z, g('sweep')), w(Y, g('twist'))); turn(f'wingforearm_{sd}', w(WX, .22 * fl(.03)), w(N0, 30 * f)); turn(f'winghand_{sd}', w(WX, .16 * fl(.05)), w(N0, -40 * f))
            for k, (a, lag) in enumerate(((-30, .06), (-21, .06), (-10, .05), (0, .04)), 1): b = -sp(lag) * (.034, .034, .030, .022)[k - 1]; b = 22 * np.tanh(b / 22); turn(f'wing_{k}a_{sd}', w(WX, .35 * b), w(N0, a * f)); turn(f'wing_{k}b_{sd}', w(WX, .55 * b), w(N0, -4 * f)); turn(f'wing_{k}c_{sd}', w(WX, .75 * b), w(N0, -6 * f))
            o = 0 if sg > 0 else .04; turn(f'upperarm_{sd}', w(Y, g('arm', t - o)), w(X, g('armout', t - o))); turn(f'forearm_{sd}', (Y, g('elbow', t - o))); turn(f'hand_{sd}', (Y, g('wrist', t - o)))
            hand = unit(np.array(LIMB['arm_' + sd][3]) - LIMB['arm_' + sd][2])
            for k in (1, 2, 3): b = g('grip', t - o - .03 * k); x = f'finger_{k}'; d = unit(R.end[i[f'{x}_{sd}']] - R.at[i[f'{x}_{sd}']]); turn(f'{x}_{sd}', (Y, -b * (.6 if k > 1 else .3))); turn(f'{x}_tip_{sd}', (Y, -b))
        Q, P = np.zeros((len(R.name), 3, 3)), np.zeros((len(R.name), 3)); legs = {}; helpers = {w['bone'] for w in s.webs}; air = 'thigh' in c
        for b, (n, p) in enumerate(zip(R.name, R.parent)):
            if p < 0: Q[b], P[b] = np.eye(3), s.J[b]; continue
            if n in helpers: continue
            P[b] = P[p] + Q[p] @ (s.J[b] - s.J[p])
            if n == 'pelvis': P[b] = s.J[b] + [g('x'), g('y'), g('z')]
            sd = n.split('_')[-1]
            if n.startswith(('thigh', 'shin', 'foot')):
                if air: Q[b] = Q[p] @ rot(Y, -g(n.split('_')[0] + ('2' if sd == 'right' and n.split('_')[0] + '2' in c else ''))); continue
                if n.startswith('thigh'): legs[sd] = s.limb('leg_' + sd, Q, P, g('heel'), g('splay'))
                Q[b] = legs[sd][('thigh', 'shin', 'foot').index(n.split('_')[0])]; continue
            if n.startswith('toe_'): Q[b] = Q[p] @ rot(Y, -g('toes') * (.35 if n.startswith('toe_1') else 1)) if air else np.eye(3); continue
            Q[b] = Q[p] @ D.get(n, np.eye(3))
        return Q, P
    # ---- wing skins: helper bones ride between the bones at the edges of their skin
    def base(s, w, at):
        u, v = w['u'], w['v']; e = .04; bez = lambda k, x: at(w[k], x)
        if w['kind'] == 'fan': A, B = bez('a', u), bez('b', u); along = bez('a', u + e) + bez('b', u + e) - bez('a', u - e) - bez('b', u - e); return (1 - v) * A + v * B, along, B - A
        if w['kind'] == 'front': A, B = bez('h', 0.), bez('a', 1.); return A + (B - A) * u, B - A, bez('b', u) - A - (B - A) * u
        f = lambda u, v: (1 - v) * bez('a', u) + v * bez('b', u) + (1 - u) * (bez('c', v) - (1 - v) * bez('a', 0.) - v * bez('b', 0.)); return f(u, v), f(u, v) - f(u - 2 * e, v), f(u, v + e) - f(u, v - e)
    def hang(s, Q, P, billow):
        def at(e, u): W, n = s.memo(e, u); x = e[0](np.atleast_1d(u))[0]; return sum(w * (P[b] + Q[b] @ (x - s.J[b])) for w, b in zip(W, n) if w > 1e-4)
        for k, w in enumerate(s.webs): b = s.i[w['bone']]; p0, l0, c0 = w['rest']; p, l, c = s.base(w, at); n0, n = np.cross(l0, c0), np.cross(l, c); T = frame3(l, n) @ frame3(l0, n0).T; Q[b] = T; P[b] = p + T @ (s.J[b] - p0) + unit(n) * billow[k]; s.normal[k] = unit(n)
        return Q, P
    cache = {}
    def memo(s, e, u):
        k = (id(e[1]), round(float(u), 5))
        if k not in s.cache: W, n = e[1](np.atleast_1d(u)); s.cache[k] = (W[0], [s.i[x] for x in n])
        return s.cache[k]
    def clip(s, T, c):
        n = round(T * FPS); s.reach = 0; F = [s.pose(k / FPS, c) for k in range(n)]; s.normal = np.zeros((len(s.webs), 3)); w0 = np.zeros(len(s.webs)); pos, nor = [], []
        for Q, P in F: s.hang(Q, P, w0); pos.append([P[s.i[w['bone']]].copy() for w in s.webs]); nor.append(s.normal.copy())
        pos, nor = np.array(pos), np.array(nor); vel = (np.roll(pos, -1, 0) - np.roll(pos, 1, 0)) * FPS / 2; vn = (vel * nor).sum(2); size = np.array([w['size'] for w in s.webs]); b = np.zeros_like(vn); x = np.zeros(vn.shape[1])
        for r in range(3):
            for k in range(n): x = x + .42 * (-.020 * vn[k] * size - x); b[k] = x                       # the air pushes the skins back, a little late
        b = 7.5 * size * np.tanh(b / (7.5 * size)); out = [s.hang(Q, P, b[k]) for k, (Q, P) in enumerate(F)]; return np.array([q for q, _ in out]), np.array([p for _, p in out])
def roar():
    T = 5.; k = lambda *a: keys(T, a); on = k((0, 0), (1.5, 0), (1.85, 1), (3.3, 1), (3.8, 0)); br = wave(T, 2)
    return T, dict(z=lambda t: .5 * br(t) + float(k((0, 0), (.6, 0), (1.3, -5.5), (1.72, 2.2), (2.0, .6), (3.3, .4), (4.1, -1.2), (4.7, 0))(t)), x=k((0, 0), (.6, 0), (1.3, 5), (1.75, -4), (3.3, -3), (4.3, 0)),
        splay=k((0, 0), (.6, 0), (1.3, 16), (1.75, 0), (4, 0)), pitch=k((0, 0), (.6, 0), (1.3, -4), (1.78, 13), (2.4, 11), (3.3, 12), (4.2, 0)), arch=lambda t: .8 * br(t - .2) + float(k((0, 0), (.6, 0), (1.25, -7), (1.8, 9), (3.3, 8), (4.2, 0))(t)), heel=k((0, 0), (.7, 0), (1.3, 5), (1.72, -5), (2.1, -2), (3.3, -2), (4.2, 0)),
        neck=k((0, -4), (.6, -2), (1.3, -26), (1.85, 20), (2.6, 16), (3.3, 19), (4.1, -6), (4.6, -4)), nod=k((0, -2), (.6, 0), (1.3, 16), (1.85, -2), (3.3, -4), (4.1, 0), (4.6, -2)), look=k((0, 4), (.5, 22), (1.2, 16), (1.85, 4), (2.5, 14), (3.1, -4), (3.9, 2), (4.6, 4)),
        shake=lambda t: 3.6 * float(on(t)) * np.sin(2 * np.pi * 3.6 * t), tilt=lambda t: 3. * float(on(t)) * np.sin(2 * np.pi * 1.8 * t + .6), jaw=lambda t: float(k((0, 4), (.5, 6), (1.3, 5), (1.8, 36), (3.2, 34), (3.75, 5), (4.4, 4))(t)) + 1.1 * float(on(t)) * np.sin(2 * np.pi * 7.2 * t), tongue=lambda t: 9 * float(on(t)) * (1 + .35 * np.sin(2 * np.pi * 3.6 * t)),
        tail=lambda t: 2.6 * np.sin(2 * np.pi * 2 * t / T) + 2.4 * float(on(t)) * np.sin(2 * np.pi * 1.2 * t), lift=k((0, 2), (.6, 2), (1.3, 26), (1.85, -4), (3.3, 10), (4.3, 2)), curl=k((0, 0), (1.3, 6), (1.9, -8), (3.3, -4), (4.3, 0)),
        flap=lambda t: 1.2 * br(t - .1) + float(k((0, -13), (.65, -14), (1.38, 24), (1.80, -36), (2.22, 24), (2.62, -26), (3.08, 13), (3.5, 6), (4.3, -13))(t)), fold=k((0, .85), (.65, .85), (1.2, .55), (1.5, -.05), (1.85, .0), (2.08, .5), (2.32, -.05), (2.65, 0), (2.88, .3), (3.12, -.1), (3.5, .05), (4.4, .85)), sweep=k((0, 6), (.65, 6), (1.3, 2), (1.8, -6), (3.4, -4), (4.4, 6)), twist=k((0, 0), (1.35, 6), (1.62, -10), (1.85, -3), (2.1, 9), (2.42, -8), (2.7, -2), (2.95, 6), (3.3, 0)),
        arm=k((0, 0), (.6, 3), (1.3, 16), (1.85, 16), (3.3, 12), (4.2, 0)), armout=k((0, 0), (1.3, 5), (1.85, 13), (3.3, 11), (4.2, 0)), elbow=k((0, 4), (.6, 6), (1.3, 30), (1.85, 16), (3.3, 12), (4.2, 4)), wrist=k((0, 0), (.6, 0), (1.3, 6), (1.85, 14), (3.3, 10), (4.2, 0)), grip=k((0, 6), (.7, 0), (1.3, 22), (1.85, -12), (3.2, -6), (3.8, 16), (4.5, 6)))
def fly():
    T = 1.2; k = lambda *a: keys(T, a); w = lambda a, ph, n=1, c=0: (lambda t: c + a * np.sin(2 * np.pi * (n * t / T + ph)))
    return T, dict(z=lambda t: 78 + 6.5 * np.sin(2 * np.pi * (t / T - .10 + .5)), x=w(1.5, .1), pitch=w(2.2, .02, 1, -3), arch=w(2.4, .15), neck=w(2.6, .42, 1, -9), nod=w(2.2, .1, 1, 9), look=w(0, 0, 1, 3), jaw=w(1.2, .3, 1, 6), tail=w(1.5, .2), lift=w(9, .30, 1, 2), curl=w(3., .1),
        flap=k((0, 27), (.12, 24), (.36, -8), (.60, -39), (.72, -38), (.98, 0)), fold=k((0, .12), (.18, -.06), (.55, -.04), (.70, .12), (.92, .60), (1.08, .42)), sweep=k((0, 4), (.3, -7), (.62, -6), (.9, 7)), twist=k((0, 1), (.30, -10), (.60, -4), (.88, 12)),
        thigh=w(2., .3, 1, 34), thigh2=w(2., .38, 1, 42), shin=w(2.5, .25, 1, 12), shin2=w(2.5, .33, 1, 2), foot=w(4, .2, 1, 46), toes=w(4, .1, 1, 24), arm=w(2, .3, 1, -9), armout=w(1.5, .4, 1, 9), elbow=w(3, .2, 1, -16), wrist=w(3, .1, 1, -20), grip=w(4, .1, 1, 14))
FIRE = (1.52, 3.40)                                                      # the fire leaves the mouth between these times
def fire():
    T = 5.; k = lambda *a: keys(T, a); on = k((0, 0), (1.45, 0), (1.62, 1), (3.3, 1), (3.6, 0)); br = wave(T, 2); push = lambda t: float(on(t)) * (np.sin(2 * np.pi * 5.2 * t) + .6 * np.sin(2 * np.pi * 8.4 * t + 1))
    return T, dict(z=lambda t: .5 * br(t) + float(k((0, 0), (.5, 0), (1.25, 2.4), (1.62, -4.2), (3.3, -3.6), (4.1, -.6), (4.7, 0))(t)), x=lambda t: .25 * push(t) + float(k((0, 0), (.5, 0), (1.25, 6), (1.62, -5), (3.3, -4), (4.3, 0))(t)),
        pitch=k((0, 0), (.5, 0), (1.25, 10), (1.65, -2), (3.3, -1), (4.2, 0)), arch=lambda t: .8 * br(t - .2) + float(k((0, 0), (.5, 0), (1.25, 10), (1.65, 2), (3.3, 2), (4.2, 0))(t)), heel=k((0, 0), (.6, 0), (1.25, -4), (1.65, 3), (3.3, 3), (4.2, 0)), splay=k((0, 0), (.6, 0), (1.25, 0), (1.65, 11), (3.3, 10), (4.2, 0)),
        neck=lambda t: .5 * push(t) + float(k((0, -4), (.5, -2), (1.22, 34), (1.62, 9), (2.4, 12), (3.3, 8), (4.1, -5), (4.6, -4))(t)), nod=k((0, -2), (.5, 0), (1.22, -20), (1.62, -4), (3.3, -2), (4.1, 0), (4.6, -2)), look=k((0, 4), (.5, 14), (1.25, 2), (1.62, 2), (2.1, 0), (3.0, -38), (3.4, -42), (4.0, -10), (4.6, 4)),
        shake=lambda t: .5 * push(t), tilt=k((0, 0), (1.25, 0), (1.65, -4), (3.1, 5), (4, 0)), jaw=lambda t: float(k((0, 4), (.5, 5), (1.0, 13), (1.30, 7), (1.5, 31), (3.35, 31), (3.75, 9), (4.4, 4))(t)) + .5 * push(t), tongue=lambda t: 0,
        tail=lambda t: 2.6 * np.sin(2 * np.pi * 2 * t / T) + 1.0 * float(on(t)) * np.sin(2 * np.pi * 1.1 * t), lift=k((0, 2), (.5, 2), (1.25, -6), (1.7, 18), (3.3, 14), (4.3, 2)), curl=k((0, 0), (1.25, -8), (1.75, 9), (3.3, 6), (4.3, 0)),
        flap=lambda t: 1.0 * push(t) + 1.2 * br(t - .1) + float(k((0, -13), (.55, -14), (1.28, 22), (1.68, -6), (2.0, 5), (2.6, 2), (3.3, 6), (4.3, -13))(t)), fold=k((0, .85), (.55, .85), (1.15, .30), (1.55, -.08), (3.3, -.05), (4.4, .85)), sweep=k((0, 6), (.55, 6), (1.25, 4), (1.65, -3), (3.3, -2), (4.4, 6)), twist=k((0, 0), (1.25, 5), (1.5, -8), (1.9, 4), (3.3, 3), (4.2, 0)),
        arm=k((0, 0), (.5, 2), (1.25, 13), (1.65, 5), (3.3, 6), (4.2, 0)), armout=k((0, 0), (1.25, 7), (1.65, 11), (3.3, 10), (4.2, 0)), elbow=k((0, 4), (1.25, 18), (1.65, 10), (3.3, 10), (4.2, 4)), wrist=k((0, 0), (1.25, 8), (1.65, 12), (3.3, 10), (4.2, 0)), grip=k((0, 6), (.7, 0), (1.25, 18), (1.65, -10), (3.2, -6), (3.8, 14), (4.5, 6)))
CLIPS = dict(roar=roar, fire=fire, fly=fly)
