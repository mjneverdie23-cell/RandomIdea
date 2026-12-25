"""Shared constants for the Bergen map pipeline.

World frame: metres, x = east, y = up, z = SOUTH (so -z is north), origin at Torget.
"""
import json, math, os, zlib
import numpy as np
from pyproj import Transformer

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.environ.get('BERGEN_CACHE', os.path.join(HERE, 'cache'))
OUT = os.path.abspath(os.path.join(HERE, '..', '..', 'public', 'data'))
LAT0, LON0 = 60.3930, 5.3240
HALF = 4096.0            # playable world is [-HALF, HALF] on x and z
STEP = 4.0               # terrain grid spacing
N = int(2 * HALF / STEP) + 1   # 2049
CRS = f'+proj=tmerc +lat_0={LAT0} +lon_0={LON0} +k=1 +x_0=0 +y_0=0 +ellps=GRS80 +units=m'
_fwd = Transformer.from_crs('EPSG:4326', CRS, always_xy=True)
_inv = Transformer.from_crs(CRS, 'EPSG:4326', always_xy=True)
os.makedirs(CACHE, exist_ok=True); os.makedirs(OUT, exist_ok=True)

def to_world(lon, lat):
    x, n = _fwd.transform(lon, lat)
    return x, -np.asarray(n)

def to_lonlat(x, z):
    return _inv.transform(x, -np.asarray(z))

def project(geom):
    import shapely
    return shapely.transform(geom, lambda c: np.column_stack(to_world(c[:, 0], c[:, 1])))

def write_bin(name, data: bytes):
    """Every data file is raw-deflate compressed; src/core/data.ts inflates it."""
    c = zlib.compressobj(9, zlib.DEFLATED, -15)
    z = c.compress(data) + c.flush()
    with open(os.path.join(OUT, name), 'wb') as f: f.write(z)
    print(f'  {name}: {len(data)/1e6:.2f} MB raw -> {len(z)/1e6:.2f} MB')

def write_json(name, obj):
    write_bin(name, json.dumps(obj, ensure_ascii=False, separators=(',', ':')).encode())
