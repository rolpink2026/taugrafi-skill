#!/usr/bin/env python3
"""Kota 3D di dekat tiap titik untuk peta biasa (opsional, web/kotadekat.js): bangunan bertinggi asli beratap citra satelit, pohon, bayangan, mobil, dan motor.

  python3 siapkan3d.py storyboard.json          # sekali dulu, supaya pusat petanya ada
  python3 siapkan_kota.py <proyek>              # membaca "3d": {"kota_dekat": [{"nama", "lon", "lat"}, ...]} -> kota.json + berkasnya
  python3 siapkan3d.py storyboard.json          # kota.json ikut dipasang

Datanya sama dengan gaya Bumi 3D (siapkan_bumi.py): Overture Maps, Google Open Buildings 2.5D, Esri, OpenStreetMap. Butuh: overturemaps rasterio shapely scipy pillow mapbox-vector-tile numpy."""
import json, math, os, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor
P = os.path.abspath(sys.argv[1]); os.chdir(P); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import siapkan_bumi as B
GESER = {"motorway": 5.2, "trunk": 5.2, "primary": 2.9, "secondary": 2.3, "tertiary": 1.7, "minor": 1.1, "service": .8}      # jarak lajur dari sumbu jalan (m)

def jalan_dekat(lon, lat, r_m=620):
    """semua jalan di sekitar titik, dipotong di tepi lingkaran: [[geser_m, besar 0/1, [[lon, lat], ...]], ...]"""
    z = 14; n = 2 ** z; X, Y = B.merc(lon, lat); q = r_m / 1000 / (B.KM_EQ * math.cos(math.radians(lat))); out = []
    for x in range(int((X - q) * n), int((X + q) * n) + 1):
        for y in range(int((Y - q) * n), int((Y + q) * n) + 1):
            for c, a in B.vektor(z, x, y):
                if c not in GESER: continue
                S = []
                for p in a:
                    o, l = B.lonlat((x + p[0]) / n, (y + p[1]) / n); dalam = math.hypot((o - lon) * 110300 * math.cos(math.radians(lat)) / math.cos(math.radians(7.8)), (l - lat) * 110574) < r_m and -.01 <= p[0] <= 1.01 and -.01 <= p[1] <= 1.01
                    if dalam: S.append([round(o, 7), round(l, 7)])
                    elif S: out.append([GESER[c], int(c not in ("minor", "service")), S]); S = []
                if S: out.append([GESER[c], int(c not in ("minor", "service")), S])
    return [q for q in out if len(q[2]) > 1]

def satu(a):
    T, pusat = a; t = time.time(); p = B.J(f"denah_{T['nama']}.geojson"); r = T.get("r_kota_m", 1500)
    if not os.path.exists(p):
        dx, dy = r / (111320 * math.cos(math.radians(T["lat"]))), r / 110574
        subprocess.run([sys.executable, "-m", "overturemaps.cli", "download", f"--bbox={T['lon'] - dx:.6f},{T['lat'] - dy:.6f},{T['lon'] + dx:.6f},{T['lat'] + dy:.6f}", "-f", "geojson", "--type=building", "-o", p], check=True, timeout=400)
    k = B.kota(({**T, "r_kota_m": r}, pusat)); k["jalan"] = jalan_dekat(T["lon"], T["lat"]); print(f"{T['nama']}: {len(k['jalan'])} ruas jalan, {time.time() - t:.0f} dtk", flush=True); return k

def pilah(K):
    """titik yang berdekatan: tiap bangunan, pohon, dan jalan hanya milik titik terdekat, supaya tidak digambar dua kali"""
    import numpy as np
    k = B.KM_EQ * math.cos(math.radians(K[0]["pusat"][1])); xz = [tuple((v - c) * k for v, c in zip(B.merc(q["lon"], q["lat"]), B.merc(*q["pusat"]))) for q in K]
    for i, q in enumerate(K):
        lain = [(x - xz[i][0], z - xz[i][1]) for j, (x, z) in enumerate(xz) if j != i]; milik = lambda x, z: all(x * x + z * z <= (x - a) ** 2 + (z - b) ** 2 for a, b in lain)
        d = np.fromfile(q["berkas"], np.float32); out = []; n0 = n1 = p = 0
        while p < len(d): n = int(d[p]); e = p + 4 + 2 * n; n0 += 1; (milik(float(d[p + 4:e:2].mean()), float(d[p + 5:e:2].mean())) and (out.append(d[p:e]), n1 := n1 + 1)); p = e
        np.concatenate(out).tofile(q["berkas"]); t = np.fromfile(q["pohon"], np.float32).reshape(-1, 4); np.array([r for r in t if milik(float(r[0]), float(r[1]))], np.float32).tofile(q["pohon"])
        J = []
        for lj, besar, L in q["jalan"]:
            S = []
            for o, l in L:
                X, Y = B.merc(o, l); c = B.merc(q["lon"], q["lat"])
                if milik((X - c[0]) * k, (Y - c[1]) * k): S.append([o, l])
                elif S: J.append([lj, besar, S]); S = []
            if S: J.append([lj, besar, S])
        q["jalan"] = [v for v in J if len(v[2]) > 1]; print(f"{q['nama']}: {n1} dari {n0} bangunan, {len(q['jalan'])} ruas jalan")
    json.dump(K, open("kota.json", "w"))

if __name__ == "__main__":
    K = json.load(open("storyboard.json"))["3d"]["kota_dekat"]; pusat = json.load(open("proyek3d.json"))["peta"]["pusat"]
    lama = {k["nama"]: k for k in (json.load(open("kota.json")) if os.path.exists("kota.json") else []) if k.get("pusat") == pusat}; baru = [k for k in K if k["nama"] not in lama or (lama[k["nama"]]["lon"], lama[k["nama"]]["lat"]) != (k["lon"], k["lat"])]
    hasil = dict(lama)
    with ProcessPoolExecutor(3) as ex:
        for k in ex.map(satu, [(k, pusat) for k in baru]): k["pusat"] = pusat; hasil[k["nama"]] = k; json.dump([hasil[q["nama"]] for q in K if q["nama"] in hasil], open("kota.json", "w"))
    pilah([hasil[q["nama"]] for q in K if q["nama"] in hasil])
    print("kota.json:", ", ".join(q["nama"] for q in K if q["nama"] in hasil))
