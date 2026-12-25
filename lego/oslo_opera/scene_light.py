"""Same scene file as ../dravens_blade/view/scene.py, but without what nobody can see: studs under solid pieces, tubes inside bricks, fully enclosed pieces."""
import json, base64, os, sys, numpy as np; sys.path.insert(0, '../dravens_blade'); from ldraw import flat, info
import engine as E; RECT = {*E.PLATE.values(), *E.TILE.values(), *E.BRICK.values(), '3027', '30363', '60477'}; TRANS = {33, 40, 41, 43, 47}
b64 = lambda a: base64.b64encode(np.asarray(a, '<f4').tobytes()).decode()
def light(ps, dst, studs=True):
    """studs=True: covered studs are left out, right for the finished model only"""
    occ = {(q['x'] + a, q['y'] + b, z): q['c'] not in TRANS for q in ps for a in range(q['w']) for b in range(q['d']) for z in range(q['l'], q['l'] + q['h'])}; keep = []; gone = 0
    for q in ps:
        n = q['p']; f = lambda dx, dy, dz: all(occ.get((q['x'] + a + dx, q['y'] + b + dy, q['l'] + z + dz)) or (0 <= a + dx < q['w'] and 0 <= b + dy < q['d'] and 0 <= z + dz < q['h']) for a in range(q['w']) for b in range(q['d']) for z in range(q['h']))
        if studs:
            if all(f(*d) for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1))) : gone += 1; continue
            if n in RECT and q['studs'] and all(occ.get((x, y, q['l'] + q['h'])) for x, y in q['studs']): n += '#'
        keep.append((n, q))
    names = sorted({n for n, _ in keep}); parts = []; tri = 0
    for n in names:
        p = n.rstrip('#'); T, _, L, _ = flat(p + '.dat'); v = T.reshape(-1, 3); lo, hi = v.min(0), v.max(0); c = (lo + hi) / 2; k = 1 - .5 / np.maximum(hi - lo, 1); i = info(p); y0 = i['y0']
        if p in RECT:                                                                          # nothing deeper than the shell
            B = i['outline'].bounds; ins = lambda t: (np.abs(t[..., 0]) < B[2] - 1.5) & (t[..., 2] > B[1] + 1.5) & (t[..., 2] < B[3] - 1.5) & (t[..., 1] > y0 + (.5 if p not in ('30363', '60477') else 21)) ; T = T[~ins(T).all(1)]; L = L[~ins(L).all(1)] if len(L) else L
        if n[-1] == '#': T = T[~(T[..., 1].min(1) < y0 - .1)]; L = L[~(L[..., 1].min(1) < y0 - .1)]
        tri += len(T); parts.append(dict(v=b64((T - c) * k + c), e=b64((L - c) * k + c)))
    keep.sort(key=lambda r: r[1].get('step', 0)); json.dump(dict(names=names, parts=parts, inst=[[names.index(n), q['c'], q.get('step', 0)] + [round(float(x), 4) for x in np.c_[q['R'], q['t']].ravel()] for n, q in keep]), open(dst, 'w')); print(dst, len(keep), 'pieces drawn,', gone, 'enclosed ones left out')
if __name__ == '__main__': import pickle; light(pickle.load(open('out/set.pkl', 'rb')), 'out/scene.json')
