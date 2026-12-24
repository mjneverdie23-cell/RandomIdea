"""Turns one joint at a time and reports how far it gets before the parts touch (more than 1 cubic millimetre)."""
import numpy as np, manifold3d as mf, io, contextlib, pose
from pose import Q, NECK, SHOULDER, r, X, Y, Z, T, part, man
def solid(ps): return mf.Manifold.batch_boolean([man(m) for _, m, _ in ps], mf.OpType.Add).simplify(.05)
def mv(s, M): return s.transform(np.asarray(M)[:3, :4])
A, F, H, TH, B, TO, HD = [solid(p) for p in (part('05_upper_arm'), part('06_forearm'), part('07_hands', 'open'), part('08_thigh'), part('09_boot'), part('04_torso'), part('01_head'))]; HA = solid(part('03_hair')); C = solid(part('11_cape')); AR = mv(A, T(SHOULDER) @ r(-17, Y) @ T([11.4, 0, 0])); AL = AR.mirror([1, 0, 0])
def lim(f, seq):
    ok = None; b0 = None
    for a in seq:
        v = f(a)
        if b0 is None: b0 = v
        if v > b0 + 1.0: break
        ok = a
    return ok
hip = T([7.6, 0, 42]); sh = T(SHOULDER); body = TO + C
R = {'elbow bends forward': lim(lambda a: (A ^ mv(F, T([0, 0, -Q['UAL']]) @ r(-a, X))).volume(), range(0, 121, 5)),
 'elbow turns (bent 40)': lim(lambda a: (A ^ mv(F, T([0, 0, -Q['UAL']]) @ r(a, Z) @ r(-40, X))).volume(), range(0, 91, 10)),
 'arm swings forward': lim(lambda a: (body ^ mv(A, sh @ r(-17, Y) @ r(-a, X) @ T([11.4, 0, 0]))).volume(), range(0, 181, 10)),
 'arm swings back': lim(lambda a: (body ^ mv(A, sh @ r(-17, Y) @ r(a, X) @ T([11.4, 0, 0]))).volume(), range(0, 91, 10)),
 'arm lifts sideways': lim(lambda a: (body ^ mv(A, sh @ r(-a, Y) @ T([11.4, 0, 0]))).volume(), range(17, 120, 5)),
 'knee bends back': lim(lambda a: (TH ^ mv(B, T([0, 0, -Q['THL']]) @ r(a, X))).volume(), range(0, 91, 5)),
 'leg swings forward': lim(lambda a: (body ^ mv(TH, hip @ r(-13, Y) @ r(-a, X))).volume(), range(0, 91, 5)),
 'leg swings back': lim(lambda a: (body ^ mv(TH, hip @ r(-13, Y) @ r(a, X))).volume(), range(0, 61, 5)),
 'wrist tilts': lim(lambda a: (F ^ mv(H, T([0, 0, -Q['FAL']]) @ r(a, X))).volume(), range(0, 46, 5)),
 'head turns, hair clear of body and arms': lim(lambda a: ((HD + HA).simplify(.05) ^ mv(TO + C + AR + AL, r(a, Z) @ T([0, -.5, -Q['NKZ']]))).volume(), range(0, 91, 5)),
 'head nods': lim(lambda a: ((HD + HA).simplify(.05) ^ mv(TO + C, r(a, X) @ T([0, -.5, -Q['NKZ']]))).volume(), range(0, 41, 5))}
for k, v in R.items(): print(f'{k}: {v} degrees')
