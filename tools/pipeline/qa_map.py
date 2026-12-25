"""Render a top-down QA picture of the built data: python qa_map.py out.png [cx cz half px]"""
import json, struct, sys, zlib
import numpy as np
from PIL import Image, ImageDraw
from common import OUT, HALF, N, STEP
rd = lambda n: zlib.decompress(open(f'{OUT}/{n}.bin', 'rb').read(), -15); js = lambda n: json.loads(rd(n))
cx, cz, hw, px = (float(v) for v in (sys.argv[2:6] or (0, 0, HALF, 1600))); px = int(px); k = px / 2 / hw
T = lambda f: [((f[i] - cx + hw) * k, (f[i + 1] - cz + hw) * k) for i in range(0, len(f), 2)]
b = np.frombuffer(rd('terrain'), np.uint8).reshape(2, N, N); H = np.cumsum((b[0].astype(np.uint16) | b[1].astype(np.uint16) << 8).astype(np.int16).astype(np.int32), 1) * .02
gz, gx = np.gradient(H, STEP); sh = np.clip(.75 + (gx + gz) * .5, .3, 1.15); im = Image.fromarray(np.clip(np.stack([sh * 150, sh * 175, sh * 130], -1), 0, 255).astype(np.uint8))
f = (2 * HALF) / (N - 1); im = im.transform((px, px), Image.AFFINE, (2 * hw / px / f, 0, (cx - hw + HALF) / f, 0, 2 * hw / px / f, (cz - hw + HALF) / f), Image.BILINEAR); d = ImageDraw.Draw(im)
C = dict(park=(120, 180, 100), grass=(130, 185, 105), forest=(80, 130, 80), pitch=(90, 170, 90), plaza=(205, 195, 180), parking=(150, 150, 155), pier=(170, 150, 130), garden=(140, 180, 120), cemetery=(110, 160, 110), platform=(190, 190, 190))
for a in js('areas'):
    if a['k'] in C: d.polygon(T(a['r'][0]), C[a['k']])
w = js('water')
for p in w['sea']:
    d.polygon(T(p[0]), (60, 100, 140))
    for h in p[1:]: d.polygon(T(h), (170, 190, 150))
for l in w['lakes']: d.polygon(T(l['r'][0]), (80, 130, 180))
t = rd('trees'); n = struct.unpack('<I', t[:4])[0]; ux = np.frombuffer(t, '<u2', n, 4) / 8 - HALF; uz = np.frombuffer(t, '<u2', n, 4 + 2 * n) / 8 - HALF
for x, z in zip((ux - cx + hw) * k, (uz - cz + hw) * k):
    if 0 < x < px and 0 < z < px: r = max(.5, 2 * k); d.ellipse((x - r, z - r, x + r, z + r), (50, 100, 50))
for nm in ('roads', 'rails'):
    R = js(nm)
    for e in R['edges']:
        p = e[10]; f2 = [v for i in range(0, len(p), 3) for v in (p[i], p[i + 2])]
        col = (190, 60, 190) if nm == 'rails' else (255, 90, 60) if e[6] & 1 else (120, 120, 200) if e[6] & 2 else (250, 225, 130) if e[2] < 5 else (240, 240, 240) if e[2] < 9 else (200, 190, 170)
        d.line(T(f2), col, max(1, int(e[4] * k)))
b = rd('buildings'); o = 4; S = [(238, 232, 220), (215, 170, 130), (180, 90, 70), (190, 190, 200), (150, 170, 200), (140, 140, 140), (170, 150, 130), (255, 215, 0), (200, 60, 40), (220, 200, 160), (120, 200, 200)]
for _ in range(struct.unpack('<I', b[:4])[0]):
    s_, ro, fl, nr = struct.unpack_from('<BBBB', b, o); o += 4 + 24 + 12
    for i in range(nr):
        m = struct.unpack_from('<I', b, o)[0]; o += 4; f = np.frombuffer(b, '<f4', m * 2, o); o += m * 8
        if i == 0 and abs(f[0] - cx) < hw + 50 and abs(f[1] - cz) < hw + 50: d.polygon(T(f), S[s_], (60, 50, 50) if k > .5 else None)
im.save(sys.argv[1])
