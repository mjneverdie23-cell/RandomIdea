"""Film strip of stick figures to choose clip ranges.  look_cmu.py out.png file.glb start end n [side|front]"""
import sys, numpy as np
from PIL import Image, ImageDraw
from rig import *
rig = Rig('/home/user/assets-src/people/npz/Male_Adult_17.npz')
def strip(clips, out, n=16, w=100, h=130):
    im = Image.new('RGB', (n * w, len(clips) * 2 * h), 'white'); d = ImageDraw.Draw(im)
    for r, (name, R, T, a, b) in enumerate(clips):
        for k in range(n):
            f = int(round(a + (b - a) * k / (n - 1))); P = rig.fk(R[f], T[f] * [0, 1, 0])
            for v in (0, 1):
                X = P[:, 2] if v == 0 else P[:, 0]; ox, oy = k * w + w / 2, (r * 2 + v) * h + h - 12
                for i, p in enumerate(rig.par):
                    if p >= 0: d.line([(ox + X[p] * 55, oy - P[p, 1] * 55), (ox + X[i] * 55, oy - P[i, 1] * 55)], fill='red' if KEEP[i][0] == 'R' else 'blue' if KEEP[i][0] == 'L' else 'black', width=2)
                d.ellipse([ox + X[5] * 55 - 4, oy - P[5, 1] * 55 - 12, ox + X[5] * 55 + 4, oy - P[5, 1] * 55 - 2], outline='black'); d.line([(k * w, oy), (k * w + w, oy)], fill='#bbb')
            d.text((k * w + 2, r * 2 * h + 2), f'{name[:10] if k == 0 else ""} {f}', fill='black')
    im.save(out)
if __name__ == '__main__':
    C = []
    for a in sys.argv[2:]: f, s, e = a.split(':'); R, T = read_cmu(f'/home/user/assets-src/people/cmu/{f}.glb', rig); C.append((f, R, T, int(s), min(int(e) if int(e) else 10**9, len(R) - 1)))
    strip(C, sys.argv[1])
