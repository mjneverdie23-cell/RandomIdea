"""Join the five Sculta exports into one GLB. Repeated mail rows and rivets stay
shared meshes, so 14,700-odd rings do not balloon the file. Usage: combine.py OUT IN..."""
import sys, bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
for g in sys.argv[2:]:
    bpy.ops.import_scene.gltf(filepath=g)
keep = {}
for o in bpy.data.objects:                       # same look, same material
    for s in o.material_slots:
        k = s.material.name.split(".")[0]
        s.material = keep.setdefault(k, s.material)
tris = 0; per = {}
for o in bpy.data.objects:
    if o.type == "MESH":
        o.data.calc_loop_triangles(); n = len(o.data.loop_triangles); tris += n
lo = [min((o.matrix_world @ __import__("mathutils").Vector(c))[i] for o in bpy.data.objects if o.type == "MESH" for c in o.bound_box) for i in range(3)]
hi = [max((o.matrix_world @ __import__("mathutils").Vector(c))[i] for o in bpy.data.objects if o.type == "MESH" for c in o.bound_box) for i in range(3)]
print("objects", len([o for o in bpy.data.objects if o.type == "MESH"]), "triangles drawn", tris, "size m", [round(h - l, 3) for l, h in zip(lo, hi)], "materials", sorted(keep))
bpy.ops.export_scene.gltf(filepath=sys.argv[1], export_format="GLB")
