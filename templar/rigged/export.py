"""Put mesh, weights, skeleton and motion into one animated file -> out/templar_rigged.glb
   python export.py ../lowpoly/out/templar_low.glb"""
import sys
import numpy as np
from skeleton import BONES
from glb import read_parts, Writer
from weights import all_weights, prepare, NAMES
parts = prepare(read_parts(sys.argv[1])); W = all_weights(parts, "out/weights.npz"); m = np.load("out/motion.npz"); T = m["T"]; c = dict(np.load("out/cloak.npz"))
D = np.concatenate([np.stack([m[b] for b in NAMES], 1), c["bones"]], 1); nb, nc = len(NAMES), len(c["pivot"]); ROWS, COLS = 9, 13
names = NAMES + [f"cloak_{r}_{k}" for r in range(ROWS) for k in range(COLS)]
parent = [names.index(BONES[b][0]) if BONES[b][0] else -1 for b in NAMES] + [names.index("chest")] * nc
def frame(h, t):
    y = (t - h) / np.linalg.norm(t - h); x = np.cross(y, (0, 0, 1) if abs(y[2]) < .9 else (0, 1, 0)); x /= np.linalg.norm(x)
    M = np.eye(4); M[:3, :3] = np.stack([x, y, np.cross(x, y)], 1); M[:3, 3] = h; return M
rest = np.array([frame(*BONES[b][1:]) for b in NAMES] + [frame(p, p - (0, 0, .1)) for p in c["pivot"]])
C = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]])
def trs(M):
    U, _, Vt = np.linalg.svd(M[..., :3, :3]); R = U @ Vt; w = np.stack([1 + R[..., 0, 0] + R[..., 1, 1] + R[..., 2, 2], 1 + R[..., 0, 0] - R[..., 1, 1] - R[..., 2, 2], 1 - R[..., 0, 0] + R[..., 1, 1] - R[..., 2, 2], 1 - R[..., 0, 0] - R[..., 1, 1] + R[..., 2, 2]], -1)
    a, b, d = R[..., 2, 1] - R[..., 1, 2], R[..., 0, 2] - R[..., 2, 0], R[..., 1, 0] - R[..., 0, 1]; e, f, g = R[..., 0, 1] + R[..., 1, 0], R[..., 0, 2] + R[..., 2, 0], R[..., 1, 2] + R[..., 2, 1]
    Q = np.stack([np.stack([w[..., 0], a, b, d], -1), np.stack([a, w[..., 1], e, f], -1), np.stack([b, e, w[..., 2], g], -1), np.stack([d, f, g, w[..., 3]], -1)], -2)
    q = np.take_along_axis(Q, w.argmax(-1)[..., None, None], -2)[..., 0, :]; q /= np.linalg.norm(q, axis=-1, keepdims=True)
    return M[..., :3, 3], q[..., [1, 2, 3, 0]]
world = np.einsum("ij,tbjk,bkl->tbil", C, D, rest); wr = np.einsum("ij,bjl->bil", C, rest)
w = Writer(); J = w.j; jn = []
for b, n in enumerate(names):
    p = parent[b]; L = wr[b] if p < 0 else np.linalg.inv(wr[p]) @ wr[b]; t, q = trs(L); J["nodes"].append({"name": n, "translation": t.tolist(), "rotation": q.tolist()}); jn.append(b)
    if p >= 0: J["nodes"][p].setdefault("children", []).append(b)
ibm = np.array([np.linalg.inv(wr[b]) for b in range(len(names))]).transpose(0, 2, 1).reshape(-1, 16).astype(np.float32)
J["skins"] = [{"name": "knight", "joints": jn, "skeleton": 0, "inverseBindMatrices": w.acc(ibm, "MAT4")}]
top = [0]
for n, (P, N, F, mat) in parts.items():
    M = c[n + "_w"] if n + "_w" in c else W[n]; off = nb if n + "_w" in c else 0
    j = np.argsort(-M, 1)[:, :4]; k = np.take_along_axis(M, j, 1); k /= k.sum(1, keepdims=True); j = np.where(k > 0, j + off, 0)
    i = w.mesh(n, P, N, F, mat, j, k); J["nodes"][i]["skin"] = 0; top.append(i)
J["scenes"][0]["nodes"] = top
tm = w.acc(T.astype(np.float32)[:, None], "SCALAR", mm=True); an = {"name": "victory", "samplers": [], "channels": []}
for b in range(len(names)):
    p = parent[b]; L = world[:, b] if p < 0 else np.linalg.inv(world[:, p]) @ world[:, b]; t, q = trs(L)
    for i in range(1, len(q)):
        if q[i] @ q[i - 1] < 0: q[i] = -q[i]
    for path, v, kind, still in (("translation", t, "VEC3", np.ptp(t, 0).max() < 1e-6), ("rotation", q, "VEC4", np.ptp(q, 0).max() < 1e-6)):
        if still and np.abs(v[0] - J["nodes"][b][path]).max() < 1e-6: continue
        an["samplers"].append({"input": tm, "output": w.acc(v.astype(np.float32), kind), "interpolation": "LINEAR"}); an["channels"].append({"sampler": len(an["samplers"]) - 1, "target": {"node": b, "path": path}})
J["animations"] = [an]; w.save("out/templar_rigged.glb")
print(len(names), "bones,", sum(len(p[2]) for p in parts.values()), "triangles,", len(T), "frames,", round(len(w.b) / 1e6, 2), "MB")
