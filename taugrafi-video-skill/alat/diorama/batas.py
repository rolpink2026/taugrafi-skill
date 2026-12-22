#!/usr/bin/env python3
"""Ambil batas wilayah resmi (BIG, geoservices.big.go.id) lalu sederhanakan jadi GeoJSON kecil untuk Peta Diorama.

  python3 batas.py data "Pekalongan" --kec "Doro,Talun" --desa "Lolong@Karanganyar" [--prov "Jawa Tengah"] [--daftar]

Hasil: data/<nama>.geojson (kabupaten, tiap kecamatan, tiap desa) dan data/<provinsi>.geojson bila --prov diisi.
--daftar hanya mencetak nama kecamatan dan desanya. Nama kabupaten ditulis seperti di BIG: "Pekalongan" = kabupaten, "Kota Pekalongan" = kota.
Pasang: pip install shapely. Kredit di video: "Batas: BIG".
"""
import argparse, json, math, os, sys, time, urllib.parse, urllib.request
from shapely.geometry import shape, mapping, Polygon, MultiPolygon
from shapely.ops import unary_union
from shapely import make_valid, set_precision, transform
B = "https://geoservices.big.go.id/rbi/rest/services/BATASWILAYAH"

def ambil(lapisan, where, **tambahan):
    q = dict(where=where, outFields="*", outSR=4326, returnZ="false", returnM="false", f="geojson", **tambahan)
    for coba in range(3):
        try:
            r = urllib.request.Request(f"{B}/{lapisan}/query?" + urllib.parse.urlencode(q), headers={"User-Agent": "VideoMapTool/0.2"})
            d = json.load(urllib.request.urlopen(r, timeout=180)); time.sleep(1)
            if "features" in d: return d["features"]
            sys.exit(f"BIG menolak: {str(d)[:300]}")
        except OSError as e:
            if coba == 2: sys.exit(f"BIG tidak bisa dihubungi: {e}")
            time.sleep(4 * (coba + 1))

def dua(c): return [float(c[0]), float(c[1])] if isinstance(c[0], (int, float)) else [dua(x) for x in c]
def titik(g): return sum(len(p.exterior.coords) + sum(len(r.coords) for r in p.interiors) for p in getattr(g, "geoms", [g]))

class Ukur:
    """derajat <-> meter di sekitar satu lintang, supaya penyederhanaan dihitung dalam meter."""
    def __init__(s, lat): s.kx, s.ky = 111320 * math.cos(math.radians(lat)), 110600
    def m(s, g): return transform(g, lambda a: a * [s.kx, s.ky])
    def d(s, g): return transform(g, lambda a: a / [s.kx, s.ky])

def gabung(G, celah, luas_min):
    u = unary_union([g.buffer(celah, join_style=2) for g in G]).buffer(-celah, join_style=2)
    P = [Polygon(p.exterior, [r for r in p.interiors if Polygon(r).area > luas_min]) for p in getattr(u, "geoms", [u]) if p.area > luas_min]
    return P[0] if len(P) == 1 else MultiPolygon(P)

def simpan(folder, nama, g, U, maks, desimal=6):
    t = .5
    while True:
        s = g.simplify(t)
        if titik(s) <= maks and s.is_valid: break
        t *= 1.15
    o = set_precision(U.d(s), 10 ** -desimal); f = os.path.join(folder, nama.lower().replace(" ", "_") + ".geojson"); json.dump(mapping(o), open(f, "w"))
    c = o.representative_point(); b = o.bounds
    print(f"{f}: {titik(s)} titik, toleransi {t:.0f} m, {g.area/1e6:.1f} km2, tengah {c.x:.4f},{c.y:.4f}, lebar {(b[2]-b[0])*U.kx/1000:.1f} km, tinggi {(b[3]-b[1])*U.ky/1000:.1f} km")

def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("folder"); a.add_argument("kabupaten"); a.add_argument("--kec", default=""); a.add_argument("--desa", default=""); a.add_argument("--prov", default=""); a.add_argument("--daftar", action="store_true"); a = a.parse_args()
    kutip = lambda s: s.replace("'", "''")
    F = ambil("BATAS_DESAKEL_AR/MapServer/0", f"WADMKK='{kutip(a.kabupaten)}'")
    if not F: sys.exit(f"'{a.kabupaten}' tidak ada di BIG. Coba tanpa kata Kabupaten, atau 'Kota ...'")
    kec = {}
    for x in F: kec.setdefault(str(x["properties"]["WADMKC"]), []).append(x)
    if a.daftar:
        for k in sorted(kec): print(f"{k} ({len(kec[k])}): " + ", ".join(sorted(str(x["properties"]["NAMOBJ"]) for x in kec[k])))
        return
    os.makedirs(a.folder, exist_ok=True); lat = shape(dict(F[0]["geometry"], coordinates=dua(F[0]["geometry"]["coordinates"]))).centroid.y; U = Ukur(lat)
    geo = lambda x: U.m(make_valid(shape(dict(x["geometry"], coordinates=dua(x["geometry"]["coordinates"]))))).buffer(0)
    simpan(a.folder, a.kabupaten, gabung([geo(x) for x in F], .5, 2000), U, 1200)
    for k in filter(None, (s.strip() for s in a.kec.split(","))):
        if k not in kec: sys.exit(f"kecamatan '{k}' tidak ada. Pilihan: {', '.join(sorted(kec))}")
        simpan(a.folder, k, gabung([geo(x) for x in kec[k]], .5, 2000), U, 400)
    for d in filter(None, (s.strip() for s in a.desa.split(","))):
        n, _, k = d.partition("@"); c = [x for x in F if x["properties"]["NAMOBJ"] == n and (not k or x["properties"]["WADMKC"] == k)]
        if len(c) != 1: sys.exit(f"desa '{d}': ketemu {len(c)}. Tulis Desa@Kecamatan; lihat --daftar")
        simpan(a.folder, n, gabung([geo(c[0])], .5, 500), U, 400)
    if a.prov:
        P = ambil("BATAS_WILAYAH/MapServer/12", f"WADMPR='{kutip(a.prov)}'", maxAllowableOffset=.0003)
        simpan(a.folder, a.prov, gabung([geo(x) for x in P], 40, 300000), U, 1500, 5)
if __name__ == "__main__": main()
