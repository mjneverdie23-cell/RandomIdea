"""Blender: Rocketbox animation FBX -> npz of world rotations (game frame) and pelvis positions per frame.  blender -b --python anims_fbx.py -- m_walk_neutral ..."""
import bpy, sys, glob, numpy as np, re, os
sys.path.insert(0, os.path.dirname(__file__)); from mathutils import Matrix
KEEP = ['Pelvis', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head', 'L Clavicle', 'L UpperArm', 'L Forearm', 'L Hand', 'L Finger1', 'R Clavicle', 'R UpperArm', 'R Forearm', 'R Hand', 'R Finger1', 'L Thigh', 'L Calf', 'L Foot', 'L Toe0', 'R Thigh', 'R Calf', 'R Foot', 'R Toe0']
G = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1))); A = '/home/user/microsoft/microsoft-rocketbox/Assets/Animations/'; OUT = '/home/user/assets-src/people/anim/'
for name in sys.argv[sys.argv.index('--') + 1:]:
    f = glob.glob(f'{A}*/{name}.max.fbx')
    if not f: print('MISSING', name); continue
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f[0]); arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); a, b = (int(v) for v in arm.animation_data.action.frame_range)
    pb = {re.sub(r'^Bip\d+ ', '', p.name): p for p in arm.pose.bones}; R = np.zeros((b - a + 1, 24, 3, 3)); T = np.zeros((b - a + 1, 3)); L = np.zeros((b - a + 1, 2, 3))
    for i, fr in enumerate(range(a, b + 1)):
        bpy.context.scene.frame_set(fr); W = G @ arm.matrix_world
        for k, n in enumerate(KEEP): R[i, k] = np.array((W @ pb[n].matrix).to_quaternion().to_matrix())
        T[i] = (W @ pb['Pelvis'].matrix).translation; L[i, 0] = (W @ pb['L Foot'].matrix).translation; L[i, 1] = (W @ pb['R Foot'].matrix).translation
    ex = bpy.data.objects.get('MotionExtractionHelper'); mv = [0, 0, 0]
    if ex and ex.animation_data: bpy.context.scene.frame_set(a); p0 = ex.matrix_world.translation.copy(); bpy.context.scene.frame_set(b); mv = (ex.matrix_world.translation - p0)[:]
    np.savez(OUT + name + '.npz', R=R, T=T, feet=L); rng = L[:, 0, 2].max() - L[:, 0, 2].min(); print('ANIM', name, 'frames', b - a + 1, 'pelvis', T.min(0).round(2), T.max(0).round(2), 'foot swing', round(rng, 2), 'extracted', [round(v, 2) for v in mv])
