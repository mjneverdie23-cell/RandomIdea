"""Bone plates. Visible ones are traced on the reference picture and projected onto the muscle body;
hidden ones (back, far sides, lower legs) are laid out directly on the limbs in the same shapes."""
import numpy as np
from math import pi, radians
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt
import body as B
BONE, FLESH = (.50, .40, .30), (.150, .017, .021)
LIMBS = B.limbs()

# ---------- tracing: outlines in the pixel grid of six enlarged crops ----------
CROP = {"T": (500, 180, 2), "S": (840, 0, 4), "A": (1060, 120, 2), "R": (280, 240, 2), "G": (500, 560, 2), "H": (560, 0, 5)}
def pts(s): return np.array([[float(v) for v in p.split(",")] for p in s.split()])
def trace(c, s): x, y, k = CROP[c]; return pts(s) / k + (x, y)
# limb(s), crop, lift off the muscle, thickness, outline
TRACED = [
 # chest
 ("torso", "T", .05, .14, "215,378 265,335 310,300 380,290 440,310 485,370 500,420 540,470 490,470 400,455 330,430 270,405"),
 ("torso", "T", .02, .13, "275,445 330,440 420,462 500,465 550,480 590,540 560,560 470,555 400,545 340,515 300,485"),
 ("torso", "T", .10, .15, "455,310 540,230 600,165 690,120 760,100 860,100 820,150 760,230 690,300 600,370 560,400 545,450 490,370"),
 ("torso", "T", .04, .14, "820,160 860,150 830,220 800,310 760,370 720,430 690,445 640,480 605,560 590,545 545,455 560,405 620,360 700,300 760,235"),
 ("torso", "T", .03, .12, "300,280 330,220 400,200 440,250 460,310 440,310 380,285 330,265"),
 ("torso", "T", .09, .11, "425,250 450,245 500,200 580,180 545,230 470,310 455,315"),
 ("torso", "T", .06, .12, "485,200 560,140 690,60 760,30 800,60 690,110 600,150 580,178 520,195 490,215"),
 # ribs
 ("torso", "T", .0, .10, "955,215 940,300 900,370 860,410 775,460 800,390 850,310 900,260"),
 ("torso", "T", .0, .10, "998,320 990,380 950,440 900,490 830,520 850,460 890,400 950,350"),
 ("torso", "T", .0, .10, "1045,415 1035,470 1000,530 940,590 915,690 900,755 870,690 865,620 890,540 920,470 980,430"),
 ("torso", "T", .02, .11, "1210,380 1205,470 1180,560 1155,610 1090,630 1085,570 1100,490 1140,430"),
 ("torso", "T", .0, .06, "1130,370 1120,400 1070,410 1020,430 1060,390"),
 # belly
 ("torso", "T", .01, .08, "605,560 660,490 692,620 660,592"),
 ("torso", "T", .02, .08, "662,545 730,485 740,560 700,640 685,625"),
 ("torso", "T", .02, .08, "706,640 750,550 790,590 800,660 790,740 740,690"),
 ("torso", "T", .02, .08, "778,745 820,720 835,770 830,830 795,865 780,800"),
 ("torso", "T", .0, .09, "360,540 440,560 520,570 590,612 560,625 500,630 420,610 385,580"),
 ("torso", "T", .01, .08, "530,570 610,570 680,640 690,685 630,652 580,612"),
 ("torso", "T", .01, .08, "600,622 680,690 760,750 780,835 720,782 640,720"),
 ("torso", "T", .0, .08, "425,625 480,625 560,660 620,700 690,780 725,855 660,830 600,740 500,690 445,670"),
 # waist and groin
 ("torso", "T", .04, .12, "1140,600 1180,640 1135,690 1080,740 1030,830 980,920 935,1030 920,960 920,890 960,820 1010,730 1060,660 1090,620"),
 ("torso", "T", .09, .16, "840,800 880,840 915,890 920,960 935,1080 945,1180 970,1270 995,1325 950,1300 890,1230 840,1160 800,1080 760,1000 740,940 735,850 790,875"),
 ("torso", "T", .03, .12, "640,835 690,890 730,940 760,1010 810,1100 870,1190 940,1290 870,1240 790,1130 720,1040 680,960 630,890 625,860"),
 ("thighL torso", "G", .10, .15, "1200,-48 1262,-5 1320,80 1290,72 1240,30 1180,35 1130,90 1090,170 1070,250 1040,330 1030,480 1010,420 1000,330 1010,230 1050,120 1100,20 1140,-30"),
 # his left shoulder: stacked slabs
 ("shoulderL trapL", "S", .34, .24, "465,160 560,125 700,108 780,115 860,150 940,210 1040,320 1130,410 1225,505 1240,552 1140,535 1050,500 970,460 880,370 800,310 690,270 545,250 540,235"),
 ("shoulderL trapL", "S", .22, .20, "325,300 440,270 580,262 680,268 800,300 880,365 975,470 860,420 750,395 600,355 440,350 345,362"),
 ("shoulderL trapL", "S", .24, .26, "193,480 330,370 440,350 560,355 700,395 850,430 980,490 1060,560 1115,605 1030,640 860,655 720,580 600,535 440,520 270,530"),
 ("shoulderL trapL", "S", .12, .18, "1045,315 1130,345 1200,380 1270,450 1300,490 1308,540 1250,520 1210,490 1130,410"),
 ("shoulderL trapL", "S", .10, .14, "350,655 440,538 600,543 720,588 860,665 700,620 500,615"),
 ("shoulderL trapL upperL", "S", .16, .26, "210,720 350,655 500,605 700,605 850,655 960,690 1060,705 1120,672 1285,705 1160,830 1040,855 850,835 700,845 560,890 440,895 320,840 260,770"),
 ("shoulderL upperL", "S", .06, .10, "1355,670 1425,720 1410,742 1290,735 1330,712"),
 ("trapL torso", "S", .05, .12, "80,540 140,520 210,535 215,570 130,605 95,595"),
 ("trapL torso", "S", .02, .10, "15,540 80,530 180,520 310,540 215,562 100,560"),
 ("trapL torso", "S", .04, .13, "150,605 210,600 285,675 215,700 135,760 140,660"),
 ("trapL torso", "S", .05, .12, "215,590 310,550 420,535 350,650 285,670"),
 # his left upper arm
 ("upperL", "S", .05, .16, "935,935 1000,920 1110,940 1250,985 1390,1100 1400,1130 1380,1230 1240,1180 1100,1100 1000,1010 940,970"),
 ("upperL shoulderL", "S", .05, .14, "1240,800 1320,795 1430,860 1515,945 1450,1050 1380,1000 1260,900"),
 ("foreL", "A", .02, .10, "218,515 280,560 350,620 430,700 480,800 440,810 375,765 280,660 240,590"),
 ("foreL", "A", .02, .10, "455,830 500,880 560,985 690,1130 700,1185 640,1130 525,995"),
 # his left forearm shield
 ("shieldL", "A", .10, .20, "250,322 345,195 425,100 480,62 552,35 600,95 545,118 490,148 440,207 372,316 285,312"),
 ("shieldL", "A", .11, .20, "285,312 372,316 440,480 510,640 560,715 580,745 515,790 480,815 420,690 345,545 262,345 250,322"),
 ("shieldL", "A", .13, .20, "515,790 580,745 700,860 800,965 920,1120 985,1230 1040,1300 1078,1360 1078,1400 1055,1478 1040,1478 960,1395 900,1310 780,1140 650,965 560,885 480,815"),
 ("shieldL", "A", .12, .20, "440,207 490,240 590,300 690,350 760,440 850,510 910,600 950,710 980,760 1010,900 1025,1060 1030,1180 1020,1275 985,1230 930,1120 935,1000 920,860 890,700 850,610 800,565 700,500 630,420 560,385 480,350 405,270"),
 ("shieldL", "A", .09, .20, "552,35 620,70 700,150 780,250 830,310 880,370 950,500 1000,620 1040,750 1060,960 1075,1200 1078,1350 1055,1320 1040,1200 1030,1050 1035,800 985,640 920,500 860,400 790,300 710,220 600,95"),
 ("shieldL", "A", .07, .18, "570,115 600,95 640,135 710,260 705,370 690,365 640,330 590,260 575,180"),
 ("shieldL", "A", .06, .16, "640,135 720,230 800,330 860,420 920,520 960,620 985,700 978,760 945,700 910,610 855,510 825,400 770,330 710,265"),
 ("shieldL", "A", .05, .16, "495,512 560,540 640,610 720,650 770,710 800,780 850,920 830,900 770,830 700,745 600,710 560,680 520,600"),
 # his right shoulder and arm
 ("shoulderR", "R", .10, .16, "693,43 660,110 620,190 560,250 500,330 460,395 480,320 515,235 560,160 620,90"),
 ("shoulderR", "R", .16, .16, "638,8 680,20 600,100 540,170 550,110 590,40"),
 ("shoulderR", "R", .06, .16, "680,178 660,230 630,300 560,320 520,400 482,460 475,400 510,320 570,260 640,210"),
 ("shoulderR", "R", .02, .12, "530,185 500,240 470,320 455,357 450,350 470,270"),
 ("shoulderR trapR", "R", .10, .14, "712,12 745,35 740,75 690,72 685,40"),
 ("upperR", "R", .03, .12, "612,392 600,450 560,530 530,600 505,680 485,660 480,590 500,510 540,440"),
 ("upperR", "R", .02, .10, "740,450 750,520 735,590 700,650 640,720 620,725 670,650 710,570 730,500"),
 ("upperR", "R", .02, .10, "830,490 820,560 790,640 740,690 640,755 620,760 700,700 770,630 800,560"),
 ("foreR", "R", .05, .10, "725,725 728,770 700,820 640,860 640,800 680,760"),
 ("foreR", "R", .05, .12, "700,835 695,890 640,940 560,980 440,1080 400,1130 470,1020 550,930 640,860"),
 ("foreR", "R", .03, .12, "630,950 620,1020 580,1090 500,1160 440,1210 370,1270 400,1200 470,1110 550,1030"),
 ("foreR", "R", .03, .13, "438,900 440,1000 400,1100 340,1180 230,1240 270,1120 300,1030 340,950"),
 ("foreR", "R", .02, .10, "500,1170 460,1240 400,1320 385,1320 430,1230"),
 ("foreR", "R", .02, .11, "210,1330 260,1290 285,1360 270,1460 230,1500 195,1400"),
 # his right forearm shield, continued past the picture edge to a point
 ("shieldR", "R", .10, .17, "318,395 340,420 335,460 290,490 250,550 200,620 160,660 150,600 200,530 265,440"),
 ("shieldR", "R", .12, .17, "318,395 345,440 350,530 410,600 438,615 340,620 300,560 285,490 290,430"),
 ("shieldR", "R", .11, .17, "340,620 438,617 400,740 365,850 340,945 265,890 290,790 320,690"),
 ("shieldR", "R", .12, .17, "265,890 340,945 270,1010 200,1060 165,1140 145,1240 140,1400 145,1600 125,1690 105,1600 85,1400 75,1200 100,1100 150,1000 210,930"),
 ("shieldR", "R", .09, .17, "150,600 165,680 130,830 80,940 75,1080 85,1180 85,1400 105,1600 125,1690 85,1610 50,1402 30,1200 25,980 60,800 100,680"),
 ("shieldR", "R", .04, .13, "325,660 300,740 270,810 200,880 160,920 185,830 210,780 270,710"),
 ("shieldR", "R", .02, .10, "220,430 210,447 175,520 130,600 105,670 140,560 190,440"),
 ("shieldR", "R", .0, .10, "350,430 400,408 450,480 480,520 470,540 440,510 400,460 355,470"),
 # his right thigh
 ("thighR", "G", .10, .12, "500,255 480,300 400,360 330,400 280,430 300,380 380,330 430,300"),
 ("thighR", "G", .06, .14, "560,282 540,330 500,380 420,430 330,480 275,530 290,470 330,410 400,350 480,300"),
 ("thighR torso", "G", .04, .14, "770,320 740,360 640,390 540,440 470,510 420,590 390,680 345,800 300,880 262,760 270,660 280,590 340,510 420,440 520,380 640,330 720,310"),
 ("thighR", "G", .04, .14, "300,420 280,480 230,560 150,640 80,720 20,800 5,790 60,690 100,610 170,520 240,460"),
 ("thighR", "G", .02, .13, "255,620 265,700 250,790 180,880 80,860 100,762 170,690"),
 ("thighR", "G", .0, .11, "830,485 770,540 720,590 660,660 600,720 520,800 440,850 510,762 580,690 660,590 720,530 780,495"),
 ("thighR", "G", .0, .10, "890,600 850,670 800,730 700,810 560,880 640,770 750,700 820,650"),
 # his left thigh
 ("thighL", "G", .12, .24, "1225,190 1275,165 1350,155 1420,190 1470,250 1515,320 1535,390 1525,500 1520,610 1420,540 1330,450 1250,360 1225,290"),
 ("thighL", "G", .04, .13, "1355,145 1430,155 1520,200 1600,270 1680,350 1740,450 1780,560 1795,640 1750,580 1710,480 1660,390 1590,310 1500,250 1420,190"),
 ("thighL", "G", .02, .14, "1055,260 1110,295 1200,350 1250,390 1300,450 1390,550 1390,660 1390,800 1340,800 1260,640 1200,500 1140,390 1070,320"),
 ("thighL", "G", .02, .13, "1390,560 1440,600 1490,680 1510,790 1480,880 1400,800 1385,660"),
 ("thighL", "G", .07, .17, "1595,465 1650,510 1720,580 1780,650 1815,762 1810,860 1690,720 1590,610 1585,540"),
 ("thighL", "G", .02, .12, "1565,690 1620,715 1700,770 1720,880 1600,850 1550,770"),
 ("thighL", "G", .0, .08, "1080,490 1140,580 1200,680 1290,762 1340,850 1250,780 1160,660 1110,570"),
]
# loose muscle hooks behind his left shoulder
HOOKS = [("shoulderL", "S", .02, .16, "1290,518 1390,525 1470,590 1520,680 1532,810 1500,815 1430,755 1405,650 1350,570"),
         ("shoulderL", "S", .06, .16, "1240,515 1310,540 1390,610 1415,690 1390,710 1330,620"), ("shoulderL", "S", .08, .16, "1110,560 1240,545 1330,630 1360,700 1300,705 1160,690 1080,665")]

# ---------- plate builder ----------
def chaikin(P, sharp=112):
    """Round the shallow corners once, keep the pointed ones."""
    out = []; n = len(P)
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]; u, v = a - b, c - b
        ang = np.degrees(np.arccos(np.clip(u @ v / (np.linalg.norm(u) * np.linalg.norm(v) + 1e-9), -1, 1)))
        out += [b] if ang < sharp else [b + u * .16, b + v * .16]
    return np.array(out)
def inside(q, P):
    x, y = q[:, :1], q[:, 1:]; a, b = P, np.roll(P, -1, 0)
    c = ((a[:, 1] > y) != (b[:, 1] > y)) & (x < (b[:, 0] - a[:, 0]) * (y - a[:, 1]) / np.where(b[:, 1] == a[:, 1], 1e-9, b[:, 1] - a[:, 1]) + a[:, 0])
    return c.sum(1) % 2 == 1
def segdist(q, a, b):
    ab = b - a; t = np.clip(((q[:, None] - a) * ab).sum(-1) / np.maximum((ab ** 2).sum(-1), 1e-12), 0, 1)
    return np.linalg.norm(q[:, None] - a - t[..., None] * ab, axis=-1)
def noise(p, seed):
    r = np.random.default_rng(seed); out = np.zeros(len(p))
    for f, a in ((3, .6), (7, .3), (17, .1)):
        for _ in range(3): k = r.normal(size=3); out += a / 3 * np.sin(p @ (k / np.linalg.norm(k)) * f * 2.2 + r.uniform(0, 6))
    return out
def plate(P, fmap, m, lift, thick, res, seed, cracks=1.0, back=.10, crest=.26, skirt=.30):
    """P: outline, fmap: outline plane -> (point, normal), m: metres per outline unit, res: mesh spacing in metres."""
    rng = np.random.default_rng(seed); P = chaikin(chaikin(np.asarray(P, float)))
    s = res / m; E = []
    for a, b in zip(P, np.roll(P, -1, 0)): k = max(1, int(np.linalg.norm(b - a) / s)); E += [a + (b - a) * i / k for i in range(k)]
    E = np.array(E); ctr = E.mean(0)
    lo, hi = E.min(0), E.max(0); gx, gy = np.meshgrid(np.arange(lo[0], hi[0], s), np.arange(lo[1], hi[1], s * .87)); gx[1::2] += s / 2
    q = np.stack([gx.ravel(), gy.ravel()], 1); q = q[inside(q, E)]; a, b = E, np.roll(E, -1, 0)
    # a ring of points one bevel width in from the outline keeps the edge crisp
    deep = segdist(q, a, b).min(1).max() if len(q) else s; bv = min(.075 / m, .32 * deep); sg = np.sign(((a[:, 0] * b[:, 1]) - (b[:, 0] * a[:, 1])).sum()); t = np.roll(E, -1, 0) - np.roll(E, 1, 0); r = E + np.stack([-t[:, 1], t[:, 0]], 1) / (np.linalg.norm(t, axis=1)[:, None] + 1e-9) * sg * bv
    r = r[inside(r, E)]; dr = segdist(r, a, b).min(1) if len(r) else np.zeros(0); r = r[dr > .93 * bv]; keep = []
    for p in r:
        if not keep or min(np.linalg.norm(p - k) for k in keep[-3:] + keep[:2]) > .35 * s: keep.append(p)
    r = np.array(keep).reshape(-1, 2); d = segdist(q, a, b).min(1) if len(q) else np.zeros(0); ok = d > bv + .5 * s; q, d = np.vstack([r, q[ok]]), np.r_[np.full(len(r), bv), d[ok]]
    Q = np.vstack([E, q]) if len(q) else E; dist = np.r_[np.zeros(len(E)), d] * m; ne = len(E)
    edges = [(i, (i + 1) % ne) for i in range(ne)]
    v, _, f, ov, _, _ = delaunay_2d_cdt([Vector(p) for p in Q], edges, [], 1, 1e-7)
    Q = np.array([tuple(p) for p in v]); dist = np.array([dist[o[0]] if o else 0 for o in ov]); F = [tuple(t) for t in f]
    W, N = fmap(Q); dm = max(dist.max(), 1e-6); bw = max(bv * m, 1e-6)
    h = thick * ((1 - crest) * np.minimum(dist / bw, 1) + crest * np.minimum(dist / dm, 1))
    shade = 1 + .10 * noise(W, seed % 9)
    h = h + .007 * noise(W * 1.3, 5) * np.minimum(dist / bw, 1)
    # cracks follow the long axis of the plate, and small pits
    ax = np.linalg.svd(E - ctr, full_matrices=False)[2][0]; area = len(Q) * res * res; g = np.zeros(len(Q))
    for _ in range(int(cracks * area * 13) + 1):
        c = Q[rng.integers(len(Q))]; L = rng.uniform(.08, .55) / m * (.4 if rng.random() < .5 else 1); an = rng.normal(0, .22); u = np.array([ax[0] * np.cos(an) - ax[1] * np.sin(an), ax[0] * np.sin(an) + ax[1] * np.cos(an)])
        k = 5; w = np.array([c + u * L * i / k + np.array([-u[1], u[0]]) * rng.normal(0, .006) / m for i in range(k + 1)])
        near = np.linalg.norm(Q - c, axis=1) < L * 1.3
        if near.any(): g[near] = np.maximum(g[near], np.clip(1 - segdist(Q[near], w[:-1], w[1:]).min(1) * m / max(.010, res * .62), 0, 1))
    h = h - .012 * g * np.minimum(dist / bw * 2, 1); shade = shade * (1 - .50 * g) * np.where(dist < 1e-9, .62, 1)
    top = W + N * (lift + h)[:, None]; n = len(top); ring = {}
    for t in F:
        for i in range(3): e = (t[i], t[(i + 1) % 3]); ring[e] = 1
    rim = [e for e in ring if (e[1], e[0]) not in ring]
    ids = sorted({i for e in rim for i in e}); loc = {i: n + k for k, i in enumerate(ids)}; bot = W[ids] - N[ids] * back; mid = n + len(ids); bot = np.vstack([bot, bot.mean(0) + 0])
    # face orientation: outward along the normals
    t = F[len(F) // 2]; nn = np.cross(top[t[1]] - top[t[0]], top[t[2]] - top[t[0]])
    flip = np.sum([np.cross(top[t[1]] - top[t[0]], top[t[2]] - top[t[0]]) @ N[t[0]] for t in F[::max(1, len(F) // 60)]]) < 0
    faces = F + [(loc[b], loc[a], mid) for a, b in rim] + [(b, a, loc[a], loc[b]) for a, b in rim]
    if flip: faces = [f[::-1] for f in faces]
    return np.vstack([top, bot]), faces, np.r_[shade, np.full(len(bot), skirt)]

def grid_normals(f, Q, e):
    P = f(Q); return np.cross(f(Q + (e, 0)) - P, f(Q + (0, e)) - P)
def smooth_tree(names):
    V, F, k = [], [], 0
    for n in names:
        t = LIMBS[n]; th = np.arange(64) * 2 * pi / 64
        G = t.C[:, None] + t.A[:, None, None] * np.cos(th)[None, :, None] * t.U[:, None] + t.B[:, None, None] * np.sin(th)[None, :, None] * t.V[:, None]
        V.append(G.reshape(-1, 3)); F += [[k + i * 64 + j, k + i * 64 + (j + 1) % 64, k + (i + 1) * 64 + (j + 1) % 64, k + (i + 1) * 64 + j] for i in range(t.n - 1) for j in range(64)]; k += t.n * 64
    return BVHTree.FromPolygons(np.vstack(V).tolist(), F)
TREES = {}
def image_map(names, P):
    """Depth of the body behind each pixel, smoothed over the plate so it stays stiff."""
    tree = TREES.setdefault(names, smooth_tree(names.split()))
    lo, hi = P.min(0), P.max(0); st = max(5, max(hi - lo) / 26); g = np.stack(np.meshgrid(np.arange(lo[0], hi[0] + st, st), np.arange(lo[1], hi[1] + st, st)), -1).reshape(-1, 2)
    g = np.vstack([g[inside(g, P)], P]); X, D = [], []
    for p in g:
        o, r = B.ray(*p); hit = tree.ray_cast(o, r)[0]
        if hit is not None: X.append(p); D.append((np.array(hit) - B.EYE) @ B.FWD)
    if len(X) < 3:          # wholly outside the limb: use the nearest point of it
        X = [P.mean(0), P.mean(0) + 5, P.mean(0) + (5, -5)]; o, r = B.ray(*X[0]); c = min((np.array(tree.find_nearest(o + r * s)[0]) for s in np.linspace(16, 21, 40)), key=lambda c: np.linalg.norm(B.pix(c)[:2] - X[0])); D = [(c - B.EYE) @ B.FWD] * 3
    X, D = np.array(X), np.array(D); D = np.minimum(D, np.quantile(D, .25) + .55); size = np.linalg.norm(hi - lo); bw = np.clip(.16 * size, 14, 40)
    def depth(Q):
        out = np.empty(len(Q))
        for s in range(0, len(Q), 4000):
            q = Q[s:s + 4000]; dx = X[None] - q[:, None]; w = np.exp(-(dx ** 2).sum(-1) / (2 * bw * bw)) + 1e-5 / (1 + (dx ** 2).sum(-1) / bw ** 2)
            M = np.concatenate([np.ones_like(dx[..., :1]), dx / bw], -1); A = np.einsum("nk,nki,nkj->nij", w, M, M) + np.diag([0, .12, .12]) * w.sum(1)[:, None, None]
            out[s:s + 4000] = np.linalg.solve(A, np.einsum("nk,nki,k->ni", w, M, D)[..., None])[:, 0, 0]
        return out
    def pos(Q): d = depth(Q); return B.EYE + ((Q[:, :1] - B.W / 2) / B.F * B.RIGHT + (B.H / 2 - Q[:, 1:]) / B.F * B.UP + B.FWD) * d[:, None]
    def f(Q):
        W = pos(Q); view = B.EYE - W; view /= np.linalg.norm(view, axis=1)[:, None]
        N = grid_normals(pos, Q, 2.0); N /= np.linalg.norm(N, axis=1)[:, None]; N *= np.sign((N * view).sum(1))[:, None]; N = .45 * N + .55 * view
        return W, N / np.linalg.norm(N, axis=1)[:, None]
    return f, float(D.mean()) / B.F
def tube_map(name, t0, th0):
    T = LIMBS[name]; L = np.linalg.norm(np.diff(T.C, axis=0), axis=1).sum()
    def f(Q):
        t = np.clip(t0 + Q[:, 1] / L, 0, 1); x = t * (T.n - 1); i = np.minimum(x.astype(int), T.n - 2); w = (x - i)[:, None]; I = lambda X: X[i] * (1 - w) + X[i + 1] * w
        a, b = I(T.A[:, None]), I(T.B[:, None]); r = (a + b) / 2; th = radians(th0) + Q[:, :1] / r; U, V = I(T.U), I(T.V)
        N = U * np.cos(th) / a + V * np.sin(th) / b; N /= np.linalg.norm(N, axis=1)[:, None]
        return I(T.C) + a * np.cos(th) * U + b * np.sin(th) * V, N
    return f
def leaf(L, W, lean=0, kind="leaf"):
    k = {"leaf": "0,-.5 .24,-.27 .46,-.02 .42,.16 .20,.34 0,.5 -.20,.30 -.46,.06 -.42,-.12 -.20,-.32", "shard": "-.1,-.5 .35,-.42 .5,-.1 .38,.2 .05,.5 -.25,.25 -.5,-.05 -.42,-.36",
         "scute": "0,-.34 .3,-.5 .5,-.2 .42,.2 0,.5 -.42,.2 -.5,-.2 -.3,-.5", "slab": "-.5,-.3 -.3,-.5 .3,-.5 .5,-.3 .46,.25 .2,.5 -.2,.5 -.46,.25"}[kind]
    p = pts(k) * (W, L); a = radians(lean); return p @ np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])

# ---------- hidden sides: limb, place along it, angle round it (90 front, 270 back), length, width, lean, shape, lift, thickness ----------
def hidden():
    H = []
    def a(n, t, th, L, W, ln, kd, lift, tk): k = kd == "leaf"; H.append((n, t, th, L * (1.5 if k else 1.12), W * (1.32 if k else 1.12), ln, kd, lift + .03 * (len(H) % 3), tk))
    for i in range(9): a("torso", .15 + .085 * i, 270, .50, .52 - .02 * i, 0, "scute", .10, .15)                       # spine
    for s in (-1, 1):
        for t, o, L, W, ln in ((.17, 34, .95, .85, 12), (.29, 45, 1.15, .95, 20), (.42, 31, .95, .62, 24), (.53, 47, .85, .5, 26), (.63, 26, .7, .46, 24), (.71, 48, .6, .42, 30)): a("torso", t, 270 + s * o, L, W, s * ln, "leaf", .06, .15)
        a("torso", .86, 270 + s * 38, .95, .8, s * -14, "shard", .06, .16)                                                       # seat
    for t, th in ((.38, 178), (.48, 186), (.58, 190), (.36, 2), (.47, -6), (.60, -10)): a("torso", t, th, .8, .42, 14 if th > 90 else -14, "leaf", .02, .11)
    a("torso", .955, 270, .5, .36, 0, "shard", .05, .12)
    for i, (t, th) in enumerate(((.25, 270), (.5, 278), (.72, 268))): a("trapL", t, th, .6, .55, 8 * i, "leaf", .06, .13)
    for t, th in ((.3, 270), (.65, 275)): a("trapR", t, th, .55, .5, 0, "leaf", .06, .13)
    for t, th in ((.25, 300), (.42, 345), (.45, 262), (.6, 300), (.68, 230)): a("shoulderL", t, th, .85, .8, 20, "slab", .14, .22)
    for t, th in ((.35, 300), (.5, 250), (.62, 330), (.68, 280)): a("shoulderR", t, th, .75, .7, 0, "slab", .12, .20)
    for t, th in ((.4, 270), (.62, 240), (.66, 310), (.5, 200)): a("upperL", t, th, .8, .48, 14, "leaf", .04, .13)
    for t, th in ((.42, 270), (.58, 230), (.6, 320), (.7, 180)): a("upperR", t, th, .8, .5, 12, "leaf", .04, .13)
    for n in "LR":
        for t, th, L, W in ((.18, 270, .8, .6), (.42, 240, 1.0, .5), (.45, 305, 1.0, .5), (.68, 272, .9, .46), (.72, 200, .7, .36), (.72, 340, .7, .36)): a("fore" + n, t, th, L, W, 8, "leaf", .04, .12)
        for t, th in ((.2, 270), (.34, 235), (.36, 305), (.52, 270), (.66, 238), (.68, 302), (.82, 270)): a("shield" + n, t, th, 1.05, .6, 0, "leaf", .03, .11)
        s = 1 if n == "L" else -1
        for t, th, L, W, ln in ((.24, 270, 1.15, .75, 14), (.44, 236, 1.2, .55, 10), (.47, 300, 1.2, .55, -8), (.68, 268, 1.1, .6, 0), (.40, 186 if n == "L" else -6, 1.1, .5, 10), (.66, 200 if n == "L" else -20, 1.0, .5, 0), (.84, 236, .7, .45, 0), (.86, 305, .7, .45, 0)): a("thigh" + n, t, th, L, W, s * ln, "leaf", .05, .15)
        # knee cap, shin blades, calf, ankle
        a("thigh" + n, .93, 90, .9, .9, 0, "scute", .08, .2); a("shin" + n, .11, 90, .95, .85, 0, "scute", .16, .22)
        a("shin" + n, .40, 92, 2.0, .62, 0, "leaf", .10, .2); a("shin" + n, .72, 90, 1.5, .5, 0, "leaf", .07, .16)
        for sg in (-1, 1):
            a("shin" + n, .30, 90 + sg * 52, 1.6, .55, sg * 8, "leaf", .06, .15); a("shin" + n, .58, 90 + sg * 62, 1.5, .5, sg * 7, "leaf", .05, .14); a("shin" + n, .84, 90 + sg * 58, 1.0, .4, sg * 4, "leaf", .05, .12)
            a("shin" + n, .24, 270 + sg * 36, 1.4, .6, sg * -6, "leaf", .05, .15); a("shin" + n, .50, 270 + sg * 32, 1.3, .5, sg * -5, "leaf", .04, .14)
        a("shin" + n, .74, 270, 1.1, .42, 0, "leaf", .04, .13); a("shin" + n, .93, 270, .6, .5, 0, "scute", .06, .14)
    return H
