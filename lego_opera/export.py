"""Building order with checks, strength, LDraw file, part lists."""
import pickle, csv, math, collections, os, networkx as nx, numpy as np, opera as O
from engine import P, OCC, TOP, check, info
NAME = {0: 'Black', 1: 'Blue', 2: 'Green', 4: 'Red', 14: 'Yellow', 15: 'White', 19: 'Tan', 70: 'Reddish Brown', 71: 'Light Bluish Gray', 72: 'Dark Bluish Gray', 78: 'Light Nougat', 84: 'Medium Nougat', 92: 'Nougat', 272: 'Dark Blue', 33: 'Trans-Dark Blue', 40: 'Trans-Black', 41: 'Trans-Medium Blue', 43: 'Trans-Light Blue', 47: 'Trans-Clear'}
BL = {0: 11, 1: 7, 2: 6, 4: 5, 14: 3, 15: 1, 19: 2, 70: 88, 71: 86, 72: 85, 78: 90, 84: 150, 92: 28, 272: 63, 33: 14, 40: 13, 41: 74, 43: 15, 47: 12}; BLID = {'3023b': '3023', '6141': '4073', '3040b': '3040', '3665a': '3665'}
comp, joints, clash = check(); assert len(comp) == 1 and not clash and len(P) <= 3000
nb = collections.defaultdict(set); [(nb[a].add(b), nb[b].add(a)) for a, b in joints]
# ---- order ----------------------------------------------------------------------------------------------------------------
PH = [('base', 'Part 1 · Base', ('base',), 14), ('water', 'Part 2 · Fjord', ('water',), 50), ('plaza', 'Part 3 · Marble plaza', ('plaza',), 48), ('foyer', 'Part 4 · Foyer', ('foyer',), 26), ('walls', 'Part 5 · Walls and sloping roofs', ('walls', 'ramps'), 30), ('roof', 'Part 6 · Roof', ('roof',), 30), ('tower', 'Part 7 · Fly tower', ('tower',), 26), ('people', 'Part 8 · People and café', ('people',), 60)]
steps = []; placed = set(); below = []
for i, q in enumerate(P): q['i'] = i
def cut(ix, n):
    ix = sorted(ix, key=lambda i: ((P[i]['x'] + P[i]['w'] / 2) // 9 if len(ix) > 2 * n else 0, P[i]['y'], P[i]['x'])); return [list(map(int, c)) for c in np.array_split(ix, max(1, round(len(ix) / n)))]
for id_, title, secs, n in PH:
    ix = [i for i, q in enumerate(P) if q['sec'] in secs]; lip = [i for i in ix if P[i]['sec'] == 'roof' and P[i]['l'] == 29 and not any(P[j]['l'] < 29 for j in nb[i])]
    if id_ == 'people': gr = [ix]                                                             # whole little towers, not level by level
    else:
        gr = [[i for i in ix if P[i]['l'] == l and i not in lip] for l in sorted({P[i]['l'] for i in ix})]; gr = [g for g in gr if g]
        if id_ == 'roof': gr.insert(1 + max(k for k, g in enumerate(gr) if P[g[0]]['l'] == 30), lip)
        if id_ != 'base':                                                                     # join thin levels into one step
            m = [gr[0]]
            for g in gr[1:]:
                if len(m[-1]) + len(g) <= n and g is not lip and m[-1] is not lip: m[-1] = m[-1] + g
                else: m.append(g)
            gr = m
    for g in gr:
        cs = cut(g, n) if len({P[i]['l'] for i in g}) == 1 or id_ != 'people' and len(g) > n * 1.4 else [sorted(g, key=lambda i: P[i]['l'])]
        if id_ == 'people': t = collections.defaultdict(list); [t[P[i]['x'] // 20].append(i) for i in g]; cs = [sorted(v, key=lambda i: P[i]['l']) for k, v in sorted(t.items())]
        steps += [(id_, title, 'from below' if g is lip else '', c) for c in cs]
bad = []
for _, _, note, c in steps:
    for i in sorted(c, key=lambda i: P[i]['l'] if not note else 0):
        q = P[i]; cells = [(q['x'] + a, q['y'] + b) for a in range(q['w']) for b in range(q['d'])]
        if q['l'] and not nb[i] & placed: bad.append(('nothing to hold on to', q['p'], q['sec'], q['x'], q['y'], q['l']))
        if not note and any(OCC.get((*xy, z)) in placed for xy in cells for z in range(q['l'] + q['h'], 70)): bad.append(('closed from above', q['p'], q['sec'], q['x'], q['y'], q['l']))
        placed.add(i)
assert sorted(i for s in steps for i in s[3]) == list(range(len(P))); print('steps', len(steps), dict(collections.Counter(s[0] for s in steps)), 'biggest', max(len(s[3]) for s in steps)); print('order problems', len(bad), bad[:10])
# ---- strength ---------------------------------------------------------------------------------------------------------------
g = nx.Graph(); g.add_nodes_from(range(len(P)))
for (a, b), n in joints.items(): g.add_edge(a, b, w=n + (g.edges[a, b]['w'] if g.has_edge(a, b) else 0))
weak = []
for a, b in nx.bridges(g):
    if g.edges[a, b]['w'] > 1: continue
    h = g.copy(); h.remove_edge(a, b); s = nx.node_connected_component(h, a); s = s if len(s) < len(P) / 2 else nx.node_connected_component(h, b)
    if len(s) > 2: weak.append((len(s), sorted({P[i]['sec'] for i in s}), P[a]['x'], P[a]['y'], P[a]['l']))
print('lumps of 3+ pieces on one stud:', len(weak), collections.Counter((w[0], *w[1]) for w in weak)); mass = lambda q: info(q['p'])['outline'].area * (info(q['p'])['y1'] - info(q['p'])['y0']) * .4 ** 3 * 1e-3 * 1.05 * (.62 if q['h'] == 1 else .4)
print('studs gripped', sum(joints.values()), '| about %.1f kg' % (sum(map(mass, P)) / 1000), '| size cm', O.W * .8, O.D * .8, round(max(q['l'] + q['h'] for q in P) * .32, 1))
pickle.dump(dict(P=P, steps=steps), open('out/steps.pkl', 'wb'))
# ---- LDraw --------------------------------------------------------------------------------------------------------------------
num = lambda v: ('%.3f' % (v + 0.0)).rstrip('0').rstrip('.') if abs(v) > 5e-4 else '0'; ln = lambda c, R, t, f: ' '.join(['1', str(c)] + [num(v) for v in list(t) + list(R.ravel())] + [f])
def head(f, t): return [f'0 FILE {f}', f'0 {t}', f'0 Name: {f}', '0 Author: fan-made design', '']
out = head('oslo_opera.ldr', f'Oslo Opera House, {len(P)} pieces (fan-made, not an official LEGO set)')
for id_, title, *_ in PH: out += [ln(16, np.eye(3), [0, 0, 0], id_ + '.ldr'), '0 STEP']
for id_, title, *_ in PH:
    out += ['0 NOFILE', ''] + head(id_ + '.ldr', title.replace('·', '-').replace('é', 'e'))
    for s in steps:
        if s[0] == id_: out += [ln(P[i]['c'], P[i]['R'], P[i]['t'], P[i]['p'] + '.dat') for i in s[3]] + ['0 STEP']
open('release/oslo_opera.mpd', 'w').write('\r\n'.join(out + ['0 NOFILE', '']))
lots = collections.Counter((q['p'], q['c']) for q in P); rows = sorted(lots.items(), key=lambda r: (NAME[r[0][1]], info(r[0][0])['title'], r[0][0])); w = csv.writer(open('release/parts_list.csv', 'w', newline='')); w.writerow(['Part', 'Name', 'Color', 'Quantity']); [w.writerow([p, ' '.join(info(p)['title'].split()), NAME[c], n]) for (p, c), n in rows]
open('release/bricklink_wanted_list.xml', 'w').write('\n'.join(['<INVENTORY>'] + [f' <ITEM><ITEMTYPE>P</ITEMTYPE><ITEMID>{BLID.get(p, p)}</ITEMID><COLOR>{BL[c]}</COLOR><MINQTY>{n}</MINQTY></ITEM>' for (p, c), n in rows] + ['</INVENTORY>'])); print(len(rows), 'lots', sum(lots.values()), 'pieces', dict(collections.Counter(NAME[q['c']] for q in P)))
