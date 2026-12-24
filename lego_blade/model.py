"""The blade, level by level. Run: python3 model.py  -> out/model.pkl"""
from build import *
import build as B, time, json
t0 = time.time(); TS = ((1, 1), (1, 2), (2, 2))
ST_ = unary_union([SHAFT, STRAP]); NOROUND = ['43722', '43723', '24307', '24299', '26601', '2450', '41769', '41770']
taken = lambda c, l: any(q['l'] <= l < q['l'] + hgt(q) and poly(q).intersection(box(c[0] + .05, c[1] + .05, c[0] + .95, c[1] + .95)).area > .01 for q in M)
def slope(p, c, x, y, d, l, g_):                                                              # d = way the low side looks: 0 right, 1 down, 2 left, 3 up
    return put(p, c, x, y, (d * 90 - 90) % 360, l, g_)
def tooth(c, x, y, d, l, g_):                                                                 # 1x1 plate with a tooth; x, y = middle of the 1x1
    r = (d * 90 - 90) % 360; return put('49668', c, x, y, r, l, g_)
lab = np.zeros((H, W), int); edge = mask(O) & ~mask(O.buffer(-.7)); sm = mask(STEEL, .05); lab[edge & sm] = 1; lab[edge & ~sm] = 2
def col01(q):
    a = poly(q).area; return LBG if share(q, STEEL) > .3 * a and share(q, STEEL.difference(O.buffer(-1))) > .15 else DBG if share(q, ST_) > .5 * a else BLACK
RT = unary_union([ann(3.05, 7.2), box(-1, -4, 1, 4)]).difference(box(-4, -9, 1, -5)); BL = O.union(box(-4, -7, 1, -5))
# ---- levels 0 and 1: two plate layers with the whole outline -----------------------------------------------------------
put('3034', BLACK, 0, 0, 90, 0, 'ring')
put('3710', LBG, 9, -17.5, 0, 0, 'blade'); put('41770', LBG, 14, -50, 270, 0, 'blade'); put('3460', LBG, 8, -49.5, 0, 0, 'blade')
layer(0, RT, PS + NOROUND, BLACK, 'ring', secs=12); layer(0, BL, PL + WE, col01, 'blade', cuts=(-42, -29, -16), labels=lab, secs=20)
put('2445', BLACK, 0, -6, 90, 1, 'ring'); put('3795', BLACK, 0, 3, 90, 1, 'ring')
for y in (-.5, .5): tooth(WHITE, 3.5, y, 2, 1, 'ring')
tooth(WHITE, 10.5, -17.5, 0, 1, 'blade'); tooth(WHITE, 15.5, -49.5, 0, 1, 'blade'); tooth(WHITE, -15.5, -44.5, 2, 1, 'blade')
put('3666', LBG, 12, -49.5, 0, 1, 'blade'); put('3460', LBG, -11, -45.5, 0, 1, 'blade')          # long plates that carry the two tips
layer(1, RT, PS + NOROUND, BLACK, 'ring', secs=12, tie=True); layer(1, BL, PL + WE, col01, 'blade', cuts=(-46, -36, -23), labels=lab, secs=20, tie=True)
print('levels 0-1:', len(M), '%.0fs' % (time.time() - t0), flush=True)
# ---- level 2: white slopes as the ground edge, turntables for the ring spikes ---------------------------------------------
from ortools.sat.python import cp_model
D4 = [(1, 0), (0, 1), (-1, 0), (0, -1)]
def edge_slopes(region, outer, c, l, g_, two=True, avoid=(), skip=None):
    """slopes on every free stud of a region, low side towards the outer line"""
    free = {q for q in top_studs(l) if region(*q) and q not in avoid and not taken(q, l)}; b = outer.boundary; m = cp_model.CpModel(); at = {}; cand = []; used = [poly(q) for q in M if q['l'] <= l < q['l'] + hgt(q)]
    def score(x, y, d): p = b.interpolate(b.project(Point(x + .5, y + .5))); vx, vy = p.x - x - .5, p.y - y - .5; n = math.hypot(vx, vy) + 1e-6; return (vx * D4[d][0] + vy * D4[d][1]) / n
    for (x, y) in free:
        for d in range(4):
            dx, dy = D4[d]; s = score(x, y, d)
            if s < .6: continue
            tx, ty = abs(dy), abs(dx); q = (x + tx, y + ty); cand.append(([(x, y)], '54200', x + .5, y + .5, d, 100 * s))
            if q in free and score(*q, d) > .6: cand.append(([(x, y), q], '85984', x + .5 + tx / 2, y + .5 + ty / 2, d, 100 * (s + score(*q, d)) + 12))
            o = (x + dx, y + dy)
            if two and box(o[0], o[1], o[0] + 1, o[1] + 1).difference(outer).area < .35 and not any(u.intersection(box(o[0] + .02, o[1] + .02, o[0] + .98, o[1] + .98)).area > .01 for u in used):
                cand.append(([(x, y), o], '11477', x + .5 + dx / 2, y + .5 + dy / 2, d, 100 * s + (95 if o in free else 30)))
    V = [m.NewBoolVar('') for _ in cand]
    for v, k in zip(V, cand):
        for q in k[0]: at.setdefault(q, []).append(v)
    for v in at.values(): m.AddAtMostOne(v)
    m.Maximize(sum(int(k[5]) * v for v, k in zip(V, cand))); sv = cp_model.CpSolver(); sv.parameters.max_time_in_seconds = 6; sv.parameters.num_workers = 4; sv.parameters.random_seed = 1; sv.Solve(m)
    for v, k in zip(V, cand):
        if sv.Value(v): slope(k[1], c, k[2], k[3], k[4], l, g_)
hub_cells = set(); CELL = lambda x, y: box(x, y, x + 1, y + 1)
steel = lambda x, y: STEEL.intersection(CELL(x, y)).area > max(.5, CORE.intersection(CELL(x, y)).area)
for (x, y) in [(2, -46), (2, -44), (2, -42)]:                                                 # splinters on the hollow side
    k = [a for a in (x, x - 1) if (a, y) in top_studs(2)]
    if k: tooth(WHITE, k[0] + .5, y + .5, 0, 2, 'blade')
edge_slopes(steel, O, WHITE, 2, 'blade')
n2 = len(M); print('edge slopes:', sum(q['l'] == 2 for q in M))
# ---- levels 2 and 3: body plates ------------------------------------------------------------------------------------------
FA = [(-10.5, -37.5), (-8.5, -32.5), (-6.5, -27.5)]; ANG = math.degrees(math.atan2(3, -4))     # feathers: 3-4-5 triangle, two studs 5 apart
SP = [(-8, -40), (-6, -35), (-4, -30)]                                                        # spearheads, top left corner
cellsof = lambda pg, f=.5: {(x, y) for x in range(-18, 18) for y in range(-55, 9) if pg.intersection(CELL(x, y)).area > f}
coreC = {q for q in cellsof(CORE, .35) if not steel(*q)}; low = box(-3, -60, 20, -5).union(box(-20, -60, 20, -24))
UP = unary_union([CELL(*q) for q in coreC] + [ST_.intersection(low), HUB]).buffer(.001).intersection(O.buffer(.02))
colU = lambda q: DBG if share(q, ST_) > .5 * poly(q).area else BLACK
layer(2, UP, PL + WE, colU, 'blade', cuts=(-44, -31, -20), secs=16, costs={w: .6 for w in WE})
for y in range(-22, -11, 2):                                                                  # saw teeth
    if (-4, y) in top_studs(2): slope('54200', DBG, -3.5, y + .5, 2, 2, 'blade')
layer(3, UP, PL + WE, colU, 'blade', cuts=(-39, -26), secs=16, max_out=.3, costs={w: .9 for w in WE})
print('levels 2-3:', len(M), '%.0fs' % (time.time() - t0), flush=True)
# ---- level 4: tiles with the silver line pattern; plates where something is built on top ------------------------------------
own = top_studs(4); sup = set()
ARM = [affinity.translate(affinity.rotate(box(-5.5, -.5, 2.5, .5), ANG, origin=(0, 0)), ax, ay) for ax, ay in FA]
for i, (sx, sy) in enumerate(SP):
    for dx, dy in [(2, 0), (3, 0), (1, 1), (2, 1)]:
        q = (sx + dx, sy + dy)
        if q in own and all(a.intersection(CELL(*q)).area < .003 for a in ARM): sup.add(q)
pins = {(math.floor(ax + dx), math.floor(ay + dy)) for ax, ay in FA for dx, dy in ((0, 0), (4, -3))}; assert pins <= set(own), pins - set(own)
for x, y in pins: put('6141', BLACK, x + .5, y + .5, 0, 4, 'blade')
shC = {q for q in own if SHAFT.intersection(CELL(*q)).area > .5}; stC = {q for q in own if q[1] < -40 and STRAP.intersection(CELL(*q)).area > .5 and all(a.intersection(CELL(*q)).area < .003 for a in ARM)}
PAT = {}
for r_, row in enumerate(open('pattern.txt').read().split('\n')):
    for k, ch in enumerate(row):
        if ch in '#.t=': PAT[(k - 18, r_ - 54)] = ch
hubC = cellsof(HUB, .6); col = {}
for q in own:
    if q in pins or q in sup or q in shC or q in stC: continue
    ch = PAT.get(q, '.'); col[q] = BLACK if q in hubC else LBG if ch in '#=' else DBG if STRAP.intersection(CELL(*q)).area > .5 else BLACK
layer(4, unary_union([CELL(*q) for q in sup]), ['3024', '3023b', '3623', '2420'], BLACK, 'blade', secs=5, need_full=True, cost=.1)
layer(4, unary_union([CELL(*q) for q in shC | stC]), PS, DBG, 'blade', secs=8, need_full=True)
rimC = {c for c in own if c in col and all(a.intersection(CELL(*c)).area < .003 for a in ARM) and c not in stC and not STRAP.intersection(CELL(*c)).area > .5 and c not in hubC and any((c[0] + a, c[1] + b) not in own for a, b in D4)}
edge_slopes(lambda x, y: (x, y) in rimC, unary_union([CELL(*c).buffer(.001) for c in own]), BLACK, 4, 'blade', two=False)      # chiselled edge of the black core
col = {c: v for c, v in col.items() if not taken(c, 4)}
tiles(col, 4, 'blade', sizes=TS)
print('level 4:', len(M), '%.0fs' % (time.time() - t0), flush=True)
# ---- clamps with silver spearheads ------------------------------------------------------------------------------------------
for i, (sx, sy) in enumerate(SP):
    c3 = {(sx + a, sy + b) for a, b in ((2, 0), (3, 0), (1, 1), (2, 1))} & sup; print('clamp', i + 1, 'stands on', len(c3), 'studs')
    for l in (5, 6): layer(l, unary_union([CELL(*q) for q in c3]), ['3024', '3023b'] if l == 5 else ['3024', '3023b', '2420'], BLACK, 'blade', secs=3, need_full=True)
    g_ = 'blade'
    put('3623', WHITE, sx + 1.5, sy + .5, 0, 7, g_); tooth(WHITE, sx + 3.5, sy + .5, 0, 7, g_)
    put('43722', WHITE, sx + 1.5, sy + 2, 270, 7, g_)
    slope('85984', WHITE, sx + 1, sy + .5, 3, 8, g_); slope('85984', WHITE, sx + 3, sy + .5, 3, 8, g_)
    put('35787', BLACK, sx + 1, sy + 2, 90, 8, g_); slope('54200', WHITE, sx + 2.5, sy + 1.5, 1, 8, g_)
# ---- feathers: each arm sits on two studs, 5 apart, at 36.87 degrees (3-4-5 triangle) -------------------------------------
def free_studs(g_, l):
    d = {c for q in M if q['g'] == g_ and q['l'] + hgt(q) == l for c in studs(q)}
    return {c for c in d if not any(q['g'] == g_ and q['l'] <= l < q['l'] + hgt(q) and affinity.translate(shape(q['p'], q['r'])[0], q['x'], q['y']).intersection(box(c[0] + .1, c[1] + .1, c[0] + .9, c[1] + .9)).area > .01 for q in M)}
def feather(n, big):
    g_ = f'feather{n}'; ax, ay = FA[n - 1]; w = math.radians(ANG); G[g_] = (ANG, ax - .5 * (math.cos(w) - math.sin(w)), ay - .5 * (math.sin(w) + math.cos(w)))
    P = lambda p, c, u, v, r, l: put(p, c, u + .5, v + .5, r, l, g_)                          # u along the feather, v across; anchor studs at u = 0 and -5
    P('3460', BLACK, -1.5, 0, 0, 5); P('3020', DBG, 4.5, .5, 0, 5); P('2450', DBG, 2, 1, 90, 6)
    P('47398' if big else '54383', DBG, 9.5 if big else 6.5, 1, 270, 6); e = 15 if big else 9
    P('3666', BLACK, 3.5, 0, 0, 7); P('6636', LBG, 3.5, 0, 0, 8); tooth(DBG, e + .5, .5, 0, 7, g_)
    P('2412b', LBG, -.5, 0, 0, 6); P('98138', WHITE, -2, 0, 0, 6)
    for q in sorted(free_studs(g_, 7)):                                                       # barbs along the outer edge
        if q[1] > 0 and (q[0], q[1] + 1) not in free_studs(g_, 7): put('54200', DBG, q[0] + .5, q[1] + .5, 0, 7, g_)
    c = {q: BLACK if q[1] == 0 else DBG for q in free_studs(g_, 7)}; tiles(c, 7, g_, sizes=((1, 1), (1, 2), (1, 3), (1, 4)))
for n in (1, 2, 3): feather(n, n < 3)
# ---- ring: turntables, silver band, dark band, outer slopes; spikes; grip -------------------------------------------------------
layer(2, unary_union([ann(3.05, 7.2), box(-1, -4, 1, 4)]).difference(box(-9, -9, 1, -5)), PS + NOROUND, BLACK, 'ring', secs=10, costs={w: .5 for w in NOROUND})
for n, (x, y, w) in enumerate(SPIKES, 1):
    g_ = f'spike{n}'; G[g_] = (w, x, y); put('3680', BLACK, x, y, 0, 3, 'ring'); put('3679', BLACK, 0, 0, 0, 3, g_)
    put('3020', BLACK, 1, 0, 0, 4, g_); put('3068b', DBG, 0, 0, 0, 5, g_); put('41770', WHITE, 3, -1, 270, 5, g_); put('41769', WHITE, 3, 1, 270, 5, g_)
    put('22385', BLACK, 2.5, 0, 270, 6, g_); put('15573', WHITE, 4.5, 0, 90, 6, g_); tooth(WHITE, 4.5, 0, 0, 7, g_)
put('27507', WHITE, 0, 0, 270, 3, 'ring'); put('27507', WHITE, 0, 0, 0, 3, 'ring')
for k in range(1, 5): put('6091', BLACK if k % 2 else DBG, .5, k - 2.5, 90, 3, 'ring')
RC = C0.buffer(7.3, 32); inR = lambda x, y: 5.2 < math.hypot(x + .5, y + .5) < 8 and y >= -8 and not (y < -5 and x < 1)
bodies = [poly(q) for q in M if q['g'].startswith('spike') and q['l'] == 4]
near = {(x, y) for x in range(-8, 9) for y in range(-9, 9) if any(b.intersection(CELL(x, y)).area > .002 for b in bodies)}
busy = {c for c in top_studs(3) if c[1] >= -8 and taken(c, 3)}
edge_slopes(lambda x, y: inR(x, y), RC, DBG, 3, 'ring', two=False, avoid=near | busy)
rest = {c: WHITE if 2.9 < math.hypot(c[0] + .5, c[1] + .5) < 4.1 else BLACK for c in top_studs(3) if c[1] >= -8 and not (c[1] < -5 and c[0] < 1) and not taken(c, 3) and not (abs(c[0] + .5) < 1 and abs(c[1] + .5) < 3)}
tiles(rest, 3, 'ring', sizes=((1, 1), (1, 2), (1, 3), (1, 4), (2, 2)))
# ---- level 5: top of the handle -------------------------------------------------------------------------------------------------
RIDGE = {(x, y) for x in (-2, -1) for y in range(-25, -13)}; own5 = {c for c in top_studs(5) if (c in shC or c in stC) and not taken(c, 5)}; col = {}
layer(5, unary_union([CELL(*c) for c in RIDGE & own5]), ['3020', '3022', '3021', '3795'], DBG, 'blade', secs=4, need_full=True)
for y in range(-24, -12, 2): slope('85984', DBG, -1.5, y, 2, 6, 'blade'); slope('85984', LBG, -.5, y, 0, 6, 'blade')
for x in (-2, -1): slope('54200', LBG if x == -1 else DBG, x + .5, -24.5 - .0, 3, 6, 'blade') if False else None
own5 = {c for c in own5 if not taken(c, 5)}
for x, y in own5: col[(x, y)] = LBG if (x, y) in stC or (x + 1, y) not in own5 | RIDGE and y < -13 else DBG
for x in (-2, -1):
    if all((x, y) in col for y in (-10, -9)): put('2412b', BLACK, x + .5, -9, 90, 5, 'blade'); col.pop((x, -10)); col.pop((x, -9))
tiles(col, 5, 'blade', sizes=TS)
print('blade:', len(M), '%.0fs' % (time.time() - t0), flush=True)
if __name__ == '__main__': pickle.dump((M, G), open('out/model.pkl', 'wb'))
