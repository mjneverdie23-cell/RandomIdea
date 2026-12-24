"""studio.py OUT.png '{"ang":20,"el":8,"at":[0,0,60],"h":150,"W":1000,"H":1200}': studio picture of out/posed.glb. Only light and materials, no invented surface detail."""
import bpy, sys, json, math; from mathutils import Vector
out, o = sys.argv[1], json.loads(sys.argv[2]); bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; bpy.ops.import_scene.gltf(filepath=o.get('glb', 'out/posed.glb'))
for x in S.objects:
    if x.parent is None: x.scale = [v * 100 for v in x.scale]                                 # 1 mm -> 0.1 units
bpy.context.view_layer.update()
C = dict(skin=((.86, .58, .44), .45, 0), blonde=((.78, .50, .16), .36, 0), blue=((.03, .20, .52), .15, 0), white=((.84, .82, .77), .55, 0), navy=((.020, .055, .155), .55, 0), silver=((.62, .64, .67), .30, .9), coral=((.68, .075, .05), .6, 0), wood=((.20, .095, .04), .6, 0), rose=((.58, .21, .18), .35, 0), umber=((.085, .040, .020), .5, 0))
for m in bpy.data.materials:
    k = m.name.split('.')[0]
    if k not in C: continue
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); c, r, t = C[k]; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = t
    if k == 'skin': b.inputs['Subsurface Weight'].default_value = .25; b.inputs['Subsurface Radius'].default_value = (1, .35, .2); b.inputs['Subsurface Scale'].default_value = .12
    if k in ('navy', 'coral', 'white'): b.inputs['Sheen Weight'].default_value = .25
    if k == 'blue': b.inputs['Coat Weight'].default_value = 1
for x in S.objects:
    if x.type == 'MESH':
        for p in x.data.polygons: p.use_smooth = True
        bpy.context.view_layer.objects.active = x; x.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38)); x.select_set(False)
at = Vector(o['at']) * .1; a, e = math.radians(o['ang']), math.radians(o['el']); d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); h = o['h'] * .1
cam = bpy.data.cameras.new('c'); c = bpy.data.objects.new('c', cam); S.collection.objects.link(c); S.camera = c; cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 24; cam.lens = 70; D = h / 2 / (12 / 70); c.location = at + d * D; c.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); cam.clip_end = 1000
R = lambda az, el: Vector((math.sin(a + math.radians(az)) * math.cos(math.radians(el)), -math.cos(a + math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el))))
for az, el, dist, size, power, col in ((-48, 42, 26, 9, 5200, (1, .95, .88)), (52, 18, 28, 14, 1500, (.86, .92, 1)), (160, 38, 26, 8, 5200, (.9, .95, 1)), (-140, 25, 26, 7, 2600, (1, .93, .85))):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = power; l.size = size; l.color = col; L = bpy.data.objects.new('a', l); S.collection.objects.link(L); v = R(az, el); L.location = Vector((0, 0, 6.5)) + v * dist; L.rotation_euler = v.to_track_quat('Z', 'Y').to_euler()
# paper backdrop that curves up behind the figure
pr = [(-60 , 0), (22, 0)] + [(22 + 14 * math.sin(t * math.pi / 24), 14 - 14 * math.cos(t * math.pi / 24)) for t in range(1, 13)] + [(36, 90)]; vs, fs = [], []; ca, sa = math.cos(a), math.sin(a); z0 = o.get('floor', -5.2) * .1
for s, z in pr: vs += [(-sa * s + ca * w, ca * s + sa * w, z + z0) for w in (-120, 120)]
fs = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(pr) - 1)]; me = bpy.data.meshes.new('b'); me.from_pydata(vs, [], fs); B = bpy.data.objects.new('b', me); S.collection.objects.link(B); mt = bpy.data.materials.new('b'); mt.use_nodes = True; mt.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.115, .135, .165, 1); mt.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .8; me.materials.append(mt); [setattr(p, 'use_smooth', True) for p in me.polygons]
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; n = w.node_tree.nodes['Background']; n.inputs[0].default_value = (.5, .6, .75, 1); n.inputs[1].default_value = .4
S.render.engine = 'CYCLES'; S.cycles.samples = o.get('N', 40); S.cycles.use_denoising = True; S.view_settings.exposure = o.get('exp', 0); S.render.resolution_x, S.render.resolution_y = o['W'], o['H']; S.render.filepath = out
if 'frames' in o:                                                                             # turntable: the figure turns, light and camera stay
    E = bpy.data.objects.new('turn', None); S.collection.objects.link(E); S.render.use_persistent_data = True
    for x in list(S.objects):
        if x.parent is None and x not in (E, c, B) and x.type != 'LIGHT': x.parent = E
    for i in range(o['frames']): E.rotation_euler = (0, 0, 2 * math.pi * i / o['frames']); S.render.filepath = f'{out}_{i:03d}.png'; bpy.ops.render.render(write_still=True)
else: bpy.ops.render.render(write_still=True)
