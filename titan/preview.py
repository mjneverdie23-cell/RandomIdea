"""Fast clay render straight from the Python meshes, for lining things up. preview.py OUT VIEW [plates]"""
import sys, bpy, numpy as np
from mathutils import Matrix, Vector
import body as B
def scene(meshes, out, view="ref", px=836, spp=8):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    mats = {}
    for name, V, Q, col in meshes:
        me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(V).tolist(), [], [list(map(int, q)) for q in Q]); me.shade_smooth() if col[0] < .4 else me.shade_flat()
        if col not in mats:
            m = bpy.data.materials.new("m"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = .7; mats[col] = m
        me.materials.append(mats[col]); sc.collection.objects.link(bpy.data.objects.new(name, me))
    c = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(c); sc.camera = c; c.data.clip_end = 500
    r = sc.render
    if view == "ref":
        M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = B.RIGHT, B.UP, -B.FWD, B.EYE
        c.matrix_world = Matrix(M.tolist()); c.data.sensor_width = 36; c.data.lens = 36 * B.F / B.W; r.resolution_x, r.resolution_y = px, round(px * B.H / B.W)
    elif view == "head":
        import head; tgt = Vector(head.w((0, -.15, .1))); eye = Vector(head.w((.5, -.1, 5))); c.location = eye; c.rotation_euler = (tgt - eye).to_track_quat("-Z", "Y").to_euler(); c.data.lens = 85; r.resolution_x = r.resolution_y = px
    else:
        a = np.radians(float(view)); tgt = Vector((0, 0, 5.3)); eye = tgt + Vector((26 * np.sin(a), -26 * np.cos(a), 1.5)); c.location = eye
        c.rotation_euler = (tgt - eye).to_track_quat("-Z", "Y").to_euler(); c.data.lens = 62; r.resolution_x, r.resolution_y = round(px * .8), px
    for loc, e, s in [((12, -14, 22), 9000, 6), ((-14, -16, 10), 3000, 8), ((4, 18, 16), 5000, 6)]:
        d = bpy.data.lights.new("l", "AREA"); d.energy = e; d.size = s; l = bpy.data.objects.new("l", d); sc.collection.objects.link(l); l.location = loc
        l.rotation_euler = (Vector((0, 0, 6)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.35, .42, .55, 1)
    r.engine = "CYCLES"; sc.cycles.samples = spp; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 2; r.filepath = out; bpy.ops.render.render(write_still=True)
if __name__ == "__main__":
    import muscle; ms = [('muscle', *muscle.skin(.04)[:2], (.25, .03, .03))]
    if len(sys.argv) > 3:
        import build; ms += [m[:4] for m in build.armour(.05) + build.extras(.03)]
    for v in sys.argv[2].split(','): scene(ms, sys.argv[1] % v, v)
