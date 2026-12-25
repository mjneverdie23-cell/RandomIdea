"""Measure the light mesh against the detailed one, and draw both. Needs Blender's Python (pip install bpy).
compare.py measure            triangle counts, surface distance and "overlap" checks
compare.py draw OUT CAM MODE  MODE: high, low or wire"""
import sys, bpy, numpy as np
from math import radians
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HI, LO, OBJ = "../realistic/out/templar_realistic.glb", "out/templar_low.glb", "out/templar_low.obj"
bpy.ops.wm.read_factory_settings(use_empty=True)
def load(p):
    old = set(bpy.data.objects)
    if p.endswith("obj"): bpy.ops.wm.obj_import(filepath=p, forward_axis="Y", up_axis="Z", global_scale=0.001)
    else: bpy.ops.import_scene.gltf(filepath=p)
    return [o for o in bpy.data.objects if o not in old and o.type == "MESH"]
def verts(o):
    c = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", c); M = np.array(o.matrix_world)
    return 1000 * (c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])
def tris(o): o.data.calc_loop_triangles(); return len(o.data.loop_triangles)
def group(obs, names): return [o for o in obs if any(o.name.startswith(n) for n in names)]
if sys.argv[1] == "measure":
    hi, lo = load(HI), load(LO)
    print("detailed", sum(map(tris, hi)), "triangles; light", sum(map(tris, lo)))
    for t, h, l in [("surcoat", ["surcoat"], ["surcoat"]), ("mantle", ["mantle"], ["mantle"]), ("mail arms", ["mail_arm"], ["arm_"]), ("mail legs", ["mail_leg"], ["leg_"]),
                    ("helm", ["helm_"], ["helm_"]), ("hands", ["hand_"], ["hand_"]), ("cuffs", ["cuff"], ["cuff"]), ("shield", ["shield_board"], ["shield_board"]), ("sword", ["sword"], ["sword"]), ("ground", ["flag", "plinth"], ["flag", "plinth"])]:
        H, L = group(hi, h), group(lo, l); V = []; F = []; n = 0
        for o in L:
            v = verts(o); V.append(v); F += [[i + n for i in p.vertices] for p in o.data.polygons]; n += len(v)
        T = BVHTree.FromPolygons(np.vstack(V).tolist(), F)
        v = np.vstack([verts(o) for o in H]); v = v[:: max(1, len(v) // 20000)]
        d = np.array([T.find_nearest(p)[3] for p in v.tolist()])
        print(f"{t:10s} {sum(map(tris, H)):8d} -> {sum(map(tris, L)):6d} triangles   distance: typical {np.median(d):4.1f} mm, 95% within {np.percentile(d, 95):4.1f} mm")
    print("everything else in the light version:", {o.name: tris(o) for o in lo if tris(o) > 350})
    def tree(names):
        V, F, n = [], [], 0
        for o in group(lo, names):
            v = verts(o); V.append(v); F += [[i + n for i in p.vertices] for p in o.data.polygons]; n += len(v)
        return BVHTree.FromPolygons(np.vstack(V).tolist(), F)
    for a, b in [("arm_", "mantle"), ("belt_buckle", "surcoat"), ("belt_tail", "surcoat"), ("belt", "surcoat"), ("scabbard", "surcoat"), ("scabbard", "mantle"), ("arm_left", "surcoat_skirt")]:
        print("overlap", a, "/", b, len(tree([a]).overlap(tree([b]))), "faces")
    sys.exit()
out, cam, mode = sys.argv[2:5]
sc = bpy.context.scene
obs = load(HI if mode == "high" else OBJ if mode == "wire" else LO)
def mat(name, col, rough=.6):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; return m
if mode != "low" or cam != "full":
    clay, ink = mat("clay", (.55, .53, .50)), mat("ink", (.02, .05, .12))
    for o in obs:
        o.data.materials.clear(); o.data.materials.append(clay); o.data.materials.append(ink)
        if mode == "wire":
            for p in o.data.polygons: p.use_smooth = False
            w = o.modifiers.new("w", "WIREFRAME"); w.thickness = (1.6 if cam == "full" else 0.8) / 1000 / max(o.matrix_world.to_scale()); w.use_replace = False; w.material_offset = 1; w.use_even_offset = False
EYE = {"full": ((-0.75, -4.8, 1.30), (0.03, 0, 0.885), 73), "hand": ((-0.42, -1.25, 1.10), (-0.17, -0.31, 0.97), 85), "torso": ((-0.6, -2.6, 1.45), (0.0, 0, 1.25), 80)}[cam]
c = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(c); sc.camera = c
c.location = EYE[0]; c.data.lens = EYE[2]; c.rotation_euler = (Vector(EYE[1]) - Vector(EYE[0])).to_track_quat("-Z", "Y").to_euler()
for loc, e, s in [((-3, -4, 4), 260, 2), ((4, -3, 2), 90, 3), ((2, 4, 3), 200, 2)]:
    d = bpy.data.lights.new("l", "AREA"); d.energy = e; d.size = s; l = bpy.data.objects.new("l", d); sc.collection.objects.link(l); l.location = loc
    l.rotation_euler = (Vector((0, 0, 1)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.10, .105, .115, 1)
r = sc.render; r.engine = "CYCLES"; r.resolution_x, r.resolution_y = (640, 800) if cam == "full" else (640, 640)
sc.cycles.samples = 14; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; r.filepath = out
bpy.ops.render.render(write_still=True)
