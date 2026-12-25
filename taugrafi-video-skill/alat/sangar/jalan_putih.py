"""Garis jalan putih transparan di atas citra satelit (seperti peta hybrid). Opsional: "peta": {"jalan_putih": true}.

Dipanggil siapkan3d.py. Data jalan OpenStreetMap (OpenFreeMap) diubah jadi gambar JARAK ke jalan terdekat (meter), bukan gambar garis,
jadi tepi garis tetap tajam sedekat apa pun kamera. Merah = jalan besar (tol/nasional/provinsi), hijau = jalan sedang, biru = jalan kecil/gang.
Hasil: jalan_dekat.png (seluas citra dekat) dan jalan_jauh.png (citra jauh; gang hanya di dalam petak rinci yang zoom-nya >= 16).
"""
import json, math, os, time, urllib.request
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import numpy as np

JARAK = 96.0                                              # meter = nilai 255
KEL = {"motorway": 0, "trunk": 0, "primary": 0, "secondary": 0, "tertiary": 1, "minor": 2}
UA = {"User-Agent": "VideoMapTool/0.2"}

def petak(z, X0, Y0, X1, Y1, cache):
    """garis jalan per kelas dalam koordinat Mercator 0..1, dari petak vektor zoom z"""
    import mapbox_vector_tile
    os.makedirs(cache, exist_ok=True); n = 2 ** z
    T = [(x, y) for x in range(int(X0 * n), int(math.ceil(X1 * n))) for y in range(int(Y0 * n), int(math.ceil(Y1 * n)))]
    url = None
    if any(not os.path.exists(f"{cache}/{z}_{x}_{y}.pbf") for x, y in T):
        url = json.load(urllib.request.urlopen(urllib.request.Request("https://tiles.openfreemap.org/planet", headers=UA), timeout=30))["tiles"][0]
    def ambil(q):
        p = f"{cache}/{z}_{q[0]}_{q[1]}.pbf"
        for a in range(3):
            if os.path.exists(p): return
            try: b = urllib.request.urlopen(urllib.request.Request(url.format(z=z, x=q[0], y=q[1]), headers=UA), timeout=30).read(); open(p, "wb").write(b)
            except Exception: time.sleep(1.5 * (a + 1))
    with ThreadPoolExecutor(4) as ex: list(ex.map(ambil, T))
    L, gagal = [[], [], []], 0
    for x, y in T:
        try: V = mapbox_vector_tile.decode(open(f"{cache}/{z}_{x}_{y}.pbf", "rb").read(), default_options={"y_coord_down": True}).get("transportation", {})
        except Exception: gagal += 1; continue
        ex = V.get("extent", 4096)
        for f in V.get("features", []):
            k = KEL.get(f["properties"].get("class")); g = f["geometry"]
            if k is None: continue
            for ln in [g["coordinates"]] if g["type"] == "LineString" else g["coordinates"] if g["type"] == "MultiLineString" else []:
                a = np.asarray(ln, float) / ex; L[k].append((a + (x, y)) / n)
    if gagal: print(f"[peringatan] {gagal} dari {len(T)} petak jalan z{z} gagal diunduh")
    return L

def _blok(a):
    """satu blok satu kelas: gambar garis 1 px di ukuran 2x -> jarak Euclid -> ukuran asli (0..255)"""
    from PIL import Image, ImageDraw
    from scipy.ndimage import distance_transform_edt, gaussian_filter
    Q, bw, bh, pad, mpp, jarak = a; M = Image.new("L", (bw, bh), 255); d = ImageDraw.Draw(M)
    for q in Q: d.line([tuple(p) for p in q], fill=0, width=1)
    D = gaussian_filter(distance_transform_edt(np.asarray(M)).astype(np.float32), 0.8)
    D = D.reshape(bh // 2, 2, bw // 2, 2).mean((1, 3))[pad:-pad, pad:-pad] * mpp / 2
    return np.clip(np.round(D / jarak * 255), 0, 255).astype(np.uint8)

def raster(L, X0, Y0, X1, Y1, w, h, mpp, blok=1280, jarak=JARAK):
    """jarak (meter) ke jalan terdekat per kelas; dihitung di ukuran 2x per blok supaya tepinya halus"""
    out = np.full((h, w, 3), 255, np.uint8); pad = int(jarak / mpp) + 4; S = np.array([w / (X1 - X0), h / (Y1 - Y0)]) * 2; J = []
    for k in range(3):
        P = [(a - (X0, Y0)) * S for a in L[k]]; B = [(p.min(0), p.max(0)) for p in P]
        for by in range(0, h, blok):
            for bx in range(0, w, blok):
                x0, y0 = (bx - pad) * 2, (by - pad) * 2; bw, bh = (min(blok, w - bx) + 2 * pad) * 2, (min(blok, h - by) + 2 * pad) * 2
                Q = [(p - (x0, y0)).astype(np.float32) for p, (a, b) in zip(P, B) if b[0] >= x0 and a[0] <= x0 + bw and b[1] >= y0 and a[1] <= y0 + bh]
                if Q: J.append((k, bx, by, (Q, bw, bh, pad, mpp, jarak)))
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as ex:
        for (k, bx, by, _), D in zip(J, ex.map(_blok, [j[3] for j in J])): out[by:by + D.shape[0], bx:bx + D.shape[1], k] = D
    return out

def buat(P, near, far, rinci, lintang, luas=None):
    """luas (opsional, "peta": {"jalan_luas": {"dekat": 9, "jauh": 8, "jarak": 1600}}): untuk satu provinsi atau lebih. Petak vektor zoom rendah (tol, nasional, provinsi)
    dan jarak yang lebih panjang supaya garisnya tetap terlihat dari ratusan km. Tanpa ini: perilaku lama, petak zoom 14 (satu kabupaten)."""
    zd, zj, jr = (luas["dekat"], luas["jauh"], float(luas.get("jarak", 1600))) if luas else (14, 12, JARAK); tambah = [zd, zj] if luas else []
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    cache = P("osm_tiles")
    for e, nama in ((near, "jalan_dekat.png"), (far, "jalan_jauh.png")):
        if e is None: continue
        tanda = json.dumps([e["z"], e["x0"], e["y0"], e["w"], e["h"], jr, [] if e is near else [[r["z"], r["x0"], r["y0"], r["w"], r["h"]] for r in rinci], *tambah])
        if os.path.exists(P(nama)) and os.path.exists(P(nama + ".tanda")) and open(P(nama + ".tanda")).read() == tanda:      # petanya sama: pakai lagi
            e["jalan"] = nama; e["jalan_m"] = jr; continue
        n = 2 ** e["z"]; X0, Y0, X1, Y1 = e["x0"] / n, e["y0"] / n, e["x1"] / n, e["y1"] / n
        mpp = 40075016.686 * math.cos(math.radians(lintang)) * (X1 - X0) / e["w"]
        if e is near: G = raster(petak(zd, X0, Y0, X1, Y1, cache), X0, Y0, X1, Y1, e["w"], e["h"], mpp, jarak=jr)
        else:
            G = raster(petak(zj, X0, Y0, X1, Y1, cache), X0, Y0, X1, Y1, e["w"], e["h"], mpp, jarak=jr)
            for r in [r for r in rinci if r["z"] >= 16]:      # di petak rinci: data lengkap sampai gang
                m = 2 ** r["z"]; q = [max(0, int((r["x0"] / m - X0) / (X1 - X0) * e["w"])), max(0, int((r["y0"] / m - Y0) / (Y1 - Y0) * e["h"])),
                                      min(e["w"], int((r["x1"] / m - X0) / (X1 - X0) * e["w"])), min(e["h"], int((r["y1"] / m - Y0) / (Y1 - Y0) * e["h"]))]
                if q[2] - q[0] < 8 or q[3] - q[1] < 8: continue
                bx = [X0 + (X1 - X0) * q[0] / e["w"], Y0 + (Y1 - Y0) * q[1] / e["h"], X0 + (X1 - X0) * q[2] / e["w"], Y0 + (Y1 - Y0) * q[3] / e["h"]]
                G[q[1]:q[3], q[0]:q[2]] = raster(petak(14, *bx, cache), *bx, q[2] - q[0], q[3] - q[1], mpp)
        Image.fromarray(G).save(P(nama), compress_level=3); e["jalan"] = nama; e["jalan_m"] = jr; open(P(nama + ".tanda"), "w").write(tanda)
        print(f"jalan putih {nama}: {e['w']}x{e['h']}, {mpp:.1f} m/px, tertutup jalan besar {np.mean(G[..., 0] < 20) * 100:.1f}%, sedang {np.mean(G[..., 1] < 20) * 100:.1f}%, kecil {np.mean(G[..., 2] < 20) * 100:.1f}%")
