"""Weights for every part: BoneDry's where it bound them, simple rules for the rest."""
import numpy as np
from skeleton import BONES, W_R, E_R
from glb import read_parts
NAMES = list(BONES); ix = NAMES.index
def smooth(a, b, x): s = np.clip((x - a) / (b - a), 0, 1); return s * s * (3 - 2 * s)

def rigid(P, b): M = np.zeros((len(P), len(NAMES))); M[:, ix(b)] = 1; return M
def nearest(P, Q, W, k=6):
    out = np.zeros((len(P), W.shape[1]))
    for i, p in enumerate(P):
        d = ((Q - p) ** 2).sum(1); j = np.argpartition(d, k)[:k]; w = 1 / (d[j] + 1e-8); out[i] = (w[:, None] * W[j]).sum(0) / w.sum()
    return out

def prepare(parts):
    """Slim the thighs where the skirt hides them, so a bent knee cannot poke through."""
    for s in "RL":
        n = "leg_right" if s == "R" else "leg_left"
        if n not in parts: continue
        P, *rest = parts[n]; a, b = BONES[f"thigh_{s}"][1], BONES[f"thigh_{s}"][2]; k = smooth(.50, .60, P[:, 2])[:, None]
        ax = a + (b - a) * ((P[:, 2:] - a[2]) / (b[2] - a[2])); parts[n] = (P + (ax * (1, 1, 0) - P * (1, 1, 0)) * .22 * k, *rest)
    return parts
def even(P, W, r):
    """Average weights over a small neighbourhood, so both faces of a cloth move as one."""
    out = np.zeros_like(W)
    for i, p in enumerate(P):
        d = ((P - p) ** 2).sum(1); k = d < 4 * r * r; w = np.exp(-d[k] / (r * r)); out[i] = w @ W[k] / w.sum()
    return out

RIDE = {"helm": "head", "inside": "head", "belt": "hips", "scabbard": "hips", "hanger": "hips", "shield": "forearm_L", "cuff_left": "forearm_L",
        "hand_left": "forearm_L", "sword": "sword", "cord": "chest", "clasp": "chest", "plinth": "root", "flagstones": "root", "bedding": "root"}
def all_weights(parts, npz):
    B = dict(np.load(npz)); W = {}
    for n, (P, *_ ) in parts.items():
        s = n[-5:] if n.endswith("right") else n[-4:]; side = "R" if n.endswith("right") else "L"
        if n in B:
            M = B[n]; assert np.abs(M[:, :3] - P).max() < 1e-4, n; W[n] = M = M[:, 3:].copy()
            if n != "hand_right": W[n] = M = even(P, M, .03 if n == "surcoat_body" else .015)
            if n == "surcoat_body":
                h = smooth(1.15, 1.085, P[:, 2])[:, None]; M[:] = M * (1 - h) + rigid(P, "hips") * h      # the belt holds the waist still
                for s in "RL":                                                                           # the arm lifts the armhole
                    d = np.linalg.norm((P - BONES[f"upper_arm_{s}"][1]) * (1, 1, .8), axis=1); a = .6 * smooth(.13, .035, d)[:, None]
                    M[:] = M * (1 - a) + rigid(P, f"upper_arm_{s}") * a
        elif n == "cuff_right":
            u = (W_R - E_R) / np.linalg.norm(W_R - E_R); d = (P - W_R) @ u; w = smooth(-.035, .012, d)
            M = rigid(P, "forearm_R_twist2"); M[:, ix("forearm_R_twist2")] = 1 - w; M[:, ix("hand_R")] = w; W[n] = M
        elif n.startswith(("sole", "toe", "spur")): W[n] = rigid(P, f"foot_{side}")
        elif n.startswith("garter"): leg = "leg_" + ("right" if side == "R" else "left"); W[n] = nearest(P, parts[leg][0], B[leg][:, 3:])
        elif n == "cross_breast": W[n] = nearest(P, parts["surcoat_body"][0], B["surcoat_body"][:, 3:])
        elif n == "surcoat_skirt":                      # hangs from the hips, carried forward by the knees
            t = .95 * smooth(1.02, .62, P[:, 2]) * smooth(.12, -.06, P[:, 1]); r = smooth(.035, -.035, P[:, 0])
            M = rigid(P, "hips"); M[:, ix("hips")] = 1 - t; M[:, ix("thigh_R")] = t * r; M[:, ix("thigh_L")] = t * (1 - r); W[n] = M
        elif n in ("mantle", "cross_shoulder"): W[n] = rigid(P, "chest")
        else: W[n] = rigid(P, next(b for k, b in RIDE.items() if n.startswith(k)))
    return {n: four(M) for n, M in W.items()}
def four(M):
    """At most four bones per point, fading the rest out smoothly instead of cutting them off."""
    q = np.sort(M, 1)[:, -5][:, None]; M = np.maximum(M - q, 0); return M / M.sum(1, keepdims=True)
def posed(P, N, W, D):
    """D: bones x 4 x 4 for one frame."""
    M = np.einsum("vb,bij->vij", W, D); Q = np.einsum("vij,vj->vi", M[:, :3, :3], P) + M[:, :3, 3]
    R = np.einsum("vij,vj->vi", M[:, :3, :3], N); return Q, R / np.maximum(np.linalg.norm(R, axis=1, keepdims=True), 1e-9)
