# Boxy SUV: Sculta vs plain Python

The same G-wagon-style SUV (4.5 m body, 9 parts: body, glass, fender flares, trim,
grille, headlight bezels, lamps, tyres, 5-hole rims) built twice:

- `suv.sculta`: [Sculta](https://github.com/wrong-nebula/sculta) script, run by the native `sculta` CLI.
- `suv_python.py`: the usual Python stack: manifold3d (Boolean/CSG kernel), numpy,
  trimesh (GLB export), Pillow plus a small numpy z-buffer for the preview images.

Both produce a GLB with 9 materials, a 4-view PNG and a 900 px iso PNG.
The geometry matches: both GLBs are watertight and have 9.921 m³ total volume
(checked independently with trimesh).

![comparison](out/comparison.png)

## Results

10 fresh processes per case, measured with `bench.py` (results in `out/bench.md`).

| | Sculta | Python | Ratio |
|---|---:|---:|---:|
| Model only, median | 30 ms | 176 ms | 5.9× |
| Model + GLB + 2 PNGs, median | 94 ms | 2147 ms | 23× |
| Peak memory (full run) | 16 MB | 246 MB | 15× |
| Code (non-blank, non-comment lines) | 28 | 184 | 6.6× |
| Code (characters) | 2,869 | 8,278 | 2.9× |
| Install size | 3.9 MB (one binary) | ~90 MB of packages + a Python install | ~25× |
| GLB size | 188 KB | 109 KB | Python 1.7× smaller |
| Triangles | 5,812 | 5,806 | ≈ |

### Where the Python lines go

| Section | Lines |
|---|---:|
| Primitive helpers (box, cylinder, pipe, rounded box) | 29 |
| The model itself | 45 |
| Materials + GLB export | 29 |
| Preview renderer | 50 |
| Main / reporting | 15 |

## What the numbers mean

- **The CSG kernel isn't the bottleneck.** manifold3d builds the whole model in
  ~10 ms in-process. The 176 ms "model only" time is mostly the cost of importing numpy,
  manifold3d and trimesh. If you keep one Python process alive and rebuild many times,
  Python's model step is as fast as Sculta's.
- **Rendering is the big gap.** Sculta has a built-in renderer that draws both PNGs in
  about 60 ms. Plain Python has nothing equivalent out of the box. matplotlib's 3D mode was tried first, but it sorts
  whole triangles instead of testing depth per pixel, so rims, the grille and a headlight
  came out wrong. It was replaced with a hand-written numpy z-buffer, which is correct
  but slow (~1.9 s). An OpenGL renderer (pyrender, Blender) would be faster but is a much
  heavier install.
- **Code size is mostly built-in vs. hand-written.** Rounded vertical edges (`bevel`),
  batch placement (`at=[...]`), PBR materials, multi-part scene export and the
  preview renderer are all one-liners in Sculta. In Python each needs helper code.
  Counting only the model section, it is 45 vs 28 lines.
- **Python's GLB is smaller** because Sculta's export adds per-face normals and UVs,
  which duplicates vertices along hard edges. (That duplication is also why a naive
  watertight check on Sculta's GLB says False until the vertices are welded.)
- Python also gets you a general-purpose language and ecosystem. Sculta's language
  is a small special-purpose language for building solids.

## Reproduce

```bash
cd other/suv-benchmark
mkdir -p out
sculta eval --strict --scene --out out/suv_sculta.glb --render out/suv_sculta.png suv.sculta
pip install manifold3d trimesh numpy pillow
python suv_python.py out
python bench.py "$(command -v python)" 10
```
