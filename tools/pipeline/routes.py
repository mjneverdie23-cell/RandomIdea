"""Stitches the rail graph into drivable routes -> public/data/routes.bin. Run after build.py: python tools/pipeline/routes.py
Every route: id, kind, line, dir, p = [x,y,z,...] smoothed at up to 0.04 m error, stops = [[name, metres from start], ...], tun = [[from, to], ...] metres in tunnel."""
import heapq, json, math, os, zlib
import numpy as np
from scipy.ndimage import gaussian_filter1d
from shapely.geometry import LineString
from common import OUT, write_json

load = lambda n: json.loads(zlib.decompress(open(os.path.join(OUT, n + '.bin'), 'rb').read(), -15))
rails, props = load('rails'), load('props'); N, E = rails['nodes'], rails['edges']; C = rails['classes']
LR, SG, FU = C.index('light_rail'), C.index('standard_gauge'), C.index('funicular')
P = [np.array(e[10]).reshape(-1, 3) for e in E]; at = [[] for _ in N]
for i, e in enumerate(E): at[e[0]].append(i * 2); at[e[1]].append(i * 2 + 1)
pts = lambda w: P[w >> 1][::-1] if w & 1 else P[w >> 1]
end = lambda w: E[w >> 1][0] if w & 1 else E[w >> 1][1]
def hd(w, tail):   # heading over the first / last few metres
    q = pts(w); q = q[::-1] if tail else q; a = q[0]; b = next((c for c in q[1:] if np.hypot(*(c - a)[[0, 2]]) > 4), q[-1]); d = (a - b if tail else b - a)[[0, 2]]; return math.atan2(d[1], d[0])
ang = lambda a, b: abs((a - b + math.pi) % (2 * math.pi) - math.pi)
length = [float(np.hypot(*np.diff(p[:, [0, 2]], axis=0).T).sum()) for p in P]
mids = [(i, np.array(LineString(P[i][:, [0, 2]]).interpolate(.5, normalized=True).coords[0])) for i in range(len(E))]
lines = [LineString(p[:, [0, 2]]) for p in P]
def left_track(w):
    """True when a parallel track of the same kind runs 2-6 m to the right, so this one is the left track."""
    g = lines[w >> 1]; hits = n = 0
    for f in (.25, .5, .75):
        a, b = np.array(g.interpolate(max(0, f - .02), normalized=True).coords[0]), np.array(g.interpolate(min(1, f + .02), normalized=True).coords[0]); d = b - a; d = d / (np.hypot(*d) or 1) * (-1 if w & 1 else 1); r = np.array([-d[1], d[0]]); m = (a + b) / 2
        ray = LineString([m + r * 1.6, m + r * 6]); n += 1; hits += any(E[j][2] == E[w >> 1][2] and j != w >> 1 and lines[j].distance(ray) < .01 for j, _ in near(m))
    return hits * 2 > n
def near(m): return [(i, q) for i, q in mids if np.hypot(*(q - m)) < length[i] / 2 + 8]
LEFT = {}
def cost(w, right):
    if not right: return length[w >> 1]
    if w not in LEFT: LEFT[w] = left_track(w)
    return length[w >> 1] * (4 if LEFT[w] else 1)
def nearest_edge(x, z, cls):
    from shapely.geometry import Point
    q = Point(x, z); i = min((i for i in range(len(E)) if E[i][2] == cls), key=lambda i: lines[i].distance(q)); return i, lines[i].distance(q)
def path(starts, goal, cls, right=True, maxturn=.75):
    """Cheapest way sequence from any start way to the goal edge or node, never turning sharply."""
    best, came, h = {}, {}, []
    for w in starts: best[w] = 0; heapq.heappush(h, (cost(w, right), w)); best[w] = cost(w, right)
    while h:
        c, w = heapq.heappop(h)
        if c > best[w]: continue
        if goal(w):
            r = [w]
            while w in came: w = came[w]; r.append(w)
            return r[::-1], c
        for v in at[end(w)]:
            if v >> 1 == w >> 1 or E[v >> 1][2] != cls or ang(hd(w, True), hd(v, False)) > maxturn: continue
            d = c + cost(v, right)
            if d < best.get(v, 1e18): best[v] = d; came[v] = w; heapq.heappush(h, (d, v))
    return None, 1e18
def smooth(ways, sig=3.0, sigh=5.0):
    p = np.vstack([pts(w) if i == 0 else pts(w)[1:] for i, w in enumerate(ways)]); s = np.r_[0, np.hypot(*np.diff(p[:, [0, 2]], axis=0).T).cumsum()]; k = np.r_[True, np.diff(s) > 1e-6]; p, s = p[k], s[k]
    n = int(s[-1]) + 1; t = np.linspace(0, s[-1], n); q = np.column_stack([np.interp(t, s, p[:, j]) for j in range(3)])
    def g(a, sg): lo, hi = 2 * a[0] - a[1:41][::-1], 2 * a[-1] - a[-41:-1][::-1]; return gaussian_filter1d(np.r_[lo, a, hi], sg)[40:-40]
    if n > 90: q = np.column_stack([g(q[:, 0], sig), g(q[:, 1], sigh), g(q[:, 2], sig)])
    tun = []; o = 0
    for w in ways:
        L = length[w >> 1]
        if E[w >> 1][6] & 2: tun.append([o, o + L])
        o += L
    m = []
    for a, b in tun: m[-1:] = [[m[-1][0], b]] if m and a - m[-1][1] < 3 else m[-1:] + [[a, b]]
    return q, [[round(a), round(b)] for a, b in m]
def simplify(q, tol=.04):
    keep = np.zeros(len(q), bool); keep[[0, -1]] = True; st = [(0, len(q) - 1)]
    while st:
        a, b = st.pop()
        if b - a < 2: continue
        t = np.linspace(0, 1, b - a + 1)[:, None]; d = np.abs(q[a:b + 1] - (q[a] * (1 - t) + q[b] * t)).max(1); i = int(d.argmax())
        if d[i] > tol or b - a > 60: i = i if d[i] > tol else (b - a) // 2; keep[a + i] = True; st += [(a, a + i), (a + i, b)]
    return q[keep]
flat = lambda q: [v for a, b, c in q for v in (round(float(a), 2), round(float(b), 2), round(float(c), 2))]
def where(q, x, z): s = np.r_[0, np.hypot(*np.diff(q[:, [0, 2]], axis=0).T).cumsum()]; d = np.hypot(q[:, 0] - x, q[:, 2] - z); i = int(d.argmin()); return float(s[i]), float(d[i])
out = []
# ------------------------------------------------------------------ Bybanen
stops = {}
for p in props:
    if p['k'] == 'stop_position' and p.get('light_rail'): stops.setdefault(p['n'], []).append((p['x'], p['z']))
SHOW = {'Bergen busstasjon': 'Bystasjonen'}
def tram(line, names, first, last, rev):
    """first / last: coordinates of the end nodes (track ends) to start from and to reach."""
    a = [min((i for i in range(len(N)) if any(E[w >> 1][2] == LR for w in at[i])), key=lambda i: math.hypot(N[i][0] - x, N[i][1] - z)) for x, z in (first, last)]
    ways, c = path(at[a[0]], lambda w: end(w) == a[1], LR)
    assert ways, (line, names)
    q, tun = smooth(ways); st = []
    for n in names:
        c = min((where(q, x, z)[::-1] for x, z in stops[n]), default=(99, 0))
        if c[0] > 2.5: print('   stop off track', line, n, c)
        st.append([SHOW.get(n, n), round(c[1], 1)])
    st.sort(key=lambda t: t[1]); s = simplify(q); print(f'  {line} {"in" if rev else "out"}: {len(ways)} edges, {len(q)} m, {len(s)} points, left-hand running {sum(length[w >> 1] for w in ways if LEFT.get(w)):.0f} m', [f'{n} {d:.0f}' for n, d in st], 'tunnel', tun)
    out.append(dict(id=f'{line}{"b" if rev else "a"}', kind='tram', line=line, dir=1 if rev else 0, p=flat(s), stops=st, tun=tun))
ONE = ['Byparken', 'Nonneseter', 'Bergen busstasjon', 'Nygård', 'Florida', 'Danmarks plass', 'Kronstad', 'Brann stadion', 'Wergeland', 'Sletten']
TWO = ['Kaigaten', 'Nonneseter', 'Bergen busstasjon', 'Fløen', 'Haukeland sjukehus', 'Kronstad', 'Mindemyren', 'Kristianborg']
if __name__ == '__main__':
    BY, KAI = (64.96, 99.99), (129.4, 124.26)
    tram('1', ONE, BY, (1911.95, 4112.92), False); tram('1', ONE, (1915.18, 4113.32), BY, True)
    tram('2', TWO, KAI, (-1018.26, 4921.77), False); tram('2', TWO, (-991.38, 4907.2), KAI, True)
    # ------------------------------------------------------------------ main line: every platform track, in and out, 900 m into the Ulriken tunnels
    node = lambda x, z: min(range(len(N)), key=lambda i: math.hypot(N[i][0] - x, N[i][1] - z))
    far = [node(6821.23, -2268.06), node(7060.79, -2424.54)]
    for k, (x, z) in enumerate(((520.58, 308.24), (524.3, 303.47), (529.7, 296.35), (554.47, 312.98))):
        s = node(x, z); o, _ = path(at[s], lambda w: end(w) in far, SG); i, _ = path([w for f in far for w in at[f]], lambda w: end(w) == s, SG)
        for nm, ways in (('out', o), ('in', i)):
            if not ways: print('  no', nm, 'route for platform', k + 1); continue
            q, tun = smooth(ways, 4, 14); L = np.r_[0, np.hypot(*np.diff(q[:, [0, 2]], axis=0).T).cumsum()]; j = next(a for a, b in tun if b - a > 2000) if nm == 'out' else L[-1] - next(b for a, b in tun if b - a > 2000)
            q = q[L < j + 900] if nm == 'out' else q[L > L[-1] - j - 900]; L = L[-1] - j; tun = [[j, j + 900]] if nm == 'out' else [[0, 900]]
            sm = simplify(q); print(f'  train {k + 1} {nm}: {len(q)} m, {len(sm)} points, portal', np.round(q[min(len(q) - 1, int(j))] if nm == 'out' else q[900]), 'height', q[:, 1].min().round(1), q[:, 1].max().round(1))
            out.append(dict(id=f'train{k + 1}{"a" if nm == "out" else "b"}', kind='train', line=f'T{k + 1}', dir=0 if nm == 'out' else 1, p=flat(sm), stops=[['Bergen', 12 if nm == 'out' else round(len(q) - 13)]], tun=tun))
    for k, (x, z) in enumerate(((669.32, 368.65), (691.44, 367.13), (678.53, 359.9), (661, 520.72), (648.93, 441.94), (830.45, 771.36), (1011.75, 866.91), (1040.25, 678.06), (1043.98, 669.7))):
        w = at[node(x, z)][0]; ways = [w]; L = length[w >> 1]
        while L < 260:
            nx = [v for v in at[end(ways[-1])] if v >> 1 != ways[-1] >> 1 and ang(hd(ways[-1], True), hd(v, False)) < .3]
            if not nx: break
            ways.append(min(nx, key=lambda v: ang(hd(ways[-1], True), hd(v, False)))); L += length[ways[-1] >> 1]
        q, _ = smooth(ways, 2, 8); q = q[:270]; out.append(dict(id=f'yard{k + 1}', kind='yard', line='', dir=0, p=flat(simplify(q)), stops=[], tun=[])); print('  yard', k + 1, len(q))
    # ------------------------------------------------------------------ Fløibanen: one track, two ways through the passing loop
    lo, hi = node(282.85, -411.33), node(1028.03, -198.68); loop = [i for i, e in enumerate(E) if e[2] == FU and sum(1 for f in E if f[2] == FU and {f[0], f[1]} == {e[0], e[1]}) == 2]
    for k, skip in enumerate(loop):
        keep, at2 = at, [[w for w in L if w >> 1 != skip] for L in at]; globals()['at'] = at2; ways, c = path(at2[lo], lambda w: end(w) == hi, FU, False); globals()['at'] = keep
        q, tun = smooth(ways, 2, 9); st = []
        for p in props:
            if p['k'] in ('platform', 'railway_station', 'stop_position'):
                s, d = where(q, p['x'], p['z'])
                if d < 14: st.append([p.get('n') or '', round(s, 1), round(d, 1)])
        print('  funicular', k, len(q), 'm', st, 'tunnel', tun, 'loop', [round(length[i]) for i in loop], q[0].round(1), q[-1].round(1)); out.append(dict(id=f'floibanen{k + 1}', kind='funicular', line='F', dir=0, p=flat(simplify(q)), stops=[[a, b] for a, b, _ in st], tun=tun))
    # ------------------------------------------------------------------ harbour: sailing routes and berths along real quays
    SD = (np.frombuffer(zlib.decompress(open(os.path.join(OUT, 'watersdf.bin'), 'rb').read(), -15), np.uint8).reshape(4096, 4096).astype(float) - 128) / 4
    def sd(x, z):
        gx, gz = np.clip((np.asarray(x) + 4096) / 2 - .5, 0, 4094.9), np.clip((np.asarray(z) + 4096) / 2 - .5, 0, 4094.9); i, j = gz.astype(int), gx.astype(int); fx, fz = gx - j, gz - i
        return (SD[i, j] * (1 - fx) + SD[i, j + 1] * fx) * (1 - fz) + (SD[i + 1, j] * (1 - fx) + SD[i + 1, j + 1] * fx) * fz
    def hull(x, z, h, W, L):
        u, v = np.meshgrid(np.linspace(-1, 1, 3) * W / 2, np.linspace(-1, 1, max(5, int(L / 4))) * L / 2); s, c = math.sin(h), math.cos(h); return sd(x + c * u + s * v, z + s * u - c * v)
    def berth(gx, gz, W, L, R=70):
        best = None
        for x in np.arange(gx - R, gx + R + 1, 3):
            for z in np.arange(gz - R, gz + R + 1, 3):
                d = sd(x, z)
                if not (-W / 2 - 3.6 < d < -W / 2 - .8): continue
                g = np.array([sd(x + 2, z) - sd(x - 2, z), sd(x, z + 2) - sd(x, z - 2)]); h = math.atan2(-g[1], -g[0])       # tangent to the quay
                q = hull(x, z, h, W, L); sc = np.hypot(x - gx, z - gz) * .02 + q.max(axis=1).std() + abs(q.max(axis=1).mean() + 1.4) + (50 if q.max() > -.5 else 0)
                if best is None or sc < best[0]: best = (sc, x, z, h)
        return best
    taken = []
    def moor(spec, W, L, gx, gz, flip=False, R=70):
        b = berth(gx, gz, W, L, R)
        if not b or b[0] > 20: print('  no berth for', spec, gx, gz, b); return
        _, x, z, h = b; h = (h + (math.pi if flip else 0)) % (2 * math.pi); taken.append((x, z, L / 2)); out.append(dict(id=f'berth{len(taken)}', kind='berth', line=spec, dir=round(h, 3), p=[round(float(x), 1), 0, round(float(z), 1)], stops=[], tun=[])); print('  moored', spec, round(x), round(z), round(math.degrees(h)), 'score', round(b[0], 1))
    moor('tallship', 12.6, 98, -215, -500); moor('cruise', 20, 125, -690, -890); moor('carferry', 17, 106, -900, 80); moor('expressboat', 10.4, 38, -330, -420); moor('expressboat', 10.4, 38, -760, 60, R=60)
    docks = [(-150, -512), (-499, -480), (-180, -291), (-117, -260), (-95, -250), (-262, -367), (-415, -498), (-200, -320), (73, -287), (58, -230)]; rnd = np.random.default_rng(5); n = 0
    boxes = [(-480, 110, -620, -170, 11), (-640, -500, -40, 130, 14), (-1280, -1130, 560, 800, 13), (-860, -700, 740, 900, 13), (-330, -140, -1200, -960, 14), (-420, -180, -2100, -1600, 15), (-1500, -1380, 480, 700, 14), (-460, -340, 1060, 1180, 14)]
    for x0, x1, z0, z1, step in boxes:
        X, Z = np.meshgrid(np.arange(x0, x1, 2.), np.arange(z0, z1, 2.)); D = sd(X, Z); c = np.argwhere((D < -2.4) & (D > -4.4)); rnd.shuffle(c)
        for i, j in c:
            x, z = X[i, j], Z[i, j]; k = rnd.random(); spec, W, L = ('sailboat', 3.3, 10.4) if k < .42 else ('motorboat', 2.35, 6.4) if k < .72 else ('fishingboat', 4.2, 12.5) if k < .9 else ('rib', 2.7, 7.6)
            if any(math.hypot(x - a, z - b) < r + L / 2 + step - 6 for a, b, r in taken) or any(math.hypot(x - a, z - b) < 34 for a, b in docks): continue
            g = np.array([sd(x + 2, z) - sd(x - 2, z), sd(x, z + 2) - sd(x, z - 2)]); l = np.hypot(*g)
            if l < 2.4: continue
            e = -(W / 2 + .9) - sd(x, z); x2, z2 = x + g[0] / l * e, z + g[1] / l * e; h = math.atan2(-g[1], -g[0]) + (math.pi if rnd.random() < .4 else 0)
            if hull(x2, z2, h, W, L).max() > -.35 or n > 130: continue
            n += 1; taken.append((x2, z2, L / 2)); out.append(dict(id=f'berth{len(taken)}', kind='berth', line=spec, dir=round(h % (2 * math.pi), 3), p=[round(float(x2), 1), 0, round(float(z2), 1)], stops=[], tun=[]))
    print('  small boats', n)
    # sailing routes. ends: [name, dwell seconds] or empty = leaves the map
    bf = berth(-150, -505, 4.2, 13.6, 30); taken.append((bf[1], bf[2], 20)); bf2 = berth(-415, -498, 4.2, 13.6, 14); taken.append((bf2[1], bf2[2], 20)); print('  beffen quays', [round(float(v), 1) for v in bf + bf2])
    e1, e2 = berth(-240, -345, 10.4, 38, 40), berth(-95, -235, 10.4, 38, 60); taken += [(e1[1], e1[2], 26), (e2[1], e2[2], 26)]; print('  express quays', [round(float(v), 1) for v in e1 + e2])
    SHIP = {
        'beffen': ('beffen', [(bf[1], bf[2]), (-153, -497), (-172, -478), (-205, -484), (-265, -510), (-350, -531), (bf2[1] + 18, bf2[2] - 14), (bf2[1], bf2[2])], ['Bradbenken', 'Nykirkekaien']),
        'express1': ('expressboat', [(e1[1], e1[2]), (e1[1] - 12, e1[2] - 34), (-250, -430), (-376, -573), (-556, -737), (-712, -838), (-896, -917), (-1088, -950), (-1514, -1004), (-2440, -1064), (-3771, -956), (-4500, -860), (-5400, -430)], ['Strandkaiterminalen', '']),
        'express2': ('expressboat', [(e2[1], e2[2]), (e2[1] - 8, e2[2] - 34), (-190, -390), (-376, -585), (-556, -752), (-712, -852), (-880, -940), (-985, -1060), (-1238, -1365), (-1802, -2558), (-2271, -3605), (-2512, -4188), (-2886, -5398)], ['Strandkaiterminalen', '']),
        'askoy': ('carferry', [(-3100, -6100), (-2820, -5300), (-2440, -4188), (-2170, -3605), (-1750, -2700), (-1500, -1900), (-1700, -1350), (-2440, -1200), (-3771, -1080), (-4500, -980), (-5600, -500)], ['', '']),
        'sail1': ('sailboat', [(-1350, -1500), (-1000, -1650), (-1080, -2150), (-1400, -2650), (-1900, -2600), (-2000, -1900), (-1350, -1500)], None), 'sail2': ('sailboat', [(-1700, -500), (-1450, -150), (-1250, 200), (-1500, 60), (-1900, -300), (-2200, -700), (-1700, -500)], None),
        'fish1': ('fishingboat', [(-2600, -900), (-1900, -800), (-1300, -400), (-1080, 60), (-1230, 90), (-1500, -260), (-2100, -720), (-2700, -760), (-2600, -900)], None), 'fish2': ('fishingboat', [(-760, -1300), (-760, -1700), (-1050, -2350), (-1500, -3000), (-1800, -3000), (-1500, -2300), (-1050, -1700), (-760, -1300)], None),
        'motor1': ('motorboat', [(-820, -1060), (-1160, -1000), (-1370, -760), (-1330, -500), (-1500, -420), (-1650, -900), (-1200, -1250), (-820, -1060)], None)}
    for k, (spec, q, ends) in SHIP.items():
        q = np.array(q, float); loop = ends is None; t = np.r_[0, np.hypot(*np.diff(q, axis=0).T).cumsum()]; m = np.arange(0, t[-1], 6.) if loop else np.r_[np.arange(0, t[-1] - 2, 6.), t[-1]]; g = np.column_stack([np.interp(m, t, q[:, 0]), np.interp(m, t, q[:, 1])]); sg = 14 if spec == 'carferry' else 2 if spec == 'beffen' else 8
        n = min(sg * 4, len(g) - 1)   # odd reflection keeps the end points at their quays
        g = np.column_stack([gaussian_filter1d(g[:, j], sg, mode='wrap') if loop else gaussian_filter1d(np.pad(g[:, j], n, mode='reflect', reflect_type='odd'), sg)[n:-n] for j in (0, 1)]); inside = np.abs(g).max(axis=1) < 4090; mn = sd(g[inside, 0], g[inside, 1]).max(); g3 = np.column_stack([g[:, 0], np.zeros(len(g)), g[:, 1]])
        print('  ship', k, len(g) * 6, 'm, closest to land', round(-mn, 1)); out.append(dict(id=k, kind='ship', line=spec, dir=int(loop), p=flat(simplify(g3, .5)), h=round({'express1': e1[3], 'express2': e2[3], 'beffen': bf[3]}.get(k, 0), 3), **({'h2': round(bf2[3], 3)} if k == 'beffen' else {}), stops=[] if loop else [[ends[0], 0], [ends[1], 0]], tun=[]))
    write_json('routes.bin', out); print(os.path.getsize(os.path.join(OUT, 'routes.bin')))
