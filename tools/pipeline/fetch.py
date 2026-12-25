"""Stage 1: download open map data for Bergen into the cache (needs network, ~1 min)."""
import io, math, os, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np, requests
from PIL import Image
from common import CACHE, HALF, to_lonlat

OVERTURE = 'overturemaps-us-west-2/release/' + os.environ.get('OVERTURE_RELEASE', '2026-12-16.0') + '/'
W, S, E, N = 5.20, 60.335, 5.42, 60.435
THEMES = ['base/type=infrastructure', 'base/type=water', 'base/type=land_use', 'base/type=land', 'places/type=place',
          'buildings/type=building_part', 'transportation/type=segment', 'buildings/type=building']

def overture(theme):
    import pyarrow.fs as fs, pyarrow.dataset as ds, pyarrow.parquet as pq
    out = f'{CACHE}/{theme.split("=")[-1]}.parquet'
    if os.path.exists(out): return
    kw = {}
    if os.environ.get('HTTPS_PROXY'): kw['proxy_options'] = os.environ['HTTPS_PROXY']
    ca = os.environ.get('SSL_CERT_FILE') or os.environ.get('REQUESTS_CA_BUNDLE')
    if ca: kw['tls_ca_file_path'] = ca
    s3 = fs.S3FileSystem(anonymous=True, region='us-west-2', **kw)
    d = ds.dataset(f'{OVERTURE}theme={theme}', filesystem=s3, format='parquet')
    f = ((ds.field('bbox', 'xmin') < E) & (ds.field('bbox', 'xmax') > W)
         & (ds.field('bbox', 'ymin') < N) & (ds.field('bbox', 'ymax') > S))
    t = d.to_table(filter=f); pq.write_table(t, out); print(theme, t.num_rows, flush=True)

def tile_xy(lon, lat, z):
    n = 2 ** z
    return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n

def terrain(z, half, name):
    """Mosaic of Terrarium elevation tiles (Kartverket 10 m DTM in Norway)."""
    out = f'{CACHE}/{name}.npz'
    if os.path.exists(out): return
    lo0, la0 = to_lonlat(-half, half); lo1, la1 = to_lonlat(half, -half)
    x0, y1 = tile_xy(lo0 - .01, la0 - .01, z); x1, y0 = tile_xy(lo1 + .01, la1 + .01, z)
    x0, x1, y0, y1 = map(int, (x0, x1, y0, y1))
    ses = requests.Session()
    def get(t):
        r = ses.get(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{t[0]}/{t[1]}.png', timeout=60); r.raise_for_status()
        a = np.asarray(Image.open(io.BytesIO(r.content)).convert('RGB')).astype(np.float32)
        return t, a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    m = np.zeros(((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256), np.float32)
    with ThreadPoolExecutor(12) as ex:
        for (x, y), a in ex.map(get, [(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]):
            m[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = a
    np.savez_compressed(out, h=m, x0=x0, y0=y0, z=z); print(name, m.shape, m.min(), m.max(), flush=True)

def canopy():
    """Meta/WRI 1 m canopy height scan -> window over Bergen (EPSG:3857)."""
    out = f'{CACHE}/canopy.npz'
    if os.path.exists(out): return
    os.environ.setdefault('GDAL_DISABLE_READDIR_ON_OPEN', 'EMPTY_DIR')
    import rasterio
    from rasterio.windows import from_bounds
    from pyproj import Transformer
    t = Transformer.from_crs('EPSG:4326', 'EPSG:3857', always_xy=True)
    a = t.transform(*to_lonlat(-HALF - 200, HALF + 200)); b = t.transform(*to_lonlat(HALF + 200, -HALF - 200))
    u = 'https://dataforgood-fb-data.s3.amazonaws.com/forests/v1/alsgedi_global_v6_float/chm/120020133.tif'
    with rasterio.open(u) as r:
        w = from_bounds(min(a[0], b[0]) - 600, min(a[1], b[1]) - 600, max(a[0], b[0]) + 600, max(a[1], b[1]) + 600, r.transform)
        d = r.read(1, window=w); tr = r.window_transform(w)
        np.savez_compressed(out, h=d.astype(np.uint8), t=np.array(tr)[:6]); print('canopy', d.shape, d.max(), r.dtypes, flush=True)

if __name__ == '__main__':
    with ThreadPoolExecutor(4) as ex:
        js = [ex.submit(overture, t) for t in THEMES] + [ex.submit(terrain, 14, HALF + 300, 'dem_near'), ex.submit(terrain, 11, 24000, 'dem_far'), ex.submit(canopy)]
        for j in js: j.result()
