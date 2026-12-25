"""show.py OUT.png '{"glb": file, "view": [angle, height], "at": [x, y, z] mm, "h": height of the picture in mm, "W":, "H":, "wire": 1, "clay": 1, "hide": [materials]}' ...: pictures of a finished GLB with Blender (Cycles). wire = draws the four-sided faces of the .obj next to it."""
import bpy, sys, json, math, os, numpy as np; from mathutils import Vector
K = 100.
def scene(o):
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; bpy.ops.import_scene.gltf(filepath=o['glb']); hide = o.get('hide', ['mud', 'stone', 'fern', 'water', 'paving', 'steel', 'brass', 'leather', 'cream', 'red'])
    for x in list(S.objects):
        if x.type != 'MESH': continue
        if x.data.materials and x.data.materials[0].name.split('.')[0] in hide: bpy.data.objects.remove(x); continue
        x.parent = None; x.scale = (K, K, K); [setattr(p, 'use_smooth', True) for p in x.data.polygons] if o.get('smooth') else None
        for m in x.data.materials:
            b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
            if x.data.color_attributes and not b.inputs['Base Color'].links: n = m.node_tree.nodes.new('ShaderNodeVertexColor'); n.layer_name = x.data.color_attributes[0].name; m.node_tree.links.new(n.outputs[0], b.inputs['Base Color'])
            if o.get('clay'):
                for i in ('Base Color', 'Normal'): [m.node_tree.links.remove(l) for l in list(b.inputs[i].links)]
                b.inputs['Base Color'].default_value = (.42, .44, .46, 1); b.inputs['Roughness'].default_value = .55
    if o.get('wire'):
        V, E, k = [], set(), 0
        for l in open(o['glb'][:-4] + '.obj'):
            if l.startswith('v '): V.append([float(t) for t in l.split()[1:4]])
            elif l.startswith('f '): f = [int(t.split('/')[0]) - 1 for t in l.split()[1:]]; E |= {(min(a, b), max(a, b)) for a, b in zip(f, f[1:] + f[:1])}
        E = np.array(sorted(E)); V = np.array(V) * K / 1000; r = o['h'] * K / 1000 * o.get('line', .0009); me = bpy.data.meshes.new('w'); a, b = V[E[:, 0]], V[E[:, 1]]; d = b - a; d /= np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]; s = np.cross(d, np.where(abs(d[:, 2:]) < .9, [[0, 0, 1.]], [[1., 0, 0]])); s /= np.linalg.norm(s, axis=1)[:, None]; t = np.cross(d, s); P = np.stack([p + r * (math.cos(q) * s + math.sin(q) * t) for p in (a, b) for q in (0, 2.0944, 4.1888)], 1).reshape(-1, 3); i = np.arange(len(E))[:, None] * 6; F = np.concatenate([i + [[0, 1, 4, 3]], i + [[1, 2, 5, 4]], i + [[2, 0, 3, 5]]])
        me.vertices.add(len(P)); me.vertices.foreach_set('co', P.astype('f4').ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.astype('i4').ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype='i4')); me.update(); x = bpy.data.objects.new('w', me); S.collection.objects.link(x); m = bpy.data.materials.new('w'); m.use_nodes = True; e = m.node_tree.nodes['Principled BSDF']; e.inputs['Base Color'].default_value = (*o.get('ink', (.0, .012, .035)), 1); e.inputs['Roughness'].default_value = .8; me.materials.append(m)
    k = K / 1000; at = Vector(o['at']) * k; h = o['h'] * k; a, e = map(math.radians, o['view']); d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); cam = bpy.data.cameras.new('c'); c = bpy.data.objects.new('c', cam); S.collection.objects.link(c); S.camera = c; cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 24; cam.lens = 85; D = h * 85 / 24; c.location = at + d * D; c.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); cam.clip_end = 2000
    def light(az, el, dist, size, power, col): t = a + math.radians(az); l = bpy.data.lights.new('a', 'AREA'); f = h / 14; l.energy = power * f * f; l.size = size * f; l.color = col; L = bpy.data.objects.new('a', l); S.collection.objects.link(L); v = Vector((math.sin(t) * math.cos(math.radians(el)), -math.cos(t) * math.cos(math.radians(el)), math.sin(math.radians(el)))); L.location = at + v * dist * f; L.rotation_euler = v.to_track_quat('Z', 'Y').to_euler()
    light(-52, 50, 42, 8, 25000, (1, .945, .85)); light(62, 18, 44, 24, 6500, (.86, .92, 1)); light(170, 42, 42, 12, 7000, (.92, .96, 1)); w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; n = w.node_tree.nodes['Background']; n.inputs[0].default_value = (.5, .58, .7, 1); n.inputs[1].default_value = .35
    fl, f, ca, sa = o.get('floor', 0) * k, max(1, h / 14), math.cos(a), math.sin(a); R0 = 30 * f; pr = [(-200 * f, 0), (R0, 0)] + [(R0 + 40 * f * math.sin(t * math.pi / 32), 40 * f * (1 - math.cos(t * math.pi / 32))) for t in range(1, 17)] + [(R0 + 40 * f, 300 * f)]      # paper backdrop
    g = bpy.data.meshes.new('g'); g.from_pydata([(at.x - sa * p + ca * q, at.y + ca * p + sa * q, z + fl) for p, z in pr for q in (-400 * f, 400 * f)], [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(pr) - 1)]); [setattr(p, 'use_smooth', True) for p in g.polygons]; g = bpy.data.objects.new('g', g); S.collection.objects.link(g); m = bpy.data.materials.new('g'); m.use_nodes = True; q = m.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value = (.17, .19, .19, 1); q.inputs['Roughness'].default_value = .9; q.inputs['Specular IOR Level'].default_value = .1; g.data.materials.append(m)
    S.render.engine = 'CYCLES'; S.cycles.samples = o.get('N', 12); S.cycles.use_denoising = True; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = o.get('exp', 0); S.render.resolution_x, S.render.resolution_y = o.get('W', 1000), o.get('H', 640); S.render.film_transparent = False
for i in range(1, len(sys.argv), 2): scene(json.loads(sys.argv[i + 1])); bpy.context.scene.render.filepath = sys.argv[i]; bpy.ops.render.render(write_still=True)
