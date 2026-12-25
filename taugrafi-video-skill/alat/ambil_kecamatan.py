#!/usr/bin/env python3
"""Batas semua kecamatan di satu kabupaten (BPS lewat HDX/OCHA, CC BY-IGO) -> GeoJSON kecil dengan properties.nama, untuk peta.area mesin 3D.
  python3 ambil_kecamatan.py idn_admin_boundaries.gdb.zip "Karanganyar" data/kec.geojson
Unduh sekali (±219 MB): https://data.humdata.org/dataset/cod-ab-idn → idn_admin_boundaries.gdb.zip. Pasang: pip install pyogrio shapely numpy
Cadangan bila server BIG (diorama/batas.py) mati; OpenStreetMap umumnya tidak punya batas kecamatan di Jawa Tengah. Kredit: "Batas: BPS/OCHA"."""
import json, sys
import pyogrio, shapely
from shapely.geometry import mapping
z, kab, keluar = sys.argv[1:4]
m, _, g, f = pyogrio.raw.read(f"/vsizip/{z}", layer="idn_admin3", where="adm2_name='%s'" % kab.replace("'", "''"), columns=["adm3_name", "adm2_name", "adm1_name"])      # adm2_name wajib ikut dibaca: tanpa itu saringannya diam-diam menghasilkan 0
N = f[list(m["fields"]).index("adm3_name")]; F = []
if not len(N): sys.exit(f"'{kab}' tidak ditemukan. Tulis seperti di BPS: 'Malang' (kabupaten), 'Kota Malang' (kota)")
for n, q in zip(N, shapely.from_wkb(g)):
    q = shapely.make_valid(q); q = max(getattr(q, "geoms", [q]), key=lambda x: x.area)
    F.append(dict(type="Feature", properties=dict(nama=n), geometry=mapping(shapely.set_precision(q.simplify(.0002), 1e-6))))
json.dump(dict(type="FeatureCollection", features=F), open(keluar, "w")); print(len(F), "kecamatan:", ", ".join(sorted(N)))
