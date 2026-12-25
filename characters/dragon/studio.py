"""studio.py OUT.png '{"view":[ang,el],"at":[x,y,z],"h":height,"W":..,"H":..,"N":samples,"npz":file}': picture with Blender (Cycles)."""
import bpy, sys, json, math, numpy as np; from mathutils import Vector
out, o = sys.argv[1], json.loads(sys.argv[2]); bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; K = .1
def mesh(n, v, f, m, c=None):
    me = bpy.data.meshes.new(n); me.vertices.add(len(v)); me.vertices.foreach_set('co', (v * K).astype('f4').ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.astype('i4').ravel())
    me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 3, dtype='i4')); me.update(); me.polygons.foreach_set('use_smooth', np.ones(len(f), bool)); x = bpy.data.objects.new(n, me); S.collection.objects.link(x)
    mt = bpy.data.materials.new(n); mt.use_nodes = True; b = mt.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*m[1].get('color', (.5, .5, .5))[:3], 1); b.inputs['Roughness'].default_value = m[1].get('roughness', .5); b.inputs['Metallic'].default_value = float(m[0] in ('steel', 'brass')); me.materials.append(mt)
    if c is not None:
        a = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', c.astype('f4').ravel()); n = mt.node_tree.nodes.new('ShaderNodeVertexColor'); n.layer_name = 'c'; mt.node_tree.links.new(n.outputs[0], b.inputs['Base Color']); mt.node_tree.links.new(n.outputs[1], b.inputs['Roughness'])
    return x
Z = np.load(o['npz'], allow_pickle=False)
for k in [k[:-2] for k in Z.files if k.endswith('|v')]:
    x = mesh(k, Z[k + '|v'], Z[k + '|f'], json.loads(str(Z[k + '|m'])), Z[k + '|c'] if k + '|c' in Z.files else None)
    if k + '|n' in Z.files: x.data.normals_split_custom_set_from_vertices(Z[k + '|n'])
at = Vector(o['at']) * K; a, e = map(math.radians, o['view']); d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); h = o['h'] * K
cam = bpy.data.cameras.new('c'); c = bpy.data.objects.new('c', cam); S.collection.objects.link(c); S.camera = c; cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 24; cam.lens = o.get('lens', 70); D = h * cam.lens / 24; c.location = at + d * D; c.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); cam.clip_end = 1000
def light(az, el, dist, size, power, col):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = power; l.size = size; l.color = col; L = bpy.data.objects.new('a', l); S.collection.objects.link(L); t = a + math.radians(az); v = Vector((math.sin(t) * math.cos(math.radians(el)), -math.cos(t) * math.cos(math.radians(el)), math.sin(math.radians(el)))); L.location = Vector((0, 0, 4)) + v * dist; L.rotation_euler = v.to_track_quat('Z', 'Y').to_euler()
light(-52, 50, 42, 8, 25000, (1, .945, .85)); light(62, 18, 44, 24, 6500, (.86, .92, 1)); light(170, 42, 42, 12, 7000, (.92, .96, 1))
# paper backdrop that curves up behind the model
F = o.get('floor', 0) * K; R0 = 34; pr = [(-120, 0), (R0, 0)] + [(R0 + 26 * math.sin(t * math.pi / 32), 26 - 26 * math.cos(t * math.pi / 32)) for t in range(1, 17)] + [(R0 + 26, 160)]; ca, sa = math.cos(a), math.sin(a)
g = bpy.data.meshes.new('g'); g.from_pydata([(-sa * p + ca * q, ca * p + sa * q, z + F) for p, z in pr for q in (-260, 260)], [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(pr) - 1)]); G = bpy.data.objects.new('g', g); S.collection.objects.link(G); mt = bpy.data.materials.new('g'); mt.use_nodes = True
b = mt.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.17, .19, .19, 1); b.inputs['Roughness'].default_value = .9; b.inputs['Specular IOR Level'].default_value = .1; g.materials.append(mt); [setattr(p, 'use_smooth', True) for p in g.polygons]
if 'fstop' in o: cam.dof.use_dof = True; cam.dof.focus_distance = D + o.get('focus', 0) * K; cam.dof.aperture_fstop = o['fstop']
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; n = w.node_tree.nodes['Background']; n.inputs[0].default_value = (.5, .58, .7, 1); n.inputs[1].default_value = .35
S.render.engine = 'CYCLES'; S.cycles.samples = o.get('N', 10); S.cycles.use_denoising = True; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = o.get('exp', 0); S.render.resolution_x, S.render.resolution_y = o.get('W', 1100), o.get('H', 650); S.render.filepath = out
if 'frames' in o:                                                         # turntable: OUT_000.png ...
    E = bpy.data.objects.new('turn', None); S.collection.objects.link(E); S.render.use_persistent_data = True
    for x in S.objects:
        if x.type == 'MESH' and x is not G: x.parent = E
    for i in range(*o.get('range', [o['frames']])): E.rotation_euler = (0, 0, 2 * math.pi * i / o['frames']); S.render.filepath = f'{out}_{i:03d}.png'; bpy.ops.render.render(write_still=True)
else: bpy.ops.render.render(write_still=True)
