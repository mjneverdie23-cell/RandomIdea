"""Rigid-body simulation of the Santa Ride. Units: cm, g, s. Gear teeth come from the Sculta parts, one convex block per tooth.
Run ./build.sh first, then: MU=0.35 T=2 REV=1.5 python3 simulation/santa_ride_sim.py  (friction, seconds, crank turns per second)
The base is held still. Parts are rigid and exactly the drawn size. Only contact moves things: finger spring -> knob -> crank teeth -> ring teeth -> pins -> sleigh and reindeer."""
import os, sys, time, json, numpy as np, mujoco, trimesh
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, '.')
import make_plates as M
VAR = 'new'
MU = float(os.environ.get('MU', .35)); T_END = float(os.environ.get('T', 2.0)); REV = float(os.environ.get('REV', 1.5)); DT = float(os.environ.get('DT', 1e-4)); OUT = os.environ.get('OUT', '')
D = M.DC / 10; V = lambda *a: ' '.join('%.7g' % x for x in np.ravel(a))
assets, spec = [], {}
def hull(name, pts2, z0, z1):
    p = np.vstack([np.c_[pts2, np.full(len(pts2), z)] for z in (z0, z1)]) / 10
    assets.append(f'<mesh name="{name}" vertex="{V(p)}" inertia="convex"/>')
OFF = 47 * 360 / 84; OLD = VAR == 'old'; ARM = 1.3 if OLD else 1.55; Z0C, Z1C = (3.4, 10.4) if OLD else (3.7, 10.1)
def teeth(part, n, root, pre, z0=3.4, z1=10.4):
    m = part[0][1]; v = m.vertices; r = np.hypot(v[:, 0], v[:, 1]); a = np.arctan2(v[:, 1], v[:, 0]); pit = 2 * np.pi / n
    k = (abs(v[:, 2] - z0) < 1e-3) & (r > root - .05); v, a = v[k], a[k]; i = np.round(a / pit).astype(int) % n; off = abs((a / pit + .5) % 1 - .5)
    for t in range(n):
        p = v[(i == t) & (off < .45)][:, :2]; assert len(p) >= 6, (pre, t, len(p)); hull(f'{pre}{t}', p, z0, z1)
teeth(M.P['04'], 84, 81.5, 'rt'); teeth(M.P['05'], 28, 25.5, 'ct', Z0C, Z1C)
def sector(name, r0, r1, z0, z1, n): a = np.pi / n; hull(name, np.array([[r0, -r0 * np.tan(a)], [r1, -r1 * np.tan(a)], [r1, r1 * np.tan(a)], [r0, r0 * np.tan(a)]]), z0, z1)
sector('ringblock', 58, 70, 3.4, 10.4, 42); sector('crankbore', 4.1, 6.5, Z0C, 9.0, 16); sector('boretop', 3.2, 5, 10.3, 20.2, 16); sector('deckhole', 7.3 if OLD else 7.7, 10, 11.2, 14.4, 16); sector('hole', 2.35, 4.2, 0, 5.4, 12)
def around(mesh, n, cx, cy, z, bits, extra=''):
    return ''.join(f'<geom type="mesh" mesh="{mesh}" pos="{V(cx, cy, z)}" euler="0 0 {360 * i / n}" {bits} {extra}/>' for i in range(n))
bit = lambda b: f'contype="{1 << b}" conaffinity="{1 << b}"'
def inertial(parts, dens, T=np.eye(4)):
    m = trimesh.util.concatenate([p[1] for p in parts]); m = m.copy(); m.apply_transform(T); m.apply_scale(.1)
    vol = sum(p[1].volume for p in parts) / 1000; c = m.center_mass; I = m.moment_inertia; k = vol / m.volume * dens; I = I * k
    return f'<inertial pos="{V(c)}" mass="{vol * dens:.6g}" fullinertia="{V(I[0, 0], I[1, 1], I[2, 2], I[0, 1], I[0, 2], I[1, 2])}"/>', vol * dens
E = np.eye(4)
ring_i, ring_m = inertial(M.P['04'], .56); crank_i, crank_m = inertial(M.P['05'] + M.P['06'], .7)
rw = [(0, 8), (34.5, 6), (58.5, 6), (82, 6)]; names = ['sleigh', 'pair1', 'pair2', 'rudolph']; keys = [('07', '08', '09'), ('12',), ('12',), ('13',)]
pins = ''
for (a, d) in rw:
    for s in (-1, 1):
        t = np.radians(a + s * d); x, y = 7.5 * np.cos(t), 7.5 * np.sin(t)
        pins += f'<geom type="cylinder" size=".3 .25" pos="{V(x, y, 1.25)}" {bit(5)}/><geom type="cylinder" size=".22 .2475" pos="{V(x, y, 1.7475)}" {bit(5)}/>'
feet = ''.join(f'<geom type="sphere" size=".05" pos="{V(r * np.cos(t), r * np.sin(t), .39)}" {bit(3)}/>' for r in (6.4, 7.7) for t in np.arange(12) * np.pi / 6)
cfeet = ''.join(f'<geom type="sphere" size=".03" pos="{V(.56 * np.cos(t), .56 * np.sin(t), Z0C / 10 + .03)}" {bit(3 if OLD else 9)}/>' for t in np.arange(8) * np.pi / 4)
rr, zb, zt = (3.0, Z0C / 10, Z1C / 10)
rim = ''.join(f'<geom type="sphere" size=".03" pos="{V(rr * np.cos(t), rr * np.sin(t), zb + .03)}" {bit(8)}/><geom type="sphere" size=".03" pos="{V(rr * np.cos(t), rr * np.sin(t), zt - .03)}" {bit(7)}/>' for t in np.arange(32) * np.pi / 16)
rtop = ''.join(f'<geom type="sphere" size=".03" pos="{V(8.1 * np.cos(t), 8.1 * np.sin(t), 1.01)}" {bit(7)}/>' for t in np.arange(16) * np.pi / 8)
fig, masses = '', {}
for nm, ks, (a, d) in zip(names, keys, rw):
    parts = sum([M.P[k] for k in ks], []); i, masses[nm] = inertial(parts, 1.1); g = ''
    if nm == 'sleigh': pass
    for s in (-1, 1):
        t = np.radians(s * d); x, y = 7.5 * np.sin(t), 7.5 - 7.5 * np.cos(t); g += around('hole', 12, x, y, 0, bit(5))
        g += ''.join(f'<geom type="sphere" size=".02" pos="{V(x + .265 * np.cos(u), y + .265 * np.sin(u), .02)}" {bit(5)}/>' for u in np.arange(8) * np.pi / 4)
    T = M.ride(a + OFF); q = np.zeros(4); mujoco.mju_mat2Quat(q, T[:3, :3].ravel()); fig += f'<body name="{nm}" pos="{V(T[:3, 3] / 10)}" quat="{V(q)}"><freejoint/>{i}{g}</body>'
xml = f'''<mujoco><compiler angle="degree" inertiafromgeom="false" balanceinertia="true"/><option timestep="{DT}" gravity="0 0 -981" integrator="implicitfast" cone="elliptic" impratio="5" iterations="60" ccd_iterations="60"/>
<size memory="200M"/><default><geom friction="{MU} 0.0005 0.0001" condim="3" solref="{max(4 * DT, 4e-4)} 1" solimp="0.95 0.99 0.0005"/></default><asset>{''.join(assets)}</asset><worldbody>
<geom name="ribs" type="plane" size="30 30 1" pos="0 0 .34" {bit(3)}/><geom name="floor" type="plane" size="30 30 1" pos="0 0 .24" {bit(8)}/><geom name="deck" type="plane" size="30 30 1" pos="0 0 1.12" euler="180 0 0" {bit(7)}/><geom name="hub" type="cylinder" size="5.76 .4" pos="0 0 .75" {bit(2)}/><geom type="cylinder" size="{.38 if OLD else .385} {.28 if OLD else .325}" pos="{V(D, 0, .55 if OLD else .575)}" {bit(4)}/>{'' if OLD else f'<geom type="cylinder" size=".3 .445" pos="{V(D, 0, 1.435)}" {bit(4)}/><geom type="plane" size="30 30 1" pos="0 0 .37" {bit(9)}/>'}
{around('deckhole', 16, D, 0, 0, bit(6))}
<body name="ring" euler="0 0 {OFF}"><freejoint/>{ring_i}{''.join(f'<geom type="mesh" mesh="rt{t}" {bit(1)}/>' for t in range(84))}{around('ringblock', 42, 0, 0, 0, bit(2))}{pins}{feet}{rtop}</body>
<body name="crank" pos="{V(D, 0, 0)}" euler="0 0 {180 / 28}"><freejoint/>{crank_i}{''.join(f'<geom type="mesh" mesh="ct{t}" {bit(1)}/>' for t in range(28))}{around('crankbore', 16, 0, 0, 0, bit(4))}{'' if OLD else around('boretop', 16, 0, 0, 0, bit(4))}<geom type="cylinder" size=".7 .3" pos="0 0 1.2" {bit(6)}/>{cfeet}{rim}<site name="knob" pos="{ARM} 0 {3.6 if OLD else 2.9}"/></body>
{fig}</worldbody></mujoco>'''
# mesh geoms are recentred by the compiler but keep their place through geom pos, so nothing else to do
m = mujoco.MjModel.from_xml_string(xml); d = mujoco.MjData(m)
B = {n: m.body(n).id for n in ['ring', 'crank'] + names}; site = m.site('knob').id; vel = np.zeros(6)
yaw = lambda b: np.arctan2(d.xmat[b][3], d.xmat[b][0])
mujoco.mj_forward(m, d); th0 = yaw(B['crank']); log = []; frames = []; t0 = time.time(); FPS = 240; nxt = 0; PRE = .15; ph = th0; w = 0
K, C = 1e6, 1500.   # finger: 1000 N/m, a fingertip pressing sideways
n = int((T_END + PRE) / DT)
for s in range(n):
    t = d.time - PRE; w = 0 if t < 0 else -2 * np.pi * REV * min(1, t / .35) * (1 if t < .35 else 1); ph += w * DT
    d.xfrc_applied[:] = 0; tgt = np.array([D + ARM * np.cos(ph), ARM * np.sin(ph)]); tv = ARM * w * np.array([-np.sin(ph), np.cos(ph)])
    p = d.site_xpos[site]; mujoco.mj_objectVelocity(m, d, mujoco.mjtObj.mjOBJ_SITE, site, vel, 0); f = np.zeros(3)
    if t >= 0: f[:2] = K * (tgt - p[:2]) + C * (tv - vel[3:5]); d.xfrc_applied[B['crank'], :3] = f; d.xfrc_applied[B['crank'], 3:] = np.cross(p - d.xipos[B['crank']], f)
    if t >= nxt / FPS - 1e-9: frames.append([[*d.xpos[b], *d.xquat[b]] for b in B.values()]); nxt += 1
    if s % 10 == 0:
        depth = min([c.dist for c in d.contact[:d.ncon]] or [0]); log.append([t, yaw(B['crank']), yaw(B['ring']), np.hypot(*f[:2]) / 1e5, *d.xpos[B['ring']], np.degrees(np.arccos(min(1, d.xmat[B['ring']][8]))), np.degrees(np.arccos(min(1, d.xmat[B['crank']][8]))), depth, d.ncon] + [np.degrees(np.arccos(min(1, d.xmat[B[k]][8]))) for k in names] + [d.xpos[B[k]][2] - 1.5 for k in names])
    mujoco.mj_step(m, d)
    if not np.isfinite(d.qpos).all() or d.warning[mujoco.mjtWarning.mjWARN_BADQACC].number: print('UNSTABLE at', t); break
L = np.array(log); k = L[:, 0] > .5; un = np.unwrap(L[:, 1:3], axis=0); r = np.degrees(un - un[0])
print(f'{VAR} mu {MU} dt {DT} rev/s {REV}: {time.time() - t0:.0f}s wall, contacts up to {L[:, 10].max():.0f}; masses g: ring {ring_m:.0f}, crank {crank_m:.0f}, ' + ', '.join(f'{a} {b:.0f}' for a, b in masses.items()))
print(f'crank turned {r[-1, 0]:.1f} deg, ride turned {r[-1, 1]:.1f} deg, ratio {-r[-1, 0] / r[-1, 1]:.3f} (design 3.000)')
print(f'finger force N: steady mean {L[k, 3].mean():.2f}, 99% {np.percentile(L[k, 3], 99):.2f}, max incl. start {L[:, 3].max():.2f}')
print(f'ring: sideways {np.hypot(L[:, 4], L[:, 5]).max() * 10:.2f} mm, lift {L[:, 6].max() * 10:.3f} mm, tilt {L[:, 7].max():.2f} deg | crank tilt {L[:, 8].max():.2f} deg | deepest contact overlap {-L[:, 9].min() * 10:.4f} mm')
for i, nm in enumerate(names): print(f'  {nm}: rocks up to {L[:, 11 + i].max():.2f} deg, lifts {L[:, 15 + i].max() * 10:.3f} mm')
om = np.gradient(un[:, 1], L[:, 0]); om = np.convolve(om, np.ones(10) / 10, 'same'); print(f'ride speed when steady: {np.degrees(om[k][:-20]).mean():.0f} deg/s, ripple +-{np.degrees(om[k][:-20]).std():.1f}')
if OUT: np.save(OUT, np.array(frames)); np.save(OUT + '_log', L)
