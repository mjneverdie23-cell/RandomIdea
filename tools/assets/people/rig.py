"""Skeleton maths shared by the animation build: world rotations <-> positions, limb solving, glTF skeleton reading. Game frame: x right, y up, -z forward."""
import numpy as np, json, struct
KEEP = ['Pelvis', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head', 'L Clavicle', 'L UpperArm', 'L Forearm', 'L Hand', 'L Finger1', 'R Clavicle', 'R UpperArm', 'R Forearm', 'R Hand', 'R Finger1', 'L Thigh', 'L Calf', 'L Foot', 'L Toe0', 'R Thigh', 'R Calf', 'R Foot', 'R Toe0']
IX = {n: i for i, n in enumerate(KEEP)}; norm = lambda v: np.asarray(v, float) / np.linalg.norm(v)
def rot(x=0, y=0, z=0):
    x, y, z = np.radians([x, y, z]); cx, sx, cy, sy, cz, sz = np.cos(x), np.sin(x), np.cos(y), np.sin(y), np.cos(z), np.sin(z)
    return np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]) @ np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
def frame(d, h): d = norm(d); h = np.asarray(h, float); h = norm(h - d * h.dot(d)); return np.stack([d, h, np.cross(d, h)], 1)
def between(a, b):
    a, b = norm(a), norm(b); v = np.cross(a, b); c = a.dot(b); K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)
def m2q(m):
    m = np.asarray(m); q = np.zeros(m.shape[:-2] + (4,)); t = m[..., 0, 0] + m[..., 1, 1] + m[..., 2, 2]
    q[..., 3] = np.sqrt(np.maximum(0, 1 + t)) / 2; q[..., 0] = np.copysign(np.sqrt(np.maximum(0, 1 + m[..., 0, 0] - m[..., 1, 1] - m[..., 2, 2])) / 2, m[..., 2, 1] - m[..., 1, 2]); q[..., 1] = np.copysign(np.sqrt(np.maximum(0, 1 - m[..., 0, 0] + m[..., 1, 1] - m[..., 2, 2])) / 2, m[..., 0, 2] - m[..., 2, 0]); q[..., 2] = np.copysign(np.sqrt(np.maximum(0, 1 - m[..., 0, 0] - m[..., 1, 1] + m[..., 2, 2])) / 2, m[..., 1, 0] - m[..., 0, 1])
    return q / np.linalg.norm(q, axis=-1, keepdims=True)
def q2m(q):
    q = q / np.linalg.norm(q, axis=-1, keepdims=True); x, y, z, w = np.moveaxis(q, -1, 0)
    return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1), np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1), np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], -2)
def nlerp(a, b, t): b = np.where((a * b).sum(-1, keepdims=True) < 0, -b, b); q = a + (b - a) * t; return q / np.linalg.norm(q, axis=-1, keepdims=True)
class Rig:
    def __init__(s, npz):
        d = np.load(npz); s.rest = d['rest']; s.par = d['parent']; s.R0 = s.rest[:, :3, :3]; s.P0 = s.rest[:, :3, 3]; s.off = np.array([s.P0[0] if p < 0 else s.R0[p].T @ (s.P0[i] - s.P0[p]) for i, p in enumerate(s.par)])
    def fk(s, R, T):
        P = np.zeros((24, 3))
        for i, p in enumerate(s.par): P[i] = T if p < 0 else P[p] + R[p] @ s.off[i]
        return P
    def local(s, R): return np.stack([R[..., i, :, :] if p < 0 else np.swapaxes(R[..., p, :, :], -1, -2) @ R[..., i, :, :] for i, p in enumerate(s.par)], -3)
    def world(s, L):
        W = [None] * 24
        for i, p in enumerate(s.par): W[i] = L[..., i, :, :] if p < 0 else W[p] @ L[..., i, :, :]
        return np.stack(W, -3)
class Pose:
    """Start from a reference pose (world rotations) and bend parts in character space."""
    def __init__(s, rig, R, T): s.r = rig; s.R = R.copy(); s.T = np.array(T, float); s.ref = R.copy()
    def turn(s, names, x=0, y=0, z=0, carry=True):
        D = rot(x, y, z); hit = {IX[n] for n in names}; ch = set(hit)
        if carry:
            for i, p in enumerate(s.r.par):
                if p in ch: ch.add(i)
        for i in ch: s.R[i] = D @ s.R[i]
        return s
    def torso(s, x=0, y=0, z=0, spread=True):
        """Lean (x<0 forward) growing along the spine; legs stay."""
        legs = [i for i in range(16, 24)]; keep = s.R[legs].copy()
        for n, k in (('Spine', .34), ('Spine1', .33), ('Spine2', .33)): s.turn([n], x * k, y * k, z * k)
        s.R[legs] = keep; return s
    def head(s, x=0, y=0, z=0): return s.turn(['Neck'], 0, 0, 0).turn(['Head'], x, y, z)
    def _two(s, a, b, c, u, f, hinge):
        P = s.r.P0; A, B, C = IX[a], IX[b], IX[c]; ur, fr = P[B] - P[A], P[C] - P[B]; hr = np.cross(ur, fr) if 'Arm' in a else np.array([1., 0, 0])
        h = np.cross(u, f) if hinge is None else np.asarray(hinge, float); Du = frame(u, h) @ frame(ur, hr).T; Df = frame(f, h) @ frame(fr, hr).T; s.R[A] = Du @ s.r.R0[A]; s.R[B] = Df @ s.r.R0[B]; return Df
    def arm(s, side, u, f, twist=0, hinge=None, curl=0, wrist=(0, 0, 0)):
        D = s._two(f'{side} UpperArm', f'{side} Forearm', f'{side} Hand', norm(u), norm(f), hinge); h, g = IX[f'{side} Hand'], IX[f'{side} Finger1']; k = norm(f); a = np.radians(twist); K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); D = (np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K) @ D
        s.R[h] = rot(*wrist) @ D @ s.r.R0[h]; F = s.R[h] @ s.r.R0[h].T @ s.r.R0[g]; hp = s.r.P0; pd = norm(hp[g] - hp[h]); ax = norm(np.cross(pd, [0, 0, -1])) ; q = np.radians(curl); X = s.R[h] @ s.r.R0[h].T @ ax; K = np.array([[0, -X[2], X[1]], [X[2], 0, -X[0]], [-X[1], X[0], 0]]); s.R[g] = (np.eye(3) + np.sin(q) * K + (1 - np.cos(q)) * K @ K) @ F; return s
    def reach(s, side, target, hint, **k):
        P = s.r.fk(s.R, s.T); A, B, C = (IX[f'{side} {n}'] for n in ('UpperArm', 'Forearm', 'Hand')); S = P[A]; t = np.asarray(target, float); l1, l2 = np.linalg.norm(s.r.P0[B] - s.r.P0[A]), np.linalg.norm(s.r.P0[C] - s.r.P0[B]); d = min(np.linalg.norm(t - S), l1 + l2 - .005); u = norm(t - S); x = (l1 * l1 - l2 * l2 + d * d) / (2 * d); y = np.sqrt(max(0, l1 * l1 - x * x)); h = np.asarray(hint, float); h = norm(h - u * h.dot(u)); E = S + u * x + h * y; return s.arm(side, E - S, S + u * d - E, **k)
    def leg(s, side, u, f, foot=0, yaw=0, toe=0, hinge=(1, 0, 0)):
        s._two(f'{side} Thigh', f'{side} Calf', f'{side} Foot', norm(u), norm(f), hinge); s.R[IX[f'{side} Foot']] = rot(foot, yaw) @ s.r.R0[IX[f'{side} Foot']]; s.R[IX[f'{side} Toe0']] = rot(foot + toe, yaw) @ s.r.R0[IX[f'{side} Toe0']]; return s
    def out(s): return s.R.copy(), s.T.copy()
MAP = {'Pelvis': 'root', 'Spine': 'lowerback', 'Spine1': 'upperback', 'Spine2': 'thorax', 'Neck': 'lowerneck', 'Head': 'head', 'L Clavicle': 'lclavicle', 'L UpperArm': 'lhumerus', 'L Forearm': 'lradius', 'L Hand': 'lhand', 'L Finger1': 'lfingers', 'R Clavicle': 'rclavicle', 'R UpperArm': 'rhumerus', 'R Forearm': 'rradius', 'R Hand': 'rhand', 'R Finger1': 'rfingers', 'L Thigh': 'lfemur', 'L Calf': 'ltibia', 'L Foot': 'lfoot', 'L Toe0': 'ltoes', 'R Thigh': 'rfemur', 'R Calf': 'rtibia', 'R Foot': 'rfoot', 'R Toe0': 'rtoes'}
ALIGN = {'L UpperArm': ('L Forearm', 'lradius'), 'L Forearm': ('L Hand', 'lwrist'), 'R UpperArm': ('R Forearm', 'rradius'), 'R Forearm': ('R Hand', 'rwrist'), 'L Thigh': ('L Calf', 'ltibia'), 'L Calf': ('L Foot', 'lfoot'), 'R Thigh': ('R Calf', 'rtibia'), 'R Calf': ('R Foot', 'rfoot')}
def read_cmu(path, rig, step=2):
    """Retarget one CMU skeleton clip (60 fps) onto the rig; returns R[n,24,3,3], T[n,3] at 30 fps."""
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]
    def acc(i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; c = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}[a['type']]; ty = {5126: np.float32, 5122: np.int16}[a['componentType']]; r = np.frombuffer(B, ty, a['count'] * c, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, c).astype(float); return r / 32767 if ty == np.int16 else r
    N = j['nodes']; name = {x['name']: i for i, x in enumerate(N)}; par = {c: i for i, x in enumerate(N) for c in x.get('children', [])}; an = j['animations'][0]; Q = {}; TR = {}; F = 0
    for c in an['channels']: d = acc(an['samplers'][c['sampler']]['output']); (Q if c['target']['path'] == 'rotation' else TR)[c['target']['node']] = d[::step]; F = max(F, len(d[::step]))
    W = {}; rest = {}
    def world(i):
        if i not in W: L = q2m(Q[i]) if i in Q else np.tile(np.eye(3), (F, 1, 1)); W[i] = L if i not in par else world(par[i]) @ L
        return W[i]
    def rp(i):
        t = np.array(N[i].get('translation', [0, 0, 0]), float); return t if i not in par else rp(par[i]) + t
    Y = np.diag([-1., 1, -1]); R = np.zeros((F, 24, 3, 3)); T = TR[name['root']] @ Y; hip = rp(name['root'])[1] - min(rp(name[k])[1] for k in ('ltoes_end', 'rtoes_end'))
    for i, k in enumerate(KEEP):
        s = name[MAP[k]]; D = Y @ world(s) @ Y; M = np.eye(3)
        if k in ALIGN: c, sc = ALIGN[k]; M = between(rig.P0[IX[c]] - rig.P0[i], Y @ (rp(name[sc]) - rp(s)))
        R[:, i] = D @ M @ rig.R0[i]
    for side in 'LR':                                  # hand and fingers follow the forearm alignment
        a = IX[f'{side} Forearm']; M = rig.R0[a].T @ between(rig.P0[IX[f'{side} Hand']] - rig.P0[a], Y @ (rp(name[f'{side.lower()}wrist']) - rp(name[f'{side.lower()}radius']))).T
        for k in (f'{side} Hand', f'{side} Finger1'): R[:, IX[k]] = R[:, a] @ rig.R0[a].T @ rig.R0[IX[k]]
    T = T * (rig.P0[0][1] / hip); return R, T
