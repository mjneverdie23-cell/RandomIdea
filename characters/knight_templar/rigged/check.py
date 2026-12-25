"""Does anything pass through anything else? Uses the light knight, all frames.   python check.py ../lowpoly/out/templar_low.glb"""
import sys
import numpy as np, bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from glb import read_parts
from weights import prepare, all_weights, posed, NAMES
from skeleton import SWORD
parts = prepare(read_parts(sys.argv[1])); W = all_weights(parts, "out/weights.npz"); m = np.load("out/motion.npz"); T = m["T"]; D = np.stack([m[b] for b in NAMES], 1); c = dict(np.load("out/cloak.npz"))
def at(n, i): return c[n][i] if n in ("mantle", "cross_shoulder") else posed(parts[n][0], parts[n][1], W[n], D[i])[0]
def tree(ns, i):
    V, F, o = [], [], 0
    for n in ns: V.append(at(n, i)); F.append(parts[n][2] + o); o += len(V[-1])
    return BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(F).tolist())
G = {"blade": ["sword_blade", "sword_guard"], "body": ["surcoat_body", "surcoat_skirt", "belt"], "helm": [n for n in parts if n.startswith("helm")], "shield": [n for n in parts if n.startswith("shield")],
     "legs": ["leg_right", "leg_left", "toe_left", "toe_right"], "left arm": ["arm_left", "cuff_left", "hand_left"], "right arm": ["arm_right", "cuff_right"], "right hand": ["hand_right"], "cloak": ["mantle"], "belt gear": [n for n in parts if n.startswith(("scabbard", "hanger"))]}
PAIRS = [("blade", x) for x in ("body", "helm", "shield", "legs", "left arm", "right arm", "cloak", "belt gear")] + [("right hand", x) for x in ("body", "helm", "shield")] + [("right arm", "cloak"), ("right arm", "helm"), ("left arm", "cloak"), ("body", "cloak"), ("legs", "body"), ("shield", "body"), ("shield", "cloak"), ("belt gear", "cloak"), ("helm", "cloak")]
hits = {p: [] for p in PAIRS}
for i in range(len(T)):
    t = {g: tree(ns, i) for g, ns in G.items()}
    for a, b in PAIRS: hits[a, b].append(len({x for x, _ in t[a].overlap(t[b])}))
for p, h in hits.items():
    h = np.array(h); k = np.nonzero(h)[0]; print("%-24s" % " / ".join(p), "clear" if not len(k) else "touch in %d frames, %.2f-%.2f s, at most %d faces (start pose %d)" % (len(k), T[k[0]], T[k[-1]], h.max(), h[0]))
tip = np.array([D[i, NAMES.index("sword")] @ np.append(SWORD[1], 1) for i in range(len(T))])[:, :3]
print("lowest sword tip %.1f mm; feet move %.2f mm" % (1000 * tip[:, 2].min(), 1000 * max(np.abs(D[:, NAMES.index(f"foot_{s}")] - np.eye(4)).max() for s in "RL")))
g = [np.linalg.inv(D[i, NAMES.index("hand_R")]) @ D[i, NAMES.index("sword")] for i in range(len(T)) if T[i] > 1.2]
print("sword slip in the hand after gripping: %.4f mm" % (1000 * np.abs(np.array(g) - g[0]).max()))
