"""film.py OUT_FOLDER '{"frames": 48, "only": [0, 6], "W": 540, "H": 800, "N": 16, "turn": 1}': paints the koi of out/koi.glb and films the spinner with Blender.
turn 1 = counterclockwise seen from above, as the blades are cupped. Colours are kept in flat areas, so that they can be printed."""
import bpy, sys, json, math, os, numpy as np; from mathutils import Vector
o = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}; out = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); os.makedirs(out, exist_ok=True)
P, R, MID, Z0, L0, LB, SB, CB = 240, 36, -53, 42, 58, 106, .72765, .68595
WHITE, ORANGE, BLACK = (.88, .85, .78), (.86, .095, .002), (.012, .012, .016)
SPOTS = {'koi1': [(ORANGE, [(.92, 0, .10, .75), (.78, .35, .09, .9), (.52, -.1, .15, 1.1), (.40, .5, .07, .6), (.17, 0, .10, 1.2)])],
         'koi2': [(ORANGE, [(.80, .1, .11, 1.0), (.56, .35, .10, .8), (.28, -.2, .11, 1.1), (.95, -.5, .05, .4)]), (BLACK, [(.66, -.55, .07, .55), (.42, .55, .07, .5), (.13, .3, .06, .8), (.88, .75, .05, .35), (.50, -.7, .05, .4), (.34, -.8, .04, .4)])]}
def paint(v, name):
    """v in mm -> colour of each point of a koi"""
    k = name.startswith('koi2'); r = np.hypot(v[:, 0], v[:, 1]); z = v[:, 2]; a = np.arctan2(v[:, 1], v[:, 0]) - math.radians(MID) - k * math.pi; a = a - 2 * math.pi * np.round((a - z / P * 2 * math.pi) / (2 * math.pi)); x = (a - Z0 / P * 2 * math.pi) * R; y = z - Z0
    l = x * CB + y * SB; b = -x * SB + y * CB; b = b - 6.5 * np.clip((150 - l) / 130, 0, 1) ** 2 * (3 - 2 * np.clip((150 - l) / 130, 0, 1)) * np.sin(l / 23 + .4); s = (l - L0) / LB; q = b / 12.; c = np.tile(WHITE, (len(v), 1))
    w = .16 * np.sin(l * .55 + 3 * np.sin(b * .4)) + .14 * np.sin(b * .8 + l * .3 + 1)
    for col, spots in SPOTS[name[:4]]:
        for s0, q0, ds, dq in spots: c[((s - s0) / ds) ** 2 + ((q - q0) / dq) ** 2 + w < 1] = col
    if 'fin' in name: c[:] = ORANGE if not k else WHITE; c[l < 26] = WHITE if not k else BLACK; c[(l > 30) & (np.abs(b) > 20)] = WHITE if not k else BLACK
    c[(r - R < -3.5) & ('fin' not in name)] = WHITE          # the belly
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
    me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.update()
def mat(n, c, r, metal=0): m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = metal; return m
steel = mat('steel', (.6, .6, .62), .3, 1)
def cyl(r, z0, z1): bpy.ops.mesh.primitive_cylinder_add(radius=r * K, depth=(z1 - z0) * K, location=(0, 0, (z0 + z1) / 2 * K), vertices=32); bpy.context.object.data.materials.append(steel)
cyl(2.6, 234.5, 246); cyl(.5, 246, 420)          # swivel and line
def light(az, el, d, size, e, col): l = bpy.data.lights.new('a', 'AREA'); l.energy, l.size, l.color = e, size, col; L = bpy.data.objects.new('a', l); S.collection.objects.link(L); t, f = math.radians(az), math.radians(el); q = Vector((math.sin(t) * math.cos(f), -math.cos(t) * math.cos(f), math.sin(f))); L.location = q * d + Vector((0, 0, 11)); L.rotation_euler = q.to_track_quat('Z', 'Y').to_euler()
light(-38, 35, 60, 22, 26000, (1, .95, .87)); light(60, 12, 60, 40, 9000, (.85, .93, 1)); light(165, 40, 60, 25, 16000, (1, .97, .9))
W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; N = W.node_tree; g = N.nodes.new('ShaderNodeTexCoord'); r = N.nodes.new('ShaderNodeValToRGB'); p = N.nodes.new('ShaderNodeSeparateXYZ'); mix = N.nodes['Background']; N.links.new(g.outputs['Window'], p.inputs[0]); N.links.new(p.outputs[1], r.inputs[0]); N.links.new(r.outputs[0], mix.inputs[0]); r.color_ramp.elements[0].color = (.50, .60, .50, 1); r.color_ramp.elements[1].color = (.78, .88, .95, 1); mix.inputs[1].default_value = .75
cam = bpy.data.cameras.new('c'); c = bpy.data.objects.new('c', cam); S.collection.objects.link(c); S.camera = c; cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 24; cam.lens = 85; h = o.get('h', 272) * K; e = math.radians(o.get('el', 4)); at = Vector((0, 0, o.get('z', 112) * K)); d = Vector((0, -math.cos(e), math.sin(e))); c.location = at + d * h * 85 / 24; c.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
S.render.engine = 'CYCLES'; S.cycles.samples = o.get('N', 16); S.cycles.use_denoising = True; S.cycles.max_bounces = 4; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = o.get('exp', .1); S.render.resolution_x, S.render.resolution_y = o.get('W', 540), o.get('H', 800); S.render.use_persistent_data = True; S.render.threads_mode = 'FIXED'; S.render.threads = o.get('threads', 4); F = o.get('frames', 48)
for i in o.get('only') or range(*o.get('part', [0, F])): c.location.x = o.get('x', 0) * K; hub.rotation_euler = (0, 0, math.radians(o.get('start', 106) + o.get('turn', 1) * 360 * i / F)); S.render.filepath = f'{out}/{i:03d}.png'; bpy.ops.render.render(write_still=True)
