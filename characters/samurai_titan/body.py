"""Camera and muscle body of the samurai titan.

The camera is chosen to match the reference picture (1672 x 941 pixels). Every joint is given as a
picture position plus a distance from the camera, so the pose lines up with the drawing by construction.
World: metres, Z up, ground at 0, the titan looks towards -Y.
"""
import numpy as np
from math import sin, cos, pi, radians, sqrt

W, H, F, PITCH, D0 = 1672, 941, 2720.0, radians(12), 20.0
RIGHT = np.array([1, 0, 0.0]); FWD = np.array([0, cos(PITCH), sin(PITCH)]); UP = np.array([0, -sin(PITCH), cos(PITCH)])
def rel(px, py, d): return RIGHT * (px - W / 2) / F * d + UP * (H / 2 - py) / F * d + FWD * d
EYE = np.array([0, 0, 6.1]) - rel(985, 770, D0)
def at(px, py, d): return EYE + rel(px, py, d)
def ray(px, py):
    v = rel(px, py, 1.0); return EYE, v / np.linalg.norm(v)
def pix(p):
    q = np.asarray(p, float) - EYE; d = q @ FWD
    return np.stack([W / 2 + F * (q @ RIGHT) / d, H / 2 - F * (q @ UP) / d, d], -1)
def ppm(d): return F / d          # pixels per metre at distance d

unit = lambda v: v / np.linalg.norm(v)
def spline(P, n):
    """Catmull-Rom through the rows of P, n samples evenly spaced in row index."""
    P = np.asarray(P, float); m = len(P) - 1; out = []
    E = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    for t in np.linspace(0, m - 1e-9, n):
        i = int(t); w = t - i; a, b, c, d = E[i:i + 4]
        out.append(.5 * (2 * b + (c - a) * w + (2 * a - 5 * b + 4 * c - d) * w * w + (3 * b - a - 3 * c + d) * w ** 3))
    return np.array(out)

class Tube:
    """A limb: rings along a curved axis. Row = x, y, z, half width along `side`, half depth across it."""
    def __init__(s, name, rows, side, twist=0.5, strands=26, ridge=0.05, seed=1, n=44, m=132, power=1.0):
        s.name, s.twist = name, twist
        R = spline(rows, n); s.C, s.A, s.B = R[:, :3], np.maximum(R[:, 3], .01), np.maximum(R[:, 4], .01)
        T = np.gradient(s.C, axis=0); s.T = T / np.linalg.norm(T, axis=1)[:, None]
        side = np.asarray(side, float); s.U = np.array([unit(side - t * (side @ t)) for t in s.T]); s.V = np.cross(s.T, s.U)
        s.n, s.m = n, m
        rng = np.random.default_rng(seed); th = np.arange(m) * 2 * pi / m; sv = np.linspace(0, 1, n)
        # rope-like muscle strands: each has its own position, width and strength
        q = np.zeros((n, m)); cen = np.sort(rng.uniform(0, 2 * pi, strands)); wid = rng.uniform(.6, 1.5, strands) * 2 * pi / strands; amp = rng.uniform(.45, 1, strands); ph = rng.uniform(0, 6, strands)
        for c, w, a, p in zip(cen, wid, amp, ph):
            d = (th[None] - c - twist * sv[:, None] - .10 * np.sin(5 * sv[:, None] + p) + pi) % (2 * pi) - pi
            q = np.maximum(q, a * np.sqrt(np.clip(1 - (d / w) ** 2, 0, 1)))
        end = np.clip(np.minimum(sv, 1 - sv) * 9, 0, 1)[:, None]
        r = 1 + ridge * (q * 1.6 - .8) * end
        ca, sa = np.cos(th), np.sin(th)
        e = lambda v: np.sign(v) * np.abs(v) ** power
        s.G = s.C[:, None] + r[..., None] * (s.A[:, None, None] * e(ca)[None, :, None] * s.U[:, None] + s.B[:, None, None] * e(sa)[None, :, None] * s.V[:, None])
    def point(s, t, th, lift=0.0):
        """Point on the smooth limb (no strands) at t in 0..1 along it and angle th round it, plus its outward normal."""
        f = t * (s.n - 1); i = min(int(f), s.n - 2); w = f - i; L = lambda X: X[i] * (1 - w) + X[i + 1] * w
        a, b, U, V = L(s.A), L(s.B), L(s.U), L(s.V)
        nrm = unit(U * cos(th) / a + V * sin(th) / b)
        return L(s.C) + a * cos(th) * U + b * sin(th) * V + nrm * lift, nrm
    def mesh(s):
        V = s.G.reshape(-1, 3); m = s.m
        Q = [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for i in range(s.n - 1) for j in range(m)]
        k = len(V); V = np.vstack([V, s.C[0], s.C[-1]])
        Q += [[k, (j + 1) % m, j] for j in range(m)] + [[k + 1, (s.n - 1) * m + j, (s.n - 1) * m + (j + 1) % m] for j in range(m)]
        return V, Q

def R(px, py, d, a, b): return [*at(px, py, d), a, b]
def px_rows(rows, depth=.85):            # row = px, py, d, half width in pixels
    return [R(x, y, d, w / ppm(d), depth * w / ppm(d)) for x, y, d, w in rows]

# The chest is turned about 38 degrees to the viewer's left and rolled 18 degrees.
yaw, roll = radians(38), radians(18)
SIDE = RIGHT * cos(yaw) * cos(roll) + UP * cos(yaw) * sin(roll) - FWD * sin(yaw)

def limbs():
    T = {}
    T["torso"] = Tube("torso", [R(850, 212, 19.2, .8, .55), R(862, 268, 19.25, 1.42, .95), R(862, 340, 19.35, 1.86, 1.26), R(882, 425, 19.5, 1.72, 1.2), R(920, 505, 19.7, 1.36, 1.02),
                               R(950, 575, 19.85, 1.14, .88), R(970, 640, 19.95, 1.12, .88), R(986, 705, 20, 1.2, .9), R(998, 770, 20.05, .95, .8), R(1003, 838, 20.05, .42, .45)], SIDE, twist=.35, strands=44, ridge=.035, seed=3, n=56, m=176)
    T["neck"] = Tube("neck", [R(850, 262, 19.7, 1.0, .75), R(800, 222, 19.55, .74, .6), R(755, 185, 19.3, .5, .44), R(712, 140, 18.95, .34, .32)], SIDE, twist=.5, strands=26, ridge=.06, seed=4)
    T["trapL"] = Tube("trapL", [R(755, 165, 19.45, .26, .28), R(830, 185, 19.4, .46, .46), R(920, 190, 19.0, .62, .6), R(1010, 200, 18.6, .5, .5)], UP, strands=18, ridge=.07, seed=5, n=30, m=96)
    T["trapR"] = Tube("trapR", [R(760, 200, 19.8, .26, .26), R(705, 285, 20.2, .42, .42), R(630, 310, 20.5, .5, .5)], UP, strands=16, ridge=.07, seed=6, n=26, m=96)
    # image right = his left arm, reaching towards the viewer
    T["shoulderL"] = Tube("shoulderL", [R(985, 190, 18.7, .45, .45), R(1040, 205, 18.5, .82, .8), R(1105, 220, 18.3, .84, .82), R(1165, 235, 18.15, .62, .62), R(1205, 200, 18.1, .16, .2)], UP, strands=22, ridge=.07, seed=7, n=34)
    T["hookL1"] = Tube("hookL1", px_rows([(1120, 170, 18.1, 26), (1170, 152, 18.15, 27), (1203, 166, 18.2, 22), (1220, 200, 18.2, 9)]), UP, strands=8, ridge=.05, seed=31, n=24, m=40)
    T["hookL2"] = Tube("hookL2", px_rows([(1080, 180, 17.95, 24), (1130, 168, 17.95, 26), (1168, 178, 17.98, 20), (1192, 200, 18.0, 9)]), UP, strands=8, ridge=.05, seed=32, n=24, m=40)
    T["upperL"] = Tube("upperL", [R(1035, 235, 18.5, .62, .6), R(1095, 275, 18.2, .70, .66), R(1160, 318, 17.9, .62, .6), R(1225, 368, 17.6, .55, .55), R(1290, 440, 17.4, .55, .5)], UP, twist=.6, strands=24, ridge=.07, seed=8, n=34)
    T["foreL"] = Tube("foreL", px_rows([(1215, 335, 17.55, 58), (1275, 430, 17.38, 80), (1352, 530, 17.25, 84), (1418, 628, 17.12, 72), (1455, 684, 17.05, 54), (1476, 714, 17.03, 44)]), RIGHT, strands=26, ridge=.06, seed=9)
    T["shieldL"] = Tube("shieldL", px_rows([(1246, 190, 17.05, 48), (1282, 238, 17.0, 98), (1345, 337, 16.85, 124), (1415, 465, 16.7, 128), (1476, 592, 16.6, 112), (1526, 706, 16.5, 78), (1560, 780, 16.45, 42), (1582, 835, 16.4, 14)], .72), RIGHT, twist=.25, strands=34, ridge=.03, seed=10, n=48)
    # image left = his right arm, further away
    T["shoulderR"] = Tube("shoulderR", [R(668, 332, 20.3, .52, .55), R(632, 356, 20.45, .66, .68), R(604, 398, 20.55, .60, .62), R(592, 440, 20.6, .46, .46)], FWD, strands=20, ridge=.07, seed=11, n=30)
    T["upperR"] = Tube("upperR", px_rows([(618, 360, 20.5, 70), (612, 440, 20.5, 88), (604, 520, 20.4, 82), (588, 590, 20.3, 66), (565, 640, 20.2, 58)]), RIGHT, twist=.5, strands=24, ridge=.07, seed=12, n=34)
    T["foreR"] = Tube("foreR", px_rows([(568, 600, 20.25, 52), (548, 670, 20.1, 78), (510, 755, 19.9, 84), (465, 840, 19.7, 68), (425, 920, 19.55, 50), (400, 985, 19.45, 38)]), RIGHT, strands=26, ridge=.06, seed=13)
    T["shieldR"] = Tube("shieldR", px_rows([(436, 452, 19.35, 26), (428, 520, 19.25, 66), (404, 610, 19.15, 84), (374, 710, 19.05, 80), (350, 810, 18.95, 66), (338, 910, 18.9, 48), (338, 1000, 18.85, 26), (342, 1060, 18.8, 8)], .8), RIGHT, twist=.25, strands=34, ridge=.03, seed=14, n=48)
    T["linkR"] = Tube("linkR", px_rows([(448, 520, 19.35, 30), (490, 512, 19.55, 33), (528, 570, 19.95, 36), (562, 622, 20.2, 40)]), RIGHT, strands=14, ridge=.06, seed=30, n=24, m=80)
    # legs; below the picture edge the knees, shins and feet are placed directly in the world
    T["thighL"] = Tube("thighL", px_rows([(1062, 640, 19.8, 92), (1118, 690, 19.5, 128), (1190, 782, 19.15, 143), (1268, 872, 18.8, 128), (1340, 950, 18.5, 98), (1378, 1000, 18.4, 82)], .95), RIGHT, twist=.5, strands=30, ridge=.06, seed=15, n=48)
    T["thighR"] = Tube("thighR", px_rows([(915, 735, 20.3, 88), (858, 776, 20.25, 128), (768, 852, 20.05, 150), (652, 922, 19.8, 122), (585, 985, 19.6, 96), (558, 1025, 19.55, 82)], .95), RIGHT, twist=-.5, strands=30, ridge=.06, seed=16, n=48)
    kL, kR = at(1372, 990, 18.42), at(566, 1012, 19.55)
    for n, k, foot, seed in (("L", kL, np.array([3.55, .35, .95]), 17), ("R", kR, np.array([-3.75, 1.2, .95]), 18)):
        ax = foot - k; back = np.array([0, 1.0, 0])
        T["shin" + n] = Tube("shin" + n, [[*(k + ax * t + back * o), a, b] for t, o, a, b in ((-.04, 0, .5, .52), (.12, .06, .62, .66), (.32, .22, .72, .84), (.55, .16, .56, .66), (.8, .02, .38, .44), (1.0, 0, .36, .42))], RIGHT, twist=.3, strands=26, ridge=.06, seed=seed)
        h = unit(np.array([.35 if n == "L" else -.45, -1, 0])); f = foot
        T["foot" + n] = Tube("foot" + n, [[*(f + h * t + np.array([0, 0, z - .95])), a, b] for t, z, a, b in ((-.62, .36, .30, .32), (-.35, .44, .38, .42), (.10, .55, .42, .53), (.60, .43, .50, .41), (1.10, .28, .60, .27), (1.45, .20, .60, .19))], np.cross(h, [0, 0, 1]), twist=.1, strands=16, ridge=.05, seed=seed + 2, n=34, m=96)
    return T
