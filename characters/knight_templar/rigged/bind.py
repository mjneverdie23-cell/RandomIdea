"""Ask BoneDry for the skin weights, one group of parts at a time -> out/weights.npz

  BONEDRY=/path/to/bonedry python bind.py ../lowpoly/out/templar_low.glb
"""
import os, subprocess, sys, tempfile, json
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from skeleton import BONES, GROUPS
from glb import read_parts, write_static, read_skins
from weights import prepare

parts = prepare(read_parts(sys.argv[1])); exe = os.environ["BONEDRY"]; tmp = tempfile.mkdtemp()
def run(item):
    g, (names, bones, res) = item
    src, dst, code = f"{tmp}/{g}_in.glb", f"{tmp}/{g}.glb", f"{tmp}/{g}.bd"
    write_static(src, {n: parts[n] for n in names})
    t = lambda v: "(%.5f, %.5f, %.5f)" % tuple(v)
    have, lines = set(), []
    for b in bones:
        p, h, tl = BONES[b]
        lines.append(f'  | bone("{b}", {f"""parent="{p}", """ if p in have else (f"""parent="{bones[0]}", """ if have else "")}head={t(h)}, tail={t(tl)})'); have.add(b)
    open(code, "w").write(f'mesh = load("{src}")\nrig = skeleton("{g}")\n' + "\n".join(lines) +
                          f'\n  | bind_skin(mesh="mesh", res={res}, stiffness=1.0, cor=false, mode="lbs")\n  | refine_skin(gate=true)\n')
    r = subprocess.run([exe, "eval", "--out", dst, code], capture_output=True, text=True)
    return g, r.returncode, (r.stdout + r.stderr)[:600], dst, code
out = {}
with ThreadPoolExecutor(4) as ex:
    for g, rc, log, dst, code in ex.map(run, GROUPS.items()):
        print(g, rc, log.strip())
        if rc: sys.exit(1)
        for name, (P, J, W, joints) in read_skins(dst).items():
            print("   ", name, len(P), "verts; original", len(parts[name][0]) if name in parts else "?", "bones", len(joints))
            M = np.zeros((len(P), len(BONES))); idx = [list(BONES).index(j) for j in joints]
            np.add.at(M, (np.repeat(np.arange(len(P)), 4), np.array(idx)[J.ravel()]), W.ravel())
            out[name] = np.concatenate([P, M], 1)
np.savez_compressed("out/weights.npz", **out)
