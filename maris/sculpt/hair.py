"""Long loose hair, parted on her left: a cap and about ninety flat locks with combed strands that start at the parting, lie on the skull and then fall in front of or behind the shoulders. Coordinates of face.py."""
from lib import *; import manifold3d as mf; from scipy.spatial import cKDTree; import face
rnd = np.random.default_rng(7); G = face.skin(); V = G.reshape(-1, 3); O = A(0, 1, 21); D = V - O; R = np.linalg.norm(D, axis=1); T = cKDTree(D / R[:, None])
def rad(d): e, i = T.query(d, k=8); w = 1 / (e + .01); return (R[i] * w).sum(-1) / w.sum(-1)          # distance of the scalp in direction d
def dirn(az, el): az, el = np.radians(az), np.radians(el); return np.stack([np.sin(az) * np.cos(el), -np.cos(az) * np.cos(el), np.sin(el)], -1)
def noise(t, f): return sum(np.sin(2 * np.pi * (f * k * t + rnd.random())) / k for k in (1, 2, 3)) / 1.8
def lock(P, w, h, strands, tw=0, taper=.3, start=.25, n=110, depth=.34):
    t = np.linspace(0, 1, n); q = spline(P, n); c = np.c_[np.zeros(n), np.ones(n), np.clip(q[:, 2], 12, 22)]; Tn = np.gradient(q, axis=0); Tn /= np.linalg.norm(Tn, axis=1)[:, None]
    N = q - c; N -= (N * Tn).sum(1)[:, None] * Tn; N /= np.linalg.norm(N, axis=1)[:, None]; B = np.cross(Tn, N); a = tw * ss(t, .55, 1)[:, None]; N, B = N * np.cos(a) + B * np.sin(a), B * np.cos(a) - N * np.sin(a)
    W = w * (start + (1 - start) * ss(t, 0, .22)) * (1 - np.clip((t - 1 + taper) / taper, 0, 1) ** 2.2 * .93) * (1 + .07 * noise(t, 1.1)); H = h * (.45 + .55 * ss(t, 0, .2)) * (1 - .6 * np.clip((t - 1 + taper) / taper, 0, 1) ** 2)
    u = np.sin(np.linspace(-1, 1, 45) * np.pi / 2 * .97) ; u /= u[-1]; ph = .35 * noise(t, .8)[:, None]; k = strands
    x = u[None] * (1 + .05 * np.sin(5 * u + 3 * t[:, None])); s1 = np.abs(np.sin(np.pi * (k * x / 2 + ph + .25 * np.sin(3 * x + 4 * t[:, None])))) ** .6; s2 = np.abs(np.sin(np.pi * (k * 1.0 * x + 1.7 * ph + rnd.random()))) ** .8
    top = np.clip(1 - np.abs(u) ** 2.6, 0, 1)[None] ** .55; dp = np.minimum(depth, H * .32)[:, None]; hh = H[:, None] * (.12 + .88 * top) - dp * (1 - s1) - .3 * dp * (1 - s2); hh = np.maximum(hh, .08)
    up = q[:, None] + B[:, None] * (W[:, None] * u[None])[..., None] + N[:, None] * hh[..., None]; ub = np.linspace(.97, -.97, 12); lo = q[:, None] + B[:, None] * (W[:, None] * ub[None])[..., None] - N[:, None] * (H[:, None] * .45 * (1 - np.abs(ub) ** 3)[None] + .05)[..., None]
    return np.concatenate([up, lo], 1)
def part(s): return A(3.6 - 2.2 * s, -17.6 + 27 * s, 0)[:2]                                   # the parting seen from above, s = 0 forehead .. 1 crown
def path(side, s, az, off, L, wave=0., jit=0.):
    """side of the head, place on the parting, direction in which it leaves the skull (0 front, 90 ear, 180 back), height above the skull, z of the tip"""
    p = part(s); d0 = A(p[0] + side * .5, p[1] - 1, 24 - 3 * (1 - s)); d0 /= np.linalg.norm(d0); a1, e1 = np.degrees(np.arctan2(side * d0[0], -d0[1])), np.degrees(np.arcsin(d0[2])); pts = []
    if a1 < -90: a1 += 360
    for i, k in enumerate([0, .1, .3, .52, .75, 1.0]):
        e = e1 + (-6 - e1) * k ** 1.05; a = a1 + (az - a1) * (k ** .8 if az < 100 else k ** .7); d = dirn(a, e); w = ss(e1, 60, 76); D1 = dirn(az, -6); d0s = d0 * [side, 1, 1]; om = np.arccos(np.clip(d0s @ D1, -1, 1)); d = (1 - w) * d + w * (np.sin((1 - k) * om) * d0s + np.sin(k * om) * D1) / np.sin(om); d = d / np.linalg.norm(d) * [side, 1, 1]; pts.append(O + d * (rad(d) + off * (.45 if i == 0 else .85 if i == 1 else 1 + .12 * k)))
    x, y, z = pts[-1]
    if az < 84:                                                                              # in front of the shoulder
        f = (84 - az) / 27; pts += [A(side * (18.7 - .9 * f), -5.8 - 4.2 * f, 8.5), A(side * (17.4 - 1.4 * f), -8.8 - 3.6 * f, -1), A(side * (16.2 - 2.0 * f + .6 * jit), -12.6 - 1.4 * f, -1 + .38 * (L + 1)), A(side * (13.2 - 2.0 * f + jit), -14.6 - .8 * f, -1 + .72 * (L + 1)), A(side * (13.4 - 3.2 * f + 1.3 * jit), -15.2 - .5 * f, L)]
    else:                                                                                    # behind it
        f = (az - 84) / 96; w = np.radians(84 + 96 * f ** .8); X = lambda r: r * np.sin(w) ** .8 if f < 1 else 0.
        pts += [A(side * X(20.6), 1 - 19.8 * np.cos(w) + 4.2 * (1 - f), 7), A(side * X(18.6), 1 - 20.5 * np.cos(w) + 13.5 * (1 - f), -3), A(side * (X(16.4) + jit), 17.6 + 3.6 * f, -13), A(side * (X(16.5) + 1.3 * jit), 17.4 + 3.4 * f, (L - 13) / 2), A(side * (X(15.6) + 1.6 * jit), 18.4 + 2.2 * f, L)]
    P = np.array(pts); b = np.zeros_like(P); b[6:, 0] = wave * np.array([.3, -.8, .9, .1, -1.0])[:len(P) - 6]; o = P[6:] - [0, 1, 0]; o[:, 2] = 0; P[6:] += o / np.linalg.norm(o, axis=1)[:, None] * (off - 1.5) * .85; return P + b
def cap():                                                                                   # smooth layer below the locks, so that no skin shows
    q = G.copy(); q = O + (q - O) * 1.0; n = q - O; n /= np.linalg.norm(n, axis=-1)[..., None]; th = np.arctan2(q[..., 0], -q[..., 1]); q = q + n * (1.25 + .16 * np.abs(np.sin(th * 26 + 2 * np.sin(q[..., 2] * .2))))[..., None]; return grid(q)
def M(m): return mf.Manifold(mf.Mesh(m.vertices.astype(np.float32), m.faces.astype(np.uint32)))
if __name__ == '__main__':
    L = []
    def add(side, s, az, off, w, h, k, z, wave=0, jit=0, **q): L.append(grid(lock(path(side, s, az, off, z, wave, jit), w, h, k, **q)))
    for side in (1, -1):
        for i, az in enumerate(np.linspace(63, 180, 13)):                                      # lower layer: wide
            s = np.interp(az, [63, 84, 130, 180], [.03, .22, .7, 1.0]); add(side, s, az, 1.5, 5.6, 1.9, 7, (-22 if az < 84 else -31) - 1.5 * rnd.random(), .5, taper=.24)
        for i, az in enumerate(np.linspace(59, 176, 16)):                                      # upper layer
            s = np.interp(az, [59, 84, 130, 176], [.0, .24, .72, 1.0]); add(side, s + .03 * rnd.random(), az + 3 * rnd.random(), 2.5 + .5 * rnd.random(), 3.9 + .8 * rnd.random(), 1.9, 6, (-25 if az < 84 else -34) + 5 * rnd.random(), (.9 + .5 * rnd.random()) * (1 if i % 2 else -1), 1.2 * (rnd.random() - .5), tw=.5 * (rnd.random() - .5), taper=.34)
        for i, az in enumerate(np.r_[np.linspace(57, 80, 7), np.linspace(90, 178, 11)]):       # thin strands on top
            s = np.interp(az, [57, 84, 130, 178], [.0, .24, .72, 1.0]); add(side, s + .05 * rnd.random(), az + 4 * rnd.random(), 3.5 + .5 * rnd.random(), 1.5 + .7 * rnd.random(), 1.35, 3, (-26.5 if az < 84 else -36) + 9 * rnd.random(), (1.0 + .8 * rnd.random()) * (1 if i % 2 else -1), 1.8 * (rnd.random() - .5), tw=1.0 * (rnd.random() - .5), taper=.45, n=120)
    bad = [m for m in L if not m.is_volume]; print(len(L), 'locks,', len(bad), 'open')
    B = [M(m) if m.volume > 0 else M((m.invert(), m)[1]) for m in L]; c = cap(); c.invert() if c.volume < 0 else 0
    # the cap ends at the hairline: a curved knife in front of it
    e = [(-60, 60), (-60, -20), (-1, -20), (-2, 0), (-4, 10), (-7.5, 18), (-10.5, 25), (-13.5, 31), (-15.6, 35), (-17, 38), (-30, 60)]; kn = mf.CrossSection([np.array(e).tolist()]).extrude(80).translate([0, 0, -40]); kn = kn.transform(np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0]], float))
    low = mf.Manifold.cube([80, 80, 40], True).translate([0, 0, -14]); c = M(c) - kn - low; h = mf.Manifold.batch_boolean(B + [c], mf.OpType.Add); tol = .012
    while h.num_tri() > 190000: h = h.simplify(tol); tol *= 1.25                                 # Sculta reads at most 200,000 triangles
    # room for the head, then split along the parting: each half goes on from its own side
    import face as F_; h = h - man(F_.solid([grid(O + (G[::2, ::3] - O) * 1.012), F_.neck()]), .02); k = mf.Manifold.cube([80, 200, 200], True).translate([40, 0, 0]).rotate([0, 0, -4.66]).translate([1.9, 3.3, 0])
    for n, q in (('hair_L', h ^ k.translate([.02, 0, 0])), ('hair_R', h - k)): x = q.to_mesh(); save(n, trimesh.Trimesh(x.vert_properties[:, :3], x.tri_verts, process=False), .004, .5)
