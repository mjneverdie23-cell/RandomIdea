"""Paints the foliage atlas: 2048 x 1024 colour on top, the same area of coverage (alpha) below, saved as one 2048 x 2048 webp.
Cells of 512: broadleaf A, broadleaf B, birch, spruce bough | pine tuft, fern, grass, bark strips (broadleaf, birch, conifer, dry twig)
Run: python foliage.py out.webp"""
import sys, numpy as np, cv2
rng = np.random.default_rng(5); C = 512; S = 2; N = C * S
def cell(bg): return np.full((N, N, 3), bg, np.float32), np.zeros((N, N), np.uint8)
def poly(im, al, pts, col, a=255):
    p = np.round(np.array(pts) * 16).astype(np.int32); cv2.fillPoly(im, [p], [float(c) for c in col], cv2.LINE_AA, 4); cv2.fillPoly(al, [p], a, cv2.LINE_AA, 4)
def line(im, al, a, b, w, col):
    A = tuple(int(round(v * 16)) for v in a); B = tuple(int(round(v * 16)) for v in b); cv2.line(im, A, B, [float(c) for c in col], max(1, int(round(w))), cv2.LINE_AA, 4); cv2.line(al, A, B, 255, max(1, int(round(w))), cv2.LINE_AA, 4)
def leaf(im, al, x, y, ang, L, W, col, tip=.62):
    d = np.array([np.cos(ang), np.sin(ang)]); n = np.array([-d[1], d[0]]); t = np.linspace(0, 1, 9); w = W * np.sin(np.pi * t ** tip) ** .8; c = np.array([x, y]) + np.outer(t * L, d)
    left, right = c + n * w[:, None], c - n * w[:, None]; col = np.array(col, float)
    poly(im, al, np.vstack([left, c[::-1]]), col * 1.1); poly(im, al, np.vstack([c, right[::-1]]), col * .86); line(im, al, c[0], c[-1], 1.6 * S, col * 1.3)
G = lambda r, g, b: np.array([r, g, b], float)
def vary(c, s=.13): return c * (1 + rng.normal(0, s)) + G(rng.normal(0, 5), rng.normal(0, 4), rng.normal(0, 3))
def broad(base, big):
    im, al = cell(base * .8); twigs = []
    for k in range(9 if big else 11):
        a = -np.pi / 2 + rng.uniform(-1.25, 1.25); L = rng.uniform(.5, .9) * N * .62; p0 = np.array([N * .5 + rng.normal(0, 20), N * .8]); p1 = p0 + L * np.array([np.cos(a) * .95, np.sin(a)]); twigs.append((p0, p1)); line(im, al, p0, p1, 3.5 * S, G(70, 58, 42))
    for lay, (k, dark) in enumerate([(120, .5), (120, .74), (120, 1.)]):
        for _ in range(k):
            r = np.sqrt(rng.uniform(0, 1)) * N * .40; t = rng.uniform(0, 2 * np.pi); x, y = N * .5 + r * np.cos(t), N * .49 + r * np.sin(t) * .95
            if rng.uniform() < .22 * (r / (N * .4)) ** 3: continue
            L = rng.uniform(.10, .155) * N * (1 if big else .74); leaf(im, al, x, y, np.arctan2(y - N * .62, x - N * .5) + rng.normal(0, .7), L * .8, L * (.27 if big else .23), vary(base * dark))
    return im, al
def birch(base):
    im, al = cell(base * .8)
    for k in range(17):
        x = N * rng.uniform(.10, .90); y = N * rng.uniform(.02, .22); L = N * rng.uniform(.5, .78); vx = rng.normal(0, .8); pts = []
        for i in range(26): pts.append((x, y)); x += vx * S + rng.normal(0, 1.5); vx *= .93; y += L / 26
        for a, b in zip(pts, pts[1:]): line(im, al, a, b, 1.6 * S, G(74, 54, 40))
        dark = rng.choice([.55, .78, 1.])
        for (a, b) in pts[1:]:
            for _ in range(3):
                ang = np.pi / 2 + rng.normal(0, .95); l = rng.uniform(.038, .062) * N; leaf(im, al, a + rng.normal(0, 9 * S), b, ang, l, l * .33, vary(base * dark), .5)
    return im, al
def spruce(base):
    im, al = cell(base * .7); cx = N * .5
    def twig(p, ang, L, w, dark):
        d = np.array([np.cos(ang), np.sin(ang)]); n = np.array([-d[1], d[0]]); q = np.array(p) + d * L; line(im, al, p, q, w * .8, base * dark * .55)
        m = max(6, int(L / (2.4 * S)))
        for i in range(m):
            t = i / m; c = np.array(p) + d * L * t; l = w * (1.25 - .5 * t) * rng.uniform(.8, 1.2)
            for s in (-1, 1): e = c + d * l * .75 + n * s * l * .8; line(im, al, c, e, 2.6 * S, vary(base * dark * (1 + .38 * t), .1))
    line(im, al, (cx, N * .985), (cx, N * .05), 6 * S, G(62, 48, 36))
    for dark in (.55, .8, 1.05):
        for i in range(15):
            t = (i + rng.uniform(0, .8)) / 15; y = N * (.96 - t * .86); L = N * (.47 * (1 - t) ** .62 + .06) * rng.uniform(.8, 1.05)
            for s in (-1, 1):
                a = -np.pi / 2 + s * rng.uniform(.75, 1.15); twig((cx, y), a, L, 11 * S, dark); 
                for k in range(3): u = rng.uniform(.25, .85); b = (cx + np.cos(a) * L * u, y + np.sin(a) * L * u); twig(b, a + rng.choice([-1, 1]) * rng.uniform(.4, .75), L * (1 - u) * .8, 9 * S, dark * 1.05)
    twig((cx, N * .3), -np.pi / 2, N * .26, 12 * S, 1.15); return im, al
def pine(base):
    im, al = cell(base * .7)
    for dark, k in ((.5, 26), (.78, 24), (1.05, 22)):
        for _ in range(k):
            r = np.sqrt(rng.uniform()) * N * .33; t = rng.uniform(0, 2 * np.pi); c = np.array([N * .5 + r * np.cos(t), N * .5 + r * np.sin(t)]); out = np.arctan2(c[1] - N * .6, c[0] - N * .5); line(im, al, c - 40 * S * np.array([np.cos(out), np.sin(out)]), c, 3 * S, G(92, 62, 42))
            for _ in range(58): a = out + rng.normal(0, .8); l = rng.uniform(.08, .14) * N; line(im, al, c, c + l * np.array([np.cos(a), np.sin(a)]), 1.9 * S, vary(base * dark, .14))
    return im, al
def fern(base):
    im, al = cell(base * .7)
    for dark, k in ((.55, 5), (.8, 6), (1.05, 6)):
        for _ in range(k):
            a = -np.pi / 2 + rng.uniform(-1.1, 1.1); L = N * rng.uniform(.6, .92); p = np.array([N * .5 + rng.normal(0, 14), N * .985]); v = np.array([np.cos(a), np.sin(a)]); m = 34; prev = p
            for i in range(m):
                t = i / m; v = v + np.array([np.sign(v[0]) * .010, .028 * t]); v /= np.linalg.norm(v); q = prev + v * L / m; line(im, al, prev, q, 2.5 * S * (1 - t) + 1, base * dark * .8); n = np.array([-v[1], v[0]]); w = N * .115 * np.sin(np.pi * min(1, (t * .92 + .08)) ** .75) + 3
                for s in (-1, 1): e = q + n * s * w + v * w * .5; leaf(im, al, *q, np.arctan2(*(e - q)[::-1]), np.hypot(*(e - q)), 5.2 * S * (1 - t * .5), vary(base * dark * (.9 + .25 * t), .08), .7)
                prev = q
    return im, al
def grass(base):
    im, al = cell(base * .75)
    for dark, k in ((.5, 60), (.78, 60), (1.05, 55)):
        for _ in range(k):
            x = N * (.5 + rng.normal(0, .16)); H = N * rng.uniform(.35, .95); lean = rng.normal(0, .22) + (x / N - .5) * .7; t = np.linspace(0, 1, 9); cx = x + lean * H * t ** 1.8; cy = N * .995 - H * t * (1 - .1 * abs(lean) * t); w = rng.uniform(3.2, 6) * S * (1 - t ** 1.6) + .4; c = vary(base * dark, .12); c2 = c * G(1.22, 1.12, .95)
            for i in range(8): u = i / 8; poly(im, al, [(cx[i] - w[i], cy[i]), (cx[i] + w[i], cy[i]), (cx[i + 1] + w[i + 1], cy[i + 1]), (cx[i + 1] - w[i + 1], cy[i + 1])], (c * (1 - u) * .8 + c2 * u) + c * .15)
    return im, al
def noise(w, h, fx, fy, o=5):
    out = np.zeros((h, w), np.float32); a = 1.
    for k in range(o): g = rng.normal(0, 1, (max(2, int(fy * 2 ** k)), max(2, int(fx * 2 ** k)))).astype(np.float32); out += a * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC); a *= .6
    return (out - out.mean()) / out.std()
def barks():
    w, h = N // 4, N; out = []
    n = noise(w, h, 9, 3); r = np.abs(noise(w, h, 7, 2, 4)); b1 = np.clip(1 + n * .10 - np.exp(-r * 6) * .5, .3, 1.5)[..., None] * G(104, 94, 78)
    n = noise(w, h, 3, 9, 4); b2 = np.clip(1 + n * .045, .7, 1.1)[..., None] * G(206, 202, 192)
    for _ in range(70): y, x, l = rng.integers(0, h), rng.integers(-20, w), rng.integers(12, 110); cv2.ellipse(b2, (int(x), int(y)), (int(l), int(rng.integers(2, 9))), 0, 0, 360, [float(v) for v in G(58, 52, 46) * rng.uniform(.7, 1.6)], -1, cv2.LINE_AA)
    b2 = cv2.GaussianBlur(b2, (5, 5), 0); n = noise(w, h, 6, 5); r = np.abs(noise(w, h, 5, 4, 4)); b3 = np.clip(1 + n * .13 - np.exp(-r * 7) * .45, .3, 1.5)[..., None] * G(112, 82, 60); n = noise(w, h, 9, 2); b4 = np.clip(1 + n * .15, .4, 1.5)[..., None] * G(84, 70, 54)
    return np.concatenate([b1, b2, b3, b4], 1).astype(np.float32), np.full((N, N), 255, np.uint8)
cells = [broad(G(84, 108, 48), True), broad(G(74, 102, 46), False), birch(G(104, 124, 56)), spruce(G(54, 78, 48)), pine(G(70, 92, 60)), fern(G(82, 114, 48)), grass(G(98, 122, 58)), barks()]
def fill(im, al):      # spread leaf colour into the gaps so distant mip levels do not turn dark
    a = (al > 128).astype(np.float32); acc = im * a[..., None]; wt = a.copy(); res, rw = acc.copy(), wt.copy()
    for s in (5, 17, 61, 241): b = cv2.GaussianBlur(acc, (0, 0), s); bw = cv2.GaussianBlur(wt, (0, 0), s); m = (rw < .5)[..., None]; res = np.where(m, b / np.maximum(bw, 1e-4)[..., None], res); rw = np.where(rw < .5, np.where(bw > .02, 1, 0), rw)
    return res
rgb = np.zeros((2 * N, 4 * N, 3), np.float32); al = np.zeros((2 * N, 4 * N), np.uint8)
for i, (im, a) in enumerate(cells):
    y, x = i // 4 * N, i % 4 * N; 
    if i < 7: im = fill(im, a); a = a.copy(); a[:, :6] = 0; a[:, -6:] = 0; a[:4] = 0; a[-3:] = a[-3:] if i in (3, 5, 6) else 0
    rgb[y:y + N, x:x + N] = im; al[y:y + N, x:x + N] = a
rgb = cv2.resize(np.clip(rgb, 0, 255), (4 * C, 2 * C), interpolation=cv2.INTER_AREA); al = cv2.resize(al, (4 * C, 2 * C), interpolation=cv2.INTER_AREA)
from PIL import Image
full = np.concatenate([rgb, np.repeat(al[..., None], 3, 2)], 0).astype(np.uint8); Image.fromarray(full).save(sys.argv[1], quality=78, method=6)
if len(sys.argv) > 2: k = al[..., None] / 255.; Image.fromarray((rgb * k + np.array([150, 170, 190]) * (1 - k)).astype(np.uint8)).save(sys.argv[2])
