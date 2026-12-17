#!/usr/bin/env python3
"""Cari koordinat tempat (Nominatim) dan garis rute jalan (OSRM) -> places.json, routes.json.

Pakai:  PROJECT=/path/proyek python3 routes.py rute.json
rute.json:
{
  "places": {"CIAMIS": "Alun-alun Ciamis", "PANTAI DRINI": "Pantai Drini", ...},
  "manual": {"CONGOT": [110.0533, -7.8975]},          # koordinat isi sendiri bila tidak ketemu
  "routes": {"tengah": ["CIAMIS", "BANJAR", ...], "pansela": [...]},
  "bbox": [108.0, -7.0, 111.0, -8.4]                  # opsional: barat, utara, timur, selatan
}
Hasil geocoding SELALU dicek: nama mirip bisa nyasar (mis. "Kota Banjar" -> Banjarmasin,
"Cilacap" -> tengah kabupaten). Tulis nama lengkap ("Kota Banjar, Jawa Barat",
"Alun-alun Cilacap") atau isi koordinat di "manual".
Hormati batas pemakaian: Nominatim 1 permintaan/detik, OSRM publik secukupnya.
"""
import json, os, sys, time, urllib.parse, urllib.request
UA = {"User-Agent": "VideoRuteTool/0.1 (one-off route map)"}
P = os.environ.get("PROJECT", os.getcwd())
cfg = json.load(open(sys.argv[1]))
places = {}
for k, q in cfg.get("places", {}).items():
    prm = dict(q=q, format="json", limit=1, countrycodes="id")
    if cfg.get("bbox"): b = cfg["bbox"]; prm.update(viewbox=f"{b[0]},{b[1]},{b[2]},{b[3]}", bounded=1)
    u = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(prm)
    r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30))
    places[k] = [float(r[0]["lon"]), float(r[0]["lat"])] if r else None
    print(f"{k:22s}", places[k], (r[0]["display_name"][:70] if r else "TIDAK KETEMU -> isi di 'manual'"))
    time.sleep(1.2)
places.update(cfg.get("manual", {}))
missing = [k for k, v in places.items() if v is None]
if missing: sys.exit(f"Koordinat belum ada: {missing}. Tambahkan di 'manual' lalu jalankan lagi.")
json.dump(places, open(os.path.join(P, "places.json"), "w"), indent=1)
out = {}
for name, wps in cfg.get("routes", {}).items():
    coords = ";".join(f"{places[w][0]:.5f},{places[w][1]:.5f}" for w in wps)
    u = f"https://router.project-osrm.org/route/v1/driving/{coords}?overview=full&geometries=geojson&steps=true"
    r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60))["routes"][0]
    out[name] = dict(coords=r["geometry"]["coordinates"], km=r["distance"] / 1000, legs=[round(l["distance"] / 1000, 1) for l in r["legs"]], wps=wps)
    print(f"rute {name}: {r['distance']/1000:.1f} km, per ruas {out[name]['legs']}")
    import re as _re
    isTol = lambda nm: bool(_re.search(r"\b(tol|toll)\b", nm or "", _re.I))
    ruas = {}
    for lg in r["legs"]:
        for st in lg.get("steps", []):
            if isTol(st.get("name")): ruas[st["name"]] = ruas.get(st["name"], 0) + st["distance"]
    tol = sum(ruas.values())
    if tol > 1000:
        for nm, d in sorted(ruas.items(), key=lambda x: -x[1])[:8]: print(f"    tol: {nm} ±{d/1000:.0f} km")
        print(f"  PERINGATAN: ±{tol/1000:.0f} km lewat jalan TOL (profil OSRM = mobil). Motor dilarang lewat tol:\n"
              f"  tambahkan titik antara di jalan arteri (mis. kota-kota Pantura/jalan nasional) lalu jalankan lagi.")
json.dump(out, open(os.path.join(P, "routes.json"), "w"))
