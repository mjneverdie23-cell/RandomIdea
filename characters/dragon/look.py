"""look.py OUT.png '{"parts":["01_body"],"Q":0.6,"view":[ang,el],"at":[0,0,50],"h":120,...}': quick picture of parts, sculpted by preview.py."""
import sys, json, subprocess, numpy as np, os, preview, paint
EARLY = ('fore', 'hind', 'wing', 'trunk', 'spine', 'body', 'beam', 'skull', 'digits', 'leg', 'foot')                      # these come before the numbered script, the others after it
def files(p):
    l = open(f'{p}.sculta').readline(); w = l[7:].split() if l.startswith('# with:') else []; return ['lib.sculta'] + [f'{q}.sculta' for q in w if q in EARLY] + [f'{p}.sculta'] + [f'{q}.sculta' for q in w if q not in EARLY]
def meshes(p, col=True, **k):
    g = preview.load(files(p), **k); r = {n: m for n, m in g.items() if isinstance(m, preview.Mesh) and not n.startswith('_')}
    for n, m in r.items(): m.col = paint.paint(m.v, m.f, m.mat[0], p + n) if col else None
    return r
if __name__ == '__main__':
    o = json.loads(sys.argv[2]); d = {}
    from concurrent.futures import ProcessPoolExecutor as P
    with P(4) as ex: R = [f.result() for f in [ex.submit(meshes, p, Q=o.get('Q', .6)) for p in o['parts']]]
    for p, r in zip(o['parts'], R):
        for n, m in r.items(): n = p + n; d[n + '|v'] = m.v.astype('f4'); d[n + '|f'] = m.f.astype('i4'); d[n + '|m'] = json.dumps(m.mat); d[n + '|c'] = m.col.astype('f4')
    t = sys.argv[1] + '.npz'; np.savez(t, **d); subprocess.run([os.environ['BPY'], 'studio.py', sys.argv[1], json.dumps({**o, 'npz': t})], check=True, stdout=subprocess.DEVNULL, stderr=open(sys.argv[1] + '.log', 'w'))
