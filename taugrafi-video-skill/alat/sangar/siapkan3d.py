#!/usr/bin/env python3
"""Siapkan data untuk mesin 3D (render3d.mjs) dari storyboard.json.

Pakai:  PROJECT=/path/proyek python3 siapkan3d.py storyboard.json [--tanpa-whisper]

Menghasilkan di folder proyek:
  proyek3d.json      timeline adegan, waktu tiap kata (karaoke), waktu pemicu, peta, wilayah
  dem_*.bin          ketinggian (Float32, meter) untuk relief 3D, dari AWS Terrain Tiles (Mapzen, terbuka)

Waktu kata: faster-whisper (model small, sekali unduh) disejajarkan dengan teks VO.
Tanpa whisper: perkiraan proporsional jumlah huruf (lebih kasar).
"""
import difflib, io, json, math, os, re, subprocess, sys, time, urllib.request
import numpy as np
from PIL import Image
sys.setrecursionlimit(20000)

PROJ = os.environ.get("PROJECT") or os.getcwd()
if not os.environ.get("PROJECT") and not os.path.exists("scenes_vo.json"):   # dipanggil dari luar folder proyek: pakai folder storyboard-nya
    for _a in sys.argv[1:]:
        if _a.endswith(".json") and os.path.exists(os.path.join(os.path.dirname(os.path.abspath(_a)), "scenes_vo.json")): PROJ = os.path.dirname(os.path.abspath(_a))
SBF = sys.argv[1]; SB = json.load(open(SBF))
# gaya acuan skill (gaya_acuan.json): "acuan" true = bawaan (nye_jogja), nama gaya, atau false; kunci storyboard menang
_AC = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "gaya_acuan.json")))
_pil = SB.get("3d", {}).get("acuan", True)
if _pil is not False:
    _nama = _AC["bawaan"] if _pil is True else _pil
    if _nama not in _AC["gaya"]: sys.exit(f"acuan '{_nama}' tidak ada; pilihan: {', '.join(_AC['gaya'])}")
    _ac = {k: v for k, v in _AC["gaya"][_nama].items() if not k.startswith("_")}
    SB["3d"] = {**_ac, **SB.get("3d", {})}
    print(f"gaya acuan: {_nama}")
def P(p): return p if os.path.isabs(p) else os.path.join(PROJ, p)
def dur(p): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                        capture_output=True, text=True).stdout)

# ------------------------------------------------------------------ timeline (sama aturannya dengan render_daerah.py)
GAP = SB.get("jeda_antar_adegan", 0.3)
t = SB.get("mulai", 0.5); SC = []
for i, s in enumerate(SB["adegan"]):
    wav = P(s.get("wav", f"vo/{i}.wav")); d = dur(wav)
    SC.append(dict(s, i=i, t0=round(t, 3), vo_d=round(d, 3), wav=wav)); t += d + s.get("jeda", GAP)
for i in range(len(SC) - 1): SC[i]["t1"] = SC[i + 1]["t0"]
SC[-1]["t1"] = round(t + SB.get("ekor", 2.6), 3)
TOTAL = SC[-1]["t1"]

# ------------------------------------------------------------------ waktu kata
def norm(w):
    w = w.lower().replace("–", "-")
    return re.sub(r"[^0-9a-zà-ž]", "", w)

def kata_proporsional(s):
    toks = s["vo"].split(); L = sum(len(x) + 1 for x in toks); acc = 0; out = []
    for w in toks:
        a = acc / L * s["vo_d"]; acc += len(w) + 1; b = acc / L * s["vo_d"]
        out.append([w, round(s["t0"] + a, 3), round(s["t0"] + b, 3)])
    return out

def kata_whisper(model, s):
    pcm = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", s["wav"], "-f", "f32le", "-ac", "1", "-ar", "16000", "-"]), np.float32)
    toks = s["vo"].split(); A = [norm(x) for x in toks]
    def dengar(prompt):
        segs, _ = model.transcribe(pcm, language="id", word_timestamps=True, beam_size=5, initial_prompt=prompt)
        rec = [(w.word.strip(), w.start, w.end) for sg in segs for w in (sg.words or [])]
        cocok = sum(b.size for b in difflib.SequenceMatcher(None, A, [norm(x[0]) for x in rec], autojunk=False).get_matching_blocks())
        return rec, cocok
    rec, cocok = dengar(s["vo"])
    if cocok < 0.6 * len(toks):   # whisper bisa berhalusinasi ("Terima kasih sudah menonton") karena prompt, mis. ada tawa [laughter]
        rec2, cocok2 = dengar(None)
        print(f"[info] adegan {s['i']}: kata cocok {cocok}/{len(toks)} dengan prompt -> ulang tanpa prompt: {cocok2}/{len(toks)}")
        if cocok2 > cocok: rec = rec2
    B = [norm(x[0]) for x in rec]
    tm = [None] * len(toks)
    for blk in difflib.SequenceMatcher(None, A, B, autojunk=False).get_matching_blocks():
        for k in range(blk.size): tm[blk.a + k] = (rec[blk.b + k][1], rec[blk.b + k][2])
    # isi yang tidak cocok: interpolasi antar tetangga, proporsional huruf
    n = len(toks); i = 0
    while i < n:
        if tm[i] is not None: i += 1; continue
        j = i
        while j < n and tm[j] is None: j += 1
        a = tm[i - 1][1] if i > 0 else 0.0
        b = tm[j][0] if j < n else s["vo_d"]
        L = sum(len(toks[k]) + 1 for k in range(i, j)); acc = 0
        for k in range(i, j):
            x0 = a + (b - a) * acc / L; acc += len(toks[k]) + 1; x1 = a + (b - a) * acc / L; tm[k] = (x0, x1)
        i = j
    return [[w, round(s["t0"] + a, 3), round(s["t0"] + max(b, a + 0.06), 3)] for w, (a, b) in zip(toks, tm)]

# waktu kata disimpan per berkas suara (sidik isi wav + teks), jadi menyiapkan ulang tanpa ganti suara tidak mendengar ulang
import hashlib
SIMPAN = P("vo/_kata_simpan.json"); simpanan = {}
if os.path.exists(SIMPAN):
    try: simpanan = json.load(open(SIMPAN))
    except Exception: simpanan = {}
def sidik(s): return hashlib.sha1(open(P(s["wav"]), "rb").read() + s["vo"].encode()).hexdigest()
model = None
if "--tanpa-whisper" not in sys.argv and any(sidik(s) not in simpanan for s in SC):
    try:
        from faster_whisper import WhisperModel
        model = WhisperModel("small", device="cpu", compute_type="int8")
    except Exception as e:
        print("[info] whisper tidak bisa dipakai, pakai perkiraan:", e)
for s in SC:
    asal, sd = "perkiraan", sidik(s)
    if "--tanpa-whisper" not in sys.argv and sd in simpanan: asal = "simpanan"; s["kata"] = [[w, round(s["t0"] + a, 3), round(s["t0"] + b, 3)] for w, a, b in simpanan[sd]]
    elif model: asal = "whisper"; s["kata"] = kata_whisper(model, s); simpanan[sd] = [[w, round(a - s["t0"], 3), round(b - s["t0"], 3)] for w, a, b in s["kata"]]
    else: s["kata"] = kata_proporsional(s)
    print(f"adegan {s['i']}: {s['t0']:.2f}-{s['t1']:.2f}  {len(s['kata'])} kata  ({asal})")
if model: json.dump(simpanan, open(SIMPAN, "w"), ensure_ascii=False)

def waktu(s, pemicu, geser=-0.12):
    """detik absolut saat frasa pemicu mulai diucapkan (atau angka detik dari awal adegan)."""
    if pemicu is None: return s["t0"]
    if isinstance(pemicu, (int, float)): return round(s["t0"] + pemicu, 3)
    q = [norm(x) for x in pemicu.split()]; K = [norm(k[0]) for k in s["kata"]]
    for i in range(len(K) - len(q) + 1):
        if K[i:i + len(q)] == q: return round(s["kata"][i][1] + geser, 3)
    print(f"[peringatan] pemicu '{pemicu}' tidak ditemukan di adegan {s['i']}; pakai awal adegan")
    return s["t0"]

# subtitle: potongan frasa, tiap kata membawa waktunya
def potong(kata):
    out, cur = [], []
    for k in kata:
        cur.append(k)
        w = k[0]
        if (w.endswith((",", ".", "?", "!", ":")) and len(cur) >= 2) or len(cur) >= 5: out.append(cur); cur = []
    if cur:
        if out and len(cur) <= 1: out[-1] += cur
        else: out.append(cur)
    return out

# ------------------------------------------------------------------ peta: mosaic + DEM
def tile_ext(img):
    z, x0, y0 = map(int, open(P(img) + ".meta").read().split()[:3]); w, h = Image.open(P(img)).size
    return dict(img=img, z=z, x0=x0, y0=y0, x1=x0 + w / 256, y1=y0 + h / 256, w=w, h=h)

def terrarium(zd, X0, Y0, X1, Y1):
    """mosaik ketinggian (meter) untuk rentang tile (zoom zd, koordinat tile pecahan)."""
    d = P("dem_tiles"); os.makedirs(d, exist_ok=True)
    tx0, ty0, tx1, ty1 = int(math.floor(X0)), int(math.floor(Y0)), int(math.floor(X1 - 1e-9)), int(math.floor(Y1 - 1e-9))
    M = np.zeros(((ty1 - ty0 + 1) * 256, (tx1 - tx0 + 1) * 256), np.float32)
    for x in range(tx0, tx1 + 1):
        for y in range(ty0, ty1 + 1):
            p = f"{d}/{zd}_{x}_{y}.png"
            if not (os.path.exists(p) and os.path.getsize(p) > 100):
                u = f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{zd}/{x}/{y}.png"
                for a in range(4):
                    try:
                        open(p, "wb").write(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "VideoMapTool/0.2"}), timeout=30).read()); break
                    except Exception: time.sleep(1.5 * (a + 1))
            try: a = np.asarray(Image.open(p).convert("RGB"), np.float32)
            except Exception: print("[peringatan] tile DEM gagal", zd, x, y); continue
            M[(y - ty0) * 256:(y - ty0 + 1) * 256, (x - tx0) * 256:(x - tx0 + 1) * 256] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    return M, tx0, ty0

def dem_grid(ext, zd, gw, name):
    k = 2 ** (zd - ext["z"]); X0, Y0, X1, Y1 = ext["x0"] * k, ext["y0"] * k, ext["x1"] * k, ext["y1"] * k
    M, tx0, ty0 = terrarium(zd, X0, Y0, X1, Y1)
    gh = max(2, round(gw * (Y1 - Y0) / (X1 - X0)))
    xs = (X0 + (X1 - X0) * np.arange(gw) / (gw - 1) - tx0) * 256 - 0.5
    ys = (Y0 + (Y1 - Y0) * np.arange(gh) / (gh - 1) - ty0) * 256 - 0.5
    from scipy.ndimage import map_coordinates, gaussian_filter
    M = gaussian_filter(M, 0.8)
    yy, xx = np.meshgrid(ys, xs, indexing="ij")
    H = map_coordinates(M, [yy.ravel(), xx.ravel()], order=1, mode="nearest").reshape(gh, gw)
    H = np.maximum(H, -50).astype(np.float32)        # laut: dangkal saja
    H.tofile(P(name))
    print(f"DEM {name}: {gw}x{gh}, z{zd}, tinggi {H.min():.0f}..{H.max():.0f} m")
    return dict(dem=name, gw=gw, gh=gh)

pk = SB["peta"]; BUMI = bool(pk.get("bumi"))      # gaya Bumi 3D: petanya dari bumi.json (siapkan_bumi.py), bukan mosaik
mos = [] if BUMI else sorted((tile_ext(m) for m in pk["mosaic"]), key=lambda e: e["z"])
far, near = (mos[0], mos[-1]) if mos else (None, None)
cfg3 = SB.get("3d", {})
if near: near.update(dem_grid(near, cfg3.get("dem_zoom_dekat", min(12, near["z"] - 2)), cfg3.get("grid_dekat", 512), "dem_near.bin"))
if far is not near:
    far.update(dem_grid(far, cfg3.get("dem_zoom_jauh", max(7, far["z"] - 1)), cfg3.get("grid_jauh", 256), "dem_far.bin"))
# citra rinci (opsional): "rinci": ["rinci/lapak.jpg", ...] di "peta" = petak citra zoom tinggi yang ditempel di atas citra dasar
rinci = [tile_ext(m) for m in pk.get("rinci", [])]
if len(rinci) > 12: sys.exit(f"peta.rinci maksimal 12 petak (sekarang {len(rinci)})")
for e in rinci:
    if max(e["w"], e["h"]) > 8192: print(f"[peringatan] {e['img']} {e['w']}x{e['h']} melewati 8192 px per sisi; perkecil petaknya")
if rinci: print("citra rinci:", ", ".join(f"{e['img'].split('/')[-1]} z{e['z']}" for e in rinci))
if pk.get("jalan_putih"):      # garis jalan putih transparan (opsional), lihat jalan_putih.py
    import jalan_putih
    jalan_putih.buat(P, near, far if far is not near else None, rinci, float(np.mean([math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * near[k] / 2 ** near["z"])))) for k in ("y0", "y1")])), pk.get("jalan_luas"))

# ------------------------------------------------------------------ wilayah (cincin terluar terbesar, disederhanakan)
def rings_of(g):
    g = g.get("geojson", g)
    if g.get("type") == "FeatureCollection": return [r for f in g["features"] for r in rings_of(f["geometry"])]
    if g.get("type") == "Feature": return rings_of(g["geometry"])
    if g["type"] == "Polygon": return [g["coordinates"][0]]
    if g["type"] == "MultiPolygon": return [p[0] for p in g["coordinates"]]
    return []

def dp(pts, eps):
    if len(pts) < 3: return pts
    if pts[0] == pts[-1]:     # cincin tertutup: belah di titik terjauh dari titik awal
        k = max(range(len(pts)), key=lambda i: (pts[i][0] - pts[0][0]) ** 2 + (pts[i][1] - pts[0][1]) ** 2)
        return dp(pts[:k + 1], eps)[:-1] + dp(pts[k:], eps)
    a, b = np.array(pts[0]), np.array(pts[-1]); ab = b - a; L = np.hypot(*ab) or 1e-12
    d = [abs(ab[0] * (p[1] - a[1]) - ab[1] * (p[0] - a[0])) / L for p in pts[1:-1]]
    i = int(np.argmax(d)) + 1
    if d[i - 1] > eps: return dp(pts[:i + 1], eps)[:-1] + dp(pts[i:], eps)
    return [pts[0], pts[-1]]

wil = []
if pk.get("wilayah"):
    rs = rings_of(json.load(open(P(pk["wilayah"]))))
    if rs:
        r = max(rs, key=len)
        wil = [[round(x, 5), round(y, 5)] for x, y in dp([tuple(p) for p in r], cfg3.get("sederhana", 0.0012))]
        print("wilayah:", len(r), "->", len(wil), "titik")

cam = pk.get("kamera", {})
if wil: clon, clat = float(np.mean([p[0] for p in wil])), float(np.mean([p[1] for p in wil]))
else: clon, clat = cam.get("lon"), cam.get("lat")

# ------------------------------------------------------------------ OSM (OpenFreeMap, vektor) untuk lapisan neon
def osm_neon(ext, z=12):
    """jalan per kelas, sungai, waduk/danau, puncak gunung, nama kota -> osm.json (lon/lat).
    Sumber: OpenFreeMap (data © OpenStreetMap contributors, ODbL). Disimpan di cache osm_tiles/."""
    import mapbox_vector_tile
    d = P("osm_tiles"); os.makedirs(d, exist_ok=True)
    try:
        tj = json.load(urllib.request.urlopen(urllib.request.Request("https://tiles.openfreemap.org/planet", headers={"User-Agent": "VideoMapTool/0.2"}), timeout=30))
        url = tj["tiles"][0]
    except Exception as e:
        print("[info] OpenFreeMap tidak bisa diakses, lapisan neon OSM dilewati:", e); return None
    k = 2 ** (z - ext["z"]); X0, Y0, X1, Y1 = ext["x0"] * k, ext["y0"] * k, ext["x1"] * k, ext["y1"] * k
    KEL = {"motorway": "tol", "trunk": "utama", "primary": "utama", "secondary": "kedua", "tertiary": "ketiga", "minor": "kecil", "rail": "rel"}
    out = dict(jalan={v: [] for v in dict.fromkeys(KEL.values())}, sungai=[], air=[], puncak=[], tempat=[])
    def ll(x, y, gx, gy, ext_):
        X = (x + gx / ext_) / 2 ** z; Y = (y + gy / ext_) / 2 ** z
        lon = X * 360 - 180; lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * Y))))
        return [round(lon, 5), round(lat, 5)]
    def lines(geom):
        t, c = geom["type"], geom["coordinates"]
        return [c] if t == "LineString" else c if t == "MultiLineString" else []
    def polys(geom):
        t, c = geom["type"], geom["coordinates"]
        return [c[0]] if t == "Polygon" else [p[0] for p in c] if t == "MultiPolygon" else []
    n = 0
    for x in range(int(X0), int(math.ceil(X1))):
        for y in range(int(Y0), int(math.ceil(Y1))):
            p = f"{d}/{z}_{x}_{y}.pbf"
            if not os.path.exists(p):
                for a in range(3):
                    try:
                        open(p, "wb").write(urllib.request.urlopen(urllib.request.Request(url.format(z=z, x=x, y=y), headers={"User-Agent": "VideoMapTool/0.2"}), timeout=30).read()); break
                    except Exception: time.sleep(1.5 * (a + 1))
            try: T = mapbox_vector_tile.decode(open(p, "rb").read(), default_options={"y_coord_down": True})
            except Exception: continue
            n += 1
            for f in T.get("transportation", {}).get("features", []):
                kel = KEL.get(f["properties"].get("class"))
                if not kel: continue
                ex = T["transportation"].get("extent", 4096)
                for ln in lines(f["geometry"]):
                    pts = dp([tuple(ll(x, y, gx, gy, ex)) for gx, gy in ln], 0.00012)
                    if len(pts) > 1: out["jalan"][kel].append([list(q) for q in pts])
            for f in T.get("waterway", {}).get("features", []):
                if f["properties"].get("class") not in ("river", "canal", "stream"): continue
                ex = T["waterway"].get("extent", 4096)
                for ln in lines(f["geometry"]):
                    pts = dp([tuple(ll(x, y, gx, gy, ex)) for gx, gy in ln], 0.00012)
                    if len(pts) > 1: out["sungai"].append([f["properties"].get("class"), [list(q) for q in pts]])
            for f in T.get("water", {}).get("features", []):
                ex = T["water"].get("extent", 4096)
                for rg in polys(f["geometry"]):
                    pts = dp([tuple(ll(x, y, gx, gy, ex)) for gx, gy in rg], 0.0001)
                    if len(pts) > 3: out["air"].append([list(q) for q in pts])
            for f in T.get("mountain_peak", {}).get("features", []):
                pr = f["properties"]; ex = T["mountain_peak"].get("extent", 4096)
                if pr.get("name") and pr.get("ele"):
                    gx, gy = f["geometry"]["coordinates"]
                    out["puncak"].append(dict(nama=pr.get("name:id") or pr["name"], ele=int(pr["ele"]), lonlat=ll(x, y, gx, gy, ex)))
            for f in T.get("place", {}).get("features", []):
                pr = f["properties"]; ex = T["place"].get("extent", 4096)
                if pr.get("class") in ("city", "town") and pr.get("name"):
                    gx, gy = f["geometry"]["coordinates"]
                    out["tempat"].append(dict(nama=pr["name"], kelas=pr["class"], lonlat=ll(x, y, gx, gy, ex)))
    # buang duplikat titik (fitur titik muncul di beberapa tile)
    for key in ("puncak", "tempat"):
        seen, uniq = set(), []
        for q in sorted(out[key], key=lambda q: -q.get("ele", 0)):
            if q["nama"] in seen: continue
            seen.add(q["nama"]); uniq.append(q)
        out[key] = uniq
    json.dump(out, open(P("osm.json"), "w"), separators=(",", ":"))
    print(f"OSM neon: {n} tile, jalan " + ", ".join(f"{k}={len(v)}" for k, v in out["jalan"].items())
          + f", sungai={len(out['sungai'])}, air={len(out['air'])}, puncak={len(out['puncak'])}, kota={len(out['tempat'])}")
    return "osm.json"

osm = osm_neon(near, cfg3.get("osm_zoom", 12)) if cfg3.get("neon", True) and not BUMI else None

def bangunan_osm(ext, pusat_lonlat, cfg):
    """gedung OSM (OpenFreeMap z14) di sekitar titik fokus -> bangunan.bin (Float32: [n, tinggi_m, x0, z0, ...] km lokal).
    Detail penuh dalam r_dalam km (luas >= 30 m2), gedung besar (>= 200 m2) sampai r_luar km."""
    import mapbox_vector_tile
    z = 14; d = P("osm_tiles"); os.makedirs(d, exist_ok=True)
    try:
        url = json.load(urllib.request.urlopen(urllib.request.Request("https://tiles.openfreemap.org/planet", headers={"User-Agent": "VideoMapTool/0.2"}), timeout=30))["tiles"][0]
    except Exception as e:
        print("[info] OpenFreeMap tidak bisa diakses, gedung 3D dilewati:", e); return None
    KM = 40075.016686 * math.cos(math.radians(clat))
    def merc(lon, lat):
        r = math.radians(lat); return (lon + 180) / 360, (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2
    Xc, Yc = merc(clon, clat)
    fx, fz = [(v - c) * KM for v, c in zip(merc(*pusat_lonlat), (Xc, Yc))]
    r_in, r_out = cfg.get("bangunan_radius_km", 2.6), cfg.get("bangunan_luar_km", 4.5)
    tinggi_min = cfg.get("bangunan_tinggi_min", 4.0)
    k = 2 ** (z - ext["z"]); X0, Y0, X1, Y1 = ext["x0"] * k, ext["y0"] * k, ext["x1"] * k, ext["y1"] * k
    data, n_in, n_out = [], 0, 0
    for x in range(int(X0), int(math.ceil(X1))):
        for y in range(int(Y0), int(math.ceil(Y1))):
            # lewati tile yang seluruhnya di luar r_luar
            cxk = ((x + 0.5) / 2 ** z - Xc) * KM; czk = ((y + 0.5) / 2 ** z - Yc) * KM
            if math.hypot(cxk - fx, czk - fz) > r_out + 2.5: continue
            p = f"{d}/{z}_{x}_{y}.pbf"
            if not os.path.exists(p):
                for a in range(3):
                    try:
                        open(p, "wb").write(urllib.request.urlopen(urllib.request.Request(url.format(z=z, x=x, y=y), headers={"User-Agent": "VideoMapTool/0.2"}), timeout=30).read()); break
                    except Exception: time.sleep(1.5 * (a + 1))
            try: T = mapbox_vector_tile.decode(open(p, "rb").read(), default_options={"y_coord_down": True})
            except Exception: continue
            L = T.get("building", {}); ex = L.get("extent", 4096); mpx = KM * 1000 / 2 ** z / ex   # meter per unit tile
            for f in L.get("features", []):
                pr = f["properties"]
                if pr.get("hide_3d"): continue
                h = max(float(pr.get("render_height") or 5), tinggi_min) - float(pr.get("render_min_height") or 0)
                g = f["geometry"]; polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"] if g["type"] == "MultiPolygon" else []
                for pg in polys:
                    ring = pg[0]
                    if len(ring) < 4: continue
                    a2 = sum(ring[i][0] * ring[i + 1][1] - ring[i + 1][0] * ring[i][1] for i in range(len(ring) - 1))
                    area = abs(a2) / 2 * mpx * mpx
                    if area < 30: continue
                    gx = sum(q[0] for q in ring) / len(ring); gy = sum(q[1] for q in ring) / len(ring)
                    bx = ((x + gx / ex) / 2 ** z - Xc) * KM; bz = ((y + gy / ex) / 2 ** z - Yc) * KM
                    dd = math.hypot(bx - fx, bz - fz)
                    if dd > r_out or (dd > r_in and area < 200): continue
                    # tepi lingkaran dibuat memudar acak (tidak membentuk piringan tegas dari atas)
                    tepi = cfg.get("bangunan_tepi_km", 1.0)
                    if area < 200 and dd > r_in - tepi and ((math.sin(bx * 12.9898 + bz * 78.233) * 43758.5453) % 1) > (r_in - dd) / tepi: continue
                    pts = dp([tuple(q) for q in ring[:-1]] + [tuple(ring[0])], 0.6 / mpx)
                    pts = pts[:-1] if len(pts) > 1 and pts[0] == pts[-1] else pts
                    if len(pts) < 3: continue
                    data += [len(pts), round(h, 1)]
                    for gx_, gy_ in pts: data += [((x + gx_ / ex) / 2 ** z - Xc) * KM, ((y + gy_ / ex) / 2 ** z - Yc) * KM]
                    if dd <= r_in: n_in += 1
                    else: n_out += 1
    np.array(data, dtype=np.float32).tofile(P("bangunan.bin"))
    print(f"gedung 3D: {n_in} dalam {r_in} km + {n_out} besar sampai {r_out} km -> bangunan.bin ({len(data) * 4 / 1e6:.1f} MB)")
    return "bangunan.bin"

bangunan = None
if cfg3.get("bangunan"):
    fk = cfg3.get("bangunan_pusat") or [clon, clat]
    bangunan = bangunan_osm(near, fk, cfg3)

# ------------------------------------------------------------------ salah tulis yang biasanya lolos tanpa pesan
POPUP = ("belah", "duel", "gelembung", "layar", "kipas", "lotre", "cek", "kilat", "stiker", "hujan", "judul", "poster", "susun", "bukti", "ulasan", "papan", "argo", "liputan")
WARNA = ("oranye", "hijau", "biru", "merah", "kuning", "ungu", "tosca", "pink", "emas", "putih")
def periksa(x, letak):
    if isinstance(x, list): [periksa(v, letak) for v in x]
    if not isinstance(x, dict): return
    w = x.get("warna")
    if isinstance(w, str) and not all(v in WARNA or v == "krem" for v in w.split("|")) and not re.fullmatch("#[0-9a-fA-F]{6}", w): print(f"[peringatan] {letak}: warna '{w}' tidak dikenal (jadi hitam); pakai #rrggbb atau {', '.join(WARNA)}")
    for k in ("gambar", "foto"):
        if isinstance(x.get(k), str) and not os.path.exists(P(x[k])): print(f"[peringatan] {letak}: gambar {x[k]} tidak ada")
    [periksa(v, letak) for v in x.values()]
for s in SC:
    for f in s.get("popup", []):
        if f.get("jenis") not in POPUP: print(f"[peringatan] adegan {s['i']}: popup '{f.get('jenis')}' tidak ada" + (" (tulis sejajar dengan \"popup\", bukan di dalamnya)" if f.get("jenis") in ("info", "foto", "pil") else f"; pilihan: {', '.join(POPUP)}"))
        if f.get("penanda") and f["penanda"] not in pk.get("penanda", {}): print(f"[peringatan] adegan {s['i']}: penanda '{f['penanda']}' tidak ada di peta.penanda")
    periksa({k: s.get(k) for k in ("popup", "info", "foto", "pil")}, f"adegan {s['i']}")
periksa(pk.get("penanda", {}), "peta.penanda")

# ------------------------------------------------------------------ keluaran
ad = []
for s in SC:
    a = dict(i=s["i"], t0=s["t0"], t1=s["t1"], vo_d=s["vo_d"], vo=s["vo"], kata=s["kata"],
             sub=[[[k[0], k[1], k[2]] for k in c] for c in potong(s["kata"])],
             kartu=s.get("kartu"), judul=s.get("judul"), wav=os.path.relpath(s["wav"], PROJ))
    if s.get("kartu_pemicu") is not None: a["kartu_t"] = waktu(s, s["kartu_pemicu"])
    if s.get("judul"): a["judul_t"] = waktu(s, s.get("judul_pemicu"))
    if s.get("judul_sampai") is not None: a["judul_sampai"] = s["judul_sampai"]
    if isinstance(s.get("pil"), list): a["pil"] = [dict(q, t=waktu(s, q.get("pemicu"))) for q in s["pil"]]
    elif s.get("pil"): a["pil"] = dict(s["pil"], t=waktu(s, s["pil"].get("pemicu")))
    for k in ("kartu_label", "suasana", "radar", "gempa_durasi", "gempa_kuat"):
        if s.get(k) is not None: a[k] = s[k]
    if s.get("gempa_pemicu") is not None: a["gempa_t"] = waktu(s, s["gempa_pemicu"])
    if s.get("kembang_api_pemicu") is not None: a["kembang_api_t"] = waktu(s, s["kembang_api_pemicu"])
    if s.get("foto"): a["foto"] = [dict(f, t=waktu(s, f.get("pemicu"))) for f in s["foto"]]   # polaroid lokasi
    if s.get("judul_y"): a["judul_y"] = s["judul_y"]   # geser judul adegan ini (bawaan 400)
    if s.get("popup"):   # popup & efek foto (web/popup.js): pemicu di tiap popup, di isi[], kiri, kanan
        a["popup"] = []
        for f in s["popup"]:
            q = dict(f, t=waktu(s, f.get("pemicu")))
            if f.get("henti"): q["henti"] = [round(waktu(s, x) - q["t"], 3) if isinstance(x, str) else x for x in f["henti"]]   # kata = berhenti tepat saat diucapkan
            if f.get("isi"): q["isi"] = [dict(x, t=waktu(s, x.get("pemicu"))) for x in f["isi"]]
            if (f.get("panel") or {}).get("harga_pemicu") is not None: q["panel"] = dict(f["panel"], harga_t=waktu(s, f["panel"]["harga_pemicu"]), **({"tambahan": dict(f["panel"]["tambahan"], t=waktu(s, f["panel"]["tambahan"]["pemicu"]))} if f["panel"].get("tambahan") else {}))
            for k in ("kiri", "kanan"):
                if f.get(k):
                    q[k] = dict(f[k])
                    if f[k].get("pemicu") is not None: q[k]["t"] = waktu(s, f[k]["pemicu"])
                    if f[k].get("sampai") is not None: q[k]["t1"] = waktu(s, f[k]["sampai"])
            if q.get("jenis") == "duel":   # tanpa "sampai", kartu yang disebut dulu berhenti saat kartu lainnya disebut
                kk = sorted((q[k] for k in ("kiri", "kanan") if q.get(k) and "t" in q[k]), key=lambda x: x["t"])
                if len(kk) == 2 and kk[0]["t"] < kk[1]["t"]: kk[0].setdefault("t1", kk[1]["t"])
            a["popup"].append(q)
    if s.get("info"): a["info"] = [dict(f, t=waktu(s, f.get("pemicu"))) for f in s["info"]]   # kartu info lokasi (rating bintang, chip, cap)
    m = s.get("peta") or {}
    a["gumpalan"] = [dict(g, t=waktu(s, g.get("pemicu"))) for g in m.get("gumpalan", [])]
    if m.get("sungai"): a["sungai_t"] = waktu(s, m.get("sungai_pemicu"))
    if m.get("lon") is not None: a["fokus"] = dict(lon=m["lon"], lat=m["lat"], zoom=m.get("zoom", 12))
    if s.get("kamera3d"): a["kamera3d"] = [dict(k, t=waktu(s, k.get("pemicu", k.get("t", 0)), 0)) for k in s["kamera3d"]]
    for k in ("wilayah_pemicu", "label_wilayah_pemicu"):
        if s.get(k) is not None: a[k.replace("_pemicu", "_t")] = waktu(s, s[k])
    ad.append(a)

# garis/rute: waktu mulai dari kata pemicu di adegan tertentu ("adegan": indeks)
rute = []
for r in pk.get("rute", []):
    r = dict(r)
    if r.get("adegan") is not None:
        s = SC[int(r["adegan"])]; r["t"] = waktu(s, r.get("pemicu"))
    rute.append(r)
area = None     # area menyala di dalam wilayah (opsional): area_peta.py
if pk.get("area"):
    import area_peta
    area = area_peta.buat(P, pk["area"], wil)
    for a in area["isi"]: a["nyala"] = [dict(t=(t0 := waktu(SC[int(n["adegan"])], n.get("pemicu"))), t1=round(t0 + n.get("durasi", 4), 3), kuat=n.get("kuat", 1)) for n in a["nyala"]]
model = []     # ikon landmark 3D: [{jenis, lonlat, skala, adegan, pemicu, hilang_adegan, hilang_pemicu}]
for m in pk.get("model", []):
    m = dict(m)
    if m.get("adegan") is not None: m["t"] = waktu(SC[int(m["adegan"])], m.get("pemicu"))
    if m.get("hilang_adegan") is not None: m["hilang_t"] = waktu(SC[int(m["hilang_adegan"])], m.get("hilang_pemicu"))
    model.append(m)

if len(SB.get("kredit", "")) > 109:   # satu baris 19 px: lewat ~109 huruf ujung kiri-kanannya terpotong layar
    print(f"[peringatan] kredit {len(SB['kredit'])} huruf, terpotong di layar; ringkas jadi maks 109 dan pindahkan sisanya ke deskripsi")

out = dict(W=1080, H=1920, FPS=SB.get("fps", 30), T=TOTAL, judul_video=SB.get("judul_video", ""),
           kredit=SB.get("kredit", ""), kata_kunci=SB.get("kata_kunci", []),
           akun=SB.get("akun", "@lewatsiniajah"), label_wilayah=SB.get("label_wilayah", ""),
           peta=dict(dekat=near, jauh=far if far is not near else None, **({"bumi": {**json.load(open(P("bumi.json"))), **pk["bumi"]}} if BUMI else {}), **({"rinci": rinci} if rinci else {}), **({"area": area} if area else {}), **({"kota": [{k: v for k, v in q.items() if k != "pusat"} for q in json.load(open(P("kota.json"))) if q["pusat"] == [clon, clat]]} if cfg3.get("kota_dekat") and os.path.exists(P("kota.json")) else {}), pusat=[clon, clat], osm=osm, bangunan=bangunan,
                     penanda=pk.get("penanda", {}), sungai=pk.get("sungai", []), kamera=cam, rute=rute, model=model, **({"kendaraan": pk["kendaraan"]} if pk.get("kendaraan") else {})),
           wilayah=wil, adegan=ad, gaya=SB.get("3d", {}))
json.dump(out, open(P("proyek3d.json"), "w"), ensure_ascii=False, indent=1)
print(f"proyek3d.json siap: {len(ad)} adegan, {TOTAL:.2f} detik")
