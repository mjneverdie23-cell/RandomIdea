"""render.py RIGGED.glb CLIP PREFIX '{"view":, "at":, "h":, "W":, "H":, "N":}' FRAME ...: pictures of a motion, read from the finished file with Blender (Cycles)."""
import sys, json, os; a = sys.argv; HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = a[:1]; sys.path.insert(0, HERE + '/../../../tools/retopology'); import show, bpy
glb, clip, pre, o = a[1], a[2], a[3], json.loads(a[4]); show.scene(dict(o, glb=os.path.abspath(glb))); S = bpy.context.scene; fps = S.render.fps; S.cycles.denoising_prefilter = 'FAST'; S.render.use_persistent_data = True
for x in S.objects:
    if x.type == 'ARMATURE': x.scale = (show.K,) * 3; act = next(y for y in bpy.data.actions if y.name.split('_')[0] == clip or y.name == clip); x.animation_data_create(); [x.animation_data.nla_tracks.remove(t) for t in list(x.animation_data.nla_tracks)]; x.animation_data.action = act; x.animation_data.action_slot = act.slots[0] if hasattr(act, 'slots') else None
for f in map(int, a[5:]): t = f / 25 * fps; S.frame_set(int(t), subframe=t % 1); S.render.filepath = f'{pre}{f:03d}.png'; bpy.ops.render.render(write_still=True)
