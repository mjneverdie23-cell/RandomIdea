"""Does every armour piece touch the body or another piece, and do the feet stand on the ground?"""
import bpy, numpy as np, build, muscle
from mathutils.bvhtree import BVHTree
bpy.ops.wm.read_factory_settings(use_empty=True)
V, F, _ = muscle.skin(.04); body = BVHTree.FromPolygons(V.tolist(), F.tolist()); parts = build.armour(.05); ex = build.extras(.04)
print("lowest muscle point %.3f m, lowest armour point %.3f m, top %.2f m" % (V[:, 2].min(), min(np.asarray(p[1])[:, 2].min() for p in parts), max(np.asarray(p[1])[:, 2].max() for p in parts + ex)))
T = [BVHTree.FromPolygons(np.asarray(p[1]).tolist(), [list(map(int, f)) for f in p[2]]) for p in parts + ex]; free = []
for i, p in enumerate(parts + ex):
    if not T[i].overlap(body): free.append(i)
grounded = set(range(len(T))) - set(free); todo = set(free); go = True
while go:
    go = [i for i in todo if any(T[i].overlap(T[j]) for j in grounded)]; grounded |= set(go); todo -= set(go)
print(len(T), "pieces;", len(T) - len(free), "sit in the muscle,", len(free) - len(todo), "attach through another piece, floating:", [((parts + ex)[i][0], i) for i in todo])
