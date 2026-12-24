"""Puts blade and stand together, checks everything, writes the LDraw file and part lists."""
import pickle, collections, sys, numpy as np, math
import build as B; from build import *; from ldraw import info, flat; from stand import stand
from scipy.spatial import cKDTree; from shapely import contains_xy
Q = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)
def rotm(r): c, s = math.cos(math.radians(r)), math.sin(math.radians(r)); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def world(q):
    """rotation and position (LDU) of a blade part in the upright model"""
    r = q['r']; x, y = q['x'], q['y']; t = B.G.get(q['g'])
    if t: a = math.radians(t[0]); x, y = t[1] + math.cos(a) * x - math.sin(a) * y, t[2] + math.sin(a) * x + math.cos(a) * y; r = r + t[0]
    return Q @ rotm(r), Q @ np.array([20 * x, -8 * q['l'] - info(q['p'])['y1'], -20 * y])
def assemble():
    M, G = pickle.load(open('out/model.pkl', 'rb')); B.G.update(G); B.M[:] = []; P = []
    for q in M: R_, t = world(q); P.append(dict(p=q['p'], c=q['c'], R=R_, t=t, g=q['g'], l=q['l']))
    S_, col, base = stand(); tiles(col, 0, 's', sizes=((1, 1), (1, 2), (1, 4), (2, 2), (2, 4)))
    for s in S_: P.append(dict(p=s['p'], c=s['c'], R=rotm(s['turn']), t=np.array(s['pos'], float), g='stand', l=0))
    for q in B.M: P.append(dict(p=q['p'], c=q['c'], R=rotm(q['r']), t=np.array([q['x'] * 20, base - 8, q['y'] * 20]), g='stand', l=0))
    return P
def cells_under(p):
    """stud holes under a part: cell middles in part space (LDU, x and z)"""
    o, st, f, _ = shape(p, 0); return [((a + .5 - f[0]) * 20, -(b + .5 - f[1]) * 20) for a, b in local(p, 0)[1]]
def check(P):
    st, sd, si, hp, hd, hi = [], [], [], [], [], []
    for i, q in enumerate(P):
        T, C, L, S = flat(q['p'] + '.dat')
        for s in S:
            if q['p'] == '6091' or (s[4] < -.9 and abs(s[1] - info(q['p'])['y0']) > .5): continue
            if s[4] > .5: continue
            st.append(q['R'] @ np.array(s[:3]) + q['t']); sd.append(q['R'] @ np.array(s[3:])); si.append(i)
        if q['p'] == '3679': continue
        for x, z in cells_under(q['p']): hp.append(q['R'] @ np.array([x, info(q['p'])['y1'], z]) + q['t']); hd.append(q['R'] @ np.array([0, 1, 0])); hi.append(i)
    st, sd, hp, hd = map(np.array, (st, sd, hp, hd)); tr = cKDTree(hp); link = collections.Counter(); used = set()
    for k, (p, d) in enumerate(zip(st, sd)):
        for j in tr.query_ball_point(p, .6):
            if d @ hd[j] < -.99 and hi[j] != si[k]: link[(si[k], hi[j])] += 1; used.add(k)
    par = list(range(len(P)))
    def f(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for a, b in link: par[f(a)] = f(b)
    tt = [i for i, q in enumerate(P) if q['p'] in ('3680', '3679')]                           # turntable halves click together
    for i in tt:
        for j in tt:
            if i < j and np.allclose(P[i]['t'], P[j]['t'], atol=.1): par[f(i)] = f(j)
    comp = collections.defaultdict(list); [comp[f(i)].append(i) for i in range(len(P))]; comp = sorted(comp.values(), key=len, reverse=True)
    # overlaps: boxes made of outline x height, for parts standing the same way up
    hit = []; pr = []
    for q in P:
        up = q['R'] @ np.array([0, 1, 0]); i_ = info(q['p']); o = i_['outline']; A = q['R']
        e1, e2 = (np.array([1, 0, 0]), np.array([0, 1, 0])) if abs(up[2]) > .9 else (np.array([1, 0, 0]), np.array([0, 0, 1])); ex, ez = A @ [1, 0, 0], A @ [0, 0, 1]
        pl = affinity.affine_transform(o, [ex @ e1, ez @ e1, ex @ e2, ez @ e2, q['t'] @ e1, q['t'] @ e2]); h0 = (A @ [0, i_['y0'], 0] + q['t']) @ up; h1 = (A @ [0, i_['y1'], 0] + q['t']) @ up
        pr.append((abs(up[2]) > .9, pl.buffer(-.25), min(h0, h1), max(h0, h1)))
    from shapely.strtree import STRtree; tree = STRtree([p[1] for p in pr])
    for i, (k, pl, a, b) in enumerate(pr):
        for j in tree.query(pl):
            if j > i and pr[j][0] == k and min(b, pr[j][3]) - max(a, pr[j][2]) > .5 and {P[i]['p'], P[j]['p']} != {'3680', '3679'}:
                ar = pl.intersection(pr[j][1]).area
                if ar > 2: hit.append((i, int(j), round(ar)))
    clash = []                                                                                # studs that poke into a part without a hole for them
    inv = [(q['R'].T, q['t']) for q in P]
    for k in range(len(st)):
        if k in used: continue
        v = st[k] + sd[k] * 2
        for i, q in enumerate(P):
            if i == si[k] or np.linalg.norm(q['t'] - v) > 260: continue
            w = inv[i][0] @ (v - inv[i][1]); i_ = info(q['p'])
            if i_['y0'] + .3 < w[1] < i_['y1'] - .3 and i_['outline'].distance(Point(w[0], w[2])) < 5: clash.append((si[k], i))
    clash = [c for c in clash if P[c[1]]['p'] not in ('35787', '22385', '27507')]                # checked on the real geometry: these tiles are hollow over every stud
    return comp, link, hit, clash, len(st) - len(used)
VOL = {}
def mass(p):
    """grams, from part volume (approx.: 45% of the outline block is plastic)"""
    i = info(p); return i['outline'].area * (i['y1'] - i['y0']) * .4 ** 3 * 1e-3 * 1.05 * (.62 if i['y1'] - i['y0'] < 9 else .4)
if __name__ == '__main__':
    P = assemble(); comp, link, hit, clash, bare = check(P); ds = lambda i: f"{P[i]['p']}/{P[i]['c']}/{P[i]['g']}/L{P[i]['l']}@({P[i]['t'][0] / 20:.1f},{P[i]['t'][1] / 20:.1f})"
    print('PIECES', len(P), '| groups', {g: sum(q['g'] == g for q in P) for g in dict.fromkeys(q['g'] for q in P)}); print('kinds', len({q['p'] for q in P}), 'part+colour lots', len({(q['p'], q['c']) for q in P}))
    print('connected lumps:', [len(c) for c in comp][:12]); [print('  loose:', [ds(i) for i in c][:5]) for c in comp[1:14]]
    print('overlaps', len(hit)); [print('  ', ds(a), ds(b), r) for a, b, r in hit[:14]]
    print('stud clashes', len(clash)); [print('  ', ds(a), ds(b)) for a, b in clash[:14]]; print('bare studs', bare)
    m = np.array([mass(q['p']) for q in P]); cg = sum(a * (q['R'] @ np.array([*np.array(info(q['p'])['outline'].centroid.coords[0])[[0]], (info(q['p'])['y0'] + info(q['p'])['y1']) / 2, info(q['p'])['outline'].centroid.y]) + q['t']) for a, q in zip(m, P)) / m.sum()
    print('mass about %.0f g, centre of gravity x %.1f z %.1f studs; base x +-8, z +-8' % (m.sum(), cg[0] / 20, cg[2] / 20)); pickle.dump(P, open('out/set.pkl', 'wb'))
