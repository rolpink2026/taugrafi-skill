#!/usr/bin/env python3
"""Ubah teks data Google Maps kiriman user (durian.txt) jadi fakta.json, sumber tunggal angka di kartu, naskah, dan deskripsi.
  python3 fakta_maps.py durian.txt fakta.json        Nomor telepon dan tautan sengaja tidak ikut disimpan.
  python3 fakta_maps.py durian.txt fakta.json --ulasan fakta_semua.json      gaya 14: + nomor urut, telepon, dan semua teks ulasan. Hanya untuk folder proyek, JANGAN disimpan ke repo.
Bentuk teksnya, per tempat: "1. Nama (Jenis)", "Rating 4,5 dari 120 ulasan", "Alamat: …", "Telepon: …", "Jam buka: Senin 08.00–17.00; …", "- 5 bintang, 2 bulan lalu, oleh NAMA PENGULAS: \"…\"" (bagian oleh boleh tidak ada; bentuk Petik Peta "- NAMA, 5 bintang, 2 bulan lalu, mengunggah 3 foto: …" juga terbaca), "Koordinat: -7.5, 111.2"; sekali di atas: "dibaca 26 Desember 2026". Kiriman user bentuknya lain: rapikan dulu ke bentuk ini."""
import json, re, sys
s = open(sys.argv[1], encoding='utf-8').read(); s = re.sub(r'(?m)^(\s*- )([^\n"]+?), (\d) bintang, ([^:\n]+?)(?:, mengunggah [^:\n]*)?: "', r'\1\3 bintang, \4, oleh \2: "', s); q = lambda p, b: (re.search(p, b) or [None, None])[1]; R = []
baca = q(r'dibaca (\d+ \w+ \d{4})', s)
for b in re.split(r'\n(?=\s*\d+\. )', '\n' + s):
    if not re.match(r'\s*\d+\. ', b): continue
    k = q(r'Koordinat: (-?[\d.]+, ?-?[\d.]+)', b); r = q(r'Rating ([\d,]+)', b); H = dict(re.findall(r'(Senin|Selasa|Rabu|Kamis|Jumat|Sabtu|Minggu)(?: \([^()]*\))? (Buka 24 jam|Tutup|[\d.]+[–-][\d.]+)', q(r'Jam(?: buka)?: ([^\n]*)', b) or ''))
    R.append(dict(nama=re.match(r'\s*\d+\. (.*?)(?: \([^()]*\))?\s*\n', b)[1].strip(), jenis=q(r'\d+\. .*\(([^()]*)\)\s*\n', b), rating=float(r.replace(',', '.')) if r else None, ulasan=int((q(r'dari ([\d.]+) ulasan', b) or '0').replace('.', '')) or None, alamat=q(r'Alamat: ([^\n]*)', b), jam=H or None, koordinat=[float(x) for x in k.split(',')] if k else None, sumber='Google Maps (kiriman user)', dibaca=baca))
if not R: sys.exit('0 tempat terbaca: bentuk teksnya belum sesuai (lihat keterangan di atas)')
if '--ulasan' in sys.argv:
    B = [b for b in re.split(r'\n(?=\s*\d+\. )', '\n' + s) if re.match(r'\s*\d+\. ', b)]; U = [dict(no=i + 1, **r, telepon=q(r'Telepon: ([^\n]*)', b), ulasan_teks=[dict(bintang=int(x), waktu=w.strip(), teks=t, **({'nama': n.strip()} if n else {})) for x, w, n, t in re.findall(r'- (\d) bintang, ([^:\n]+?)(?:, oleh ([^\n]+?))?: "(.*?)"(?=\s*(?:\n|$))', b, re.S)]) for i, (r, b) in enumerate(zip(R, B))]
    json.dump(dict(_catatan='HANYA untuk folder proyek: berisi nomor telepon dan ulasan orang', dibaca=baca, tempat=U), open(sys.argv[sys.argv.index('--ulasan') + 1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('ulasan:', sum(len(x['ulasan_teks']) for x in U), 'dari', len(U), 'tempat')
json.dump(dict(dibaca=baca, tempat=R), open(sys.argv[2], 'w'), ensure_ascii=False, indent=1); print(len(R), 'tempat;', ', '.join(f"{x['nama']} {x['rating']}/{x['ulasan']}" for x in R))
