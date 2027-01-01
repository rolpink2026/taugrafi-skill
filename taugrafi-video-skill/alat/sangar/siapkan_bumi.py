#!/usr/bin/env python3
"""Data untuk gaya Bumi 3D (web/bumi.js): relief, bangunan, pohon, lalu lintas, awan, dan ubin citra.

  python siapkan_bumi.py <proyek> data          # sekali per daftar titik: dem_*.bin, kota_*.bin, pohon_*.bin, orto_*.jpg, awan.png -> bumi.json
  node render3d.mjs <proyek> --ubin 6           # hitung ubin yang akan dilihat kamera -> ubin_perlu.json
  python siapkan_bumi.py <proyek> ubin          # unduh ubin itu + gambar jalan putih di atasnya -> ubin/

Masukan <proyek>/titik.json: {"pusat": [lon, lat], "dem": [barat, utara, timur, selatan], "titik": [{"nama", "lon", "lat", "zoom": 19, "r_km": 1.2, "kota": true}]}
Sumber: citra Esri World Imagery; bangunan Overture Maps (OSM, Google Open Buildings, Microsoft); tinggi Google Open Buildings 2.5D Temporal (CC BY 4.0);
relief AWS Terrain Tiles; jalan OpenStreetMap lewat OpenFreeMap. Butuh: overturemaps rasterio shapely scipy pillow mapbox-vector-tile numpy.
"""
import hashlib, io, json, math, os, subprocess, sys, time, urllib.request
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
Image.MAX_IMAGE_PIXELS = None
P = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.getcwd(); J = lambda *a: os.path.join(P, *a)
UA = {"User-Agent": "VideoMapTool/0.2"}; KM_EQ = 40075.016686
ESRI = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
OBT = "https://storage.googleapis.com/open-buildings-temporal-data/"

def merc(lon, lat): r = math.radians(lat); return (lon + 180) / 360, (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2
def lonlat(X, Y): return X * 360 - 180, math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * Y))))
def ambil(u, p=None, coba=4):
    if p and os.path.exists(p): return open(p, "rb").read()
    for a in range(coba):
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read()
            if p: open(p + ".tmp", "wb").write(b); os.replace(p + ".tmp", p)
            return b
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            time.sleep(1.5 * (a + 1))
        except Exception: time.sleep(1.5 * (a + 1))
    return None
KOSONG = {}                                               # ubin "Map data not yet available"
def citra(z, x, y):
    d = J("mentah_ubin"); os.makedirs(d, exist_ok=True); b = ambil(ESRI.format(z=z, x=x, y=y), f"{d}/{z}_{x}_{y}.jpg")
    if not b or len(b) < 1200: return None
    try: im = Image.open(io.BytesIO(b)).convert("RGB")
    except Exception: return None
    if z >= 17 and len(b) < 3200 and np.asarray(im).std() < 14 and np.asarray(im).mean() > 140: return None      # gambar pengganti Esri: abu-abu rata bertulisan
    return im

# ------------------------------------------------------------------ relief
def dem(z, kotak, nama):
    X0, Y0 = merc(kotak[0], kotak[1]); X1, Y1 = merc(kotak[2], kotak[3]); n = 2 ** z; x0, y0, x1, y1 = int(X0 * n), int(Y0 * n), int(X1 * n) + 1, int(Y1 * n) + 1; d = J("dem_ubin"); os.makedirs(d, exist_ok=True)
    T = [(x, y) for x in range(x0, x1) for y in range(y0, y1)]; M = np.zeros(((y1 - y0) * 256, (x1 - x0) * 256), np.float32)
    def satu(t): return t, ambil(f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{t[0]}/{t[1]}.png", f"{d}/{z}_{t[0]}_{t[1]}.png")
    with ThreadPoolExecutor(8) as ex:
        for (x, y), b in ex.map(satu, T):
            if b: a = np.asarray(Image.open(io.BytesIO(b)).convert("RGB"), np.float32); M[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    from scipy.ndimage import gaussian_filter
    M = np.maximum(gaussian_filter(M, 0.7 if z < 11 else 1.4), 0).astype(np.float32); M.tofile(J(nama)); print(f"relief {nama}: z{z} {M.shape[1]}x{M.shape[0]}, {M.max():.0f} m")
    return dict(dem=nama, z=z, x0=x0 + .5 / 256, y0=y0 + .5 / 256, x1=x1 - .5 / 256, y1=y1 - .5 / 256, gw=M.shape[1], gh=M.shape[0])

# ------------------------------------------------------------------ awan (dapat diulang tanpa sambungan)
def awan():
    if os.path.exists(J("awan.png")): return
    n = 1024; r = np.random.default_rng(7)
    def bising(frek, okt):
        a = np.zeros((n, n)); amp = 1.0
        for _ in range(okt):
            g = r.random((frek, frek)); u = np.arange(n) * frek / n; i = u.astype(int); f = u - i; f = f * f * (3 - 2 * f); A = g[np.ix_(i % frek, i % frek)]; B = g[np.ix_(i % frek, (i + 1) % frek)]; C = g[np.ix_((i + 1) % frek, i % frek)]; D = g[np.ix_((i + 1) % frek, (i + 1) % frek)]
            a += amp * ((A * (1 - f) + B * f) * (1 - f)[:, None] + (C * (1 - f) + D * f) * f[:, None]); amp *= 0.54; frek = min(frek * 2, n // 2)
        return (a - a.min()) / (a.max() - a.min())
    def sel(k):                                           # gumpalan kumulus: jarak ke titik acak, dibalik
        q = r.random((k * k, 2)); q = (np.stack(np.meshgrid(np.arange(k), np.arange(k)), -1).reshape(-1, 2) + q) / k; from scipy.spatial import cKDTree
        t = cKDTree(np.concatenate([q + [a, b] for a in (-1, 0, 1) for b in (-1, 0, 1)])); X = (np.stack(np.meshgrid(np.arange(n), np.arange(n)), -1).reshape(-1, 2) + .5) / n; return 1 - np.clip(t.query(X, workers=4)[0] * k / 1.05, 0, 1).reshape(n, n)
    a = 0.42 * bising(5, 7) + 0.30 * sel(9) ** 1.2 + 0.18 * sel(22) + 0.10 * sel(52); a = (a - a.min()) / (a.max() - a.min()); a = np.clip((a - .18) / .70, 0, 1); b = bising(4, 5)
    Image.fromarray((np.stack([a, b, sel(16)], -1) * 255).astype(np.uint8)).save(J("awan.png")); print("awan.png")

# ------------------------------------------------------------------ kota
def orto(z, X, Y, n, nama):                               # mosaik n x n ubin di sekitar titik
    k = 2 ** z; x0, y0 = round(X * k - n / 2), round(Y * k - n / 2); M = Image.new("RGB", (n * 256, n * 256)); ada = 0
    with ThreadPoolExecutor(6) as ex: H = list(ex.map(lambda t: (t, citra(z, x0 + t[0], y0 + t[1])), [(i, j) for i in range(n) for j in range(n)]))
    for (i, j), im in H:
        if im: M.paste(im, (i * 256, j * 256)); ada += 1
    if ada < n * n * .9: return None
    M.save(J(nama), quality=91); return dict(z=z, x0=x0, y0=y0, x1=x0 + n, y1=y0 + n), M

def tinggi_raster(lon, lat, r_m):
    import rasterio
    from rasterio.warp import transform
    from rasterio.windows import from_bounds
    sisi = "326" if lat > 0 else "327"; nm = "obt_index.json" if lat <= 0 else "obt_index_utara.json"      # utara khatulistiwa (Batam, Singapura, Malaysia, Thailand) memakai zona UTM 326xx
    p = J("..", nm); p = p if os.path.exists(p) else J(nm)
    if not os.path.exists(p):
        I = []; t = ""; N = []
        while True:
            a = json.loads(ambil("https://storage.googleapis.com/storage/v1/b/open-buildings-temporal-data/o?prefix=v1/manifests/&maxResults=1000" + (f"&pageToken={t}" if t else ""))); N += [i["name"] for i in a["items"]]; t = a.get("nextPageToken")
            if not t: break
        for m in [m for m in N if "2023" in m and any(f"{sisi}{q}" in m for q in range(46, 55))]:
            d = json.loads(ambil(OBT + m)); a = d["uriPrefix"].replace("gs://open-buildings-temporal-data/", ""); e = "EPSG:" + m.split("EPSG_")[1][:5]
            for ts in d["tilesets"]:
                for s in ts["sources"]: q = s["affineTransform"]; I.append([e, q["translateX"], q["translateY"] - s["dimensions"]["height"] * .5, q["translateX"] + s["dimensions"]["width"] * .5, q["translateY"], a + s["uris"][0]])
        json.dump(I, open(q := f"{p}.{os.getpid()}", "w")); os.replace(q, p)      # ditulis utuh dulu: beberapa titik diproses bersamaan
    os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR"); I = json.load(open(p)); e = f"EPSG:{sisi}{int((lon + 180) / 6) + 1}"; x, y = [v[0] for v in transform("EPSG:4326", e, [lon], [lat])]; n = int(r_m * 2 / 1.0); H = np.zeros((n, n), np.float32)
    for c in I:
        if c[0] != e or c[1] > x + r_m or c[3] < x - r_m or c[2] > y + r_m or c[4] < y - r_m: continue
        try:
            with rasterio.open("/vsicurl/" + OBT + c[5]) as r: A = r.read(2, window=from_bounds(x - r_m, y - r_m, x + r_m, y + r_m, r.transform), out_shape=(n, n), boundless=True, fill_value=0)
            H = np.maximum(H, np.nan_to_num(A))
        except Exception as g: print("[peringatan] tinggi bangunan:", str(g)[:120])
    return H, e, x - r_m, y + r_m                         # 1 m/px

def denah(lon, lat, r_m, nama):
    p = J(f"denah_{nama}.geojson")
    if not os.path.exists(p):
        dx, dy = r_m / (111320 * math.cos(math.radians(lat))), r_m / 110574; b = f"--bbox={lon - dx:.6f},{lat - dy:.6f},{lon + dx:.6f},{lat + dy:.6f}"
        exe = os.path.join(os.path.dirname(sys.executable), "overturemaps"); subprocess.run([*([exe] if os.path.exists(exe) else [sys.executable, "-m", "overturemaps.cli"]), "download", b, "-f", "geojson", "--type=building", "-o", p], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=300)
    return json.load(open(p))["features"]

def sejajar(polis, M, mpp):                               # geser denah supaya tepinya jatuh di tepi atap pada citra (maks 9 m)
    from scipy.ndimage import gaussian_filter, sobel, shift
    from scipy.signal import fftconvolve
    g = np.asarray(M.convert("L"), np.float32); g = gaussian_filter(g, 1.2); G = np.hypot(sobel(g, 0), sobel(g, 1)); G = np.minimum(G, np.percentile(G, 97)); G = (G - G.mean()) / (G.std() + 1e-6); L = Image.new("L", M.size, 0); d = ImageDraw.Draw(L)
    for q in polis: d.line([tuple(a) for a in q] + [tuple(q[0])], fill=255, width=2)
    E = np.asarray(L, np.float32) / 255; n = int(9 / mpp); C = fftconvolve(G, E[::-1, ::-1], mode="same"); h, w = C.shape; c = C[h // 2 - n - 1:h // 2 + n, w // 2 - n - 1:w // 2 + n]; c = gaussian_filter(c, 0.8); y, x = np.unravel_index(np.argmax(c), c.shape); z = (c.max() - c.mean()) / (c.std() + 1e-6)
    return ((x - n), (y - n), z)

def kota(a):
    T, pusat = a; from shapely.geometry import shape, Polygon; from shapely import contains_xy
    nama, lon, lat = T["nama"], T["lon"], T["lat"]; Xc, Yc = merc(*pusat); K = KM_EQ * math.cos(math.radians(pusat[1])); X, Y = merc(lon, lat); cx, cz = (X - Xc) * K, (Y - Yc) * K; r_m = T.get("r_kota_m", 2300)
    z1 = 19; o1 = orto(19, X, Y, 16, f"orto1_{nama}.jpg")
    if not o1: z1 = 18; o1 = orto(18, X, Y, 14, f"orto1_{nama}.jpg")
    o2 = orto(17, X, Y, 16, f"orto2_{nama}.jpg"); k1, M1 = o1; k2 = o2[0] if o2 else None; n1 = 2 ** z1
    F = denah(lon, lat, r_m, nama); H, eps, hx, hy = tinggi_raster(lon, lat, r_m)
    from rasterio.warp import transform
    G = []
    for f in F:
        g = shape(f["geometry"])
        for q in (g.geoms if g.geom_type == "MultiPolygon" else [g]):
            if q.geom_type == "Polygon" and len(q.exterior.coords) > 3: G.append((np.asarray(q.exterior.coords)[:-1], f["properties"]))
    A = np.concatenate([g[0] for g in G]); ux, uy = transform("EPSG:4326", eps, A[:, 0], A[:, 1]); U = np.stack([ux, uy], 1); r = np.radians(A[:, 1]); MX = (A[:, 0] + 180) / 360; MY = (1 - np.log(np.tan(r) + 1 / np.cos(r)) / np.pi) / 2; i = 0; S = []; px = []
    mpp = KM_EQ * 1000 * math.cos(math.radians(lat)) / n1 / 256
    for q, pr in G:
        n = len(q); S.append((U[i:i + n], np.stack([MX[i:i + n], MY[i:i + n]], 1), pr)); i += n
    for u, m, pr in S:
        p = (m * n1 - (k1["x0"], k1["y0"])) * 256
        if p.min() > 0 and p.max() < M1.size[0]: px.append(p)
    gx, gy, yakin = sejajar(px[:9000], M1, mpp) if len(px) > 40 else (0, 0, 0); gx, gy = (gx, gy) if yakin > 3 else (0, 0); gm = np.array([gx, gy]) / 256 / n1
    out = []; jml = 0; mask = Image.new("L", (1200, 1200), 0); md = ImageDraw.Draw(mask); ms = 1200 / M1.size[0]; rnd = np.random.default_rng(3)
    for u, m, pr in S:
        d = math.hypot(u[:, 0].mean() - (hx + r_m), u[:, 1].mean() - (hy - r_m)); pol = Polygon(u); ar = pol.area
        if ar < (14 if d < 700 else 45 if d < 1400 else 110) or not pol.is_valid: continue
        x0, y0, x1, y1 = pol.bounds; k = 5 if ar < 900 else 9; xs, ys = np.meshgrid(np.linspace(x0, x1, k + 2)[1:-1], np.linspace(y0, y1, k + 2)[1:-1]); q = contains_xy(pol, xs.ravel(), ys.ravel()); xs, ys = xs.ravel()[q], ys.ravel()[q]
        c = np.clip((xs - hx).astype(int), 0, H.shape[1] - 1), np.clip((hy - ys).astype(int), 0, H.shape[0] - 1); v = H[c[1], c[0]]; v = v[v > 1.5]; t = pr.get("height") or (float(np.percentile(v, 70)) if len(v) else 0) or (pr.get("num_floors") or 0) * 3.4 or 4.2 + min(3, ar / 250)
        t = float(np.clip(t, 3.2, 220)); at = 0; m = m + gm; W = m
        if ar < 750 and t < 12:
            rr = pol.minimum_rotated_rectangle
            if rr.geom_type == "Polygon" and ar / max(rr.area, 1e-6) > 0.80:
                R = np.asarray(rr.exterior.coords)[:4]; B = np.linalg.lstsq(np.c_[u - u.mean(0), np.ones(len(u))], m, rcond=None)[0]; W = np.c_[R - u.mean(0), np.ones(4)] @ B; at = 1 if rnd.random() < .62 else 2
        if at == 0 and len(W) > 8:
            s = Polygon(W).simplify(0.7 / (KM_EQ * 1000)); W = np.asarray(s.exterior.coords)[:-1] if s.geom_type == "Polygon" else W
        p = np.stack([(W[:, 0] - Xc) * K - cx, (W[:, 1] - Yc) * K - cz], 1)
        if np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]) > 0: p = p[::-1]
        out += [len(p), t, at, float(rnd.integers(1, 9999))] + p.ravel().tolist(); jml += 1; md.polygon([tuple(b) for b in ((W * n1 - (k1["x0"], k1["y0"])) * 256 * ms)], fill=255)
    np.asarray(out, np.float32).tofile(J(f"kota_{nama}.bin"))
    # arah matahari pada citra: sisi bangunan yang paling gelap = arah bayangan
    L1 = np.asarray(M1.convert("L").resize((1200, 1200), Image.BOX), np.float32); mm = np.asarray(mask) > 90; geser = 5.5 / (M1.size[0] * mpp / 1200); best = []
    for az in range(0, 360, 10):
        sx, sy = -math.sin(math.radians(az)) * geser, math.cos(math.radians(az)) * geser; B = np.roll(mm, (round(sy), round(sx)), (0, 1)) & ~mm; best.append((float(L1[B].mean()), az))
    matahari = min(best)[1]
    # pohon: hijau, bertekstur, bukan di atas bangunan; puncak lokal berjarak >= 5 m
    from scipy.ndimage import gaussian_filter, maximum_filter
    lebar = M1.size[0] * mpp; n = int(lebar / 1.0); a1 = np.asarray(M1.resize((n, n), Image.BOX), np.float32); hj = a1[..., 1] - np.maximum(a1[..., 0], a1[..., 2]); l = a1.mean(-1); kasar = np.sqrt(np.maximum(gaussian_filter(l * l, 2.5) - gaussian_filter(l, 2.5) ** 2, 0)); mk = np.asarray(mask.resize((n, n)), np.float32)
    s = gaussian_filter(hj, 1.6) + 0.10 * gaussian_filter(rnd.normal(0, 30, hj.shape), 1.2); ok = (s == maximum_filter(s, 5)) & (gaussian_filter(hj, 2) > 4.5) & (kasar > 7) & (l > 14) & (l < 120) & (mk < 90); yy, xx = np.nonzero(ok); d = np.hypot(xx - n / 2, yy - n / 2); u = np.argsort(d)[:T.get("pohon_maks", 5200)]; xx, yy = xx[u], yy[u]
    mx = (k1["x0"] + (xx + .5) / n * (k1["x1"] - k1["x0"])) / n1; my = (k1["y0"] + (yy + .5) / n * (k1["y1"] - k1["y0"])) / n1; rr = rnd.uniform(2.3, 4.6, len(xx)); np.stack([(mx - Xc) * K - cx, (my - Yc) * K - cz, rr, rr * rnd.uniform(1.5, 2.1, len(xx))], 1).astype(np.float32).tofile(J(f"pohon_{nama}.bin"))
    jl = [[(5.2 if c in ("motorway", "trunk") else 2.9 if c == "primary" else 2.2), L] for c, L in jalan(lon, lat, 1700)]
    print(f"kota {nama}: {jml} bangunan (geser {gx * mpp:+.1f}, {gy * mpp:+.1f} m, yakin {yakin:.1f}), {len(xx)} pohon, {len(jl)} ruas jalan besar, citra z{z1}, matahari {matahari} derajat", flush=True)
    return dict(nama=nama, lon=lon, lat=lat, matahari=matahari, berkas=f"kota_{nama}.bin", pohon=f"pohon_{nama}.bin", orto1=f"orto1_{nama}.jpg", k1=k1, **(dict(orto2=f"orto2_{nama}.jpg", k2=k2) if k2 else {}), jalan=jl)

# ------------------------------------------------------------------ jalan (OpenFreeMap)
_U = {}
def vektor(z, x, y):
    import mapbox_vector_tile
    d = J("jalan_ubin"); os.makedirs(d, exist_ok=True); p = f"{d}/{z}_{x}_{y}.pbf"
    if not os.path.exists(p):
        if "u" not in _U: _U["u"] = json.loads(ambil("https://tiles.openfreemap.org/planet"))["tiles"][0]
        ambil(_U["u"].format(z=z, x=x, y=y), p)
    try: V = mapbox_vector_tile.decode(open(p, "rb").read(), default_options={"y_coord_down": True}).get("transportation", {})
    except Exception: return []
    e = V.get("extent", 4096); out = []
    for f in V.get("features", []):
        g = f["geometry"]
        for ln in [g["coordinates"]] if g["type"] == "LineString" else g["coordinates"] if g["type"] == "MultiLineString" else []: out.append((f["properties"].get("class"), np.asarray(ln, float) / e))
    return out
def jalan(lon, lat, r_m):
    z = 14; n = 2 ** z; X, Y = merc(lon, lat); q = r_m / 1000 / (KM_EQ * math.cos(math.radians(lat))); out = []
    for x in range(int((X - q) * n), int((X + q) * n) + 1):
        for y in range(int((Y - q) * n), int((Y + q) * n) + 1):
            for c, a in vektor(z, x, y):
                if c in ("motorway", "trunk", "primary", "secondary"):
                    L = [lonlat((x + p[0]) / n, (y + p[1]) / n) for p in a]
                    if any(math.hypot((p[0] - lon) * 110.3, (p[1] - lat) * 110.6) < r_m / 1000 for p in L): out.append((c, [[round(p[0], 6), round(p[1], 6)] for p in L]))
    return out
LEBAR = {"motorway": 20, "trunk": 15, "primary": 12, "secondary": 9, "tertiary": 7, "minor": 4.6}
MINZ = {"motorway": 8, "trunk": 9, "primary": 11, "secondary": 12, "tertiary": 13, "minor": 15}
PXMIN = {"motorway": 2.3, "trunk": 2.0, "primary": 1.9, "secondary": 1.6, "tertiary": 1.35, "minor": 1.0}
ALFA = {"motorway": .66, "trunk": .62, "primary": .60, "secondary": .52, "tertiary": .44, "minor": .32}
def laut_osm(z, x, y):                                    # poligon laut OpenStreetMap pada ubin ini (koordinat 0..1), dari ubin vektor yang sama dengan jalan
    import mapbox_vector_tile
    zv = min(z, 14); q = 2 ** (z - zv); xv, yv = x // q, y // q; vektor(zv, xv, yv); out = []
    try: V = mapbox_vector_tile.decode(open(J("jalan_ubin", f"{zv}_{xv}_{yv}.pbf"), "rb").read(), default_options={"y_coord_down": True}).get("water", {})
    except Exception: return []
    e = V.get("extent", 4096)
    for f in V.get("features", []):
        g = f["geometry"]
        if f["properties"].get("class") != "ocean": continue
        for pol in [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"] if g["type"] == "MultiPolygon" else []: out.append([np.asarray(r, float) / e * q - (x - xv * q, y - yv * q) for r in pol])
    return out
def laut_rata(im, z, x, y):                               # laut lepas pantai memakai warna ubin z9: citra laut antartingkat zoom sering beda warna sehingga tampak bertambal
    L = laut_osm(z, x, y)
    if not L: return im
    from scipy.ndimage import gaussian_filter
    S = im.size[0]; M = Image.new("L", (S, S), 0); d = ImageDraw.Draw(M)
    for pol in L:
        for i, r in enumerate(pol): d.polygon([tuple(p) for p in r * S], fill=0 if i else 255)
    w = np.clip((gaussian_filter(np.asarray(M, np.float32) / 255, 9, mode="nearest") - .62) / .34, 0, 1); w = w * w * (3 - 2 * w); q = 2 ** (z - 9); c = citra(9, x // q, y // q)
    if w.max() < .02 or c is None: return im
    c = np.asarray(c.filter(ImageFilter.GaussianBlur(2)).resize((S, S), Image.BICUBIC, box=((x % q) / q * 256, (y % q) / q * 256, (x % q + 1) / q * 256, (y % q + 1) / q * 256)), np.float32); a = np.asarray(im, np.float32); return Image.fromarray(np.clip(a + (c - a) * w[..., None], 0, 255).astype(np.uint8))
def satu_ubin(k):
    z, x, y = map(int, k.split("_")); o = J("ubin", k + ".jpg")
    if os.path.exists(o): return 1
    im = citra(z, x, y)
    if im is None: return 0
    S = 512; im = im.resize((S, S), Image.BICUBIC)
    if z >= 10: im = laut_rata(im, z, x, y)
    if z >= 8:
        zv = min(z, 14); q = 2 ** (z - zv); xv, yv = x // q, y // q; lat = lonlat(0, (y + .5) / 2 ** z)[1]; mpp = KM_EQ * 1000 * math.cos(math.radians(lat)) / 2 ** z / 256; A = Image.new("L", (S * 2, S * 2), 0); G = Image.new("L", (S * 2, S * 2), 0); da, dg = ImageDraw.Draw(A), ImageDraw.Draw(G)
        V = vektor(zv, xv, yv)
        for c in ("minor", "tertiary", "secondary", "primary", "trunk", "motorway"):
            if z < MINZ[c]: continue
            w = max(PXMIN[c], LEBAR[c] / mpp) * 4
            for cc, a in V:
                if cc != c: continue
                p = (a * q - (x - xv * q, y - yv * q)) * S * 2
                if p[:, 0].max() < -40 or p[:, 1].max() < -40 or p[:, 0].min() > S * 2 + 40 or p[:, 1].min() > S * 2 + 40: continue
                L = [tuple(b) for b in p]; dg.line(L, fill=int(ALFA[c] * 110), width=max(1, round(w + 6)), joint="curve"); da.line(L, fill=int(ALFA[c] * 255), width=max(1, round(w)), joint="curve")
        a = np.asarray(im, np.float32); g = np.asarray(G.resize((S, S), Image.BOX), np.float32)[..., None] / 255; w = np.asarray(A.resize((S, S), Image.BOX), np.float32)[..., None] / 255; a = a * (1 - g * .75); a = a * (1 - w) + np.array([240, 240, 238]) * w; im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    im.save(o, quality=88); return 1

def main():
    apa = sys.argv[2] if len(sys.argv) > 2 else "data"
    if apa == "data":
        C = json.load(open(J("titik.json"))); D = [dem(C.get("dem_zoom", 9), C["dem"], "dem_umum.bin")]
        for g in C.get("dem_rinci", []): D.append(dem(g.get("zoom", 12), g["kotak"], f"dem_{g['nama']}.bin"))
        awan(); T = [t for t in C["titik"] if t.get("kota", True)]; hanya = set(sys.argv[3].split(",")) if len(sys.argv) > 3 else None; lama = json.load(open(J("bumi.json")))["kota"] if os.path.exists(J("bumi.json")) else []; K = {k["nama"]: k for k in lama}
        with ProcessPoolExecutor(3) as ex:
            for k in ex.map(kota, [(t, C["pusat"]) for t in T if (t["nama"] in hanya if hanya else t["nama"] not in K)]): K[k["nama"]] = k
        json.dump(dict(dem=D, awan="awan.png", kota=[K[t["nama"]] for t in T if t["nama"] in K], titik=[dict(lon=t["lon"], lat=t["lat"], r_km=t.get("r_km", 1.1), zoom=t.get("zoom", 19)) for t in C["titik"]]), open(J("bumi.json"), "w")); print("bumi.json:", len(K), "kota")
    else:
        os.makedirs(J("ubin"), exist_ok=True); L = [k for k in json.load(open(J("ubin_perlu.json"))) if not os.path.exists(J("ubin", k + ".jpg"))]; print("ubin perlu dibuat:", len(L), flush=True)
        def unduh(k): z, x, y = map(int, k.split("_")); citra(z, x, y)
        t = time.time()
        with ThreadPoolExecutor(8) as ex: list(ex.map(unduh, L))
        V = {f"{min(int(z), 14)}_{int(x) >> max(0, int(z) - 14)}_{int(y) >> max(0, int(z) - 14)}" for z, x, y in (k.split("_") for k in L) if int(z) >= 8}
        with ThreadPoolExecutor(8) as ex: list(ex.map(lambda k: vektor(*map(int, k.split("_"))), V))
        print(f"terunduh {time.time() - t:.0f} dtk, {len(V)} petak jalan", flush=True)
        with ProcessPoolExecutor(4) as ex: r = list(ex.map(satu_ubin, sorted(L), chunksize=24))
        print(f"ubin jadi {sum(r)} dari {len(L)} ({time.time() - t:.0f} dtk); sisanya memakai ubin induk")
if __name__ == "__main__": main()
