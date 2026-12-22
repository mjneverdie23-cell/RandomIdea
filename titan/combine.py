"""Joins the GLBs that Sculta made into one file. It adds no geometry. combine.py OUT IN..."""
import sys, bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
for g in sys.argv[2:]: bpy.ops.import_scene.gltf(filepath=g)
keep = {}; n = t = 0
for o in list(bpy.data.objects):
    for s in o.material_slots: s.material = keep.setdefault(s.material.name.split(".")[0], s.material)
    if o.type == "MESH": n += 1; t += sum(len(p.vertices) - 2 for p in o.data.polygons)
bpy.ops.export_scene.gltf(filepath=sys.argv[1]); print("PARTS", n, "TRIANGLES", t, "MATERIALS", sorted(keep))
