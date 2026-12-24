import finish as F, networkx as nx; from finish import *
def weak(P, link):
    g = nx.Graph(); g.add_nodes_from(range(len(P)))
    for (a, b), n in link.items(): g.add_edge(a, b, w=n + (g.edges[a, b]['w'] if g.has_edge(a, b) else 0))
    for i, q in enumerate(P):
        for j in range(i):
            if {q['p'], P[j]['p']} == {'3680', '3679'} and np.allclose(q['t'], P[j]['t'], atol=.1): g.add_edge(i, j, w=9)
    out = []
    for a, b in nx.bridges(g):
        if g.edges[a, b]['w'] > 1: continue
        h = g.copy(); h.remove_edge(a, b); s = nx.node_connected_component(h, a); o = (a, b)
        if len(s) > len(P) / 2: s = nx.node_connected_component(h, b); o = (b, a)
        if len(s) > 2: out.append((len(s), o, s))
    return sorted(out, key=lambda r: -r[0])
if __name__ == '__main__':
    P = F.assemble(); comp, link, *_ = check(P); d = lambda i: f"{P[i]['p']} L{P[i]['l']} ({P[i]['t'][0]/20:.1f},{P[i]['t'][1]/20:.1f})"
    for n, (a, b), s in weak(P, link): print(n, 'pieces hang by', d(a), '->', d(b), '| levels', sorted({P[i]['l'] for i in s}), 'x', [round(min(P[i]['t'][0]/20 for i in s),1), round(max(P[i]['t'][0]/20 for i in s),1)], 'y', [round(min(P[i]['t'][1]/20 for i in s),1), round(max(P[i]['t'][1]/20 for i in s),1)])
