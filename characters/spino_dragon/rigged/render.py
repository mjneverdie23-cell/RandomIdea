"""render.py RIGGED.glb CLIP PREFIX '{"view":, "at":, "h":, "W":, "H":, "N":, "dim":, "fire":}' FRAME ...: pictures of a motion, read from the finished file with Blender (Cycles).
dim = strength of the studio lights; fire = folder of flames.py: its lights shine on the scene and its flames are laid over the picture."""
import sys, json, os, numpy as np; a = sys.argv; HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = a[:1]; sys.path.insert(0, HERE + '/../../../tools/retopology'); import show, bpy
glb, clip, pre, o = a[1], a[2], a[3], json.loads(a[4]); show.scene(dict(o, glb=os.path.abspath(glb))); S = bpy.context.scene; fps = S.render.fps; S.cycles.denoising_prefilter = 'FAST'; S.render.use_persistent_data = True; dim = o.get('dim', 1); lamps = []
for x in S.objects:
    if x.type == 'ARMATURE': x.scale = (show.K,) * 3; act = next(y for y in bpy.data.actions if y.name.split('_')[0] == clip or y.name == clip); x.animation_data_create(); [x.animation_data.nla_tracks.remove(t) for t in list(x.animation_data.nla_tracks)]; x.animation_data.action = act; x.animation_data.action_slot = act.slots[0] if hasattr(act, 'slots') else None
    if x.type == 'LIGHT': x.data.energy *= dim
S.world.node_tree.nodes['Background'].inputs[1].default_value *= dim
if 'fire' in o:
    L = np.load(o['fire'] + '/lights.npy'); mm = show.K / 1000
    for k in range(L.shape[1]): l = bpy.data.lights.new(f'fire_{k}', 'POINT'); l.use_soft_falloff = False; lamps.append(bpy.data.objects.new(f'fire_{k}', l)); S.collection.objects.link(lamps[-1])
def blur(x, s):                                                           # soft glow round bright flames
    n = int(3 * s) + 1; k = np.exp(-.5 * (np.arange(-n, n + 1) / s) ** 2); k /= k.sum(); h, w = x.shape[:2]; f = lambda m: np.fft.rfft(k, m)[:, None]
    for ax in (0, 1): x = np.moveaxis(x, ax, 0); m = x.shape[0] + 2 * n; x = np.moveaxis(np.fft.irfft(np.fft.rfft(x, m, axis=0) * f(m)[..., None], m, axis=0)[n:n + x.shape[0]], 0, ax)
    return x
def lay(path, f):                                                         # flames over the picture, in linear light, then the same film look as every other picture
    i = bpy.data.images.load(path + '.exr'); w, h = i.size; p = np.empty(w * h * 4, 'f4'); i.pixels.foreach_get(p); p = p.reshape(h, w, 4); F = np.load(f'{o["fire"]}/fire_{f:03d}.npy')[::-1]; c = F[..., :3]; s = h / 486; p[..., :3] = p[..., :3] * F[..., 3:] + c * o.get('gain', 1); p[..., :3] += o.get('gain', 1) * (.10 * blur(c, 5 * s) + .05 * blur(c, 18 * s) + .035 * blur(c, 60 * s)) if c.any() else 0
    q = bpy.data.images.new('q', w, h, float_buffer=True); q.colorspace_settings.name = 'Linear Rec.709'; q.pixels.foreach_set(p.ravel()); S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGB'; S.render.image_settings.color_depth = '8'; q.save_render(path + '.png', scene=S); bpy.data.images.remove(i); bpy.data.images.remove(q); os.remove(path + '.exr')
for f in map(int, a[5:]):
    t = f / 25 * fps; S.frame_set(int(t), subframe=t % 1); path = f'{pre}{f:03d}'
    for k, x in enumerate(lamps): v = L[f, k]; e = v[3:6].astype(float); x.hide_render = bool(e.max() < 1); x.location = v[:3] * mm; x.data.energy = float(o.get("glow", .012) * e.max()); x.data.color = e / max(e.max(), 1e-9); x.data.shadow_soft_size = float(max(4., .8 * v[6]) * mm)
    if lamps: S.render.image_settings.file_format = 'OPEN_EXR'; S.render.image_settings.color_mode = 'RGB'; S.render.image_settings.color_depth = '16'
    S.render.filepath = path + ('.exr' if lamps else '.png'); bpy.ops.render.render(write_still=True)
    if lamps: lay(path, f)
