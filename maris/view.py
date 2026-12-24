"""view.py OUT.png '{"ang":20,"el":8,"at":[0,0,20],"h":60,"W":800,"H":800}' a.glb [b.glb ...]: quick Blender picture, millimetres"""
import bpy, sys, json, math; from mathutils import Vector
out, o, files = sys.argv[1], json.loads(sys.argv[2]), sys.argv[3:]; bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
for f in files: bpy.ops.import_scene.gltf(filepath=f)
k = .001; at = Vector(o.get('at', (0, 0, 0))) * k; a, e = math.radians(o.get('ang', 0)), math.radians(o.get('el', 8)); d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
cam = bpy.data.cameras.new('c'); C = bpy.data.objects.new('c', cam); S.collection.objects.link(C); S.camera = C; cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 24; cam.lens = 12 / math.tan(math.radians(12)); D = o.get('h', 60) * k / 2 / math.tan(math.radians(12)); C.location = at + d * D; C.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); cam.clip_start = D * .01; cam.clip_end = D * 30
for az, el, s, w in ((-35, 50, 2.6, .25), (60, 25, .9, .6), (170, 40, 1.6, .4)):
    l = bpy.data.lights.new('s', 'SUN'); l.energy = s; l.angle = w; L = bpy.data.objects.new('s', l); S.collection.objects.link(L); z, y = math.radians(az) + a, math.radians(el); L.rotation_euler = Vector((math.sin(z) * math.cos(y), -math.cos(z) * math.cos(y), math.sin(y))).to_track_quat('Z', 'Y').to_euler()
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (*o.get('bg', (.72, .80, .86)), 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
S.render.engine = 'CYCLES'; S.cycles.samples = o.get('N', 12); S.cycles.use_denoising = True; S.view_settings.view_transform = 'Standard'; S.render.resolution_x, S.render.resolution_y = o.get('W', 800), o.get('H', 800); S.render.filepath = out; bpy.ops.render.render(write_still=True)
