"""Area menyala (kecamatan/desa di dalam wilayah) untuk mesin 3D: poligon -> tekstur "jarak ke batas", supaya tepinya tajam di zoom berapa pun.
Dipanggil siapkan3d.py bila storyboard punya peta.area:
  "area": {"berkas": "data/kec.geojson", "isi": [{"nama": "Ngadirojo", "warna": "oranye", "asal": [lon, lat], "nyala": [{"adegan": 0, "pemicu": 2.1, "durasi": 4, "kuat": 1}]}]}
berkas = FeatureCollection dengan properties.nama. asal = titik mulai gelombang warnanya (biasanya pin pertama di area itu). Maks 8 area."""
import json, math, hashlib, os
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt as edt
JANGKAU = 4.0                                             # km: jarak terjauh yang disimpan
def merc(lo, la): r = math.radians(la); return (lo + 180) / 360, (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2
def cincin(g): return [q[0] for q in ([g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"])]
def buat(P, spek, wil):
    JK = float(spek.get("jangkau") or JANGKAU); tp = JK * 1.25      # "jangkau" (km, opsional): untuk satu provinsi isi ±0,16 x jari-jari wilayah, kalau tidak cahayanya bocor ke luar batas
    F = {f["properties"]["nama"].lower(): f["geometry"] for f in json.load(open(P(spek["berkas"])))["features"]}; isi = spek["isi"]; assert len(isi) <= 8, "maks 8 area"
    for a in isi: assert a["nama"].lower() in F, f"area '{a['nama']}' tidak ada di {spek['berkas']}; yang ada: {sorted(F)}"
    lo, la = [p[0] for p in wil], [p[1] for p in wil]; kos = math.cos(math.radians(sum(la) / len(la))); mx, my = tp / (111.32 * kos), tp / 110.6
    A, B = merc(min(lo) - mx, max(la) + my), merc(max(lo) + mx, min(la) - my); W = 1800; H = round(W * (B[1] - A[1]) / (B[0] - A[0])); km = 40075.0 * kos * (B[0] - A[0]) / W
    kunci = hashlib.sha1(json.dumps([spek["berkas"], [a["nama"] for a in isi], len(wil), os.path.getsize(P(spek["berkas"])), W] + ([JK] if spek.get("jangkau") else []), sort_keys=True).encode()).hexdigest()[:12]
    n = -(-(len(isi) + 1) // 3); nama = [f"area_{kunci}_{i}.png" for i in range(n)]
    if not all(os.path.exists(P(f)) for f in nama):
        def sdf(rs):
            m = Image.new("L", (W * 2, H * 2)); d = ImageDraw.Draw(m)
            for r in rs: d.polygon([((merc(*p[:2])[0] - A[0]) / (B[0] - A[0]) * W * 2, (merc(*p[:2])[1] - A[1]) / (B[1] - A[1]) * H * 2) for p in r], fill=255)
            q = np.asarray(m) > 0; s = (edt(q) - edt(~q)) * km / 2; s = s.reshape(H, 2, W, 2).mean((1, 3)); return np.clip((s / JK * .5 + .5) * 255, 0, 255).round().astype(np.uint8)
        K = [sdf([wil])] + [sdf(cincin(F[a["nama"].lower()])) for a in isi]; K += [np.zeros((H, W), np.uint8)] * (3 * n - len(K))
        for i, f in enumerate(nama): Image.fromarray(np.dstack(K[3 * i:3 * i + 3])).save(P(f))
    print(f"area menyala: {', '.join(a['nama'] for a in isi)} ({W}x{H}, {km * 1000:.0f} m/px)")
    return dict(img=nama, sudut=[[min(lo) - mx, max(la) + my], [max(lo) + mx, min(la) - my]], jangkau=JK, isi=[dict(nama=a["nama"], warna=a.get("warna", "oranye"), asal=a["asal"], nyala=a.get("nyala", []), kuat=a.get("kuat", 1)) for a in isi])
