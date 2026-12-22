"""Measure the light titan against the detailed one. Needs Blender's Python (pip install bpy).
Distances run from points spread evenly over the VISIBLE detailed surface to the nearest light surface."""
import sys, bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HI, LO = "../out/samurai_titan.glb", "out/titan_low.glb"
bpy.ops.wm.read_factory_settings(use_empty=True)
def load(p):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=p); out = {}
    for o in bpy.data.objects:
        if o not in old and o.type == "MESH":
            c = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", c); W = np.array(o.matrix_world); o.data.calc_loop_triangles(); t = np.empty(len(o.data.loop_triangles) * 3, int); o.data.loop_triangles.foreach_get("vertices", t); out[o.name.split(".")[0] + (o.name if "." in o.name else "")] = (c.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3], t.reshape(-1, 3))
    return out
def join(D):
    V, F, n = [], [], 0
    for v, t in D: V.append(v); F.append(t + n); n += len(v)
    return np.vstack(V), np.vstack(F)
tree = lambda V, F: BVHTree.FromPolygons(V.tolist(), F.tolist())
hi, lo = load(HI), load(LO); aV, aF = join(hi.values()); lV, lF = join(lo.values()); whole, light = tree(aV, aF), tree(lV, lF); rng = np.random.default_rng(1)
g = np.arange(400); ph = np.arccos(1 - 2 * (g + .5) / 400); th = pi_ = np.pi * (1 + 5 ** .5) * g; DIR = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1)
print("detailed", len(aF), "triangles; light", len(lF))
HEAD = ("bowl", "brow", "cheek", "chin", "crest", "guard", "horn", "jaw", "muzzle", "nos", "strut", "visor", "wing", "skull")
for t, names in (("muscle", ("muscle", "plug")), ("front plates", ("plate_", "spike", "back_brick", "back_wedge")), ("grooved plates", ("back_fan", "back_seat", "back_flank", "back_shoulder", "back_trap", "back_upper", "back_fore", "back_thigh", "shin", "knee", "instep")), ("shields", ("frame", "panel", "wrap")), ("feet, toes", ("toe", "ankle", "foot_strap")), ("fists", ("finger", "thumb", "palm", "hand", "wrist", "knuckle")), ("helmet, mask", HEAD)):
    h = {n: d for n, d in hi.items() if n.startswith(names) and "_seam" not in n}; V, F = join(h.values()); T = V[F]; ar = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); i = rng.choice(len(F), 6000, p=ar / ar.sum()); a, b = rng.random((2, 6000)); k = a + b > 1; a[k], b[k] = 1 - a[k], 1 - b[k]
    p = T[i, 0] + (T[i, 1] - T[i, 0]) * a[:, None] + (T[i, 2] - T[i, 0]) * b[:, None]; d = []
    for q in p.tolist():                                    # visible = at least one of a few directions escapes to open air
        q = Vector(q)
        if any(whole.ray_cast(q + Vector(DIR[j]) * .004, Vector(DIR[j]))[0] is None for j in range(int(rng.integers(20)), 400, 20)): d.append(light.find_nearest(q)[3])
    d = 1000 * np.array(d); m = sum(len(x[1]) for n, x in lo.items() if n.startswith(names)); print(f"{t:15s} {len(F):7d} -> {m:6d} triangles   typical {np.median(d):4.0f} mm, 95% within {np.percentile(d, 95):4.0f} mm, worst {d.max():4.0f} mm  ({len(d)} points)")
