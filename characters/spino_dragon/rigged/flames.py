"""flames.py sim OUTDIR [CELL]: the fire of the motion `fire`, a gas on a 3D grid: a burning jet from the bone mouth_fire that spreads, rises, swirls and burns out.
Writes the burning gas, smoke, sparks and the light they give for every frame. flames.py draw RIGGED.glb OUTDIR CAMERA [FRAME ...]: the flames as seen by the camera,
hidden by the dragon where it stands in front. mm, seconds, z up; the ground is a wall, all other sides are open."""
import sys, os, json, numpy as np, scipy.fft as fft; from numba import njit, prange; import motion
LO, HI = np.array([-375., -115, 0]), np.array([-95., 135, 175]); SUB = 4; LIFE = .66; SPEED = 1080.; PAR = dict(parallel=True, fastmath=True, cache=True)
@njit(fastmath=True, inline='always')
def tri(f, x, y, z):                                                     # value between the grid points
    nx, ny, nz = f.shape; x = min(max(x, 0.), nx - 1.001); y = min(max(y, 0.), ny - 1.001); z = min(max(z, 0.), nz - 1.001); i, j, k = int(x), int(y), int(z); a, b, c = x - i, y - j, z - k
    return (1 - a) * ((1 - b) * ((1 - c) * f[i, j, k] + c * f[i, j, k + 1]) + b * ((1 - c) * f[i, j + 1, k] + c * f[i, j + 1, k + 1])) + a * ((1 - b) * ((1 - c) * f[i + 1, j, k] + c * f[i + 1, j, k + 1]) + b * ((1 - c) * f[i + 1, j + 1, k] + c * f[i + 1, j + 1, k + 1]))
@njit(**PAR)
def trace(X, u, v, w, h, ox, oy, oz):                                    # where the gas in each cell was h ago (cells); u v w sit on the faces of the cells
    nx, ny, nz = X.shape[:3]
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz):
                x, y, z = i + ox, j + oy, k + oz; a, b, c = tri(u, x + .5, y, z), tri(v, x, y + .5, z), tri(w, x, y, z + .5); p, q, r = x - .5 * h * a, y - .5 * h * b, z - .5 * h * c; X[i, j, k, 0] = x - h * tri(u, p + .5, q, r) - ox; X[i, j, k, 1] = y - h * tri(v, p, q + .5, r) - oy; X[i, j, k, 2] = z - h * tri(w, p, q, r + .5) - oz
@njit(**PAR)
def carry(out, f, X, back):                                              # moves f along; back: a first guess moved back again, to undo most of the blur
    nx, ny, nz = f.shape
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz): out[i, j, k] = tri(f, X[i, j, k, 0], X[i, j, k, 1], X[i, j, k, 2])
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz): back[i, j, k] = f[i, j, k] - tri(out, 2 * i - X[i, j, k, 0], 2 * j - X[i, j, k, 1], 2 * k - X[i, j, k, 2])
@njit(**PAR)
def mend(out, f, X, back):
    nx, ny, nz = f.shape
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz):
                x, y, z = min(max(X[i, j, k, 0], 0.), nx - 1.001), min(max(X[i, j, k, 1], 0.), ny - 1.001), min(max(X[i, j, k, 2], 0.), nz - 1.001); a, b, c = int(x), int(y), int(z); lo, hi = 1e30, -1e30
                for p in (a, a + 1):
                    for q in (b, b + 1):
                        for r in (c, c + 1): t = f[p, q, r]; lo = min(lo, t); hi = max(hi, t)
                out[i, j, k] = min(max(out[i, j, k] + .5 * tri(back, x, y, z), lo), hi)
@njit(**PAR)
def push(u, v, w, Y, H, N, sx, sy, sz, dt, lift, stir, curl, dx):        # forces: hot gas rises, noise stirs the flame, small swirls are kept alive
    nx, ny, nz = Y.shape; m = N.shape[0]; W = np.zeros((nx, ny, nz, 4), np.float32)
    for i in prange(1, nx - 1):
        for j in range(1, ny - 1):
            for k in range(1, nz - 1):
                if H[i, j, k] < .004: continue
                a = (w[i, j + 1, k] + w[i, j + 1, k + 1] - w[i, j - 1, k] - w[i, j - 1, k + 1] - v[i, j, k + 1] - v[i, j + 1, k + 1] + v[i, j, k - 1] + v[i, j + 1, k - 1]) * .25; b = (u[i, j, k + 1] + u[i + 1, j, k + 1] - u[i, j, k - 1] - u[i + 1, j, k - 1] - w[i + 1, j, k] - w[i + 1, j, k + 1] + w[i - 1, j, k] + w[i - 1, j, k + 1]) * .25; c = (v[i + 1, j, k] + v[i + 1, j + 1, k] - v[i - 1, j, k] - v[i - 1, j + 1, k] - u[i, j + 1, k] - u[i + 1, j + 1, k] + u[i, j - 1, k] + u[i + 1, j - 1, k]) * .25; W[i, j, k, 0], W[i, j, k, 1], W[i, j, k, 2], W[i, j, k, 3] = a, b, c, np.sqrt(a * a + b * b + c * c)
    G = np.zeros((nx, ny, nz, 3), np.float32)
    for i in prange(1, nx - 1):
        for j in range(1, ny - 1):
            for k in range(1, nz - 1):
                h = H[i, j, k]
                if h < .004: continue
                a, b, c = W[i + 1, j, k, 3] - W[i - 1, j, k, 3], W[i, j + 1, k, 3] - W[i, j - 1, k, 3], W[i, j, k + 1, 3] - W[i, j, k - 1, 3]; l = curl / (np.sqrt(a * a + b * b + c * c) + 1e-3); a *= l; b *= l; c *= l; p, q, r = W[i, j, k, 0], W[i, j, k, 1], W[i, j, k, 2]; n = min(h * 2, 1.) * stir; x, y, z = int(i + sx) % m, int(j + sy) % m, int(k + sz) % m
                G[i, j, k, 0] = (b * r - c * q + n * N[x, y, z, 0]) * dt; G[i, j, k, 1] = (c * p - a * r + n * N[x, y, z, 1]) * dt; G[i, j, k, 2] = (a * q - b * p + n * N[x, y, z, 2] + lift * h) * dt
    for i in prange(1, nx):
        for j in range(1, ny):
            for k in range(1, nz): u[i, j, k] += .5 * (G[i, j, k, 0] + G[i - 1, j, k, 0]); v[i, j, k] += .5 * (G[i, j, k, 1] + G[i, j - 1, k, 1]); w[i, j, k] += .5 * (G[i, j, k, 2] + G[i, j, k - 1, 2])
def settle(u, v, w, grow, dx, cache={}):                                 # pressure: the gas neither piles up nor vanishes, it only grows where it burns
    n = grow.shape
    if n not in cache: e = lambda k, N: 4 * np.sin(np.pi * k / (2 * N)) ** 2; cache[n] = -(e(np.arange(1, n[0] + 1), n[0])[:, None, None] + e(np.arange(1, n[1] + 1), n[1])[:, None] + e(np.arange(n[2]) + .5, n[2])).astype('f4')
    w[:, :, 0] = 0; d = u[1:] - u[:-1] + v[:, 1:] - v[:, :-1] + w[:, :, 1:] - w[:, :, :-1] - grow * dx; k = dict(workers=4, overwrite_x=True); d = fft.dct(fft.dst(fft.dst(d, 2, axis=0, **k), 2, axis=1, **k), 4, axis=2, **k) / cache[n]; p = fft.idst(fft.idst(fft.idct(d, 4, axis=2, **k), 2, axis=1, **k), 2, axis=0, **k)
    u[1:-1] -= p[1:] - p[:-1]; u[0] -= 2 * p[0]; u[-1] += 2 * p[-1]; v[:, 1:-1] -= p[:, 1:] - p[:, :-1]; v[:, 0] -= 2 * p[:, 0]; v[:, -1] += 2 * p[:, -1]; w[:, :, 1:-1] -= p[:, :, 1:] - p[:, :, :-1]; w[:, :, -1] += 2 * p[:, :, -1]
def swirls(m, dx, rng):                                                  # a tile of noise without sources: random waves of 8 to 30 mm
    k = np.stack(np.meshgrid(*[np.fft.fftfreq(m, dx)] * 3, indexing='ij'), -1); l = np.linalg.norm(k, axis=-1); A = np.where((l > 1 / 30) & (l < 1 / 8), np.maximum(l, 1e-9) ** -1.8, 0)[..., None] * np.fft.fftn(rng.standard_normal((m, m, m, 3)), axes=(0, 1, 2)); N = np.real(np.fft.ifftn(np.cross(1j * k, A), axes=(0, 1, 2))); return (N / N.std()).astype('f4')
# ---- colours of the flame in linear light: burning gas 1 (white-yellow) ... 0 (dark red)
RAMP = np.array([(0, 0, 0, 0), (.06, .05, .004, 0), (.16, .40, .052, .002), (.32, 1.45, .37, .006), (.52, 3.1, 1.38, .025), (.74, 5., 3.1, .10), (1, 7., 5.6, .6)])
LUT = np.stack([np.interp(np.linspace(0, 1, 256), RAMP[:, 0], RAMP[:, c]) for c in (1, 2, 3)], 1).astype('f4')
def mouth():                                                             # place and direction of the bone mouth_fire in small steps
    import skeleton; C, R, W, webs = skeleton.build(); D = motion.Dragon(R, []); T, c = motion.CLIPS['fire'](); b = R.i['mouth_fire']; d0 = skeleton.unit(R.end[b] - R.at[b]); n = round(T * motion.FPS) * SUB; D.webs = []; helpers = {w['bone'] for w in webs}; out = []
    for i in range(n): Q, P = D.pose(i / motion.FPS / SUB, c); out.append(np.r_[P[b], Q[b] @ d0])
    return np.array(out)
def sim(out, dx):
    os.makedirs(out, exist_ok=True); rng = np.random.default_rng(7); M = mouth(); np.save(out + '/mouth.npy', M); n = np.round((HI - LO) / dx).astype(int); f4 = lambda *s: np.zeros(s, 'f4'); u, v, w = f4(n[0] + 1, n[1], n[2]), f4(n[0], n[1] + 1, n[2]), f4(n[0], n[1], n[2] + 1); Y, H, S = f4(*n), f4(*n), f4(*n); N = swirls(64, dx, rng); dt = 1 / motion.FPS / SUB; ax = [LO[k] + (np.arange(n[k]) + .5) * dx for k in range(3)]; Xs = {k: f4(*s, 3) for k, s in dict(c=n, u=u.shape, v=v.shape, w=w.shape).items()}; tmp = {k: (f4(*x.shape[:3]), f4(*x.shape[:3])) for k, x in Xs.items()}; lights = []; edge = np.ones(n, 'f4')
    for k in (0, 1, 2): x = np.arange(n[k]) + .5; q = np.minimum(x, n[k] - x) if k < 2 else n[k] - x; edge *= np.clip(q * dx / 20, 0, 1).reshape([-1 if j == k else 1 for j in range(3)]).astype('f4')      # calm zone at the open sides
    calm = 1 - .22 * (1 - edge) ** 2; sparks = np.zeros((0, 8)); a, b = motion.FIRE; wob = rng.uniform(0, 6.28, 12); first = int((a - .02) * motion.FPS); started = False
    for f in range(round(motion.CLIPS['fire']()[0] * motion.FPS)):
        for s in range(SUB):
            i = f * SUB + s; t = i * dt; on = float(np.clip((t - a) / .10, 0, 1) * np.clip((b - t) / .18, 0, 1))
            if on > 0: started = True
            if not started: continue
            for k, o in (('c', (0, 0, 0)), ('u', (-.5, 0, 0)), ('v', (0, -.5, 0)), ('w', (0, 0, -.5))): trace(Xs[k], u, v, w, dt / dx, *o)
            new = []
            for k, q in (('u', u), ('v', v), ('w', w), ('c', Y), ('c', H), ('c', S)): o = f4(*q.shape); carry(o, q, Xs[k], tmp[k][1]); mend(o, q, Xs[k], tmp[k][1]); new.append(o)
            u, v, w, Y, H, S = new
            burn = np.minimum(Y, dt / LIFE * (.55 + .9 * Y)); Y = Y - burn; S += .30 * burn * (Y < .35); S *= np.exp(-1.5 * dt); H = np.maximum(H * np.exp(-1.15 * dt), 0); grow = 3.6 * np.minimum(Y * 4, 1) * (Y > .03)
            if on > 0:                                                   # the jet, flickering in strength and direction
                p, d = M[i, :3], M[i, 3:]; g = lambda k: np.sin(wob[k] + t * (31 + 9 * k)) + .6 * np.sin(wob[k + 4] + t * (57 + 13 * k)); e1 = np.cross(d, [0, 0, 1.]); e1 /= np.linalg.norm(e1); e2 = np.cross(e1, d); d = d + e1 * .075 * g(0) + e2 * .075 * g(1); d /= np.linalg.norm(d); V = SPEED * on * (1 + .13 * g(2)); r0 = 6.4 * (.75 + .25 * on); lo = np.maximum(((p - 14 - LO) / dx).astype(int), 0); hi = np.minimum(((p + 14 - LO) / dx).astype(int) + 2, n); c = tuple(slice(x, y) for x, y in zip(lo, hi)); Px, Py, Pz = np.meshgrid(*[ax[k][c[k]] - p[k] for k in range(3)], indexing='ij'); l = Px * d[0] + Py * d[1] + Pz * d[2]; rr = np.sqrt(np.maximum(Px ** 2 + Py ** 2 + Pz ** 2 - l * l, 0)); m = (np.clip((r0 - rr) / 1.8, 0, 1) * np.clip((l + 7) / 2, 0, 1) * np.clip((9 - l) / 3, 0, 1)).astype('f4'); Y[c] = np.maximum(Y[c], m * (.94 + .05 * g(3)) * on ** .3); H[c] = np.maximum(H[c], m)
                for q, x in ((u, 0), (v, 1), (w, 2)): q[c] = q[c] * (1 - m) + m * V * d[x]
                k = rng.poisson(.55 * on); q = p + d * 8 + rng.normal(0, 2.2, (k, 3)); sparks = np.r_[sparks, np.c_[q, V * d * rng.uniform(.6, 1.15, (k, 1)) + rng.normal(0, 130, (k, 3)), rng.uniform(.4, 1.3, k), np.ones(k)]]
            z = M[min(i, len(M) - 1), 3:] * t * 210 / dx; push(u, v, w, Y, H, N, *(1e4 - z), dt, 1400., 5000., 5., dx); u[:-1] *= calm; u[1:] *= calm; v[:, :-1] *= calm; v[:, 1:] *= calm; w[:, :, :-1] *= calm; w[:, :, 1:] *= calm; Y *= calm; H *= calm; [np.clip(q, -1.5 * SPEED, 1.5 * SPEED, out=q) for q in (u, v, w)]; settle(u, v, w, grow.astype('f4'), dx)
            if len(sparks): q = np.clip((sparks[:, :3] - LO) / dx - .5, 1, n - 2.001).astype(int); g = np.stack([u[tuple(q.T)], v[tuple(q.T)], w[tuple(q.T)]], 1); sparks[:, 3:6] += (g - sparks[:, 3:6]) * min(1, 9 * dt) + np.array([0, 0, -120.]) * dt; sparks[:, :3] += sparks[:, 3:6] * dt; hit = sparks[:, 2] < .5; sparks[hit, 2] = .5; sparks[hit, 5] *= -.35; sparks[hit, 3:5] *= .7; sparks[:, 7] -= dt / sparks[:, 6]; sparks = sparks[sparks[:, 7] > 0]
        # light: the burning gas in five groups by distance from the mouth
        g = np.where(Y > .02); L = np.zeros((5, 7))
        if len(g[0]):
            y = Y[g]; e = LUT[(np.clip(y, 0, 1) * 255).astype(int)] * dx ** 3; q = np.stack([ax[k][g[k]] for k in range(3)], 1); D = np.linalg.norm(q - M[min(f * SUB, len(M) - 1), :3], axis=1); B = np.digitize(D, (28, 62, 105, 155))
            for k in range(5):
                i = B == k
                if i.any(): lum = e[i].sum(1); L[k] = np.r_[(q[i] * lum[:, None]).sum(0) / lum.sum(), e[i].sum(0), np.sqrt((((q[i] - (q[i] * lum[:, None]).sum(0) / lum.sum()) ** 2).sum(1) * lum).sum() / lum.sum())]
        t = f / motion.FPS
        if a - .45 < t < a + .05: q = M[f * SUB]; L[0] = np.r_[q[:3] - q[3:] * 9, np.array([1, .42, .03]) * 22000 * ((t - a + .45) / .5) ** 2, 5]      # the throat glows before the blast
        lights.append(L)
        if started and (len(g[0]) or S.max() > .01): any_ = np.where((Y > .01) | (S > .01)); lo = np.array([x.min() for x in any_]); hi = np.array([x.max() + 1 for x in any_]); c = tuple(slice(x, y) for x, y in zip(np.maximum(lo - 1, 0), hi + 1)); np.savez(f'{out}/gas_{f:03d}.npz', Y=(np.clip(Y[c], 0, 1) * 65535).astype('u2'), S=(np.clip(S[c], 0, 1) * 65535).astype('u2'), at=LO + (np.maximum(lo - 1, 0) + .5) * dx, dx=dx, sparks=sparks)
        if f % 10 == 0 and started: print(f, 'burning', round(float((Y > .1).sum() * dx ** 3)), 'mm3, fastest', round(float(max(abs(u).max(), abs(w).max()))), 'mm/s', flush=True)
        elif started and not len(g[0]) and S.max() < .01 and t > b: started = False; u[:], v[:], w[:], H[:] = 0, 0, 0, 0
    np.save(out + '/lights.npy', np.array(lights))
# ---- the picture
def camera(o): a, e = np.radians(o['view']); d = np.array([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)]); r = np.array([np.cos(a), np.sin(a), 0]); u = np.cross(d, r); D = o['h'] * 85 / 24; at = np.array(o['at'], float); return at + d * D, -d, r, u, D
@njit(**PAR)
def march(out, depth, C, F, R, U, D, h, Y, S, at, dx, lut, thick):
    n, m = depth.shape; q = np.array(Y.shape); hi = at + (q - 1) * dx
    for i in prange(n):
        for j in range(m):
            y, x = (.5 - (i + .5) / n) * h, ((j + .5) / m - .5) * h * m / n; r = np.empty(3); l = 0.
            for k in range(3): r[k] = F[k] * D + R[k] * x + U[k] * y; l += r[k] * r[k]
            l = np.sqrt(l); a, b = 0., depth[i, j]
            for k in range(3):
                r[k] /= l; g = r[k] if abs(r[k]) > 1e-9 else 1e-9; p, s = (at[k] - C[k]) / g, (hi[k] - C[k]) / g; a = max(a, min(p, s)); b = min(b, max(p, s))
            T = 1.; ds = .7 * dx; t = a + ds * (((i * 7 + j * 13) % 16) / 16.); c0 = c1 = c2 = 0.
            while t < b and T > .01:
                g0, g1, g2 = (C[0] + r[0] * t - at[0]) / dx, (C[1] + r[1] * t - at[1]) / dx, (C[2] + r[2] * t - at[2]) / dx; f = tri(Y, g0, g1, g2); s = tri(S, g0, g1, g2)
                if f > .01 or s > .004:
                    z = min(max((f - .03) / .30, 0.), 1.); kf = thick * z * z * (3 - 2 * z); ks = .05 * s; k = kf + ks; A = T * (1 - np.exp(-k * ds)); e = min(int(f * 255), 255); w = kf / (k + 1e-9); c0 += A * (w * lut[e, 0] + (1 - w) * .020); c1 += A * (w * lut[e, 1] + (1 - w) * .019); c2 += A * (w * lut[e, 2] + (1 - w) * .018); T -= A
                t += ds
            out[i, j, 0] = c0; out[i, j, 1] = c1; out[i, j, 2] = c2; out[i, j, 3] = T
def hidden(P, F, cam, o):                                                # distance to the dragon or the ground for every pixel
    import trimesh; C, f, r, u, D = cam; W, H = o['W'], o['H']; x = ((np.arange(W) + .5) / W - .5) * o['h'] * W / H; y = (.5 - (np.arange(H) + .5) / H) * o['h']; d = f * D + r * x[None, :, None] + u * y[:, None, None]; d = (d / np.linalg.norm(d, axis=2, keepdims=True)).reshape(-1, 3); m = trimesh.Trimesh(P, F, process=False); z = np.where(d[:, 2] < -1e-6, -C[2] / np.minimum(d[:, 2], -1e-6), 1e9); t = m.ray.intersects_first(np.repeat(C[None], len(d), 0), d); k = np.where(t >= 0)[0]; T = m.triangles[t[k]]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); z[k] = np.minimum(z[k], ((T[:, 0] - C) * n).sum(1) / (d[k] * n).sum(1)); return z.reshape(H, W)
def draw(glb, out, o, frames):
    import importlib.util as iu; sys.argv = ['check.py', glb]; x = iu.spec_from_file_location('rigcheck', os.path.dirname(os.path.abspath(__file__)) + '/check.py'); check = iu.module_from_spec(x); x.loader.exec_module(check); M = check.worlds(next(a for a in check.j['animations'] if a['name'] == 'fire')); cam = camera(o); H, W = o['H'], o['W']
    for f in frames:
        img = np.zeros((H, W, 4), 'f4'); img[..., 3] = 1; p = f'{out}/gas_{f:03d}.npz'
        if os.path.exists(p):
            g = np.load(p); z = hidden(check.moved(M[f]), check.F, cam, o); march(img, z, *cam, float(o['h']), (g['Y'] / 65535).astype('f4'), (g['S'] / 65535).astype('f4'), g['at'], float(g['dx']), LUT, .16); C, F, R, U, D = cam
            for s in g['sparks']:                                        # sparks: short glowing streaks
                a = s[:3] - C; e = a - s[3:6] * .012
                for t in np.linspace(0, 1, 22):
                    q = a + (e - a) * t; l = q @ F; X, Yy = (q @ R) / l * D / o['h'] * H + W / 2 - .5, H / 2 - (q @ U) / l * D / o['h'] * H - .5; i, j = int(round(Yy)), int(round(X))
                    if 1 <= i < H - 1 and 1 <= j < W - 1 and np.linalg.norm(q) < z[i, j] + 1:
                        for di in (-1, 0, 1):
                            for dj in (-1, 0, 1): img[i + di, j + dj, :3] += np.array([9, 3.2, .5]) * s[7] * .055 * H / 486 * np.exp(-((i + di - Yy) ** 2 + (j + dj - X) ** 2) / .35)
        np.save(f'{out}/fire_{f:03d}.npy', img)
if __name__ == '__main__':
    if sys.argv[1] == 'sim': sim(sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 1.3)
    else: o = json.loads(sys.argv[4]); draw(sys.argv[2], sys.argv[3], o, [int(x) for x in sys.argv[5:]] or range(round(motion.CLIPS['fire']()[0] * motion.FPS)))
