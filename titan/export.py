"""Builds the whole titan and writes a GLB. export.py OUT [plate spacing] [muscle voxel]"""
import sys, bpy, numpy as np, build, muscle, armour as A
out, res, vox = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
V, F, sh = muscle.skin(vox); ms = [("muscle", V, F, A.FLESH, sh)] + build.armour(res) + build.extras(res * .8)
def mat(n, rough, spec):
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = rough; b.inputs["Specular IOR Level"].default_value = spec
    a = nt.nodes.new("ShaderNodeVertexColor"); a.layer_name = "Col"; nt.links.new(a.outputs[0], b.inputs["Base Color"]); return m
mats = {"flesh": mat("flesh", .52, .35), "bone": mat("bone", .72, .3)}; groups = {}
for m in ms: groups.setdefault(m[0].rstrip("_0123456789"), []).append(m)
tris = 0
for g, L in groups.items():
    V, F, C, k = [], [], [], 0
    for _, v, f, c, s in L:
        v = np.asarray(v); V.append(v); F += [tuple(int(i) + k for i in q) for q in f]; k += len(v); s = np.ones(len(v)) if s is None else np.broadcast_to(np.asarray(s, float), (len(v),))
        C.append(np.c_[np.clip(np.outer(s, c), 0, 1), np.ones(len(v))])
    me = bpy.data.meshes.new(g); me.from_pydata(np.vstack(V).tolist(), [], F); me.validate(); tris += sum(len(p.vertices) - 2 for p in me.polygons)
    a = me.color_attributes.new("Col", "BYTE_COLOR", "POINT"); a.data.foreach_set("color", np.vstack(C).ravel()); me.color_attributes.active_color = a
    flesh = g in ("muscle", "hook", "hand", "finger", "thumb", "skull"); me.materials.append(mats["flesh" if flesh else "bone"])
    me.shade_smooth() if flesh or g == "face" else me.set_sharp_from_angle(angle=.42)
    sc.collection.objects.link(bpy.data.objects.new(g, me))
bpy.ops.export_scene.gltf(filepath=out, export_vertex_color="ACTIVE", export_all_vertex_colors=False); print("PARTS", len(ms), "TRIANGLES", tris)
