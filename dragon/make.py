"""make.py: the pose and the proportions of the dragon. Writes spine.sculta, skull.sculta and all numbered scripts. Run it after changing a number."""
import os, re, random, numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
f4 = lambda *v: ', '.join(str(round(float(x), 4) + 0) for x in np.ravel(v)); W = lambda n, t: open(n + '.sculta', 'w').write(t); unit = lambda v: v / np.linalg.norm(v)
ZC = 54                                                                  # height of the spine in the trunk
# ---- the spine: neck in an S, straight trunk, tail that sinks to the ground and curls round to the left
NECK = np.array([(-48, 0, 54), (-62, 0, 58), (-74, -.5, 69), (-79, -2, 85), (-77, -4.5, 101), (-77.5, -8, 116), (-87, -13.5, 127), (-100, -20, 131)], float)
TAIL = np.array([(48, 0, 54), (66, 0, 50.5), (84, -1, 41), (100, -4, 29), (115, -11, 17.5), (126, -23, 8), (129, -39, 4.4), (122, -55, 3.6), (106, -67, 2.8), (86, -73, 2.6), (66, -75.5, 4.6), (51, -74, 11), (41.5, -70, 21)], float)
def curve(P, d):                                                         # points every 0.25 mm and arc length
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; c = CubicSpline(t, P, bc_type=((1, np.array(d, float)), (2, np.zeros(3)))); u = np.linspace(0, t[-1], 6000); p = c(u); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    g = np.arange(0, s[-1], .25); return g, np.stack([np.interp(g, s, p[:, k]) for k in range(3)], 1)
gn, pn = curve(NECK, (-1, 0, 0)); gt, pt = curve(TAIL, (1, 0, 0)); x = np.arange(-48, 48, .25)
s = np.r_[-48 - gn[:0:-1], x, 48 + gt]; P = np.r_[pn[:0:-1], np.stack([x, 0 * x, 0 * x + ZC], 1), pt]; S0, S1 = float(s[0]), float(s[-1])
T = np.gradient(P, s, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; T[np.abs(s) < 48] = (1, 0, 0)
side = np.where((s < 0)[:, None], np.array([0, 1., 0]) - T * T[:, 1:2], np.cross([0, 0, 1.], T)); R = side / np.linalg.norm(side, axis=1)[:, None]; U = np.cross(T, R)
def table(name, v, h, g=None, dec=3):                                    # control values of a smooth curve with knots h apart through v(s)
    g = s if g is None else g; k = np.arange(np.floor(g[0] / h) - 1, np.ceil(g[-1] / h) + 2) * h; t = np.abs((g[:, None] - k) / h); B = (np.maximum(2 - t, 0) ** 3 - 4 * np.maximum(1 - t, 0) ** 3) / 6
    c = np.linalg.lstsq(np.r_[B, .02 * np.eye(len(k))[1:-1] - .01 * np.eye(len(k))[:-2] - .01 * np.eye(len(k))[2:]], np.r_[v, np.zeros(len(k) - 2)], rcond=None)[0]; return f'{name} = [' + ', '.join(f'({k_:g}, {round(float(c_), dec) + 0:g})' for k_, c_ in zip(k, c)) + ']\n', dict(zip(k, c))
# ---- thickness along the spine: s from the head for the neck, s in the trunk, s from the end for the tail; to the back, belly, flank
GIRTH = [(S0 - 4, 6, 6.4, 5.7), (S0, 6.3, 6.8, 6), (S0 + 8, 8.3, 8.9, 7.3), (S0 + 22, 8.8, 9.1, 7.6), (S0 + 42, 9.7, 10.4, 8.4), (S0 + 62, 11.8, 13, 10.2), (S0 + 78, 14, 16, 12.4), (-46, 16.4, 19, 14.8), (-34, 17.6, 20.4, 16.6), (-20, 17.6, 19.8, 17), (0, 16.4, 16.8, 15.7), (18, 15.6, 13.6, 14.2), (32, 15.6, 12.8, 13.8), (48, 13.6, 11.7, 11.9), (66, 11, 10, 10), (90, 8.6, 8.3, 8.3), (118, 6.7, 6.4, 6.6), (150, 5.3, 5, 5.3), (185, 4.2, 4, 4.2), (215, 3.4, 3.2, 3.4), (245, 2.7, 2.5, 2.6), (S1, 2.3, 2.3, 2.3), (S1 + 6, 2.2, 2.2, 2.2)]
G = np.array(GIRTH); gr = [PchipInterpolator(G[:, 0], G[:, k]) for k in (1, 2, 3)]; at = lambda q: np.array([np.interp(q, s, P[:, k]) for k in range(3)]); fr = lambda q: [unit(np.array([np.interp(q, s, V[:, k]) for k in range(3)])) for V in (T, R, U)]
# ---- wings: shoulder Sh, elbow E, wrist Wr, finger tips, hip, neck; y outwards, the same on both sides
Sh, E, Wr, Hip, Nb = [np.array(v, float) for v in ((-22, 9, 64), (0, 33, 88), (-30, 55, 128), (42, 9, 64), (-41, 6, 63))]; TIPS = np.array([(-52, 104, 198), (14, 122, 184), (61, 110, 142), (84, 78, 95)], float)
N = unit(np.cross(TIPS[0] - Wr, TIPS[3] - Wr)); N = N if N[1] < 0 else -N                      # the upper side of the wing
FB = [np.array([Wr, Wr + .33 * (t - Wr) + 9 * N, Wr + .70 * (t - Wr) + 8 * N, t]) for t in TIPS]
if __name__ == '__main__':
    out = '# The spine: place (SX, SY, SZ), sideways (RX ..) and upwards (UX ..) direction along s, then the distance to back, belly and flank.\n' + f'ZC = {ZC}\nHEADS = {f4(S0)}\nTAILS = {f4(S1)}\n'
    for n, V in (('S', P), ('R', R), ('U', U)): out += ''.join(table(n + 'XYZ'[k], V[:, k], 5)[0] for k in range(3))
    girth = {}
    for n, g in zip('TBW', gr): t, girth[n] = table('S' + n, g(s), 8); out += t
    W('spine', out)
    BONES = '''# muscles of the wing arm, y outwards
def armroot(x, y, z) = smin(cap(x, y, z, -22, 9, 64, -8.8, 23.4, 78.4, 7.4, 5.0), cap(x, y, z, -30, 9, 60, -10, 20, 76, 6.0, 3.8), 3)
def arm(x, y, z) = smin(smin(armroot(x, y, z), cap(x, y, z, -8.8, 23.4, 78.4, 0, 33, 88, 5.0, 4.0), 2), smin(smin(cap(x, y, z, 0, 33, 88, -30, 55, 128, 4.2, 2.7), cap(x, y, z, -2, 35, 93, -14, 43.5, 107, 4.2, 2.6), 2), cap(x, y, z, -29, 54.5, 126.5, -31, 56, 130, 3.4, 3.4), 2.5), 2.5)
'''; W('wing', BONES)
    # ---- trunk and tail
    leg = {}; HIND = (30, 9.5, 56); FORE = (-32, 10.5, 54)
    leg['hl'] = dict(S=-1, K=(10, 19, 34), A=(36, 17, 18), F=(25, 17.5, 5.4), up=0); leg['hr'] = dict(S=1, K=(21, 19, 31.5), A=(49, 17, 20), F=(44, 17.5, 5.4), up=0)
    leg['fl'] = dict(S=-1, K=(-27, 19.5, 37), A=(-45, 18.5, 23), F=(-49, 18.5, 15.4), up=10); leg['fr'] = dict(S=1, K=(-20, 18.5, 32), A=(-37, 17.5, 14.5), F=(-40, 17.5, 5.4), up=0)
    hind = '''# Hind leg: muscles as a field that is 0 on the skin. y counts outwards from the middle. A pose is knee k, ankle a, foot f.
def upper(x, y, z, kx, ky, kz) = smin(smin(cap(x, y, z, 30, 9.5, 58, kx, ky, kz, 14.5, 7.2, 1.25), cap(x, y, z, 18, 9, 54, kx - 1, ky, kz + 3, 10, 6.2, 1.25), 6), cap(x, y, z, 41, 8.5, 55, kx + 7, ky - 1, kz + 2, 9, 5, 1.2), 6)
def shin(x, y, z, kx, ky, kz, ax, ay, az) = smin(cap(x, y, z, kx, ky, kz, ax, ay, az, 6.4, 3.5, 1.1), cap(x, y, z, kx + 5, ky, kz - 2, ax + .4, ay, az + 6, 5.2, 2.5, 1.1), 3)
'''
    fore = '''# Foreleg: muscles as a field that is 0 on the skin. y counts outwards from the middle. A pose is elbow k, wrist a, foot f.
def upper(x, y, z, kx, ky, kz) = smin(cap(x, y, z, -33, 10.5, 56, kx, ky, kz, 11.5, 5.7, 1.25), cap(x, y, z, -42, 9.5, 50, kx - 2, ky, kz + 1, 8.5, 4.6, 1.2), 6)
def shin(x, y, z, kx, ky, kz, ax, ay, az) = smin(cap(x, y, z, kx, ky, kz, ax, ay, az, 5.3, 3.3, 1.1), cap(x, y, z, kx - 2, ky, kz - 1, ax, ay, az + 6, 4.8, 2.6, 1.1), 3)
'''
    sole = 'def sole(x, y, z, ax, ay, az, fx, fy, fz) = smin(smin(cap(x, y, z, ax, ay, az, fx, fy, fz, 3.7, 3.7), cap(x, y, z, ax + 1.7, ay, az + 1, ax + 1.9, ay, az - 2.4, 2.4, 1.9), 2), cap(x, y, z, fx, fy, fz - .9, fx - 2, fy, fz - 1.8, 4.3, 3.5), 2)\n'
    W('hind', hind + sole); W('fore', fore + sole)
    def limbs(l, r):                                                     # left and right legs stand differently: the numbered script picks by the sign of y
        a, b = leg[l]['K'], leg[r]['K']; return f'upper(x, abs(y), z, lerp({a[0]}, {b[0]}, SIDE), lerp({a[1]}, {b[1]}, SIDE), lerp({a[2]}, {b[2]}, SIDE))'.replace('SIDE', 'clamp(.5 + 9 * y, 0, 1)')
    plain = 'MORE = 4\nPL = {}\ndef over(x, y, z) = 99\n'
    W('01_neck', '# with: trunk spine body\n' + plain.format(4.2) + f'neck = stretch(HEADS, -56, 236)\n')
    W('02_chest', '# with: fore wing trunk spine body\nMORE = 20\nPL = 4.6\n' + 'def over(x, y, z) = smin(' + limbs('fl', 'fr') + ', armroot(x, abs(y), z), 4)\nchest = stretch(-59, -7, 380)\n')
    W('03_hips', '# with: hind trunk spine body\nMORE = 20\nPL = 4.6\ndef over(x, y, z) = ' + limbs('hl', 'hr') + '\nhips = stretch(-10, 60, 340)\n')
    W('04_tail_a', '# with: trunk spine body\n' + plain.format(4.2) + 'tail_a = stretch(57, 140, 170)\n'); W('05_tail_b', '# with: trunk spine body\n' + plain.format(3.4) + 'tail_b = stretch(137, TAILS, 90, tip=0)\n')
    # ---- legs: toes a = degrees outwards, L = length, r = thickness, cl, cr = claw
    TOES = [dict(a=-28, fx=-1.1, fy=-2.4, L=11.5, r=2.55, bn=.004, cl=7, cr=1.55), dict(a=1, fx=-1.7, fy=0, L=14, r=2.75, n=4, cl=7.8, cr=1.7), dict(a=31, fx=-1.1, fy=2.4, L=12, r=2.5, bn=-.004, cl=6.8, cr=1.5), dict(a=-142, p=28, fx=1.6, fy=-2.2, fz=1.4, L=5.6, r=1.35, n=2, cl=4.4, cr=.95, main=0)]
    CL = []
    def limb(n, w, k, HX, g):
        q0 = leg[k]; K, A, F, S, up = q0['K'], q0['A'], q0['F'], q0['S'], q0['up']; D = []
        for q in TOES:
            q = dict(dict(p=0, n=3, bn=0, cu=0, fx=0, fz=0, le=.42, main=1), **q); q['ox'] = F[0] + q['fx']; q['oy'] = F[1] + q['fy']
            if q['main']: q['oz'] = up + .45 + .85 * q['r'] + .35; q['p'] = float(np.degrees(np.arcsin((.22 * q['r'] + .35) / q['L'])))
            else: q['oz'] = F[2] + q['fz']
            D.append(q)
        def axis(q, t): a, p = np.radians(q['a']), np.radians(q['p']); s_, h = q['bn'] * t * t, -q['cu'] * t * t; return np.stack([q['ox'] - np.cos(a) * (np.cos(p) * t + np.sin(p) * h) + np.sin(a) * s_, q['oy'] + np.sin(a) * (np.cos(p) * t + np.sin(p) * h) + np.cos(a) * s_, q['oz'] - np.sin(p) * t + np.cos(p) * h], -1)
        for q in D:                                                      # room up to the middle line of the neighbouring toe
            q['lim'] = []
            for sg in (-1, 1):
                nb = [o for o in D if o is not q and o['main'] and q['main'] and (o['a'] - q['a']) * sg > 0]
                if not nb: q['lim'] += [99, 0]; continue
                o = min(nb, key=lambda o: abs(o['a'] - q['a'])); X, Y = [], []; l = np.array([np.sin(np.radians(q['a'])), np.cos(np.radians(q['a'])), 0]) * sg; O = axis(o, np.linspace(-2, o['L'], 300))
                for t in np.linspace(.12 * q['L'], q['L'], 24):
                    c = axis(q, np.array(t)); gg = np.linspace(0, 4 * q['r'], 200); p = c + gg[:, None] * l; m = np.where(gg / q['r'] >= np.linalg.norm(p[:, None] - O[None], axis=2).min(1) / o['r'])[0]
                    if len(m): X.append(t); Y.append(gg[m[0]])
                kk, b = np.polyfit(X, Y, 1); q['lim'] += [b, kk]
        def fld(q): a, p = np.radians(q['a']), np.radians(q['p']); return f"dig(x, y, z, {f4(q['ox'], q['oy'], q['oz'], np.cos(a), np.sin(a), np.cos(p), np.sin(p), q['L'], q['r'])}, {q['n']}, {f4(q['bn'], q['cu'])})"
        toes = fld(D[0])
        for q in D[1:]: toes = f'smin({toes},\n    {fld(q)}, WEB)'
        for i, q in enumerate(D):
            L, r = q['L'], q['r']; rt = .66 * r; dc = L - .95 * rt; ar, p = np.radians(q['a']), np.radians(q['p']); s_, h_ = q['bn'] * dc * dc, .10 * rt
            w_ = (q['ox'] - np.cos(ar) * (np.cos(p) * dc + np.sin(p) * h_) + np.sin(ar) * s_, q['oy'] + np.sin(ar) * (np.cos(p) * dc + np.sin(p) * h_) + np.cos(ar) * s_, q['oz'] - np.sin(p) * dc + np.cos(p) * h_)
            CL.append(f"claw_{k}{i + 1} = aim(nail({q['cl']}, {q['cr']}, {q['le']}), {f4(w_)}, {S}, {f4(q['a'] + np.degrees(np.arctan(2 * q['bn'] * L)), q['p'])})")
        loc = lambda nm, d: f'{nm} = [' + ', '.join(f'({a:g}, {round(float(b), 3):g})' for a, b in d.items() if -80 <= a <= 80) + ']\n'
        W(n, f'# with: {w} {"wing " if w == "fore" else ""}trunk spine leg foot digits\nS = {S}\ndef root(x, y, z) = {"smin(upper(x, y, z, KX, KY, KZ), armroot(x, y, z), 4)" if w == "fore" else "upper(x, y, z, KX, KY, KZ)"}\n' + ''.join(f'{a} = {b}\n' for a, b in zip(('KX', 'KY', 'KZ', 'AX', 'AY', 'AZ', 'FX', 'FY', 'FZ'), (*K, *A, *F))) + ''.join(f'{a} = {b}\n' for a, b in zip(('HX', 'HY0', 'HZ', 'Z0', 'Z1', 'D0', 'D1', 'V0', 'V1', 'R0', 'R1', 'NZ', 'NM'), (*HX, up + .7, *g)))
          + loc('HT', girth['T']) + loc('HB', girth['B']) + loc('HW', girth['W']) + f'RC = 6\nWEB = 2.4\n# the toes as one field\ndef toes(x, y, z) = {toes}\nleg = limbskin(0)\n' + ''.join(f"toe_{i + 1} = digit({f4(q['a'], q['p'], q['L'], q['r'])}, {q['n']}, {f4(q['bn'], q['cu'], *q['lim'], q['ox'], q['oy'], q['oz'])})\n" for i, q in enumerate(D)))
    gz = lambda k, *r: (leg[k]['K'][2] + 24, leg[k]['K'][2] + 11, leg[k]['K'][2] + 17, *r)          # top of the part, and where it dives under the skin of the trunk
    limb('06_hind_left', 'hind', 'hl', HIND, gz('hl', 37, 43, 15, 27, 330, 236)); limb('07_hind_right', 'hind', 'hr', HIND, gz('hr', 37, 43, 15, 27, 330, 236)); limb('08_fore_left', 'fore', 'fl', FORE, gz('fl', 30, 36, 13, 25, 270, 224)); limb('09_fore_right', 'fore', 'fr', FORE, gz('fr', 30, 36, 13, 25, 270, 224))
    # ---- wing arms and fingers
    ARM = np.array([(-26, 5, 60), (-15, 16, 71), (-5, 27.5, 83), (-1.5, 34, 91), (-8, 39.5, 100.5), (-19, 47, 113.5), (-30, 55, 128), (-32.5, 56.8, 131)], float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ARM, axis=0), axis=1))]; g = np.linspace(0, t[-1], 400); c = CubicSpline(t, ARM); A_ = c(g); ln = t[-1]; ta = np.gradient(A_, g, axis=0); ta /= np.linalg.norm(ta, axis=1)[:, None]
    ra = N - ta * (ta @ N)[:, None]; ra /= np.linalg.norm(ra, axis=1)[:, None]; tabs = ''.join(table(nm + 'XYZ'[k], V[:, k], 4, g)[0] for nm, V in (('P', A_), ('E', ra)) for k in range(3))
    armtxt = lambda S: f'''# with: fore wing trunk spine
# Wing arm: rings across its bone, solved against the same field as the chest, so that it grows out of the shoulder.
S = {S}
{tabs}HT = [{', '.join(f'({a:g}, {round(float(b), 3):g})' for a, b in girth['T'].items() if -64 <= a <= 24)}]
HB = [{', '.join(f'({a:g}, {round(float(b), 3):g})' for a, b in girth['B'].items() if -64 <= a <= 24)}]
HW = [{', '.join(f'({a:g}, {round(float(b), 3):g})' for a, b in girth['W'].items() if -64 <= a <= 24)}]
def all(x, y, z) = smin(lump(x, y, z, spl(HT, 8, x), spl(HB, 8, x), spl(HW, 8, x)), smin(upper(x, y, z, {f4(leg['fl' if S < 0 else 'fr']['K'])}), arm(x, y, z), 4), 5)
def ahit(X, Y, Z, dx, dy, dz, r) = clamp(r - .9 * all(X + r * dx, Y + r * dy, Z + r * dz), .1, 13)
def ahit3(X, Y, Z, dx, dy, dz, r) = ahit(X, Y, Z, dx, dy, dz, ahit(X, Y, Z, dx, dy, dz, ahit(X, Y, Z, dx, dy, dz, r)))
def ahit9(X, Y, Z, dx, dy, dz) = ahit3(X, Y, Z, dx, dy, dz, ahit3(X, Y, Z, dx, dy, dz, ahit3(X, Y, Z, dx, dy, dz, 1.5)))
def apt(X, Y, Z, dx, dy, dz, tx, ty, tz, u, r, q=max(.05, r + lerp(hide(X + r * dx, S * (Y + r * dy), Z + r * dz), .30 * tiles(X + r * dx, Y + r * dy, Z + r * dz, 1.9, tx, ty, tz), ss(8, 20, u)) - 3 * ss(.9, 2.6, arm(X + r * dx, Y + r * dy, Z + r * dz)) - 3 * ss(15, 9, u))) = (X + q * dx, S * (Y + q * dy), Z + q * dz)
def aat(c, k, X, Y, Z, ex, ey, ez, tx, ty, tz, u, dx=c * ex + k * (ty * ez - tz * ey), dy=c * ey + k * (tz * ex - tx * ez), dz=c * ez + k * (tx * ey - ty * ex)) = apt(X, Y, Z, dx, dy, dz, tx, ty, tz, u, ahit9(X, Y, Z, dx, dy, dz))
def aring(u, M, X=spl(PX, 4, u), Y=spl(PY, 4, u), Z=spl(PZ, 4, u), a=spl(PX, 4, u + .2) - spl(PX, 4, u - .2), b=spl(PY, 4, u + .2) - spl(PY, 4, u - .2), d=spl(PZ, 4, u + .2) - spl(PZ, 4, u - .2), ex=spl(EX, 4, u), ey=spl(EY, 4, u), ez=spl(EZ, 4, u)) = [aat(cos(2 * pi * j / M), sin(2 * pi * j / M), X, Y, Z, ex, ey, ez, a / .4, b / .4, d / .4, u) for j in range(M)]
arm_skin = sheet([aring({round(ln, 3)} * i / (round(260 * Q) - 1), round(112 * Q)) for i in range(round(260 * Q))], t=0, closed=true) | mat("skin", color=(.32, .10, .07), roughness=.6)
'''
    fing = '''def fr(u, r0, r1) = (r0 + (r1 - r0) * pow(u, .8) + .30 * r0 * gs((u - .40) / .022) + .24 * r0 * gs((u - .72) / .018)) * sqrt(min(1, (1.004 - u) / .02))
def fpt(u, c, k, r0, r1, x0, y0, z0, x1, y1, z1, x2, y2, z2, x3, y3, z3, r=fr(u, r0, r1)) = rod(u, c, k, x0, y0, z0, x1, y1, z1, x2, y2, z2, x3, y3, z3, %s, r * (1 + .09 * tiles(bz(x0, x1, x2, x3, u) + r * c, bz(y0, y1, y2, y3, u) + r * k, bz(z0, z1, z2, z3, u), 1.4, .3, .5, .4)))
def finger(L, r0, r1, x0, y0, z0, x1, y1, z1, x2, y2, z2, x3, y3, z3) = sheet([[fpt(i / (round(1.9 * L * Q) - 1), cos(2 * pi * j / round(34 * Q)), sin(2 * pi * j / round(34 * Q)), r0, r1, x0, y0, z0, x1, y1, z1, x2, y2, z2, x3, y3, z3) for j in range(round(34 * Q))] for i in range(round(1.9 * L * Q))], t=0, closed=true) | mat("bone", color=(.30, .12, .09), roughness=.6)
'''
    # thin skin between the bones: u from the wrist outwards, v across. The free edge is scalloped, the skin bellies out and has creases.
    skin = '''def crumple(x, y, z, u, v, k) = .15 * sin(k * v + 1.6 * sin(4.2 * u + 5 * v)) * ss(.12, .35, u) * pow(max(0, sin(pi * v)), .5) + .12 * sin(34 * u + 5 * sin(2.6 * pi * v) + 3 * v) * ss(.45, .9, u) + .10 * scales(x, y, z, 2.2)
def skinpt(u, v, k, B, x, y, z, n=B * pow(max(0, sin(pi * v)), .9) * u * (1.25 - .45 * u) + crumple(x, y, z, u, v, k)) = (x + n * NX, S * (y + n * NY), z + n * NZ)
def scallop(u, v, c) = u * (1 - c * u * u * pow(max(0, sin(pi * v)), .85))
'''
    fingers, skins = '', ''
    knuckle = '''# the wrist: a scaly ball that rounds off the end of the arm
def knob(a, b, x=cos(a) * cos(b), y=sin(a) * cos(b), z=sin(b), r=3.36 + .30 * tiles(3.4 * x - 31, 3.4 * y + 56, 3.4 * z + 130, 1.9, -.6, .4, .7)) = (-31 + r * x, S * (56 + r * y), 130 + r * z)
knuckle = sheet([[knob(2 * pi * j / round(80 * Q), -1.54 + 3.08 * i / (round(60 * Q) - 1)) for j in range(round(80 * Q))] for i in range(round(60 * Q))], t=0, closed=true) | mat("bone", color=(.30, .12, .09), roughness=.6)
'''
    for i, (b, r0, r1) in enumerate(zip(FB, (2.5, 2.2, 2.1, 2.1), (.62, .5, .5, .5))): fingers += f'bone_{i + 1} = finger({f4(np.linalg.norm(b[3] - b[0]))}, {r0}, {r1}, ' + ', '.join('S * ' + str(round(float(v), 3)) if j % 3 == 1 else str(round(float(v), 3)) for j, v in enumerate(b.ravel())) + ')\n'
    bzs = lambda b, t: tuple('bz(' + ', '.join(str(round(float(v), 3)) for v in b[:, k]) + f', {t})' for k in range(3))
    for i in range(3):
        a, b = bzs(FB[i], 'w'), bzs(FB[i + 1], 'w'); skins += f'def p{i + 1}(u, v, w=scallop(u, v, {(.20, .22, .24)[i]})) = skinpt(u, v, {(15, 17, 17)[i]}, {(8, 9, 9)[i]}, ' + ', '.join(f'lerp({p}, {q}, v)' for p, q in zip(a, b)) + ')\n'
        m = round(np.linalg.norm(TIPS[i] - TIPS[i + 1]) * 1.35); skins += f'web_{i + 1} = sheet([[p{i + 1}(.05 + .95 * i / (round(128 * Q) - 1), j / (round({m} * Q) - 1)) for j in range(round({m} * Q))] for i in range(round(128 * Q))], t=.45) | mat("web", color=(.42, .13, .08), roughness=.5)\n'
    # between the last finger, the arm and the body: a patch through its four edges
    def fit(p):                                                          # cubic Bezier through a list of points
        q = np.linspace(0, 1, len(p)); m = 1 - q; Bn = np.stack([m ** 3, 3 * m * m * q, 3 * m * q * q, q ** 3], 1); r = p - Bn[:, [0]] * p[0] - Bn[:, [3]] * p[-1]; c = np.linalg.lstsq(Bn[:, 1:3], r, rcond=None)[0]; return np.array([p[0], *c, p[-1]])
    i0, i1 = [np.linalg.norm(A_ - v, axis=1).argmin() for v in (Sh, Wr)]; back = A_[i0:i1 + 1][::-1].copy(); back[0], back[-1] = Wr, Sh; q = np.linspace(0, 1, 400); arcs = np.r_[0, np.cumsum(np.linalg.norm(np.diff(back, axis=0), axis=1))]; back = np.stack([np.interp(q * arcs[-1], arcs, back[:, k]) for k in range(3)], 1)
    top = fit(back); tip = TIPS[3]; low = np.array([tip, tip + .30 * (Hip - tip) + .26 * (E - tip), tip + .68 * (Hip - tip) + .30 * (E - Hip), Hip]); flank = np.array([Sh, Sh + (Hip - Sh) / 3, Sh + 2 * (Hip - Sh) / 3, Hip])
    tb, lb, fb, kb = bzs(top, 'v'), bzs(low, 'v'), bzs(FB[3], 'u'), bzs(flank, 'u'); c3 = lambda k: f'(1 - u) * {tb[k]} + u * {lb[k]} + (1 - v) * {fb[k]} + v * {kb[k]} - ((1 - u) * (1 - v) * {Wr[k]} + (1 - u) * v * {Sh[k]} + u * (1 - v) * {tip[k]} + u * v * {Hip[k]})'
    skins += f'def p4(u, v) = skinpt(u, v, 19, 7, {c3(0)}, {c3(1)}, {c3(2)})\nweb_4 = sheet([[p4(.012 + .988 * i / (round(135 * Q) - 1), .99 * j / (round(140 * Q) - 1)) for j in range(round(140 * Q))] for i in range(round(135 * Q))], t=.45) | mat("web", color=(.42, .13, .08), roughness=.5)\n'
    # in front of the arm: from the wrist to the base of the neck
    front = np.array([Wr, Wr + .30 * (Nb - Wr) + .30 * (E - Wr), Wr + .74 * (Nb - Wr) + .16 * (E - Wr), Nb]); a, b = bzs(top, 'u'), bzs(front, 'u'); skins += 'def p5(u, v) = skinpt(.6 * v, u, 8, 2.5, ' + ', '.join(f'lerp({p}, {q}, v)' for p, q in zip(a, b)) + ')\nweb_5 = sheet([[p5(.04 + .95 * i / (round(120 * Q) - 1), j / (round(44 * Q) - 1)) for j in range(round(44 * Q))] for i in range(round(120 * Q))], t=.45) | mat("web", color=(.42, .13, .08), roughness=.5)\n'
    def euler(M): return np.degrees([np.arctan2(M[2, 1], M[2, 2]), np.arcsin(-np.clip(M[2, 0], -1, 1)), np.arctan2(M[1, 0], M[0, 0])])
    def stand(up, lean): up = unit(np.array(up, float)); l = np.array(lean, float); l = unit(l - up * (l @ up)); return euler(np.stack([-l, np.cross(up, -l), up], 1))   # z -> up, the horn bends towards lean
    for S, n in ((-1, 'left'), (1, 'right')):
        W('10_arm_left' if S < 0 else '10_arm_right', armtxt(S)); m = np.array([1, S, 1]); d = unit(Wr - E); th = unit(d + .55 * unit(np.array([-1, .1, .1]))); thumb = f"thumb = nail(9, 1.7, .5) | rot({f4(stand(th * m, np.array([-.6, .3, -1]) * m))}) | move({f4((Wr + 1.2 * th) * m)})\n"
        W(f'{11 if S < 0 else 12}_wing_{n}', f'# with: beam digits\n# Finger bones and the skin between them.\nS = {S}\nNX = {f4(N[0])}\nNY = {f4(N[1])}\nNZ = {f4(N[2])}\n' + fing % f4(N * m) + skin + fingers + skins + thumb + knuckle)
    # ---- head
    exec(open('head.py').read(), {**globals(), **locals()})
    W('18_claws', '# with: digits\n# Claws, each set in the end of its toe: hl = hind left, fr = front right ...\n' + '\n'.join(CL) + '\n')
    # ---- spikes along the back and the spade at the end of the tail
    q = [S0 + 13]
    while q[-1] < S1 - 9: q.append(q[-1] + float(np.interp(q[-1], [S0, -60, -10, 60, 150, S1], [6.2, 9.6, 8.6, 8.2, 6.8, 5])))
    L = np.interp(q, [S0, S0 + 14, -90, -60, -15, 40, 90, 160, S1], [5, 7.5, 10, 8.6, 8, 8, 7.5, 5, 3.4]); rows = []
    for a, l in zip(q, L): t_, r_, u_ = fr(a); rows.append((at(a) + u_ * (gr[0](a) - .8), stand(u_ + .35 * t_, t_), l))
    lst = lambda r: '[' + ', '.join('(' + f4(v) + ')' for v in r) + ']'
    t_, r_, u_ = fr(S1 - 2); O = at(S1 - 2); w = np.array([-.42, -.88, .22]); w = unit(w - t_ * (t_ @ w)); v = np.cross(w, t_)
    W('19_spikes', f'''# with: digits
# One flat, curved spike, set along the whole back; size by place. The tail ends in a spade with two barbs.
_spike = spike(1, .27, .42, .42, round(26 * Q), round(20 * Q)) | mat("horn", color=(.3, .24, .18), roughness=.4)
spikes = inst(_spike, at={lst(r[0] for r in rows)}, rot={lst(r[1] for r in rows)}, scale=[(l * 1.15, l * 1.15, l) for l in [{f4([r[2] for r in rows])}]])
def spadew(u) = 1.8 * (1 - ss(.05, .2, u)) + 6.8 * ss(.02, .24, u) * pow(max(0, 1 - pow(max(0, (u - .22) / .78), 1.25)), .9)
def spadept(u, c, k, w=max(.03, spadew(u)), h=(1.9 * (1 - .75 * u) * pow(abs(k), 1.5) * (.42 + .58 * gs(c * w / 1.5))) * k / max(.001, abs(k)) * sqrt(min(1, (1.003 - u) / .03)) + .13 * k * ss(.15, .4, abs(c)) * ss(1, .8, abs(c)) * ss(1, .85, u) * sin(3.1 * w * abs(c) - 26 * u) + .05 * k * sin(60 * u + 3 * abs(c)), l=24 * u - 6.5 * pow(abs(c), 1.6) * gs((u - .24) / .16)) = (OX + l * TX + w * c * VX + h * NX, OY + l * TY + w * c * VY + h * NY, OZ + l * TZ + w * c * VZ + h * NZ)
''' + ''.join(f'{nm}{ax} = {f4(vv[k])}\n' for nm, vv in (('O', O), ('T', t_), ('V', v), ('N', w)) for k, ax in enumerate('XYZ')) + 'spade = sheet([[spadept(i / (round(120 * Q) - 1), cos(2 * pi * j / round(120 * Q)), sin(2 * pi * j / round(120 * Q))) for j in range(round(120 * Q))] for i in range(round(120 * Q))], t=0, closed=true) | mat("horn", color=(.3, .24, .18), roughness=.4)\n' + '''# a ribbed collar where the tail runs into the spade
def collarpt(q, c, k, r=2.75 * sqrt(max(.004, 1 - q * q)) * (1 + .05 * sin(9 * q)), l=1.6 + 5.5 * q) = (OX + l * TX + r * (c * VX + k * NX), OY + l * TY + r * (c * VY + k * NY), OZ + l * TZ + r * (c * VZ + k * NZ))
collar = sheet([[collarpt(-1 + 2 * i / (round(60 * Q) - 1), cos(2 * pi * j / round(48 * Q)), sin(2 * pi * j / round(48 * Q))) for j in range(round(48 * Q))] for i in range(round(60 * Q))], t=0, closed=true) | mat("horn", color=(.3, .24, .18), roughness=.4)
''')
    exec(open('ruins.py').read(), {**globals(), **locals()})
    print('spine from', round(S0, 1), 'to', round(S1, 1), '; head at', at(S0).round(1), '; toes', len(CL))
