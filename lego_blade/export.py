"""Building steps, LDraw file, part lists, strength notes, and the scenes for the instruction pictures."""
import pickle, collections, csv, math, os, numpy as np, networkx as nx
import finish as F, build as B; from finish import Q, rotm, check, mass; from ldraw import info
NAME = {0: 'Black', 15: 'White', 71: 'Light Bluish Gray', 72: 'Dark Bluish Gray'}; BL = {0: 11, 15: 1, 71: 86, 72: 85}
BLID = {'3023b': '3023', '4589': '4589b', '6141': '4073', '3040b': '3040', '2412b': '2412b'}
os.makedirs('release', exist_ok=True); P = F.assemble(); comp, link, hit, clash, bare = check(P); assert len(comp) == 1 and not hit and not clash and len(P) <= 1000
# ---- how firmly do things hold: smallest number of studs between any piece group and the rest
g = nx.Graph(); g.add_nodes_from(range(len(P)))
for (a, b), n in link.items(): g.add_edge(a, b, w=n + (g.edges[a, b]['w'] if g.has_edge(a, b) else 0))
for i, q in enumerate(P):
    for j in range(i): 
        if {q['p'], P[j]['p']} == {'3680', '3679'} and np.allclose(q['t'], P[j]['t'], atol=.1): g.add_edge(i, j, w=9)
weak = []
for a, b in nx.bridges(g):
    h = g.copy(); h.remove_edge(a, b); s = nx.node_connected_component(h, a); s = s if len(s) < len(P) / 2 else nx.node_connected_component(h, b)
    if len(s) > 2: weak.append((g.edges[a, b]['w'], len(s), round(sum(mass(P[i]['p']) for i in s), 1), sorted({P[i]['g'] for i in s})))
print('lumps hanging on one joint (studs, pieces, grams, where):', sorted(weak)[:12]); n = sum(w for (a, b), w in link.items() if (P[a]['g'] == 'stand') != (P[b]['g'] == 'stand')); print('studs between stand and blade:', n, '| studs gripped in all:', sum(link.values()))
m = np.array([mass(q['p']) for q in P]); cen = np.array([q['R'] @ np.array([0, (info(q['p'])['y0'] + info(q['p'])['y1']) / 2, 0]) + q['t'] for q in P]); cg = (m[:, None] * cen).sum(0) / m.sum(); hh = (188 - cg[1])
print('centre of gravity %.0f mm above the table; tips over at %.1f deg forwards, %.1f deg sideways' % (hh * .4, math.degrees(math.atan2(160 - abs(cg[2]), hh)), math.degrees(math.atan2(160 - abs(cg[0]), hh))))
pts = np.concatenate([(np.array(info(q['p'])['outline'].bounds)[[0, 1, 2, 3]].reshape(2, 2) @ q['R'][:, [0, 2]].T + q['t']) for q in P]); print('size mm (w,h,d):', np.round((pts.max(0) - pts.min(0)) * .4))
# ---- sections and steps ---------------------------------------------------------------------------------------------------
M, G = pickle.load(open('out/model.pkl', 'rb')); steps = []                                     # (section, title, part indexes)
for i, q in enumerate(P):
    q['i'] = i
    if q['p'] == '3680': q['g'] = {(4, -5): 'spike1', (6, 0): 'spike2', (4, 5): 'spike3'}[tuple(int(round(v / 20)) for v in q['t'][:2])]
def chunks(ix, key, n):
    ix = sorted(ix, key=key); k = max(1, round(len(ix) / n)); return [list(map(int, c)) for c in np.array_split(ix, k)]
S = []; blade = [q['i'] for q in P if q['g'] in ('blade', 'ring')]
for l in range(7):
    for c in chunks([i for i in blade if P[i]['l'] == l], lambda i: -P[i]['t'][1], 11): S.append(('blade', f'layer {l + 1}', c))
    if l == 3:
        for n in (1, 2, 3): S.append(('blade', f'attach spike {n}', [q['i'] for q in P if q['g'] == f'spike{n}']))
for n in (3, 2, 1): S.append(('blade', f'attach feather {n}', [q['i'] for q in P if q['g'] == f'feather{n}']))
for n in (3, 2, 1):
    box_ = lambda i: P[i]['l'] >= 7 and [(-8, -40), (-6, -35), (-4, -30)][n - 1][1] <= P[i]['t'][1] / 20 <= [(-8, -40), (-6, -35), (-4, -30)][n - 1][1] + 3.2
    S.append(('blade', f'spearhead {n}', sorted([i for i in blade if box_(i)], key=lambda i: P[i]['l'])))
st = [q['i'] for q in P if q['g'] == 'stand']; lv = lambda i: round((188 - (P[i]['t'][1] + info(P[i]['p'])['y1'])) / 8)
base = [i for i in st if lv(i) <= 2 and abs(P[i]['t'][2]) <= 160 and not (abs(P[i]['t'][0]) < 5 and lv(i) >= 2 and P[i]['p'] in ('3001', '3003'))]; post = [i for i in base if lv(i) >= 2]; col = [i for i in st if i not in base]
SS = [('stand', 'base plates', [i for i in base if lv(i) == 0]), ('stand', 'base plates', [i for i in base if lv(i) == 1])] + [('stand', 'base', c) for c in chunks(post, lambda i: (info(P[i]['p'])['y1'] - info(P[i]['p'])['y0'] > 20 and P[i]['p'] != '4589', P[i]['t'][2]), 12)] + [('stand', 'column', c) for c in chunks(col, lambda i: -P[i]['t'][1], 9)]

seen = sorted(i for _, _, c in S + SS for i in c); print('not in a step:', [(P[i]['p'], P[i]['g'], P[i]['l']) for i in set(range(len(P))) - set(seen)], [i for i, n in collections.Counter(seen).items() if n > 1]); assert seen == list(range(len(P))), (len(seen), len(P))
# every piece must sit on something already there (or be on the table, layer 1), nothing may be shut in
sub = {}
for n in ('feather1', 'feather3', 'spike2'):
    ix = [q['i'] for q in P if q['g'] == n]; ls = sorted({P[i]['l'] for i in ix}); sub[n] = [[i for i in ix if P[i]['l'] == l] for l in ls]
pickle.dump(dict(P=P, blade=S, stand=SS, sub=sub), open('out/steps.pkl', 'wb')); print('steps: blade', len(S), 'stand', len(SS), 'sub-builds', {k: len(v) for k, v in sub.items()})
# ---- LDraw file ------------------------------------------------------------------------------------------------------------
num = lambda v: ('%.4f' % (v + 0.0)).rstrip('0').rstrip('.').replace('-0', '0') if abs(v) < 5e-5 else ('%.4f' % v).rstrip('0').rstrip('.')
ln = lambda c, R, t, f: ' '.join(['1', str(c)] + [num(v) for v in list(t) + list(R.ravel())] + [f])
def frame(gn): a, x, y = G[gn]; return rotm(a), np.array([20 * x, 0, -20 * y])
def head(f, title): return [f'0 FILE {f}', f'0 {title}', f'0 Name: {f}', '0 Author: fan-made design', '0 !LICENSE none, private fan build', '']
out = head('dravens_blade.ldr', "Draven's Blade, 996 pieces (fan-made, not an official LEGO set)".replace('996', str(len(P)))); out += [ln(16, np.eye(3), [0, 0, 0], 'stand.ldr'), '0 STEP', ln(16, Q, [0, 0, 0], 'blade.ldr'), '0 STEP', '0 NOFILE', '']
def inb(i): return Q.T @ P[i]['R'], Q.T @ P[i]['t']
out += head('blade.ldr', 'Blade, built lying on its back')
for sec, t, c in S:
    if t.startswith('attach'): gn = t.split()[1] + t.split()[2]; R_, o = frame(gn); out.append(ln(16, R_, o, gn + '.ldr'))
    else: out += [ln(P[i]['c'], *inb(i), P[i]['p'] + '.dat') for i in c]
    out.append('0 STEP')
out += ['0 NOFILE', '']
for gn in ('feather1', 'feather2', 'feather3', 'spike1', 'spike2', 'spike3'):
    out += head(gn + '.ldr', gn); R_, o = frame(gn); ix = [q['i'] for q in P if q['g'] == gn]
    for l in sorted({P[i]['l'] for i in ix}):
        for i in ix:
            if P[i]['l'] == l: a, b = inb(i); out.append(ln(P[i]['c'], R_.T @ a, R_.T @ (b - o), P[i]['p'] + '.dat'))
        out.append('0 STEP')
    out += ['0 NOFILE', '']
out += head('stand.ldr', 'Stand')
for sec, t, c in SS: out += [ln(P[i]['c'], P[i]['R'], P[i]['t'], P[i]['p'] + '.dat') for i in c] + ['0 STEP']
out += ['0 NOFILE', '']; open('release/dravens_blade.mpd', 'w').write('\r\n'.join(out))
# ---- part lists ------------------------------------------------------------------------------------------------------------
lots = collections.Counter((q['p'], q['c']) for q in P); rows = sorted(lots.items(), key=lambda r: (r[0][1], info(r[0][0])['title'], r[0][0]))
w = csv.writer(open('release/parts_list.csv', 'w', newline='')); w.writerow(['Part', 'Name', 'Color', 'Quantity']); [w.writerow([p, ' '.join(info(p)['title'].split()), NAME[c], n]) for (p, c), n in rows]
x = ['<INVENTORY>'] + [f' <ITEM><ITEMTYPE>P</ITEMTYPE><ITEMID>{BLID.get(p, p)}</ITEMID><COLOR>{BL[c]}</COLOR><MINQTY>{n}</MINQTY></ITEM>' for (p, c), n in rows if p not in ('3680', '3679')] + [f' <ITEM><ITEMTYPE>P</ITEMTYPE><ITEMID>3680c01</ITEMID><COLOR>11</COLOR><MINQTY>3</MINQTY></ITEM>', '</INVENTORY>']; open('release/bricklink_wanted_list.xml', 'w').write('\n'.join(x)); print(len(rows), 'lots', sum(lots.values()), 'pieces;', dict(collections.Counter(NAME[q['c']] for q in P))); print([p for p in sorted({q['p'] for q in P})])
