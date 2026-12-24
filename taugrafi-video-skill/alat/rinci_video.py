#!/usr/bin/env python3
"""Catat SEMUA isi video dari proyek3d.json (berkas yang benar-benar dibaca mesin) -> RINCIAN.md, detik demi detik.
Dipakai supaya contoh gaya ditulis dari data, bukan dari ingatan.   python3 rinci_video.py <folder_proyek> keluar.md"""
import json, math, os, sys
P, OUT = sys.argv[1:3]; J = lambda f: json.load(open(os.path.join(P, f)))
D = J('proyek3d.json'); G = D['gaya']; PT = D['peta']; S = D['adegan']; SX = sorted(J('sfx3d.json'), key=lambda s: s['t']) if os.path.exists(os.path.join(P, 'sfx3d.json')) else []
n1 = lambda x: f'{x:.2f}'.rstrip('0').rstrip('.').replace('.', ',') if isinstance(x, float) else str(x)
def rapi(v):
    if isinstance(v, float): return n1(v)
    if isinstance(v, list): return '[' + ', '.join(rapi(x) for x in v) + ']'
    if isinstance(v, dict): return '{' + ', '.join(f'{k}: {rapi(x)}' for k, x in v.items()) + '}'
    return str(v)
def par(p, buang): return '; '.join(f'{k} {rapi(v)}' for k, v in p.items() if k not in buang and v is not None)
o = []; w = o.append
w(f"# Rincian video: {D['judul_video']}\n\nDibuat otomatis oleh `alat/rinci_video.py` dari `proyek3d.json` (berkas yang dibaca mesin). Jangan diedit tangan: ubah storyboard, lalu buat ulang.\nWaktu dalam detik video; angka dalam kurung = detik sejak adegan mulai. Layar {D['W']}x{D['H']}, {D['FPS']} fps, panjang {n1(D['T'])} detik, {len(S)} adegan.\n")
w('## Setelan umum\n| Kunci | Nilai |\n|---|---|'); w(f"| kredit bawah | {D['kredit']} |\n| akun | {D['akun']} |\n| label wilayah | {D['label_wilayah']} |")
for k, v in sorted(G.items()): w(f'| 3d.{k} | {rapi(v)} |')
w('\n## Titik\n| Label pin | Warna | Lintang, bujur |\n|---|---|---|')
for k, v in PT['penanda'].items(): w(f"| {k} | {v['warna']} | {v['lonlat'][1]}, {v['lonlat'][0]} |")
if PT.get('area'):
    w('\n## Kecamatan menyala\n| Kecamatan | Warna | Menyala pada detik |\n|---|---|---|')
    for a in PT['area']['isi']: w(f"| {a['nama']} | {a['warna']} | " + ', '.join(f"{n1(x['t'])}–{n1(x['t1'])}" + (f" (kuat {n1(x['kuat'])})" if x['kuat'] != 1 else '') for x in a['nyala']) + ' |')
w('\n## Citra\n| Lapis | Berkas | Sudut (bujur, lintang) |\n|---|---|---|')
for k in ('jauh', 'dekat'): w(f"| {k} | {PT[k].get('img') or PT[k].get('berkas') or '-'} | {rapi(PT[k].get('sudut') or PT[k].get('bbox') or '-')} |")
for r in PT.get('rinci') or []: w(f"| rinci | {r.get('img') or r.get('berkas')} | {rapi(r.get('sudut') or r.get('bbox') or '-')} |")
w('\n## Garis rute\n| Ruas | Mulai | Selesai | Panjang jalan | Tebal, terang, warna |\n|---|---|---|---|---|')
def km(T): return sum(math.hypot((b[0] - a[0]) * 110.3, (b[1] - a[1]) * 110.6) for a, b in zip(T, T[1:]))
for i, r in enumerate(PT['rute']): w(f"| {i + 1} | {n1(r['t'])} | {n1(r['t'] + r['durasi'])} | {n1(round(km(r['titik']), 1))} km | {r.get('lebar')}, {n1(r.get('terang'))}, {r.get('warna')} |")
for a in S:
    t0 = a['t0']; e = []
    def tambah(t, apa, isi): e.append((t, apa, isi))
    w(f"\n## Adegan {a['i']} · {os.path.basename(a['wav'])[:-4].split('_', 1)[1]} · detik {n1(t0)}–{n1(a['t1'])}\n**Suara:** {a['vo']}\n\n**Waktu kata:** " + ' '.join(f'{k}@{n1(round(x - t0, 2))}' for k, x, _ in a['kata']) + '\n')
    if a.get('judul'): tambah(a['judul_t'], 'judul', f"\"{a['judul']}\"" + (f"; y {a['judul_y']}" if a.get('judul_y') else ''))
    if a.get('wilayah_t') is not None: tambah(a['wilayah_t'], 'batas kabupaten', 'mulai digambar, lalu isi keemasan')
    for p in a.get('pil') or []: tambah(p['t'], 'pil', f"\"{p['teks']}\" {p['warna']}")
    for g in a.get('gumpalan') or []: tambah(g['t'], 'pin jatuh', g['penanda'] + (' (tanpa label)' if g.get('label') is False else ''))
    for p in a.get('popup') or []:
        isi = f"\"{p['teks']}\"; " if p.get('teks') else ''
        tambah(p['t'], p['jenis'], isi + par(p, {'jenis', 'teks', 't', 'pemicu', 'isi'}) + (('; isi: ' + ' / '.join(par(q, {'pemicu'}) for q in p['isi'])) if p.get('isi') else ''))
    for p in a.get('info') or []: tambah(p['t'], 'kartu info', par(p, {'t', 'pemicu'}))
    for p in a.get('foto') or []:
        if isinstance(p, dict): tambah(p['t'], 'polaroid', par(p, {'t', 'pemicu'}))
    for s in SX:
        if t0 <= s['t'] < a['t1'] or (a['i'] == 0 and s['t'] < t0): tambah(s['t'], 'bunyi', f"{s['j']} ({n1(float(s['v']))})")
    w('| Detik | Apa | Rincian |\n|---|---|---|'); B = {}
    for t, apa, isi in sorted(e, key=lambda q: q[0]):
        if apa == 'bunyi': B.setdefault(round(t, 1), []).append(f'{isi}'); continue
        w(f"| {n1(round(t, 2))} ({n1(round(t - t0, 2))}) | {apa} | {isi.replace('|', '/')} |")
    if B: w('\n**Bunyi:** ' + '; '.join(f"{n1(k)} {', '.join(v)}" for k, v in B.items()))
    K = a.get('kamera3d') or []
    if K:
        w('\n**Kamera** (jarak km, miring derajat dari tegak lurus, arah derajat):\n| Detik | Bujur, lintang | Jarak | Miring | Arah | Gerak |\n|---|---|---|---|---|---|'); L = len(K); ambil = range(L) if L <= 9 else sorted({0, L - 1, *(round(i * (L - 1) / 8) for i in range(9))})
        for i in ambil: k = K[i]; w(f"| {n1(round(k['t'], 2))} | {k['lon']}, {k['lat']} | {n1(k['jarak_km'])} | {n1(k['miring'])} | {n1(k['arah'])} | {k.get('ease', 'inOutSine')} |")
        if L > 9: w(f'\n({L} kunci kamera; ditampilkan {len(ambil)}. Lengkapnya di `storyboard.json`.)')
open(OUT, 'w').write('\n'.join(o) + '\n'); print(OUT, len('\n'.join(o)) // 1024, 'KB', len(S), 'adegan')
