"""Benchmark suv.sculta vs suv_python.py: cold-process wall time, peak memory, code size, outputs.

Usage: python bench.py PYTHON_EXE [RUNS]
"""
import os
import statistics
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
PY = sys.argv[1]
RUNS = int(sys.argv[2]) if len(sys.argv) > 2 else 10

CASES = {
    "sculta  model only": ["sculta", "eval", "--strict", "--scene", "suv.sculta"],
    "python  model only": [PY, "-c", "import suv_python as s; s.build()"],
    "sculta  model+GLB+2 PNG": [
        "sh", "-c",
        "sculta eval --strict --scene --out out/suv_sculta.glb --render out/suv_sculta.png suv.sculta"
        " && sculta eval --strict --scene --render out/suv_sculta_iso.png --view iso --size 900 suv.sculta",
    ],
    "python  model+GLB+2 PNG": [PY, "suv_python.py", "out"],
}


def run(cmd):
    """Wall time (ms) and peak RSS (MB) of one fresh process (largest of its process tree via wait4)."""
    t = time.perf_counter()
    p = subprocess.Popen(cmd, cwd=HERE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    _, status, ru = os.wait4(p.pid, 0)
    dt = time.perf_counter() - t
    p.returncode = os.waitstatus_to_exitcode(status)
    if p.returncode:
        raise SystemExit(f"{cmd} failed:\n{p.stderr.read().decode()}")
    return dt * 1e3, ru.ru_maxrss / 1024


def code_size(path):
    lines = [l for l in Path(path).read_text().splitlines() if l.strip() and not l.strip().startswith("#")]
    return len(lines), sum(len(l) for l in lines)


print(f"## Wall time, {RUNS} fresh processes each (median / min), peak RSS\n")
print("| case | median ms | min ms | peak RSS MB |\n|---|---:|---:|---:|")
for name, cmd in CASES.items():
    run(cmd)  # warm the OS file cache
    res = [run(cmd) for _ in range(RUNS)]
    ts = [r[0] for r in res]
    print(f"| {name} | {statistics.median(ts):.0f} | {min(ts):.0f} | {max(r[1] for r in res):.0f} |")

print("\n## Code size (non-blank, non-comment)\n")
print("| file | lines | characters |\n|---|---:|---:|")
for f in ["suv.sculta", "suv_python.py"]:
    n, c = code_size(HERE / f)
    print(f"| {f} | {n} | {c} |")

print("\n## Independent check of exported GLBs (trimesh, vertices welded)\n")
import trimesh  # noqa: E402

print("| file | size KB | parts | triangles | all watertight | total volume m^3 |\n|---|---:|---:|---:|---|---:|")
for f in ["suv_sculta.glb", "suv_python.glb"]:
    sc = trimesh.load(OUT / f)
    # glTF splits vertices along hard edges for flat normals; weld them before checking topology
    geoms = [g.copy() for g in sc.geometry.values()]
    for g in geoms:
        g.merge_vertices(merge_tex=True, merge_norm=True)
    tris = sum(len(g.faces) for g in geoms)
    wt = all(g.is_watertight for g in geoms)
    vol = sum(g.volume for g in geoms) if wt else float("nan")
    print(f"| {f} | {(OUT / f).stat().st_size / 1024:.0f} | {len(geoms)} | {tris} | {wt} | {vol:.3f} |")
