"""Builds public/models/people/anims.bin from Rocketbox clips (anims_fbx.py), CMU mocap and hand-made poses.  python build_anims.py [film.png clip,clip]"""
import sys, json, struct, zlib, numpy as np
from rig import *
S = '/home/user/assets-src/people/'; rig = Rig(S + 'npz/Male_Adult_17.npz'); clips = {}
def loopify(R, T, k=10):
    """R,T hold k extra frames before the start; blend the tail into them so the last frame runs into the first."""
    q = m2q(rig.local(R)); n = len(q) - k
    out, t = q[k:].copy(), T[k:].copy()
    for i in range(k): w = (i + 1) / (k + 1); w = w * w * (3 - 2 * w); out[n - k + i] = nlerp(out[n - k + i], q[i], w); t[n - k + i] = t[n - k + i] * (1 - w) + T[i] * w
    return out, t
def add(name, q, T, loop, fps=30, speed=0): clips[name] = dict(q=q, T=np.asarray(T, float), loop=loop, fps=fps, speed=round(float(speed), 3))
def rb(name, src, a=None, n=None, k=10, gait=False):
    d = np.load(f'{S}anim/{src}.npz'); R, T = d['R'], d['T'].copy()
    if gait: m = len(R) - 1; v = T[-1] - T[0]; T -= np.outer(np.arange(m + 1) / m, v * [1, 0, 1]); T[:, 2] -= T[:, 2].mean(); add(name, m2q(rig.local(R[:-1])), T[:-1], True, speed=np.hypot(v[0], v[2]) * 30 / m); return
    T[:, 0] -= T[a:a + n, 0].mean(); T[:, 2] -= T[a:a + n, 2].mean(); q, t = loopify(R[a - k:a + n], T[a - k:a + n], k); add(name, q, t, True)
def cmu(name, src, a, b, yaw, loop=False, k=0, ground=False, stride=1, y=None):
    R, T = read_cmu(f'{S}cmu/{src}.glb', rig); D = rot(0, yaw, 0); s = max(0, a - k); R, T = D @ R[s:b + 1], (T[s:b + 1] - T[a] * [1, 0, 1]) @ D.T
    if ground:
        for i in range(len(R)): P = rig.fk(R[i], T[i]); T[i, 1] -= min(P[IX['L Toe0'], 1], P[IX['R Toe0'], 1], P[IX['L Foot'], 1] - .06, P[IX['R Foot'], 1] - .06) - .02
    R, T = R[::stride], T[::stride]
    if y is not None: T[:, 1] = y
    T -= np.outer(np.linspace(0, 1, len(T)), (T[-1] - T[0]) * [1, 0, 1]) if loop else 0
    if loop: q, T = loopify(R, T, k)
    else: q = m2q(rig.local(R))
    add(name, q, T, loop)
d = np.load(S + 'anim/m_idle_neutral_01.npz'); IR, IT = d['R'][40], d['T'][40] * [0, 1, 0]
P = lambda h=None: Pose(rig, IR, IT if h is None else [0, h, 0]); stand = P().out()
def keys(name, ks, fps=30, loop=False):
    """ks = [(seconds, (R, T))]; eased interpolation of local rotations."""
    q = [m2q(rig.local(r)) for _, (r, _t) in ks]; n = max(1, round(ks[-1][0] * fps)) + (0 if loop else 1); Q, Ts = [], []
    for i in range(n):
        t = i / fps; k = max(j for j in range(len(ks)) if ks[j][0] <= t + 1e-6); k = min(k, max(0, len(ks) - 2)); w = 0 if len(ks) == 1 else min(1, (t - ks[k][0]) / (ks[k + 1][0] - ks[k][0])); w = w * w * (3 - 2 * w); m = min(k + 1, len(ks) - 1); Q.append(nlerp(q[k], q[m], w)); Ts.append(ks[k][1][1] * (1 - w) + ks[m][1][1] * w)
    add(name, np.array(Q), np.array(Ts), loop, fps)
for n, s in (('walk', 'm_walk_neutral'), ('walkF', 'f_walk_neutral'), ('run', 'm_run_neutral'), ('runF', 'f_run_neutral'), ('sprint', 'm_run_fast_01'), ('drunk', 'm_walk_drunk')): rb(n, s, gait=True)
for n, s, a, c in (('idle', 'm_idle_neutral_01', 20, 90), ('idleF', 'f_idle_neutral_01', 20, 90), ('idle2', 'm_idle_look_around_01', 12, 126), ('wait', 'm_idle_waiting_01', 100, 100), ('sit', 'm_sit_chair_idle_neutral_01', 60, 80), ('sitF', 'f_sit_chair_idle_neutral_01', 60, 80), ('talk', 'm_gestic_talk_neutral_01', 90, 120), ('talkF', 'f_gestic_talk_neutral_02', 90, 120), ('listen', 'm_gestic_listen_neutral_01', 60, 80), ('phone', 'm_cell_phone_talk_01', 100, 90), ('text', 'm_cell_phone_textmessage', 100, 70), ('photo', 'm_take_picture', 90, 80), ('angry', 'm_gestic_talk_angry_01', 100, 110)): rb(n, s, a, c)
cmu('jump', '16_01-jump', 26, 45, 0, ground=True); cmu('swim', '126_04-breast-stroke', 74, 124, 0, loop=True, k=6, y=1.12); clips['swim']['T'][:, 2] += .3; clips['swim']['T'][:, 0] = 0
cmu('punch', '143_23-punching', 73, 93, 90, ground=True); cmu('punch2', '143_23-punching', 5, 25, 90, ground=True)
cmu('getup', '140_08-get-up-from-ground-laying-on-back', 42, 172, -90, stride=2); LR, LT = read_cmu(S + 'cmu/140_08-get-up-from-ground-laying-on-back.glb', rig); LD = rot(0, -90, 0); lie = (LD @ LR[42], np.array([0, LT[42][1], 0]))
# umbrella: walking and standing with the left arm from the Rocketbox umbrella clip
u = np.load(S + 'anim/m_umbrella_idle_01.npz'); ul = m2q(rig.local(u['R'][120])); arm = [IX[k] for k in ('L Clavicle', 'L UpperArm', 'L Forearm', 'L Hand', 'L Finger1')]
for n, base in (('umbrella', 'walk'), ('umbrellaStand', 'wait')): c = clips[base]; q = c['q'].copy(); q[:, arm] = ul[arm]; add(n, q, c['T'], True, speed=c['speed'])
# hand-made
def aim(dy=0, kick=0): p = P(IT[1] - .02); p.torso(-3 + kick, 0, 0); p.leg('L', (-.12, -1, -.22), (0, -1, .1)).leg('R', (.16, -1, .1), (0, -1, .22)); return p.reach('R', (.05, 1.44 + dy, -.60 + kick * .012), (.35, -1, .1), curl=50).reach('L', (-.02, 1.40 + dy, -.56 + kick * .012), (-.5, -1, .1), curl=50).out()
keys('aim', [(0, aim())]); keys('shoot', [(0, aim()), (.05, aim(.05, 5)), (.26, aim())])
keys('gun', [(0, P().arm('R', (.12, -1, .02), (.02, -1, -.12), curl=50).out())])
def seat(rec, th, ca, hx, hy, hz, foot=20): p = P(.12); p.turn(['Pelvis'], rec * .4, 0, 0).torso(rec * .6); p.head(-rec * .8); p.leg('L', (-th[0], th[1], th[2]), ca, foot).leg('R', th, ca, foot); return p.reach('R', (hx, hy, hz), (.6, -1, .3), curl=60).reach('L', (-hx, hy, hz), (-.6, -1, .3), curl=60)
keys('drive', [(0, seat(12, (.12, .16, -1), (0, -.62, -.78), .17, .42, -.42, 35).out()), (2, seat(12.6, (.12, .16, -1), (0, -.62, -.78), .17, .425, -.42, 35).out()), (4, seat(12, (.12, .16, -1), (0, -.62, -.78), .17, .42, -.42, 35).out())], loop=True, fps=10)
keys('ride', [(0, seat(-16, (.24, -.42, -.9), (-.02, -1, .32), .31, .33, -.56, 0).out())])
sc = lambda k: P(IT[1] - .035).torso(-4 + k).leg('L', (-.02, -1, -.28), (.02, -1, .2), 0, 8).leg('R', (-.02, -1, .16), (0, -1, .3), -4, -18, 6).reach('R', (.24, .98, -.42), (.7, -1, .2), curl=60).reach('L', (-.24, .98, -.42), (-.7, -1, .2), curl=60).out()
keys('scooter', [(0, sc(0)), (1.5, sc(1.2)), (3, sc(0))], loop=True, fps=10)
hu = lambda k: P().torso(2).arm('R', (.85, .25 + k, -.2), (.12, 1, -.12), hinge=(0, .2, -1)).arm('L', (-.85, .25 + k, -.2), (-.12, 1, -.12), hinge=(0, -.2, 1)).out()
keys('hands', [(0, hu(0)), (1, hu(.06)), (2, hu(0))], loop=True, fps=10)
co = lambda k: P(.42).turn(['Pelvis'], -20).torso(-34 - k).head(-18).leg('L', (-.2, -.12, -1), (.05, -1, .45), -8).leg('R', (.2, -.5, -.85), (0, -.62, .9), -45, 0, 45).reach('R', (.13, .93 - k * .004, -.52), (1, .2, -.4), curl=20).reach('L', (-.13, .93 - k * .004, -.52), (-1, .2, -.4), curl=20).out()
keys('cower', [(0, co(0)), (.35, co(4)), (.7, co(0))], loop=True, fps=15)
fa = lambda k: P().torso(-8).leg('L', (-.1, -1, -.55 + k), (0, -1, .75)).leg('R', (.12, -1, .1 - k), (0, -1, .85)).arm('R', (.9, -.05 + k, -.2), (.6, .5, -.4), hinge=(0, .3, -1)).arm('L', (-.9, -.05 - k, -.2), (-.6, .5, -.4), hinge=(0, -.3, 1)).out()
keys('fall', [(0, fa(0)), (.25, fa(.18)), (.5, fa(0)), (.75, fa(-.18)), (1, fa(0))], loop=True, fps=20)
def tr(a): p = P(1.0).torso(-6); c, s = np.cos(a), np.sin(a); p.leg('L', (-.3 + .1 * c, -1, -.55 + .3 * s), (.1, -1, .4 + .4 * c), 20).leg('R', (.3 + .1 * s, -1, -.55 - .3 * s), (-.1, -1, .4 - .4 * c), 20); return p.arm('R', (.75, -.45, -.4 + .15 * c), (.5 * s, -.1 + .15 * c, -1)).arm('L', (-.75, -.45, -.4 + .15 * c), (-.5 * s, -.1 + .15 * c, -1)).out()
keys('tread', [(i * .2, tr(i / 8 * 2 * np.pi)) for i in range(9)], loop=True, fps=20)
keys('hit', [(0, stand), (.1, P(IT[1] - .03).torso(16, 12).head(14).arm('R', (.4, -.8, -.35), (-.1, .1, -1)).arm('L', (-.4, -.8, -.35), (.1, .3, -1)).leg('L', (-.1, -1, -.2), (0, -1, .25)).leg('R', (.15, -1, .18), (0, -1, .3)).out()), (.5, stand)])
kn = Pose(rig, IR, [0, .62, .12]).turn(['Pelvis'], 38).torso(16).head(-24).leg('L', (-.15, -.35, -1), (0, -.75, -.4), 30).leg('R', (.18, -.55, -.9), (0, -.9, -.1), 20).arm('R', (.8, .1, -.7), (.2, .4, -1)).arm('L', (-.8, 0, -.7), (-.2, .4, -1)).out()
keys('knock', [(0, stand), (.24, kn), (.58, (lie[0], lie[1] + [0, .04, .25])), (.7, (lie[0], lie[1] + [0, 0, .25]))]); keys('lie', [(0, (lie[0], lie[1] + [0, 0, .25]))]); clips['getup']['T'][:, 2] += .25 * np.linspace(1, 0, len(clips['getup']['T']))
if len(sys.argv) > 1:
    from look_cmu import strip; want = sys.argv[2].split(',') if len(sys.argv) > 2 else list(clips); strip([(n, rig.world(q2m(clips[n]['q'])), clips[n]['T'], 0, len(clips[n]['q']) - 1) for n in want], sys.argv[1], n=10)
head = {'bones': KEEP, 'pelvis': float(rig.P0[0][1]), 'clips': []}; data = b''; off = 0
for n, c in clips.items():
    f = len(c['q']); head['clips'].append({'n': n, 'o': off, 'f': f, 'fps': c['fps'], 'loop': c['loop'], 'v': c['speed']}); off += f
    data += np.concatenate([np.round(c['q'].reshape(f, 96) * 32767), np.round(c['T'] * 4000), np.zeros((f, 1))], 1).astype('<i2').tobytes()
h = json.dumps(head, separators=(',', ':')).encode(); h += b' ' * (-len(h) % 4); raw = struct.pack('<I', len(h)) + h + data; co_ = zlib.compressobj(9, zlib.DEFLATED, -15); z = co_.compress(raw) + co_.flush()
import os; os.makedirs('/home/user/RandomIdea/public/models/people', exist_ok=True); open('/home/user/RandomIdea/public/models/people/anims.bin', 'wb').write(z); print('frames', off, 'raw', len(raw), 'deflated', len(z), {c['n']: (c['f'], c['v']) for c in head['clips']})
