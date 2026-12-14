## Wall time, 10 fresh processes each (median / min), peak RSS

| case | median ms | min ms | peak RSS MB |
|---|---:|---:|---:|
| sculta  model only | 30 | 29 | 14 |
| python  model only | 176 | 158 | 49 |
| sculta  model+GLB+2 PNG | 94 | 92 | 16 |
| python  model+GLB+2 PNG | 2147 | 2068 | 246 |

## Code size (non-blank, non-comment)

| file | lines | characters |
|---|---:|---:|
| suv.sculta | 28 | 2869 |
| suv_python.py | 184 | 8278 |

## Independent check of exported GLBs (trimesh, vertices welded)

| file | size KB | parts | triangles | all watertight | total volume m^3 |
|---|---:|---:|---:|---|---:|
| suv_sculta.glb | 188 | 9 | 5812 | True | 9.921 |
| suv_python.glb | 109 | 9 | 5806 | True | 9.921 |
