"""Contact check on the Sculta exports: what must touch does, what must not overlap does not.
Usage: check.py out/1_mail.glb out/3_surcoat.glb out/4_mantle.glb out/5_gear.glb   (distances in mm)"""
import sys, bpy, numpy as np
from mathutils.bvhtree import BVHTree
bpy.ops.wm.read_factory_settings(use_empty=True)
for g in sys.argv[1:]: bpy.ops.import_scene.gltf(filepath=g)
def grab(prefix):
    V, F = [], []
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith(prefix):
            M = np.array(o.matrix_world); co = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", co)
            n = sum(map(len, V)); V.append(1000 * (co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]))
            F += [[i + n for i in p.vertices] for p in o.data.polygons]
    assert V, prefix
    return np.vstack(V), F
cache = {}
def tree(p):
    if p not in cache: v, f = grab(p); cache[p] = (v, BVHTree.FromPolygons(v.tolist(), f))
    return cache[p]
def pair(a, b):
    va, ta = tree(a); vb, tb = tree(b)
    near = min(tb.find_nearest(p)[3] for p in va[:: max(1, len(va) // 6000)].tolist())
    return near, len(ta.overlap(tb))
for a, b, want in [("mail_arm_left", "shield_board", "touch"), ("cuff_left", "shield_board", "touch"), ("mail_arm_left", "shield_straps", "touch"), ("hand_left", "shield_straps", "touch"),
                   ("hand_right", "sword_pommel", "touch"), ("sole_left", "flagstones", "touch"), ("sole_right", "flagstones", "touch"), ("mail_leg_left", "sole_left", "touch"), ("mail_leg_right", "sole_right", "touch"),
                   ("belt_buckle", "surcoat", "clear"), ("belt_tail", "surcoat", "clear"), ("belt_chape", "surcoat", "clear"), ("belt_buckle", "belt_tail", "clear"), ("belt_mount", "belt_buckle", "clear"),
                   ("scabbard", "surcoat", "clear"), ("scabbard", "mantle", "clear"), ("scabbard", "shield", "clear"), ("mail_arm_left", "mantle", "clear"), ("mail_arm_right", "mantle", "clear"), ("mail_arm_left", "surcoat_skirt", "clear"), ("hand_left", "surcoat", "clear")]:
    d, n = pair(a, b)
    ok = (n > 0 or d < 1.5) if want == "touch" else n == 0
    print(f"{'ok ' if ok else 'BAD'} {a:15s} {b:15s} want {want}: gap {d:5.1f} mm, crossing faces {n}")
for s in ("left", "right"):
    v = tree("mail_leg_" + s)[0]; ax, ay = ((120, 40), (-135, -30))[s == "right"]; low = v[(v[:, 1] > ay + 5) & (v[:, 2] < 200)]
    print(s, "heel: lowest ring", round(low[:, 2].min(), 1), "mm; sole top is 9 mm")
