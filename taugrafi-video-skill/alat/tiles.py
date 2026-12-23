import math, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
T = sys.argv[1]; out = sys.argv[2]; z = int(sys.argv[3])
os.makedirs(T, exist_ok=True)   # folder petak dibuat sendiri; tanpa ini unduhan gagal diam-diam di proyek baru
# Sumber citra: TILES=eox (default, CC BY 4.0) atau TILES=esri (gaya Tau Grafi)
lon0, lat0, lon1, lat1 = map(float, sys.argv[4:8])   # west, north, east, south
def tx(lon, z): return (lon + 180) / 360 * 2**z
def ty(lat, z):
    r = math.radians(lat); return (1 - math.log(math.tan(r) + 1/math.cos(r)) / math.pi) / 2 * 2**z
x0, x1 = int(tx(lon0, z)), int(tx(lon1, z)); y0, y1 = int(ty(lat0, z)), int(ty(lat1, z))
print("tiles", (x1-x0+1)*(y1-y0+1), "x", x0, x1, "y", y0, y1)
def get(xy):
    x, y = xy; p = f"{T}/{z}_{x}_{y}.jpg"
    if os.path.exists(p) and os.path.getsize(p) > 500: return
    src = os.environ.get("TILES", "eox")
    if src == "esri":   # gaya Tau Grafi; wajib kredit "Citra satelit: Esri" dan patuhi syarat pemakaian Esri
        u = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
    else:               # EOX Sentinel-2 cloudless 2016, CC BY 4.0
        u = f"https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/{z}/{y}/{x}.jpg"
    for a in range(4):
        try:
            d = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "VideoMapTool/0.2"}), timeout=30).read()
            open(p, "wb").write(d); return
        except Exception as e: time.sleep(2 * (a + 1))
    print("FAIL", x, y)
with ThreadPoolExecutor(4) as ex: list(ex.map(get, [(x, y) for x in range(x0, x1+1) for y in range(y0, y1+1)]))
M = Image.new("RGB", ((x1-x0+1)*256, (y1-y0+1)*256))
for x in range(x0, x1+1):
    for y in range(y0, y1+1):
        p = f"{T}/{z}_{x}_{y}.jpg"
        try: M.paste(Image.open(p).convert("RGB"), ((x-x0)*256, (y-y0)*256))
        except Exception: pass
M.save(out, quality=92)
open(out + ".meta", "w").write(f"{z} {x0} {y0}")
print("mosaic", M.size)
