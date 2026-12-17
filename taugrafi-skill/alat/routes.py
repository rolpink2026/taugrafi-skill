#!/usr/bin/env python3
"""Koordinat tempat (Nominatim) + garis rute jalan (OSRM) -> places.json, routes.json.

Pakai:  PROJECT=/path/proyek python3 routes.py rute.json [--mesin motor|mobil] [--hindari-tol]

Mesin:
- motor (bawaan): Valhalla publik (valhalla1.openstreetmap.de) profil motor_scooter, tanpa tol &
  jalan bebas hambatan. Server membatasi 200 km per permintaan, jadi tiap ruas dipecah ±100 km
  dengan titik bantu diambil dari garis rute mobil OSRM, lalu disambung. Gagal -> jatuh ke OSRM.
- mobil: OSRM publik (profil mobil, bisa lewat tol) + laporan tol per potongan.
rute.json:
{
  "places": {"JAKARTA": "Monas, Jakarta", "CIREBON": "Kota Cirebon", ...},
  "manual": {"CONGOT": [110.0533, -7.8975]},     # koordinat isi sendiri bila nyasar/tak ketemu
  "routes": {"pantura": ["JAKARTA", "CIREBON", ...], "selatan": [...]},
  "bbox":   [105.0, -5.8, 115.0, -8.9]           # barat, utara, timur, selatan (disarankan)
}

Fitur:
- Geocoding mencari PERMUKIMAN dulu (kota/desa), dibatasi bbox, lalu dicek: titik yang
  melenceng > 60 km dari garis titik sebelum-sesudahnya diberi PERINGATAN (nama mirip nyasar).
- OSRM publik memakai profil MOBIL, jadi rute bisa lewat TOL (motor dilarang). Setiap potongan
  tol dilaporkan: km dari awal, panjang, nama jalan, kota terdekat.
- --hindari-tol: otomatis menambah titik antara di pusat kota terdekat dari tiap potongan tol
  lalu menghitung ulang (maks 5 putaran). Titik tambahan dicetak; pindahkan ke rute.json bila cocok.
Batas pemakaian: Nominatim 1 permintaan/detik; OSRM publik secukupnya.
"""
import json, math, os, re, sys, time, urllib.parse, urllib.request
UA = {"User-Agent": "VideoRuteTool/0.2 (one-off route map)"}
P = os.environ.get("PROJECT", os.getcwd())
cfg = json.load(open(sys.argv[1])); AVOID = "--hindari-tol" in sys.argv
BB = cfg.get("bbox")
SETTLE = {"city", "town", "village", "suburb", "hamlet", "municipality", "administrative", "quarter", "neighbourhood"}

def nom(path, **prm):
    prm.setdefault("format", "json")
    u = f"https://nominatim.openstreetmap.org/{path}?" + urllib.parse.urlencode(prm)
    r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30)); time.sleep(1.1); return r

def geocode(q):
    base = dict(q=q, limit=3, countrycodes="id")
    if BB: base.update(viewbox=f"{BB[0]},{BB[1]},{BB[2]},{BB[3]}", bounded=1)
    for extra in (dict(featureType="settlement"), {}):
        r = nom("search", **base, **extra)
        if r: return r[0]
    return None

def km(a, b):
    R = 6371; la1, la2 = math.radians(a[1]), math.radians(b[1])
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin(math.radians(b[0] - a[0]) / 2) ** 2
    return 2 * R * math.asin(math.sqrt(h))

def off_line(p, a, b):
    """jarak (km) titik p ke ruas a-b (pendekatan datar)."""
    lat0 = math.radians((a[1] + b[1]) / 2); sx = 111.32 * math.cos(lat0); sy = 110.57
    ax, ay, bx, by, px, py = a[0] * sx, a[1] * sy, b[0] * sx, b[1] * sy, p[0] * sx, p[1] * sy
    dx, dy = bx - ax, by - ay; L = dx * dx + dy * dy or 1e-9
    t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))

# ------------------------------------------------------------------ geocoding
places = {}; manual = cfg.get("manual", {})
for k, q in cfg.get("places", {}).items():
    if k in manual: continue
    r = geocode(q)
    places[k] = [float(r["lon"]), float(r["lat"])] if r else None
    tag = f"{r.get('class')}/{r.get('type')}" if r else ""
    note = ("" if (not r or r.get("type") in SETTLE or r.get("class") in ("place", "boundary"))
            else "  (landmark, ok)" if r.get("class") in ("historic", "tourism", "amenity", "leisure", "natural")
            else "  <- bukan permukiman/landmark, cek!")
    print(f"{k:20s} {places[k]} {tag:22s} {(r['display_name'][:60] if r else 'TIDAK KETEMU -> isi di manual')}{note}")
places.update(manual)
missing = [k for k, v in places.items() if v is None]
if missing: sys.exit(f"Koordinat belum ada: {missing}. Tambahkan di 'manual' lalu jalankan lagi.")
for name, wps in cfg.get("routes", {}).items():
    for i in range(1, len(wps) - 1):
        d = off_line(places[wps[i]], places[wps[i - 1]], places[wps[i + 1]])
        span = km(places[wps[i - 1]], places[wps[i + 1]])
        if d > max(60, span * 0.6):
            print(f"  PERINGATAN geocoding: {wps[i]} melenceng {d:.0f} km dari garis {wps[i-1]}–{wps[i+1]} (rute {name}). "
                  f"Kemungkinan nyasar; isi koordinat di 'manual'.")
json.dump(places, open(os.path.join(P, "places.json"), "w"), indent=1)

# ------------------------------------------------------------------ routing
isTol = lambda nm: bool(re.search(r"\b(tol|toll)\b", nm or "", re.I))
def osrm(points):
    coords = ";".join(f"{x:.5f},{y:.5f}" for x, y in points)
    u = f"https://router.project-osrm.org/route/v1/driving/{coords}?overview=full&geometries=geojson&steps=true"
    return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90))["routes"][0]

# ------------------------------------------------------------------ Valhalla (motor)
def _decode(s, prec=6):
    coords = []; i = lat = lon = 0
    while i < len(s):
        for k in (0, 1):
            sh = r = 0
            while True:
                b = ord(s[i]) - 63; i += 1; r |= (b & 0x1f) << sh; sh += 5
                if b < 0x20: break
            d = ~(r >> 1) if r & 1 else r >> 1
            if k == 0: lat += d
            else: lon += d
        coords.append([lon / 10 ** prec, lat / 10 ** prec])
    return coords

def valhalla_leg(a, b):
    body = {"locations": [{"lon": a[0], "lat": a[1]}, {"lon": b[0], "lat": b[1]}], "costing": "motor_scooter",
            "costing_options": {"motor_scooter": {"use_highways": 0, "use_tolls": 0}}, "directions_options": {"units": "kilometers"}}
    req = urllib.request.Request("https://valhalla1.openstreetmap.de/route", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", **UA})
    d = json.load(urllib.request.urlopen(req, timeout=180)); time.sleep(1.0); t = d["trip"]
    return t["summary"]["length"], _decode(t["legs"][0]["shape"]), bool(t["summary"].get("has_toll"))

def sample_along(coords, step_km=100):
    out = [coords[0]]; acc = 0.0
    for p, q in zip(coords, coords[1:]):
        acc += km(p, q)
        if acc >= step_km: out.append(q); acc = 0.0
    if out[-1] != coords[-1]: out.append(coords[-1])
    return out

def route_motor(points):
    """rute motor tanpa tol: anchor dari garis OSRM tiap ±100 km -> Valhalla per potongan."""
    total = 0.0; shape = []; legs = []; toll = False
    for a, b in zip(points, points[1:]):
        try: anchors = sample_along(osrm([a, b])["geometry"]["coordinates"], 100)
        except Exception: anchors = [a, b]
        anchors[0], anchors[-1] = a, b; L_leg = 0.0
        for p, q in zip(anchors, anchors[1:]):
            L, sh, tl = valhalla_leg(p, q); L_leg += L; shape += sh if not shape else sh[1:]; toll |= tl
        legs.append(round(L_leg, 1)); total += L_leg
    return dict(distance=total * 1000, geometry={"coordinates": shape}, legs=[{"distance": l * 1000} for l in legs], has_toll=toll)

def toll_stretches(r):
    out = []; cum = 0.0; cur = None
    for lg in r["legs"]:
        for st in lg.get("steps", []):
            pts = st["geometry"]["coordinates"] if isinstance(st.get("geometry"), dict) else None
            if isTol(st.get("name")):
                if cur is None: cur = dict(km0=cum, names=set(), a=st["maneuver"]["location"], b=st["maneuver"]["location"], d=0.0)
                cur["names"].add(st["name"]); cur["d"] += st["distance"]; cur["b"] = pts[-1] if pts else st["maneuver"]["location"]
            elif cur is not None and st["distance"] > 300:
                out.append(cur); cur = None
            cum += st["distance"]
    if cur: out.append(cur)
    return [s for s in out if s["d"] > 1000]

def near_town(lon, lat):
    try:
        r = nom("reverse", lat=lat, lon=lon, zoom=10)
        a = r.get("address", {}); nm = a.get("city") or a.get("town") or a.get("county") or a.get("municipality") or a.get("state_district")
        if not nm: return None, None
        g = geocode(nm)
        return nm, ([float(g["lon"]), float(g["lat"])] if g else None)
    except Exception: return None, None

MESIN = sys.argv[sys.argv.index("--mesin") + 1] if "--mesin" in sys.argv else "motor"
out = {}
for name, wps in cfg.get("routes", {}).items():
    pts = [places[w] for w in wps]; labels = list(wps); added = []
    if MESIN == "motor":
        try:
            r = route_motor(pts)
            print(f"rute {name} (motor, Valhalla): {r['distance']/1000:.1f} km, per ruas {[l['distance']/1000 for l in r['legs']]}, tol: {'ADA' if r['has_toll'] else 'tidak'}")
            out[name] = dict(coords=r["geometry"]["coordinates"], km=r["distance"] / 1000, toll_km=0.0 if not r["has_toll"] else None,
                             legs=[round(l["distance"] / 1000, 1) for l in r["legs"]], wps=labels, mesin="valhalla-motor")
            continue
        except Exception as e:
            print(f"  Valhalla gagal ({e}); jatuh ke OSRM mobil + laporan tol.")
    for it in range(6 if AVOID else 1):
        r = osrm(pts); st = toll_stretches(r); tol = sum(s["d"] for s in st) / 1000
        print(f"rute {name}{' (putaran '+str(it+1)+')' if AVOID else ''}: {r['distance']/1000:.1f} km, tol ±{tol:.0f} km")
        for s in st:
            mid = [(s["a"][0] + s["b"][0]) / 2, (s["a"][1] + s["b"][1]) / 2]
            s["town"], s["town_xy"] = near_town(*mid)
            print(f"    tol km {s['km0']/1000:.0f}–{(s['km0']+s['d'])/1000:.0f} (±{s['d']/1000:.0f} km) {', '.join(sorted(s['names']))[:70]}"
                  f" | dekat {s['town'] or '?'} ({mid[1]:.3f},{mid[0]:.3f})")
        if not st or not AVOID: break
        # sisipkan pusat kota terdekat di antara titik rute yang mengapit potongan tol
        inserted = False
        for s in st:
            if not s["town_xy"] or s["town"] in [a[0] for a in added]: continue
            best = min(range(1, len(pts)), key=lambda i: off_line(s["town_xy"], pts[i - 1], pts[i]))
            pts.insert(best, s["town_xy"]); labels.insert(best, s["town"].upper()); added.append((s["town"], s["town_xy"])); inserted = True
        if not inserted:
            print("    tidak bisa menambah titik otomatis lagi; tambahkan titik antara di jalan arteri secara manual."); break
    if tol > 1:
        print(f"  PERINGATAN: rute {name} masih lewat ±{tol:.0f} km TOL (motor dilarang). Tambahkan titik antara di jalan arteri.")
    if added: print(f"  titik antara ditambahkan: {[(a, [round(c, 4) for c in xy]) for a, xy in added]}")
    out[name] = dict(coords=r["geometry"]["coordinates"], km=r["distance"] / 1000, toll_km=round(tol, 1),
                     legs=[round(l["distance"] / 1000, 1) for l in r["legs"]], wps=labels, mesin="osrm-mobil")
json.dump(out, open(os.path.join(P, "routes.json"), "w"))
