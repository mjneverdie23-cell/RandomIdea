"""House rules for anyone who strikes a ball: the legs never open past 80 degrees, the toes come up as the leg follows through, the eyes go with the ball."""
import math
import numpy as np
from jj.fig_pose import Skel, STAND, Rx, Rz, unit, D2R
CAP = 78.                                                      # a little under 80: builds differ by a degree or two


def spread(k):
    """angle between the two legs, hip to ankle, in degrees"""
    a, b = (unit(k.an[q] - k.hip[q]) for q in 'LR'); return math.degrees(math.acos(float(np.clip(a @ b, -1, 1))))


def look_at(pose, d, w=1., lim=(68., 40.)):
    """turn the head toward direction d (figure frame: y ahead, x to its right, z up); w = how much"""
    if w <= 0: return pose
    k = Skel({}, pose); v = k.Rn.T @ unit(d); p = math.degrees(-math.asin(float(np.clip(v[2], -1, 1)))); yaw = math.degrees(math.atan2(-v[0], v[1])); p, yaw = float(np.clip(p, -lim[1], lim[1])), float(np.clip(yaw, -lim[0], lim[0]))
    u = (Rz(yaw * D2R) @ Rx(-p * D2R)).T @ k.Rn.T @ np.array([0, 0, 1.]); r = .75 * math.degrees(math.atan2(u[0], u[2])); h = np.asarray(pose.get('hed', STAND['hed']), float); return dict(pose, hed=tuple(h + (np.array([p, r, yaw]) - h) * w))


def tidy(pose, side='R', toes=0., look=None, w=1., cap=CAP, keep_kick=False):
    """side = the kicking leg; toes 0..1 = how far into the follow-through; keep_kick = close the angle with the other leg (overhead kicks)"""
    k = Skel({}, pose); sg = 1. if side == 'R' else -1.; pose = dict(pose); a = spread(k)
    if a > cap:
        q = ('L' if side == 'R' else 'R') if keep_kick else side; o = 'L' if q == 'R' else 'R'; d, e = k.an[q] - k.hip[q], unit(k.an[o] - k.hip[o]); L = np.linalg.norm(d); d = d / L; n = unit(d - e * (d @ e)); t = k.hip[q] + (e * math.cos(cap * D2R) + n * math.sin(cap * D2R)) * L; f = t / k.H; s_ = 1. if q == 'R' else -1.; pose['f' + q] = (f[0] * s_, f[1], f[2]); k = Skel({}, pose)
    if toes > 0:
        d = unit(k.an[side] - k.kn[side]); lift = math.degrees(math.acos(float(np.clip(-d[2], -1, 1)))); z = toes * float(np.clip((lift - 12) / 22, 0, 1)); t = pose.get('t' + side, STAND['t' + side]); pose['t' + side] = (t[0] + (float(np.clip(t[0], -14, 14)) - t[0]) * z, t[1] + (max(t[1], lift - 14) - t[1]) * z, t[2])
    return look_at(pose, look, w) if look is not None else pose
