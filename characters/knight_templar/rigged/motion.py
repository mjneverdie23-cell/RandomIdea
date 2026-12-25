"""The victory motion: he takes the planted sword, sweeps it across and thrusts it overhead.

Everything is expressed as D[bone][frame], the 4x4 move that carries a bone from
its sculpted place to where it is in that frame.
  python motion.py          prints the checks and writes out/motion.npz
"""
import numpy as np
from skeleton import BONES, HAND_R, SWORD, FINGERS, THUMB, finger_points, hr, V, E_R, S_R, W_R

FPS, LAST = 20, 4.6
T = np.arange(int(round(LAST * FPS)) + 1) / FPS
unit = lambda v: v / np.linalg.norm(v, axis=-1, keepdims=True)

def pchip(ts, ys, t):
    """Smooth curve through the keys that never overshoots them."""
    ts, ys = np.array(ts, float), np.array(ys, float); one = ys.ndim == 1
    if one: ys = ys[:, None]
    h = np.diff(ts)[:, None]; d = np.diff(ys, axis=0) / h; m = np.zeros_like(ys)
    if len(ts) > 2:
        a, b = d[:-1], d[1:]; w1, w2 = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]; ok = a * b > 0
        m[1:-1][ok] = ((w1 + w2) / (w1 / np.where(ok, a, 1) + w2 / np.where(ok, b, 1)))[ok]
    t = np.clip(t, ts[0], ts[-1]); i = np.clip(np.searchsorted(ts, t, "right") - 1, 0, len(ts) - 2)
    s = ((t - ts[i]) / (ts[i + 1] - ts[i]))[:, None]; H = h[i]
    r = (2*s**3-3*s**2+1)*ys[i] + (s**3-2*s**2+s)*H*m[i] + (-2*s**3+3*s**2)*ys[i+1] + (s**3-s**2)*H*m[i+1]
    return r[:, 0] if one else r

def m2q(R):
    w = np.array([1 + R[0,0] + R[1,1] + R[2,2], 1 + R[0,0] - R[1,1] - R[2,2], 1 - R[0,0] + R[1,1] - R[2,2], 1 - R[0,0] - R[1,1] + R[2,2]])
    i = w.argmax()
    q = [np.array([w[0], R[2,1]-R[1,2], R[0,2]-R[2,0], R[1,0]-R[0,1]]), np.array([R[2,1]-R[1,2], w[1], R[0,1]+R[1,0], R[0,2]+R[2,0]]),
         np.array([R[0,2]-R[2,0], R[0,1]+R[1,0], w[2], R[1,2]+R[2,1]]), np.array([R[1,0]-R[0,1], R[0,2]+R[2,0], R[1,2]+R[2,1], w[3]])][i]
    return q / np.linalg.norm(q)
def q2m(q):
    w, x, y, z = q / np.linalg.norm(q)
    return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
def rotkeys(ts, Rs, t):
    q = [m2q(R) for R in Rs]
    for i in range(1, len(q)):
        if q[i] @ q[i - 1] < 0: q[i] = -q[i]
    return np.array([q2m(x) for x in pchip(ts, q, t)])
def aa(axis, deg):
    a = unit(np.array(axis, float)); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); r = np.radians(deg)
    return np.eye(3) + np.sin(r) * K + (1 - np.cos(r)) * K @ K
xyz = lambda x, y, z: aa((0, 0, 1), z) @ aa((0, 1, 0), y) @ aa((1, 0, 0), x)
def rt(R, p): M = np.eye(4); M[:3, :3] = R; M[:3, 3] = p; return M
def about(R, c): return rt(R, c - R @ c)
app = lambda M, p: M[:3, :3] @ p + M[:3, 3]

# ------------------------------------------------------------------- the grip
GP = V(0, -.078, -.029)                                  # where the handle crosses the palm, hand frame
TILT = np.radians(18); C, S = np.cos(TILT), np.sin(TILT)
def hand_from(g, blade, palm):
    """Hand frame that holds the handle at g, blade leaving past the thumb, palm facing `palm`."""
    b = unit(V(*blade)); z = -V(*palm); z = unit(z - (z @ b) * b); p = np.cross(z, b)
    R = np.stack([C * b + S * p, -S * b + C * p, z], 1)
    return R, V(*g) - R @ GP
sword_dir = SWORD[0] @ V(0, 0, -1)
GRIP_Z = .864
grab_g = SWORD[1] + SWORD[0] @ V(0, 0, GRIP_Z)

# time, grip point, blade direction, direction the palm faces, where the elbow points
GRAB = (grab_g, sword_dir, (-.43, -.90, .04), (-.84, -.48, .26))
SWING = [
    (1.02, *GRAB), (1.18, *GRAB),
    (1.70, (-.27, -.50, 1.30), (.66, -.70, .28), (-.24, -.54, -.81), (-.45, .40, -.80)),
    (2.20, (-.455, -.190, 1.880), (.24, 0, .97), (-.15, -.98, 0), (-.55, -.80, -.20)),
    (2.45, (-.470, -.205, 1.850), (.32, -.05, .95), (-.15, -.98, 0), (-.55, -.80, -.20)),
    (2.80, (-.480, -.250, 1.720), (.38, -.14, .92), (-.15, -.98, 0), (-.55, -.80, -.20)),
    (3.04, (-.455, -.185, 1.885), (.25, 0, .97), (-.15, -.98, 0), (-.55, -.80, -.20)),
    (3.38, (-.465, -.200, 1.862), (.30, -.04, .95), (-.15, -.98, 0), (-.55, -.80, -.20)),
    (4.60, (-.465, -.203, 1.856), (.31, -.045, .95), (-.15, -.98, 0), (-.55, -.80, -.20)),
]
frames = [hand_from(*k[1:4]) for k in SWING]
lift = hand_from(grab_g + V(-.02, .03, .16), sword_dir, (-.35, -.75, -.75))        # clears the pommel before coming down on the grip
ts = [0, .38, .66, 1.02, 1.18]
hands = [HAND_R, HAND_R, lift] + frames[:2]
HP, HR = pchip(ts, [h[1] for h in hands], T), rotkeys(ts, [h[0] for h in hands], T)   # reaching for the sword: the hand leads

# finger curls: sculpted rest, open, closed round the handle (angles as in the sculpture)
OPEN = {"index": (2, 38, 62), "middle": (4, 40, 64), "ring": (6, 44, 68), "little": (8, 48, 74)}
GRIP = {"index": (50, 138, 200), "middle": (54, 142, 206), "ring": (58, 146, 210), "little": (60, 146, 212)}
TH = {"rest": THUMB, "open": [V(23, -20, -9), V(50, -46, -14), V(66, -72, -18), V(74, -96, -24)],
      "grip": [V(23, -20, -9), V(37, -42, -38), V(25, -62, -62), V(6, -76, -70)]}

# ------------------------------------------------------------------- the body
def key(*k): return pchip([a for a, _ in k], [np.atleast_1d(np.array(b, float)) for _, b in k], T)
hips_p = key((0, (0, 0, 0)), (.35, (0, 0, 0)), (1.0, (-.012, .035, -.052)), (1.2, (-.012, .035, -.052)), (1.75, (0, -.012, -.012)), (2.2, (0, -.012, -.002)), (2.78, (0, -.006, -.012)), (3.02, (0, -.012, -.002)), (4.6, (0, -.010, -.003)))
bend = {   # degrees about x (lean forward), y (right side up), z (right shoulder forward)
    "hips": key((0, (0, 0, 0)), (.35, (0, 0, 0)), (1.0, (7, 0, 3)), (1.2, (7, 0, 3)), (1.75, (3, 0, 2)), (2.2, (0, 1, 0)), (4.6, (0, 1, 0))),
    "spine": key((0, (0, 0, 0)), (.35, (0, 0, 0)), (1.0, (7, -3, 5)), (1.2, (7, -3, 5)), (1.75, (0, 1, 5)), (2.2, (-4, 4, -3)), (2.78, (-2, 3, -2)), (3.02, (-4, 4, -3)), (4.6, (-3.5, 4, -3))),
    "chest": key((0, (0, 0, 0)), (.35, (0, 0, 0)), (1.0, (6, -4, 6)), (1.2, (6, -4, 6)), (1.75, (-1, 2, 5)), (2.2, (-7, 5, -5)), (2.78, (-4, 4, -4)), (3.02, (-7, 5, -5)), (4.6, (-6, 5, -5))),
    "neck": key((0, (0, 0, 0)), (.30, (0, 0, 0)), (.85, (3, 2, 2)), (1.2, (3, 2, 2)), (1.8, (0, 0, 2)), (2.35, (-6, -3, 0)), (4.6, (-6, -3, 0))),
    "head": key((0, (0, 0, 0)), (.25, (0, 0, 0)), (.80, (5, 0, 8)), (1.2, (5, 0, 8)), (1.8, (-2, 0, 6)), (2.35, (-9, -2, 4)), (4.6, (-9, -2, 4))),
    "clavicle_R": key((0, (0, 0, 0)), (.35, (0, 0, 0)), (1.0, (0, -4, 12)), (1.2, (0, -4, 12)), (1.75, (0, 8, 10)), (2.2, (0, 25, -2)), (2.78, (0, 19, 0)), (3.02, (0, 25, -2)), (4.6, (0, 24, -2))),
    "clavicle_L": key((0, (0, 0, 0)), (1.0, (0, 1, 0)), (2.2, (0, -4, 3)), (4.6, (0, -4, 3))),
    "upper_arm_L": key((0, (0, 0, 0)), (.35, (0, 0, 0)), (1.0, (-10, -4, 4)), (1.2, (-10, -4, 4)), (2.25, (6, -13, 5)), (2.78, (4, -11, 5)), (3.05, (6, -13, 5)), (4.6, (6, -13, 5))),
    "forearm_L": key((0, (0, 0, 0)), (1.0, (0, 0, 0)), (2.25, (4, 0, 8)), (4.6, (4, 0, 8))),
}
elbow_pole = key((0, unit(E_R - (S_R + W_R) / 2)), (.38, unit(E_R - (S_R + W_R) / 2)), (1.02, GRAB[3]), (1.2, GRAB[3]))

def frame_of(d, side):
    d = unit(d); n = unit(np.cross(d, side)); return np.stack([d, n, np.cross(d, n)], 1)
def two_bone(a, k, e, A, tgt, pole):
    """Rest joints a,k,e -> hip/shoulder at A, end at tgt, bending toward pole. Returns both rotations and the reach used."""
    l1, l2 = np.linalg.norm(k - a), np.linalg.norm(e - k); v = tgt - A; d = np.linalg.norm(v); reach = d / (l1 + l2)
    d = min(d, .9995 * (l1 + l2)); u = unit(v); x = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    p = unit(pole - (pole @ u) * u); K = A + u * x + p * np.sqrt(max(l1 * l1 - x * x, 0)); E = A + u * d
    rs = (k - a) - ((k - a) @ unit(e - a)) * unit(e - a); n0, n1 = unit(np.cross(rs, e - a)), unit(np.cross(p, u))
    fr = lambda dv, n: np.stack([unit(dv), n, np.cross(unit(dv), n)], 1)
    return fr(K - A, n1) @ fr(k - a, n0).T, fr(E - K, n1) @ fr(e - k, n0).T, K, reach

head = lambda b: BONES[b][1]
n = len(T); D = {b: np.zeros((n, 4, 4)) for b in BONES}; log = {k: np.zeros(n) for k in ("elbow", "wrist", "twist", "leg")}
def curl_state(i):
    """0 rest, 1 open, 2 grip, as blend weights."""
    o = pchip([.35, .62, 1.0, 1.17], [0, 1, 1, 0], T[i:i+1])[0]; g = pchip([1.0, 1.17], [0, 1], T[i:i+1])[0] if T[i] > 1.0 else 0
    return (1 - o if T[i] < .9 else 0), (o), g
Hrest = rt(*HAND_R); Srest = rt(*SWORD)
# the guard turns in line with the knuckles while the hand closes
Hg = rt(*frames[0]); fingers_w = -Hg[:3, 1]; gx = SWORD[0][:, 0]; ax = sword_dir
proj = lambda v: unit(v - (v @ ax) * ax)
TURN = np.degrees(np.arctan2(np.cross(proj(gx), proj(fingers_w)) @ ax, proj(gx) @ proj(fingers_w)))
TURN = (TURN + 90) % 180 - 90
AXIS, HINGE = unit(W_R - E_R), unit(np.cross(E_R - S_R, W_R - E_R))
def solve(i, R, p, pole):
    """Hand frame -> shoulder turn, elbow angle, forearm twist and wrist bend at frame i."""
    C0 = D["clavicle_R"][i]; R1, R2, K, reach = two_bone(S_R, E_R, W_R, app(C0, S_R), p, V(*pole))
    if reach > 1: raise SystemExit(f"arm too short at {T[i]:.2f} s: {reach:.2f}")
    h = R1.T @ R2; el = np.degrees(np.arctan2(V(h[2, 1] - h[1, 2], h[0, 2] - h[2, 0], h[1, 0] - h[0, 1]) @ HINGE, np.trace(h) - 1))
    r = R2.T @ R @ HAND_R[0].T; q = m2q(r); tw = np.degrees(2 * np.arctan2(q[1:] @ AXIS, q[0])); tw = (tw + 180) % 360 - 180
    return {"sh": C0[:3, :3].T @ R1, "el": el, "tw": tw, "wr": aa(AXIS, -tw) @ r}
def torso(i):
    D["root"][i] = np.eye(4)
    def fk(b, R, move=0):
        P = D[BONES[b][0]][i]; D[b][i] = P @ about(R, head(b)); D[b][i][:3, 3] += move
    fk("hips", xyz(*bend["hips"][i]), hips_p[i])
    for b in ("spine", "chest", "neck", "head", "clavicle_R", "clavicle_L", "upper_arm_L", "forearm_L"): fk(b, xyz(*bend[b][i]))
for i in range(n): torso(i)
KT = [1.18] + [k[0] for k in SWING[2:]]
KEYS = [solve(int(round(k[0] * FPS)), *f, k[4]) for k, f in zip(SWING[1:], frames[1:])]
KEYS = {k: [x[k] for x in KEYS] for k in KEYS[0]}
print("swing keys  elbow", np.round(KEYS["el"]), " twist", np.round(KEYS["tw"]))
for i in range(n):
    A = app(D["clavicle_R"][i], S_R)
    if T[i] < 1.18: arm = solve(i, HR[i], HP[i], elbow_pole[i])
    else: arm = {k: (rotkeys if k in ("sh", "wr") else pchip)(KT, KEYS[k], T[i:i + 1])[0] for k in KEYS}     # swinging: the joints lead
    R1 = D["clavicle_R"][i][:3, :3] @ arm["sh"]; R2 = R1 @ aa(HINGE, arm["el"]); K = A + R1 @ (E_R - S_R)
    Dh = np.eye(4); Dh[:3, :3] = R2 @ aa(AXIS, arm["tw"]) @ arm["wr"]; w = K + R2 @ (W_R - E_R); Dh[:3, 3] = w - Dh[:3, :3] @ W_R
    H = Dh @ Hrest; log["twist"][i] = arm["tw"]; log["elbow"][i] = arm["el"]
    log["wrist"][i] = np.degrees(np.arccos(np.clip((np.trace(arm["wr"]) - 1) / 2, -1, 1)))
    D["upper_arm_R"][i] = rt(R1, A - R1 @ S_R)
    for k, b in enumerate(("forearm_R", "forearm_R_twist1", "forearm_R_twist2")):
        R = R2 @ aa(AXIS, arm["tw"] * (1 / 6, .5, .88)[k]); D[b][i] = rt(R, K - R @ E_R)
    D["hand_R"][i] = Dh
    r, o, g = curl_state(i)
    for f, spec in FINGERS.items():
        ang = np.array(spec[8:]) * r + np.array(OPEN[f]) * o + np.array(GRIP[f]) * g
        p0, p1 = finger_points(spec), finger_points(spec, ang)
        for k in range(3):
            R = HAND_R[0] @ aa((1, 0, 0), ang[k] - spec[8 + k]) @ HAND_R[0].T
            a0, a1 = hr(p0[k]), hr(p1[k]); D[f"{f}{k+1}_R"][i] = Dh @ rt(R, a1 - R @ a0)
    P0, P1 = [hr(p) for p in TH["rest"]], [hr(r * a + o * b + g * c) for a, b, c in zip(TH["rest"], TH["open"], TH["grip"])]
    at = P1[0]
    for k in range(3):
        u, v = unit(P0[k + 1] - P0[k]), unit(P1[k + 1] - P1[k]); c = np.cross(u, v); s = np.linalg.norm(c)
        R = aa(c, np.degrees(np.arctan2(s, u @ v))) if s > 1e-9 else np.eye(3)
        if k == 0: R = R @ aa(u, 35 * g)                    # the thumb's pad rolls in to press the handle
        D[f"thumb{k+1}_R"][i] = Dh @ rt(R, at - R @ P0[k]); at = at + R @ (P0[k + 1] - P0[k])
    turn = about(aa(ax, TURN * g), grab_g)
    D["sword"][i] = turn if T[i] <= 1.18 else H @ np.linalg.inv(Hg) @ turn
    for s in "RL":
        h, k, e = (BONES[f"{x}_{s}"][1] for x in ("thigh", "shin", "foot")); A = app(D["hips"][i], h)
        R1, R2, K, q = two_bone(h, k, e, A, e, unit(k - (h + e) / 2)); log["leg"][i] = max(log["leg"][i], q)
        D[f"thigh_{s}"][i] = rt(R1, A - R1 @ h); D[f"shin_{s}"][i] = rt(R2, K - R2 @ k); D[f"foot_{s}"][i] = np.eye(4)

if __name__ == "__main__":
    tip = np.array([app(D["sword"][i], SWORD[1]) for i in range(n)])
    print("turn", round(TURN, 1))
    print("  t   elbow wrist twist  leg   tip")
    for i in range(0, n, 2): print("%.2f  %5.0f %5.0f %5.0f  %.3f  %s" % (T[i], log["elbow"][i], log["wrist"][i], log["twist"][i], log["leg"][i], tip[i].round(2)))
    print("largest jump between frames, degrees:", {b: round(max(np.degrees(np.arccos(np.clip((np.trace(D[b][i, :3, :3].T @ D[b][i + 1, :3, :3]) - 1) / 2, -1, 1))) for i in range(n - 1)), 1) for b in ("upper_arm_R", "forearm_R", "forearm_R_twist2", "hand_R", "sword")})
    np.savez_compressed("out/motion.npz", T=T, **D)
