"""Is every part joined to the body, directly or through a neighbour, and do the feet stand on the ground? check.py GLB"""
import sys, bpy, numpy as np
from mathutils.bvhtree import BVHTree
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=sys.argv[1]); T = {}; lo = {}; hi = 0
for o in bpy.data.objects:
    if o.type != "MESH" or "cracks" in o.name: continue     # one crack part spans many plates, so it must not count as a link
    V = [o.matrix_world @ v.co for v in o.data.vertices]; T[o.name] = BVHTree.FromPolygons(V, [p.vertices[:] for p in o.data.polygons]); z = [v.z for v in V]; lo[o.name] = min(z); hi = max(hi, max(z))
done = {"muscle_torso"}; edge = ["muscle_torso"]
while edge:
    a = edge.pop()
    for b in T:
        if b not in done and T[a].overlap(T[b]): done.add(b); edge.append(b)
low = min(lo, key=lo.get); gap = {}
for b in set(T) - done:                                    # how far each loose part sits from the joined body
    me = bpy.data.objects[b]; gap[b] = round(1000 * min(T[a].find_nearest(me.matrix_world @ v.co)[3] for a in done for v in me.data.vertices))
print(len(T), "parts,", len(done), "joined. LOOSE:", ({k: f"{v} mm" for k, v in sorted(gap.items())} or "none"), "| lowest", low, round(lo[low], 3), "m | top", round(hi, 2), "m")
hit = [(a, b) for a in T if a.startswith(("finger", "thumb", "palm", "knuckle", "hand_plate")) for b in T if b.startswith(("wrap", "frame", "panel")) and T[a].overlap(T[b])]
print("fist parts cutting through a shield:", hit or "none")
