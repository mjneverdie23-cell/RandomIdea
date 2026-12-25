"""Cloth simulation for the sculpted mantle, then a fit onto cloak bones.

BoneDry can only simulate capes it generates itself, so this rebuilds the mantle's
own pleated surface from the numbers in the Sculta source, lets it hang and swing
over the moving body (position-based dynamics), and turns the result into
ROWS x COLS cloak bones.  -> out/cloak.npz
"""
import re
import numpy as np
from skeleton import BONES, SWORD
from glb import read_parts
from weights import smooth, four, NAMES
SRC, GLB = "../lowpoly/templar_low.sculta", "../lowpoly/out/templar_low.glb"
rng = np.random.default_rng(1)
rows = np.array(eval(re.search(r"_mrows = (\[.*\])", open(SRC).read()).group(1)), float)
SUB = [1, 2, 1, 1, 1, 1, 1, 1, 3, 3, 3, 3, 2]
R = np.concatenate([rows[i] + (rows[i + 1] - rows[i]) * np.arange(k)[:, None] / k for i, k in enumerate(SUB)] + [rows[-1:]])
U = np.linspace(-1, 1, 73); nr, nc = len(R), len(U)
def surface():
    u = U[None]; z, a, b, y, h, f = (R[:, i:i + 1] for i in range(6)); sin, cos = np.sin, np.cos
    p = 11.5 * u + .7 * sin(4.1 * u + .8) + .28 * sin(9.7 * u + 2.1); q = .66 + .34 * sin(6.3 * u + .5); s = 1520 - z
    d = (np.sqrt(sin(p + .0006 * s) ** 2 + .05) - .62) * f * (q + .22 * sin(5.3 * u + .004 * z)) * 1.5 + .045 * f * sin(29 * u + .011 * z + 2 * sin(.013 * z)) + 2.2 * sin(9 * u - .031 * z) * sin(4 * u + .012 * z)
    t = np.pi / 2 - u * np.radians(h) + .0004 * f * q * sin(2 * p + .0012 * s)
    return np.stack([(a + d) * cos(t), y + (b + d) * sin(t), z - .12 * f * abs(u) * u * u + (9 * sin(p) + 14 * sin(2.6 * u + 1)) * f * f / 3600], 2) / 1000
X0 = surface().reshape(-1, 3); idx = np.arange(nr * nc).reshape(nr, nc)

# ------------------------------------------------------------ constraints, in batches that never share a point
batches = []
def links(a, b, stiff):
    batches.append((a.ravel(), b.ravel(), np.linalg.norm(X0[a.ravel()] - X0[b.ravel()], axis=1), stiff))
for o in (0, 1):
    links(idx[:, o:-1:2], idx[:, o + 1::2], 1.); links(idx[o:-1:2], idx[o + 1::2], 1.)
    links(idx[o:-1:2, :-1], idx[o + 1::2, 1:], .35); links(idx[o:-1:2, 1:], idx[o + 1::2, :-1], .35)
for o in range(4):                                                     # these keep the pleats from ironing out
    c = np.arange(nc - 2); c = c[(c % 4) == o]; links(idx[:, c], idx[:, c + 2], .30)
    r = np.arange(nr - 2); r = r[(r % 4) == o]; links(idx[r], idx[r + 2], .22)
for o in range(8):
    c = np.arange(nc - 4); c = c[(c % 8) == o]; links(idx[:, c], idx[:, c + 4], .10)

# ------------------------------------------------------------ body to collide with
parts = read_parts(GLB); faces = np.concatenate([parts[k][0][parts[k][2]] for k in ("surcoat_body", "surcoat_skirt")])
bc = rng.dirichlet((1, 1, 1), 12); body = np.einsum("kc,fcx->fkx", bc, faces).reshape(-1, 3)
zs = np.arange(max(.50, body[:, 2].min()), body[:, 2].max(), .03); prof = []
for z in zs:
    p = body[abs(body[:, 2] - z) < .05]; cy = (p[:, 1].min() + p[:, 1].max()) / 2
    prof.append((abs(p[:, 0]).max(), (p[:, 1].max() - p[:, 1].min()) / 2, cy))
prof = np.array(prof)
J = {b: BONES[b][1] for b in BONES}
sc = parts["scabbard"][0]; s0, s1 = sc[sc[:, 2].argsort()[-20:]].mean(0), sc[sc[:, 2].argsort()[:20]].mean(0)
CAPS = [("upper_arm_R", J["upper_arm_R"], J["forearm_R"], .066, .062), ("forearm_R", J["forearm_R"], J["hand_R"], .060, .050),
        ("upper_arm_L", J["upper_arm_L"], J["forearm_L"], .050, .060), ("forearm_L", J["forearm_L"], BONES["forearm_L"][2], .060, .050),
        ("hips", s0, s1, .026, .020), ("shin_R", J["shin_R"], J["foot_R"], .075, .06), ("shin_L", J["shin_L"], J["foot_L"], .075, .06), ("head", J["head"] + (0, 0, .02), J["head"] + (0, .01, .2), .125, .11)]
def cap_push(X, a, b, ra, rb, off):
    d = b - a; t = np.clip((X - a) @ d / (d @ d), 0, 1); c = X - (a + t[:, None] * d); L = np.linalg.norm(c, axis=1); want = ra + (rb - ra) * t + off
    k = L < want; X[k] += c[k] / np.maximum(L[k], 1e-6)[:, None] * (want - L)[k][:, None]; return k
def cap_room(X, a, b, ra, rb):
    d = b - a; t = np.clip((X - a) @ d / (d @ d), 0, 1); return np.linalg.norm(X - (a + t[:, None] * d), axis=1) - (ra + (rb - ra) * t)
def torso_q(Y):
    ab = np.stack([np.interp(Y[:, 2], zs, prof[:, i]) for i in range(3)], 1); e = Y[:, :2] - np.stack([0 * ab[:, 2], ab[:, 2]], 1); return ab, e
def torso_room(Y):
    ab, e = torso_q(Y); r = np.sqrt((e[:, 0] / ab[:, 0]) ** 2 + (e[:, 1] / ab[:, 1]) ** 2); return np.where((Y[:, 2] > zs[0]) & (Y[:, 2] < 1.47), (r - 1) * np.minimum(ab[:, 0], ab[:, 1]), 9), r, e
MARGIN = .010
off = [np.clip(cap_room(X0, a, b, ra, rb), -.03, MARGIN) for _, a, b, ra, rb in CAPS]; toff = np.clip(torso_room(X0)[0], -.03, MARGIN)

# ------------------------------------------------------------ run
m = np.load("out/motion.npz"); T = m["T"]; D = {b: m[b] for b in NAMES}; n = len(T); fps = 1 / (T[1] - T[0])
z0 = X0[:, 2]; hold = smooth(1.44, 1.508, z0); soft = .0006 + .02 * smooth(1.25, 1.42, z0)     # collar is fixed, shoulders are helped, the rest hangs
tri = np.concatenate([np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:]], 2).reshape(-1, 3), np.stack([idx[:-1, :-1], idx[1:, 1:], idx[:-1, 1:]], 2).reshape(-1, 3)])
def goal(Dc, Dh, Dr, Dl):
    ap = lambda M: X0 @ M[:3, :3].T + M[:3, 3]
    c = smooth(.95, 1.25, z0)[:, None]; g = ap(Dc) * c + ap(Dh) * (1 - c)
    s = .75 * smooth(1.30, 1.44, z0) * smooth(.11, .19, abs(X0[:, 0])); r = (s * (X0[:, 0] < 0))[:, None]; l = (s * (X0[:, 0] > 0))[:, None]
    return g * (1 - r - l) + ap(Dr) * r + ap(Dl) * l
STEP, ITER, SETTLE = 12, 6, 30; dt = 1 / fps / STEP
X = X0.copy(); Vv = np.zeros_like(X); out = []; w = np.where(hold > .98, 0, 1.)
at = lambda b, f: D[b][int(f)] * (1 - f % 1) + D[b][min(int(f) + 1, n - 1)] * (f % 1)
for fr in range(-SETTLE, n):
    if fr >= 0: out.append(X.reshape(nr, nc, 3).copy())
    if fr == n - 1: break
    for st in range(STEP):
        f = max(fr + (st + 1) / STEP, 0); t = f / fps; M = {b: at(b, f) for b in ("chest", "hips", "spine", "clavicle_R", "clavicle_L") + tuple({c[0] for c in CAPS})}
        breeze = .2 + 1.15 * smooth(1.7, 2.8, t); wind = np.array([.45, 1.0, .10]) * breeze * (1.5 + .5 * np.sin(2.6 * t + 3.2 * X0[:, 2] + 2 * X0[:, 0]) + .3 * np.sin(5.3 * t - 4 * X0[:, 0]))[:, None]
        A, B, C = X[tri[:, 0]], X[tri[:, 1]], X[tri[:, 2]]; N = np.cross(B - A, C - A); ar = np.linalg.norm(N, axis=1, keepdims=True); N /= np.maximum(ar, 1e-12)
        vr = (wind - Vv)[tri].mean(1); F = N * (vr * N).sum(1, keepdims=True) * np.abs((vr * N).sum(1, keepdims=True)) * ar * .5
        acc = np.zeros_like(X); [np.add.at(acc, tri[:, k], F / 3) for k in range(3)]; acc *= 1.2 * .5 / (.00012)      # pushes on roughly 0.45 kg/m2 wool
        Vv = (Vv + dt * (np.clip(acc, -25, 25) + (0, 0, -9.81))) * (1 - 1.6 * dt); old = X.copy(); X = X + dt * Vv
        G = goal(M["chest"], M["hips"], M["clavicle_R"], M["clavicle_L"])
        kk = np.maximum(hold ** 2, soft)[:, None]; X = X + (G - X) * kk; X[w == 0] = G[w == 0]
        inv = {b: np.linalg.inv(M[b]) for b in ("hips", "spine", "chest")}
        for it in range(ITER):
            for a, b, L, s in batches:
                d = X[b] - X[a]; l = np.linalg.norm(d, axis=1); wa, wb = w[a], w[b]; ws = np.maximum(wa + wb, 1e-9)
                c = (d / np.maximum(l, 1e-9)[:, None]) * ((l - L) * s / ws)[:, None]; X[a] += c * wa[:, None]; X[b] -= c * wb[:, None]
            if it % 2: 
                for (b, a, e, ra, rb), o in zip(CAPS, off):
                    P = M[b]; hit = cap_push(X, P[:3, :3] @ a + P[:3, 3], P[:3, :3] @ e + P[:3, 3], ra, rb, o)
                    old[hit] += .35 * ((X - old)[hit])                                     # friction
                for b, lo, hi in (("hips", .5, 1.08), ("spine", 1.08, 1.22), ("chest", 1.22, 1.47)):
                    I = inv[b]; Y = X @ I[:3, :3].T + I[:3, 3]; room, r, e = torso_room(Y); k = (Y[:, 2] >= lo) & (Y[:, 2] < hi) & (room < toff)
                    if k.any():
                        g = e[k]; L = np.linalg.norm(g, axis=1, keepdims=True); Y[k, :2] += g / L * (toff - room)[k][:, None]
                        P = M[b]; X[k] = Y[k] @ P[:3, :3].T + P[:3, 3]
                X[:, 2] = np.maximum(X[:, 2], .012); X[w == 0] = G[w == 0]
        Vv = (X - old) / dt; sp = np.linalg.norm(Vv, axis=1, keepdims=True); Vv *= np.minimum(1, 6 / np.maximum(sp, 1e-9))
S = np.array(out)                                                      # frames x rows x cols x 3
st = np.array([np.abs(np.linalg.norm(S.reshape(n, -1, 3)[:, b] - S.reshape(n, -1, 3)[:, a], axis=2) / L - 1).max() for a, b, L, s in batches[:4] if s == 1])
sx = np.abs(np.linalg.norm(S[:, :, 1:] - S[:, :, :-1], axis=3) / np.linalg.norm(S[0, :, 1:] * 0 + X0.reshape(nr, nc, 3)[:, 1:] - X0.reshape(nr, nc, 3)[:, :-1], axis=2) - 1)
sz = np.abs(np.linalg.norm(S[:, 1:] - S[:, :-1], axis=3) / np.linalg.norm(X0.reshape(nr, nc, 3)[1:] - X0.reshape(nr, nc, 3)[:-1], axis=2) - 1)
for nm, q in (("across", sx), ("down", sz)):
    f, r, c = np.unravel_index(q.argmax(), q.shape); print("stretch %s: 99.5%% of links under %.1f%%; worst %.0f%% at %.2f s, height %.2f, u %.2f" % (nm, 100 * np.quantile(q, .995), 100 * q.max(), T[f], R[r, 0] / 1000, U[c]))
print("worst stretch %.1f%%, settled %.0f mm from the sculpture at most" % (100 * st.max(), 1000 * np.linalg.norm(S[0].reshape(-1, 3) - X0, axis=1).max()))

# ------------------------------------------------------------ cloak bones
ROWS, COLS = 9, 13
rk = np.interp(np.linspace(0, 1, ROWS), np.linspace(0, 1, nr), np.arange(nr)); ck = np.linspace(0, nc - 1, COLS)
def tents(x, k):
    i = np.clip(np.searchsorted(k, x, "right") - 1, 0, len(k) - 2); f = (x - k[i]) / (k[i + 1] - k[i]); W = np.zeros((len(x), len(k)))
    W[np.arange(len(x)), i] = 1 - f; W[np.arange(len(x)), i + 1] = f; return W
WG = np.einsum("ra,cb->rcab", tents(np.arange(nr), rk), tents(np.arange(nc), ck)).reshape(nr * nc, -1)
BM = np.zeros((n, ROWS * COLS, 4, 4)); pivot = np.zeros((ROWS * COLS, 3))
for b in range(ROWS * COLS):
    wg = WG[:, b] ** 1.5; k = wg > 0; wg = wg[k] / wg[k].sum(); a = X0[k]; ca = wg @ a; pivot[b] = ca
    for i in range(n):
        q = S[i].reshape(-1, 3)[k]; cq = wg @ q; u, _, vt = np.linalg.svd((a - ca).T @ ((q - cq) * wg[:, None])); Rm = vt.T @ np.diag([1, 1, np.sign(np.linalg.det(vt.T @ u.T))]) @ u.T
        BM[i, b, :3, :3] = Rm; BM[i, b, :3, 3] = cq - Rm @ ca; BM[i, b, 3, 3] = 1
# nudge the bones' positions so the blended surface matches the cloth, not just each patch
Xh = np.c_[X0, np.ones(len(X0))]; pin = np.linalg.pinv(WG.T @ WG + 1e-3 * np.eye(WG.shape[1])) @ WG.T
for i in range(n):
    for _ in range(3):
        fit = np.einsum("vb,bij,vj->vi", WG, BM[i], Xh)[:, :3]; BM[i, :, :3, 3] += pin @ (S[i].reshape(-1, 3) - fit)
fit = np.einsum("vb,ibjk,vk->ivj", WG, BM, Xh)[..., :3]; err = np.linalg.norm(fit - S.reshape(n, -1, 3), axis=2) * 1000
print("cloak bones follow the cloth to %.1f mm typically, %.1f mm at worst" % (np.median(err), err.max()))
def bindto(P):
    W = np.zeros((len(P), ROWS * COLS))
    for i, p in enumerate(P):
        d = ((X0 - p) ** 2).sum(1); j = np.argpartition(d, 4)[:4]; ww = 1 / (d[j] + 1e-7); W[i] = ww @ WG[j] / ww.sum()
    return four(W)
res = {}
for nme in ("mantle", "cross_shoulder"):
    P, N, *_ = parts[nme]; W = bindto(P); M = np.einsum("vb,ibjk->ivjk", W, BM); res[nme + "_w"] = W
    res[nme] = np.einsum("ivjk,vk->ivj", M[..., :3, :3], P) + M[..., :3, 3]; res[nme + "_n"] = np.einsum("ivjk,vk->ivj", M[..., :3, :3], N)
np.savez_compressed("out/cloak.npz", grid=X0, grid_w=WG, bones=BM, pivot=pivot, **res)
