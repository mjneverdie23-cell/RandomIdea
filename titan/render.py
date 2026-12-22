"""Cycles pictures of the GLB. render.py GLB OUT VIEW WIDTH SAMPLES   An OBJ is drawn as clay with its face edges.
(views: ref, head, back, side, front, feet, body)"""
import sys, bpy, numpy as np, body as B, head
from mathutils import Matrix, Vector
glb, out, view, px, spp = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.wm.obj_import(filepath=glb, forward_axis="Y", up_axis="Z") if glb.endswith("obj") else bpy.ops.import_scene.gltf(filepath=glb); sc = bpy.context.scene; r = sc.render
c = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(c); sc.camera = c; c.data.clip_end = 2000
def look(eye, tgt, lens, w, h): eye, tgt = Vector(eye), Vector(tgt); c.location = eye; c.rotation_euler = (tgt - eye).to_track_quat("-Z", "Y").to_euler(); c.data.lens = lens; r.resolution_x, r.resolution_y = px, round(px * h / w)
if view == "ref":
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = B.RIGHT, B.UP, -B.FWD, B.EYE; c.matrix_world = Matrix(M.tolist()); c.data.lens = 36 * B.F / B.W; r.resolution_x, r.resolution_y = px, round(px * B.H / B.W)
elif view == "head": look(head.w((-.6, -.35, 6)), head.w((.02, -.10, .1)), 118, 1, 1)
elif view == "feet": look((0, -13, 3.6), (0, 0, 1.75), 48, 16, 9)
elif view == "backtop": look((3, 17, 14.5), (-.3, 0, 7.6), 60, 1, 1)
elif view == "shield": look((17, -9, 7.5), (1.8, -2.5, 7.4), 62, 1, 1)
else: a = np.radians({"front": 0, "body": 12, "back": 180, "backq": 215, "side": 90, "left": 270}[view]); look((26 * np.sin(a), -26 * np.cos(a), 5.2), (0, 0, 5.05), 66, 1, 1)
if glb.endswith("obj"):
    M_ = []
    for n, col in (("clay", (.52, .50, .47, 1)), ("ink", (.01, .03, .09, 1))): m = bpy.data.materials.new(n); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = col; m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .8; M_.append(m)
    for ob in [x for x in bpy.data.objects if x.type == "MESH"]:
        ob.data.materials.clear(); [ob.data.materials.append(m) for m in M_]; [setattr(p, "use_smooth", False) for p in ob.data.polygons]; [setattr(p, "material_index", 0) for p in ob.data.polygons]
        w_ = ob.modifiers.new("w", "WIREFRAME"); w_.thickness = .003 if view == "head" else .013; w_.use_replace = False; w_.material_offset = 1; w_.use_even_offset = False
bk = view in ("back", "backq", "side", "backtop")
s = bpy.data.lights.new("sun", "SUN"); s.energy = 4.2; s.angle = .02; s.color = (1, .90, .76); o = bpy.data.objects.new("sun", s); sc.collection.objects.link(o); d = Vector((-.62, .25, -.80)) if not bk else Vector((.45, -.62, -.75)); o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; nt = wd.node_tree; N = nt.nodes.new; L = nt.links.new; bg = nt.nodes["Background"]
# blue sky with broken cloud for the camera, plain soft light for the model
tc = N("ShaderNodeTexCoord"); mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 1, 2.4); L(tc.outputs["Generated"], mp.inputs[0]); no = N("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 7; no.inputs["Detail"].default_value = 9; no.inputs["Roughness"].default_value = .62; L(mp.outputs[0], no.inputs[0])
cr = N("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = .47; cr.color_ramp.elements[1].position = .66; cr.color_ramp.elements[0].color = (.085, .145, .30, 1); cr.color_ramp.elements[1].color = (.58, .56, .62, 1); L(no.outputs[0], cr.inputs[0])
lp = N("ShaderNodeLightPath"); mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; L(lp.outputs["Is Camera Ray"], mx.inputs[0]); mx.inputs[6].default_value = (.36, .36, .42, 1); L(cr.outputs[0], mx.inputs[7]); L(mx.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = 1.0
g = bpy.data.materials.new("ground"); g.use_nodes = True; g.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.16, .125, .10, 1); g.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1
bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, 0)); bpy.context.object.data.materials.append(g)
r.engine = "CYCLES"; sc.cycles.samples = spp; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .03; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.view_settings.view_transform = "Standard"; r.filepath = out; bpy.ops.render.render(write_still=True)
