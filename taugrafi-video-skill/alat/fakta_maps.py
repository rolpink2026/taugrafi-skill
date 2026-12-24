#!/usr/bin/env python3
"""Ubah teks data Google Maps kiriman user (durian.txt) jadi fakta.json, sumber tunggal angka di kartu, naskah, dan deskripsi.
  python3 fakta_maps.py durian.txt fakta.json        Nomor telepon dan tautan sengaja tidak ikut disimpan."""
import json, re, sys
s = open(sys.argv[1], encoding='utf-8').read(); q = lambda p, b: (re.search(p, b) or [None, None])[1]; R = []
baca = q(r'dibaca (\d+ \w+ \d{4})', s)
for b in re.split(r'\n(?=\s*\d+\. )', '\n' + s):
    if not re.match(r'\s*\d+\. ', b): continue
    k = q(r'Koordinat: (-?[\d.]+, ?-?[\d.]+)', b); r = q(r'Rating ([\d,]+)', b); H = dict(re.findall(r'(Senin|Selasa|Rabu|Kamis|Jumat|Sabtu|Minggu) (Buka 24 jam|Tutup|[\d.]+[–-][\d.]+)', q(r'Jam: ([^\n]*)', b) or ''))
    R.append(dict(nama=re.match(r'\s*\d+\. (.*?)(?: \([^()]*\))?\s*\n', b)[1].strip(), jenis=q(r'\d+\. .*\(([^()]*)\)\s*\n', b), rating=float(r.replace(',', '.')) if r else None, ulasan=int((q(r'dari ([\d.]+) ulasan', b) or '0').replace('.', '')) or None, alamat=q(r'Alamat: ([^\n]*)', b), jam=H or None, koordinat=[float(x) for x in k.split(',')] if k else None, sumber='Google Maps (kiriman user)', dibaca=baca))
json.dump(dict(dibaca=baca, tempat=R), open(sys.argv[2], 'w'), ensure_ascii=False, indent=1); print(len(R), 'tempat;', ', '.join(f"{x['nama']} {x['rating']}/{x['ulasan']}" for x in R))
