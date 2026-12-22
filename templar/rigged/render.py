"""Render the victory motion with Blender's Cycles, in the same studio and materials as ../realistic/render.py.

  python render.py ../realistic/out/templar_realistic.glb --out frames [--from 0 --to 92] [--step 1]

Works for the light and the realistic knight: whichever file is given, its parts take
their weights from the light rig, and the cloak follows the simulated cloak bones.
"""
import argparse, math, os, re, sys, time
import numpy as np, bpy
from mathutils import Vector, kdtree
from skeleton import BONES
from glb import read_parts
from weights import all_weights, prepare, smooth, four, NAMES
ap = argparse.ArgumentParser(); ap.add_argument("glb"); ap.add_argument("--out", required=True); ap.add_argument("--from", dest="a", type=int, default=0); ap.add_argument("--to", dest="b", type=int, default=999)
ap.add_argument("--step", type=int, default=1); ap.add_argument("--px", type=int, default=840); ap.add_argument("--spp", type=int, default=40); ap.add_argument("--threads", type=int, default=0); ap.add_argument("--only"); ap.add_argument("--cam", default="hero"); a = ap.parse_args()
CAMS = {"hero": ((-1.35, -6.6, 1.05), (-.02, 0, 1.345), 73, (2, 3)), "close": ((-.9, -3.2, 1.75), (-.12, 0, 1.55), 62, (2, 3)), "back": ((-2.4, 6.0, 1.6), (0, 0, 1.345), 70, (2, 3)), "low": ((-.8, -2.6, .9), (0, 0, .75), 50, (2, 3))}

light = prepare(read_parts("../lowpoly/out/templar_low.glb")); LW = all_weights(light, "out/weights.npz")
mo = np.load("out/motion.npz"); T = mo["T"]; ck = dict(np.load("out/cloak.npz"))
D = np.concatenate([np.stack([mo[b] for b in NAMES], 1), ck["bones"]], 1)[:, :, :3]; nb, ix = len(NAMES), NAMES.index

# ---------------------------------------------------------------- weights for whatever model was given
rng = np.random.default_rng(0); trees = {}
def ref(names):
    """Points spread over the light parts, with their weights, ready to look up."""
    k = tuple(names)
    if k not in trees:
        Ps, Ws = [], []
        for n in names:
            P, _, F, _ = light[n]; b = np.concatenate([rng.dirichlet((1, 1, 1), 5), np.eye(3)])
            Ps.append(np.einsum("kc,fcx->fkx", b, P[F]).reshape(-1, 3)); Ws.append(np.einsum("kc,fcw->fkw", b, LW[n][F]).reshape(-1, nb))
        Ps, Ws = np.concatenate(Ps), np.concatenate(Ws); t = kdtree.KDTree(len(Ps)); [t.insert(p, i) for i, p in enumerate(Ps.tolist())]; t.balance(); trees[k] = (t, Ws)
    return trees[k]
def top4(M): M = four(M); j = np.argsort(-M, 1)[:, :4]; w = np.take_along_axis(M, j, 1); return j, w / w.sum(1, keepdims=True)
def look(P, names):
    t, W = ref(names); j = np.zeros((len(P), 4), int); w = np.zeros((len(P), 4)); q, inv = np.unique((P / .002).round().astype(int), axis=0, return_inverse=True); inv = inv.ravel(); M = np.zeros((len(q), W.shape[1]))
    for i, p in enumerate((q * .002).tolist()):
        for _, k, d in t.find_n(p, 4): M[i] += W[k] / (d * d + 1e-7)
    j, w = top4(M); return j[inv], w[inv]
grid = kdtree.KDTree(len(ck["grid"])); [grid.insert(p, i) for i, p in enumerate(ck["grid"].tolist())]; grid.balance()
def on_cloak(P):
    M = np.zeros((len(P), ck["grid_w"].shape[1]))
    for i, p in enumerate(P.tolist()):
        for _, k, d in grid.find_n(p, 4): M[i] += ck["grid_w"][k] / (d * d + 1e-7)
    j, w = top4(M); return j + nb, w
def ride(P, b): return np.tile([ix(b), 0, 0, 0], (len(P), 1)), np.tile([1., 0, 0, 0], (len(P), 1))
def weigh(n, P):
    s = "right" if "right" in n else "left"
    if n.startswith(("mantle", "cross_shoulder")): return on_cloak(P)
    if n.startswith(("mail_arm", "gambeson")): return look(P, [f"arm_{s}"])
    if "_toe" in n or n.startswith(("toe", "sole", "spur")): return ride(P, "foot_R" if s == "right" else "foot_L")
    if n.startswith(("mail_leg", "hose", "garter")): return look(P, [f"leg_{s}"])
    if n.startswith("coif"): return look(P, ["coif"])
    if n.startswith(("surcoat_body", "cross_breast", "neck_hem")): return look(P, ["surcoat_body"])
    if n.startswith("surcoat_skirt"): return look(P, ["surcoat_skirt"])
    if n.startswith(("hand_right", "stitching_right")): return look(P, ["hand_right"])
    if n.startswith(("cuff_right", "strap_right")): return look(P, ["cuff_right"])
    for k, b in (("helm", "head"), ("inside", "head"), ("rivets", "head"), ("belt", "hips"), ("scabbard", "hips"), ("hanger", "hips"), ("shield", "forearm_L"), ("cuff_left", "forearm_L"), ("strap_left", "forearm_L"), ("hand_left", "forearm_L"),
                 ("sword", "sword"), ("cord", "chest"), ("clasp", "chest"), ("plinth", "root"), ("flagstones", "root"), ("bedding", "root")):
        if n.startswith(k): return ride(P, b)
    sys.exit(f"no rule for part {n}")

# ---------------------------------------------------------------- scene
t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=a.glb); sc = bpy.context.scene
src = open("../realistic/render.py").read(); a.clay = False
mats = src[src.index("# ---------------------------------------------------------------- materials"):src.index("# ---------------------------------------------------------------- studio")]
mats = mats.replace('self.co = self.n("ShaderNodeNewGeometry").outputs["Position"]', 'self.co = self.n("ShaderNodeAttribute", attribute_name="rest").outputs["Vector"]')
exec(mats)                                                             # materials, pinned to the sculpted position so they do not swim
groups = {}
for o in list(sc.objects):
    if o.type != "MESH": continue
    if o.data.users > 1: o.data = o.data.copy()                        # mirrored parts share one mesh in the file
    me = o.data; P = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", P); M = np.array(o.matrix_world); P = P.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    if o.name.startswith(("mail_leg", "hose", "leg_")):
        n0 = "leg_right" if "right" in o.name else "leg_left"; P = prepare({n0: (P,)})[n0][0]
    j, w = weigh(o.name, P); groups.setdefault(me.materials[0].name.split(".")[0], []).append((o, P, j, w))
moving = []
for key, items in groups.items():
    count = 0
    for o, P, j, w in items:
        o.parent = None; o.matrix_world.identity(); me = o.data; me.vertices.foreach_set("co", P.astype(np.float32).ravel())
        me.attributes.new("rest", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", P.astype(np.float32).ravel())
        me.attributes.new("vid", "INT", "POINT").data.foreach_set("value", np.arange(count, count + len(P), dtype=np.int32)); count += len(P)
    bpy.ops.object.select_all(action="DESELECT")
    for o, *_ in items: o.select_set(True)
    act = items[0][0]; bpy.context.view_layer.objects.active = act
    order = [o.name for o, *_ in items]; mat = act.data.materials[0]
    if len(items) > 1: bpy.ops.object.join()
    me = act.data; me.materials.clear(); me.materials.append(mat); me.polygons.foreach_set("material_index", np.zeros(len(me.polygons), np.int32))
    vid = np.empty(len(me.vertices), np.int32); me.attributes["vid"].data.foreach_get("value", vid)      # joining may reorder the parts
    P, j, w = (np.concatenate([it[k] for it in items])[vid] for k in (1, 2, 3))
    if (j[:, 0] != ix("root")).any(): moving.append((me, P.astype(np.float32), j, w.astype(np.float32)))
print("weighted and joined in %.0f s" % (time.time() - t0), flush=True)
eye, tgt, lens, asp = CAMS[a.cam]; CAMSAVE = CAMS
stud = src[src.index("# ---------------------------------------------------------------- studio"):src.index("eye, tgt, lens, asp = CAMS")]
exec(stud)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.location = eye; cam.data.lens = lens; cam.data.sensor_width = 36
cam.rotation_euler = (Vector(tgt) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
r = sc.render; r.engine = "CYCLES"; r.resolution_x, r.resolution_y = a.px * asp[0] // asp[1], a.px; r.use_persistent_data = True
if a.threads: r.threads_mode = "FIXED"; r.threads = a.threads
cy = sc.cycles; cy.device = "CPU"; cy.samples = a.spp; cy.use_denoising = True; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .04; cy.max_bounces = 5; cy.seed = 7
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .1
os.makedirs(a.out, exist_ok=True)
todo = [int(x) for x in a.only.split(",")] if a.only else range(a.a, min(a.b, len(T) - 1) + 1, a.step)
for i in todo:
    f = os.path.abspath(f"{a.out}/{i:03d}.png")
    if os.path.exists(f): continue
    t1 = time.time(); Di = D[i].astype(np.float32)
    for me, P, j, w in moving:
        Q = np.zeros_like(P)
        for k in range(4): Mk = Di[j[:, k]]; Q += w[:, k:k + 1] * (np.einsum("vij,vj->vi", Mk[:, :, :3], P) + Mk[:, :, 3])
        me.vertices.foreach_set("co", Q.ravel()); me.update()
    r.filepath = f; bpy.ops.render.render(write_still=True); print(f"frame {i} {time.time() - t1:.0f} s", flush=True)
