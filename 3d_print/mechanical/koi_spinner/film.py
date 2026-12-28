"""film.py OUT_FOLDER '{"frames": 48, "only": [0, 6], "W": 540, "H": 960, "N": 16}': paints the koi of out/koi.glb and films the spinner with Blender.
It turns counterclockwise seen from above, head first. Colours are kept in flat areas, so that they can be printed."""
import bpy, sys, json, math, os, numpy as np; from mathutils import Vector
o = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}; out = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); os.makedirs(out, exist_ok=True)
HW, H, TURNS, ZF, R0, R1, TILT = 470, 85, 1.0, 268, 9, 2, .35; KA = 2 * np.pi * TURNS * 1.687; L = KA * (R0 + R1 / 2)          # as in koi_spinner.sculta
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def path(l):
    t = (np.sqrt(R0 * R0 + 2 * R1 * np.maximum(0, l) / KA) - R0) / R1; f = .8 * (1 - np.exp(np.minimum(0, l) / (.8 * R0))); a = 2 * np.pi * TURNS * t - f; r = R0 + R1 * t
    z = ZF + H * (.15 * t + .85 * l / L) + .28 * (np.minimum(0, l) + R0 * f); return a, r, z
WHITE, ORANGE, BLACK = (.88, .85, .78), (.86, .095, .002), (.012, .012, .016)
SPOTS = [(ORANGE, [(s * L, q, d * L, e) for s, q, d, e in [(.92, 0, .10, .75), (.78, .35, .09, .9), (.52, -.1, .15, 1.1), (.40, .5, .07, .6), (.17, 0, .10, 1.2)]])]
def paint(v, name):
    """v in mm -> colour of each point of a koi"""
    P = np.arange(-90, L + 20, 1.); a, r, z = path(P); C = np.c_[r * np.cos(a), r * np.sin(a), z].astype('f4'); near = np.concatenate([((v[i:i + 9000, None] - C[None, ::8]) ** 2).sum(2).argmin(1) for i in range(0, len(v), 9000)]) * 8; t = np.clip(near[:, None] + np.arange(-8, 9), 0, len(P) - 1); near = t[np.arange(len(v)), ((v[:, None] - C[t]) ** 2).sum(2).argmin(1)]
    l = P[near]; a = a[near]; d = v - C[near]; dz = np.clip(path(l + .5)[2] - path(l - .5)[2], -.98, .98); q = np.sqrt(1 - dz * dz); e = d[:, 0] * np.cos(a) + d[:, 1] * np.sin(a); f = (d[:, 0] * np.sin(a) - d[:, 1] * np.cos(a)) * dz + d[:, 2] * q
    up = e * np.cos(TILT) + f * np.sin(TILT); b = f * np.cos(TILT) - e * np.sin(TILT); c = np.tile(WHITE, (len(v), 1)); q = np.arctan2(b, up) / (np.pi / 2)
    w = .16 * np.sin(l * .55 + 3 * np.sin(b * .4)) + .14 * np.sin(b * .8 + l * .3 + 1)
    for col, spots in SPOTS:
        for s0, q0, ds, dq in spots: c[((l - s0) / ds) ** 2 + ((q - q0) / dq) ** 2 + w < 1] = col
    if 'fin' in name: c[:] = ORANGE; c[(l < -32) | (np.hypot(b, up) > 20 + 1.5 * np.sin(l * .9))] = WHITE
    else: c[np.abs(q) > 1.45] = WHITE          # the belly
    return c
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; bpy.ops.import_scene.gltf(filepath=HERE + '/out/koi.glb'); K = .1; hub = bpy.data.objects.new('hub', None); S.collection.objects.link(hub)
for x in [x for x in S.objects if x.type == 'MESH']:
    if x.data.users > 1: x.data = x.data.copy()          # both koi share the same eyes
    if x.data.materials[0].name.startswith('koi'): f = x.modifiers.new('fine', 'SUBSURF'); f.subdivision_type = 'SIMPLE'; f.levels = 1; w = bpy.data.meshes.new_from_object(x.evaluated_get(bpy.context.evaluated_depsgraph_get())); x.modifiers.clear(); x.data = w      # finer, for clean edges between the colours
    me = x.data; v = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', v); M = np.array(x.matrix_world); v = (v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]) * 1000; x.parent = None; x.matrix_world.identity(); me.vertices.foreach_set('co', (v * K).astype('f4').ravel()); m = me.materials[0]; n = m.name.split('.')[0]; b = next(t for t in m.node_tree.nodes if t.type == 'BSDF_PRINCIPLED'); x.parent = hub
    if n.startswith('koi'):
        A = me.color_attributes.new('paint', 'FLOAT_COLOR', 'POINT'); A.data.foreach_set('color', np.c_[paint(v, n), np.ones(len(v))].astype('f4').ravel()); t = m.node_tree.nodes.new('ShaderNodeVertexColor'); t.layer_name = 'paint'
        for l in list(b.inputs['Base Color'].links): m.node_tree.links.remove(l)
        m.node_tree.links.new(t.outputs[0], b.inputs['Base Color'])
    if n == 'gem': b.inputs['Transmission Weight'].default_value = .3; b.inputs["IOR"].default_value = 1.5
    me.polygons.foreach_set('use_smooth', np.full(len(me.polygons), n != 'gem')); me.update()
def mat(n, c, r, metal=0): m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = metal; return m
steel = mat('steel', (.6, .6, .62), .3, 1)
def cyl(r, z0, z1): bpy.ops.mesh.primitive_cylinder_add(radius=r * K, depth=(z1 - z0) * K, location=(0, 0, (z0 + z1) / 2 * K), vertices=32); bpy.context.object.data.materials.append(steel)
cyl(2.4, HW + 14, HW + 24); cyl(.45, HW + 24, HW + 150); cyl(.35, -2, 122)          # swivel, line, and the thread of the gem
def thread(p, q): p, q = Vector(p) * K, Vector(q) * K; bpy.ops.mesh.primitive_cylinder_add(radius=.35 * K, depth=(q - p).length, location=(p + q) / 2, rotation=(q - p).to_track_quat('Z', 'Y').to_euler(), vertices=16); x = bpy.context.object; x.data.materials.append(steel); x.parent = hub
for l, n, top in ((L * .72, 9, HW), (L * .28, 8, HW), (-20, 0, 122)):          # the koi hangs from two threads, the gem from its tail
    a, r, z = path(np.array([float(l)])); thread(((r[0] + n) * math.cos(a[0]), (r[0] + n) * math.sin(a[0]), z[0]), (0, 0, top))
def light(az, el, d, size, e, col): l = bpy.data.lights.new('a', 'AREA'); l.energy, l.size, l.color = e, size, col; L = bpy.data.objects.new('a', l); S.collection.objects.link(L); t, f = math.radians(az), math.radians(el); q = Vector((math.sin(t) * math.cos(f), -math.cos(t) * math.cos(f), math.sin(f))); L.location = q * d + Vector((0, 0, 22)); L.rotation_euler = q.to_track_quat('Z', 'Y').to_euler()
light(-38, 35, 60, 22, 26000, (1, .95, .87)); light(60, 12, 60, 40, 9000, (.85, .93, 1)); light(165, 40, 60, 25, 16000, (1, .97, .9))
W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; N = W.node_tree; g = N.nodes.new('ShaderNodeTexCoord'); r = N.nodes.new('ShaderNodeValToRGB'); p = N.nodes.new('ShaderNodeSeparateXYZ'); mix = N.nodes['Background']; N.links.new(g.outputs['Window'], p.inputs[0]); N.links.new(p.outputs[1], r.inputs[0]); N.links.new(r.outputs[0], mix.inputs[0]); r.color_ramp.elements[0].color = (.030, .10, .13, 1); r.color_ramp.elements[1].color = (.12, .27, .33, 1); mix.inputs[1].default_value = .75
cam = bpy.data.cameras.new('c'); c = bpy.data.objects.new('c', cam); S.collection.objects.link(c); S.camera = c; cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 24; cam.lens = 85; h = o.get('h', 590) * K; e = math.radians(o.get('el', 4)); at = Vector((0, 0, o.get('z', 222) * K)); d = Vector((0, -math.cos(e), math.sin(e))); c.location = at + d * h * 85 / 24; c.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
S.render.engine = 'CYCLES'; S.cycles.samples = o.get('N', 16); S.cycles.use_denoising = True; S.cycles.max_bounces = 4; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = o.get('exp', .1); S.render.resolution_x, S.render.resolution_y = o.get('W', 540), o.get('H', 960); S.render.use_persistent_data = True; S.render.threads_mode = 'FIXED'; S.render.threads = o.get('threads', 4); F_ = o.get('frames', 48)
for i in o.get('only') or range(*o.get('part', [0, F_])): c.location.x = o.get('x', 0) * K; hub.rotation_euler = (0, 0, math.radians(o.get('start', 0) + o.get('turn', 1) * 360 * i / F_)); S.render.filepath = f'{out}/{i:03d}.png'; bpy.ops.render.render(write_still=True)
