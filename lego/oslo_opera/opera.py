"""Oslo Opera House, 80 x 64 studs. x right, y to the back (y = 0 is the fjord side), levels in plates."""
from engine import *; import pickle, sys
BLACK, BLUE, WHITE, LBG, DBG, TAN, BROWN, NOUGAT, RED, YELLOW, GREEN, DBLUE = 0, 1, 15, 71, 72, 19, 70, 84, 4, 14, 2, 272
TCLEAR, TBLUE, TLBLUE, TBLACK = 47, 33, 43, 40
W, D = 80, 64; RL, RR, F0, F1 = (9, 27), (55, 75), 27, 55; Y0, YF, K = 18, 26, 9                # ramps left/right, foyer, first ramp row, foyer front, ramp rows
ROOF = 5 + 3 * K; rng = random.Random(7); sys.setrecursionlimit(9999)                          # 32 = level of the roof tiles
ex = lambda k: 67 + k; ox = lambda k: 17 - k                                 # outer end of ramp row k, right and left: the ramps flare out
kr = lambda y: min(max((y - Y0) // 3, 0), K - 1)
FR = {(x, y) for y in range(Y0, 46) for x in range(55, ex(kr(y)))}; FL = {(x, y) for y in range(Y0, 46) for x in range(ox(kr(y)), 27)}; WING = rect(9, 46, 75, 60); FOOT = FR | FL | WING
EDGE = {(x, y) for x, y in FOOT if any((x + a, y + b) not in FOOT | rect(27, 18, 55, 60) for a in (-1, 0, 1) for b in (-1, 0, 1))}
land = rect(6, 9, W, D); water = rect(0, 0, W, D) - land; ramps = FR | FL
# ---- base: two crossing plate layers -----------------------------------------------------------------------------------
fill(rect(0, 0, W, D), 0, BLACK, PLATE, 'base', only=[(16, 16)])
fill(water, 1, BLUE, PLATE, 'base', seed=2, only=[(8, 16), (6, 16), (6, 12), (4, 12), (8, 8), (6, 8), (4, 8), (2, 8), (4, 4), (2, 4), (2, 2), (1, 2), (1, 4), (1, 1)])
fill(land, 1, LBG, PLATE, 'base', seed=3, only=[(8, 16), (6, 16), (6, 12), (4, 12), (8, 8), (6, 8), (4, 8), (2, 8), (4, 4), (2, 4), (2, 2), (1, 2), (1, 4), (1, 1)])
# ---- height of the marble in front (top of the tiles) --------------------------------------------------------------------
def T(x, y):
    if x < 9 or x >= 75 or y >= 60 or (y >= Y0 and not F0 <= x < F1): return 4
    return 4 if y < 12 else 5 if y < 18 else 6 if y < 22 else 7
plaza = {(x, y) for x, y in land if (x, y) not in FOOT and not (F0 <= x < F1 and YF <= y < 60)}
# people stand on single studs left open between the tiles
def spot(cands, n, gap=2):
    out = []; c = sorted(cands); rng.shuffle(c)
    for q in c:
        if all(abs(q[0] - o[0]) + abs(q[1] - o[1]) >= gap for o in out): out.append(q)
        if len(out) == n: break
    return out
cafe = [(71, 20), (77, 22), (74, 25), (77, 29), (77, 34), (77, 39)]; stools = [(x - 1, y + 1) for x, y in cafe] + [(x + 2, y) for x, y in cafe] + [(x + 1, y - 1) for x, y in cafe]
crowd = spot({q for q in plaza if 10 <= q[1] < 25 and 8 < q[0] < 78 and T(*q) == T(q[0] - 1, q[1])}, 26, 5) + spot(rect(8, 19, 13, 27), 3, 3) + spot(rect(7, 24, 9, 58), 3, 6)
stand = set(crowd) | set(cafe) | set(stools)
# ---- plaza: bricks and plates under, marble tiles on top -----------------------------------------------------------------
deep = {q for q in plaza if T(*q) >= 6}; fill(deep, 2, WHITE, BRICK, 'plaza', seed=4)
fill({q for q in plaza if T(*q) in (4, 5) and not q[1] >= 60}, 2, WHITE, PLATE, 'plaza', seed=5); fill({q for q in plaza if q[1] >= 60}, 2, LBG, PLATE, 'plaza', seed=6)
fill({q for q in plaza if T(*q) == 5}, 3, WHITE, PLATE, 'plaza', seed=7); fill({q for q in plaza if T(*q) == 7}, 5, WHITE, PLATE, 'plaza', seed=8)
TS = [(1, 1), (1, 2), (1, 3), (1, 4), (2, 2), (2, 3), (2, 4), (1, 6)]
for t in (4, 5, 6, 7):
    cs = {q for q in plaza if T(*q) == t and q not in stand}; fill(cs, t - 1, lambda x, y: LBG if (x < 9 and y >= 40 or x >= 75 and y >= 40 or y >= 60) else WHITE, TILE, 'plaza', seed=10 + t, only=TS, along='x' if t > 4 else None)
# ---- foyer floor -------------------------------------------------------------------------------------------------------------
fl = rect(F0, YF, F1, 40); fill(ring(F0, YF, F1, 40) | rect(34, YF + 1, 36, 39) | rect(46, YF + 1, 48, 39), 2, LBG, BRICK, 'foyer', seed=1); fill(fl, 5, TAN, PLATE, 'foyer', seed=2)
wave = [0, 1, 2, 3, 2, 1, 0]; COLX = ((33, -1), (36, 1), (46, -1), (49, 1))
keep = {(x, 29) for x, d in COLX} | {(x, 38 - wave[(x - F0 - 1) // 4]) for x in range(F0 + 1, F1 - 1)}
fill({(x, y) for x, y in rect(F0 + 1, YF + 1, F1 - 1, 38) if (x, y) not in keep and y < 38 - wave[(x - F0 - 1) // 4]}, 6, TAN, TILE, 'foyer', seed=3, along='x')
# ---- plinth and walls under the two ramps and the back wing ---------------------------------------------------------------
side = lambda y0: {(RL[0], y) for y in range(y0, 60)} | {(RR[1] - 1, y) for y in range(y0, 60)}
back = {(x, 59) for x in range(RL[0], RR[1])}; piers = lambda y0, y1: rect(17, y0, 19, y1) | rect(65, y0, 67, y1)
cols = rect(30, 52, 32, 54) | rect(41, 52, 43, 54) | rect(52, 52, 54, 54) | rect(30, 44, 32, 46) | rect(52, 44, 54, 46) | rect(41, 44, 43, 46)
inner = lambda y0: {(RL[1] - 1, y) for y in range(y0, 46)} | {(RR[0], y) for y in range(y0, 46)}
colp = [(58, 25), (58, 31), (64, 25), (64, 31), (58, 37), (64, 37), (69, 40), (58, 43), (64, 43), (22, 25), (22, 31), (17, 26), (17, 32), (22, 37), (17, 37), (12, 40), (22, 43), (17, 43), (17, 52), (65, 52), (24, 49), (59, 49), (30, 48), (36, 48), (46, 48), (53, 50)] + [(x, y) for x in (30, 41, 52) for y in (44, 52)]            # 2x2 posts inside
front = {(x, y) for x, y in FR | FL if y < Y0 + 2}; fill((EDGE | front) - {(x + a, y + b) for x, y in colp for a in (0, 1) for b in (0, 1)}, 2, lambda x, y: BLACK if (x, y) in EDGE and kr(y) > 1 and y < 46 else WHITE, BRICK, 'walls', seed=3)
def win(x, y, j, wall):                                                                        # which bricks of the back wing are windows
    a = x if wall == 'back' else y; r = random.Random(j * 991 + a // 2 * 37 + len(wall)); return j in (1, 3, 5, 6) and r.random() < .62 and a % 8 not in (0, 1)
for x, y in colp: add('3003', LBG, x, y, 0, 2, 'walls')
for x in (RL[1] - 1, RR[0]):
    for y in (25, 31, 37, 43): add('3004', LBG, x, y, 90, 2, 'walls')
for j in range(K - 1):
    l = 5 + 3 * j; s0 = 22 + 3 * j
    under = {(x, y) for x, y in FOOT if y > s0 - 1 or (y == s0 - 1 and not (55 <= x < ex(j) or ox(j) <= x < 27))}; pc = {(x + a, y + b) for x, y in colp for a in (0, 1) for b in (0, 1)}
    def cw(x, y):
        if y == 59 and RL[0] < x < RR[1] - 1: return TBLACK if win(x, y, j, 'back') else LBG
        if y >= 46: return TBLACK if win(x, y, j, 'side') and y < 58 else LBG
        return WHITE if kr(y) == j + 1 else TBLACK                                             # white band right under the ramp edge
    A = (EDGE & under) - {q for q in pc if q in under}; g_ = {q for q in A if cw(*q) == TBLACK}; fill(g_, l, TBLACK, GLASS, 'walls', seed=j); fill(A - g_, l, cw, BRICK, 'walls', seed=j + 20, big=.5, only=[(1, 1), (1, 2), (1, 3), (1, 4), (1, 6)])
    for x, y in colp:
        if y >= s0: add('3003', cw(x, y) if {(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)} & EDGE and y < 45 else LBG, x, y, 0, l, 'walls')
    for x in (RL[1] - 1, RR[0]):                                                               # support along the foyer
        for y in (25, 31, 37, 43):
            if y >= s0: add('3004', LBG, x, y, 90, l, 'walls')
# ---- ramps: rows of 18 degree slopes, joints staggered ---------------------------------------------------------------------
for k in range(K):
    y, l = Y0 + 3 * k, 5 + 3 * k
    for x0, x1 in ((ox(k), 27), (55, ex(k))):
        x = x0
        while x < x1:
            if x1 - x == 1 or (k % 4 > 1 and x == x0): add('60477', WHITE, x, y, 0, l, 'ramps'); x += 1
            else: add('30363', WHITE, x, y, 0, l, 'ramps'); x += 2
# ---- foyer glass, leaning columns, oak wave wall ------------------------------------------------------------------------------
ramp_top = lambda y: 5 + 3 * ((y - Y0) // 3)
for t, (p, h_) in enumerate((('87544', 9), ('87544', 9), ('4864b', 6))):
    l = 6 + 9 * t
    for x in range(F0, F1, 2): add(p, TLBLUE, x, YF, 0, l, 'foyer')
    for x, r in ((F0, 90), (F1 - 1, 270)):
        for y in range(YF + 1, 45, 2):
            low = 2 if y >= 40 else l
            if ramp_top(y) < l + h_ - 1 or y < 32: 
                if y >= 40 and ramp_top(y) < l + h_ - 1 and not (x, y, l) in OCC and (x, y, l) not in TOP: pass
                add(p, TLBLUE, x, y, r, l, 'foyer')
            else:
                for m in range(h_ // 3): add('3004', LBG, x, y, 90, l + 3 * m, 'foyer')
add_low = [(x, y) for x in (F0, F1 - 1) for y in range(41, 45, 2)]
for x, y in add_low: add('3004', LBG, x, y, 90, 2, 'foyer'); add('3023b', LBG, x, y, 90, 5, 'foyer')
for x, d in COLX:                                                                             # leaning columns: an inverted and a normal slope move it one stud aside, foot and head both fixed
    add('3005', WHITE, x, 29, 0, 6, 'foyer'); l = 9
    for n in range(3): lo = min(x, x + d); add('3665a', WHITE, lo, 29, 270 if d > 0 else 90, l, 'foyer'); add('3040b', WHITE, lo, 29, 90 if d > 0 else 270, l + 3, 'foyer'); x += d; l += 6
    add('3005', WHITE, x, 29, 0, 27, 'foyer')
wave = [0, 1, 2, 3, 2, 1, 0]
for j in range(8):
    for n in range(7):
        x, y, l = F0 + 1 + 4 * n, 38 - wave[n], 6 + 3 * j; w_ = 4 if n < 6 else 2
        if j % 4 == 3 or w_ == 2:
            for q in range(0, w_, 2): add('3004', NOUGAT if (j + n) % 3 else BROWN, x + q, y, 0, l, 'foyer')
        elif (j + n) % 3 == 0: add('2877', BROWN, x, y, 0, l, 'foyer'); add('2877', BROWN, x + 2, y, 0, l, 'foyer')
        else: add('3010', NOUGAT, x, y, 0, l, 'foyer')
# ---- roof: white edge, two crossing plate layers, marble tiles -----------------------------------------------------------------
R1 = rect(26, 24, 56, 42) | rect(F0, 42, F1, 46) | rect(RL[0], 46, RR[1], 60); lip = rect(26, 24, 56, YF) | rect(26, YF, 27, 39) | rect(55, YF, 56, 39)
band = EDGE & WING; fill(lip, 29, WHITE, PLATE, 'roof', seed=1, only=[(1, 6), (1, 8), (1, 4), (2, 8), (2, 6), (2, 4), (1, 3), (1, 2), (1, 1), (2, 2)]); fill(band, 29, WHITE, PLATE, 'roof', seed=2)
for x, y in colp:
    if y >= 45 or 27 < x < 55: add('3022', WHITE, x, y, 0, 29, 'roof') if (x, y, 29) not in OCC and (x, y + 1, 29) not in OCC and (x, y, 29) in TOP else None
RP = [k for k in PLATE if k not in ((1, 10), (16, 16), (8, 16), (8, 8))]; fill(R1, 30, WHITE, PLATE, 'roof', seed=3, bridge=2.2, only=RP); fill(R1, 31, WHITE, PLATE, 'roof', seed=6, bridge=2.6, only=RP)
tw = rect(30, 38, 54, 54); plant = rect(14, 50, 24, 56); marble = (R1 | rect(RL[0], 45, RL[1], 46) | rect(RR[0], 45, RR[1], 46)) - tw - plant
rp = spot({q for q in marble if q[1] > 25 and q[1] < 59 and 10 < q[0] < 74 and not 29 < q[0] < 55}, 6, 9) + [(48, 27), (33, 30)]
fill(marble - set(rp), ROOF, WHITE, TILE, 'roof', seed=5, only=TS)
# ---- fly tower -------------------------------------------------------------------------------------------------------------------
TC = 8
for j in range(TC): fill(ring(30, 38, 54, 54) | rect(41, 45, 43, 47), ROOF + 3 * j, LBG, BRICK, 'tower', seed=40 + j, big=.55, only=[(1, 1), (1, 2), (1, 3), (1, 4), (1, 6), (2, 2)], bridge=.8)
top = ROOF + 3 * TC; fill(tw, top, LBG, PLATE, 'tower', seed=1); fill(tw, top + 1, LBG, PLATE, 'tower', seed=2, bridge=2.5)
masts = [(47, 52), (51, 43)]; box_ = rect(33, 47, 39, 51); fill(tw - set(masts) - box_, top + 2, LBG, TILE, 'tower', seed=3, only=TS)
for x, y in masts: add('3957a', DBG, x, y, 0, top + 2, 'tower')
fill(box_, top + 2, DBG, TILE, 'tower', seed=4, only=[(1, 2), (2, 2)])
fill(ring(14, 50, 24, 56), ROOF, LBG, BRICK, 'roof', seed=6); fill(plant, ROOF + 3, LBG, PLATE, 'roof', seed=7); fill(plant, ROOF + 4, LBG, TILE, 'roof', seed=8, only=TS)
# ---- life: people, cafe, boats, sculpture, water ------------------------------------------------------------------------------------
grey = lambda x, y: x < 9 and y >= 40 or x >= 75 and y >= 40 or y >= 60
def person(x, y, l): add('3024', LBG if l == 3 and grey(x, y) else WHITE, x, y, 0, l, 'people'); add('6141', rng.choice([RED, BLUE, YELLOW, GREEN, BLACK, DBG, DBLUE, RED]), x, y, 0, l + 1, 'people'); add('98138', rng.choice([78, 78, BROWN, 92]), x, y, 0, l + 2, 'people')
for q in crowd: person(*q, T(*q) - 1)
for q in rp: person(*q, ROOF)
for x, y in cafe: add('3024', WHITE, x, y, 0, 3, 'people'); add('3062b', WHITE, x, y, 0, 4, 'people'); add('3062b', WHITE, x, y, 0, 7, 'people'); add('3068b', WHITE, x, y, 0, 10, 'people')
for x, y in stools: add('6141', RED if y % 3 else BLACK, x, y, 0, 3, 'people'); add('98138', RED, x, y, 0, 4, 'people')
art = rect(18, 3, 21, 5); pole = (22, 6); buoy = (44, 4); boat = rect(56, 3, 62, 5)
fill(rect(18, 3, 21, 5), 2, WHITE, PLATE, 'water', only=[(2, 3)])
for (x, y, r, l) in ((18, 3, 0, 3), (19, 3, 90, 3), (20, 4, 180, 3), (18, 4, 270, 3)): add('54200', TCLEAR, x, y, r, l, 'water')
add('3005', TLBLUE, 19, 4, 0, 3, 'water'); add('54200', TCLEAR, 19, 4, 90, 6, 'water')
for z in range(3): add('3062b', YELLOW, *pole, 0, 2 + 3 * z, 'water')
add('6141', WHITE, *buoy, 0, 2, 'water'); add('98138', WHITE, *buoy, 0, 3, 'water')
add('3795', WHITE, 56, 3, 0, 2, 'water'); add('3020', BROWN, 57, 3, 0, 3, 'water') ; add('54200', WHITE, 56, 3, 90, 3, 'water'); add('54200', WHITE, 56, 4, 90, 3, 'water'); add('54200', WHITE, 61, 3, 270, 3, 'water'); add('54200', WHITE, 61, 4, 270, 3, 'water'); add('3004', TLBLUE, 58, 3, 90, 4, 'water') ; add('3069b', WHITE, 58, 3, 90, 7, 'water'); add('3069b', BROWN, 57, 3, 90, 4, 'water'); add('3068b', BROWN, 59, 3, 0, 4, 'water')
sea = water - art - boat - {pole, buoy}; fill(sea, 2, lambda x, y: TBLUE if (x * 7 + y * 13 + x * y) % 11 else 41, TILE, 'water', seed=9, only=[(1, 1), (1, 2), (1, 3), (1, 4), (2, 2), (2, 4)], along='x')
if __name__ == '__main__':
    comp, joints, clash = check(); print('PIECES', len(P), dict(collections.Counter(q['sec'] for q in P))); print('lumps', [len(c) for c in comp][:10], 'stud clashes', len(clash), 'joints', sum(joints.values()))
    for c in comp[1:12]: print('  loose', len(c), [(P[i]['p'], P[i]['sec'], P[i]['x'], P[i]['y'], P[i]['l']) for i in c][:4])
    print([(P[a]['p'], P[b]['p'], P[a]['x'], P[a]['y'], P[a]['l']) for a, b in clash[:8]]); pickle.dump(P, open('out/set.pkl', 'wb'))
    bare = collections.Counter((P[i]['sec'], P[i]['p'], q[2]) for q, i in TOP.items() if q not in OCC and all((q[0], q[1], z) not in OCC for z in range(q[2], q[2] + 60))); print('open studs seen from above', bare.most_common(9))
    print([q for q, i in TOP.items() if P[i]['sec'] == 'walls' and all((q[0], q[1], z) not in OCC for z in range(q[2], q[2] + 60))][:20])
