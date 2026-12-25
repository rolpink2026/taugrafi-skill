#!/usr/bin/env python3
"""Langkah pertama revisi: ukur video yang sudah ada, tulis daftar perbaikannya. Tidak mengubah proyek aslinya.
  python3 daftar_revisi.py <proyek>                          hanya melihat (REVISI.md + REVISI_foto.jpg ditulis di folder proyek)
  python3 daftar_revisi.py <proyek> --salin <proyek_v2>      salin proyeknya dulu (tanpa video dan potongan render), daftar ditulis di salinan
Panduan lengkap: references/revisi.md"""
import json, os, shutil, subprocess, sys
try: sys.stdout.reconfigure(encoding='utf-8')
except Exception: pass
from PIL import Image, ImageDraw, ImageOps
A = sys.argv[1:]; s = A[A.index('--salin') + 1] if '--salin' in A and A.index('--salin') + 1 < len(A) else None; P = next((x for x in A if not x.startswith('--') and x != s), None)
if not P or ('--salin' in A and not s): sys.exit(__doc__)
if not os.path.isfile(os.path.join(P, 'proyek3d.json')): sys.exit(f'{P} bukan folder proyek mesin 3D (tidak ada proyek3d.json). Cari folder yang berisi storyboard.json dan scenes_vo.json.')
if s:
    if os.path.exists(s): sys.exit(f'{s} sudah ada, pilih nama lain.')
    if os.path.realpath(s).startswith(os.path.realpath(P) + os.sep): sys.exit('Salinan tidak boleh berada di dalam proyek aslinya.')
    shutil.copytree(P, s, ignore=lambda d, n: [x for x in n if (os.path.samefile(d, P) and (x.startswith('bagian') or x in ('pratinjau3d', 'qa', 'seg3d'))) or x.lower().endswith('.mp4')]); print('disalin ke', s); P = s
D = json.load(open(os.path.join(P, 'proyek3d.json'), encoding='utf-8')); T = D['T']; pop = lambda a, *j: [q for q in a.get('popup') or [] if q['jenis'] in j]; M = []; jam = lambda t: f'{int(t // 60)}:{t % 60:04.1f}'
F = sorted(((q['t'], q['t'] + q.get('durasi', 4), q, a) for a in D['adegan'] for q in pop(a, 'layar')), key=lambda x: x[0]); R = []; I = [(f['t'], f['t'] + (f.get('durasi') or 4.6), f['nama']) for a in D['adegan'] for f in a.get('info') or []]
for x, y, q, a in F:
    if R and x <= R[-1][1] + .6: R[-1][1] = max(R[-1][1], y); R[-1][2] += 1
    else: R.append([x, y, 1])
    if y - x > 5.5: M.append((x, f"foto {q['gambar']} tampil {y - x:.1f} detik", 'pendekkan jadi 2-4 detik'))
    for u, v, n in I:
        if min(y, v) - max(x, u) > .3: M.append((max(x, u), f"kartu {n} muncul di atas foto {q['gambar']}", 'munculkan kartunya sesudah foto selesai, di atas peta'))
for a in D['adegan']:
    for q in a.get('foto') or []:
        for f in a.get('info') or []:
            if isinstance(q, dict) and q.get('t') is not None:
                tt = min(q['t'] + (q.get('durasi') or 3.2) + .45, f['t'] + (f.get('durasi') or 4.6)) - max(q['t'], f['t'])
                if tt > .7: M.append((max(q['t'], f['t']), f"kartu {f['nama']} menimpa polaroid {q['gambar']} {tt:.1f} detik", 'munculkan bergantian'))
for x, y, n in R:
    if y - x > 6 and n > 1: M.append((x, f'{n} foto berturut-turut {y - x:.1f} detik tanpa peta', 'sisakan satu foto terbaik, kembali ke peta, atau ganti benda 3D'))
pf = 100 * sum(y - x for x, y, _ in R) / T; nb = [(q['t'], q) for a in D['adegan'] for q in pop(a, 'poster', 'belah')]
if F:
    c = min(8, len(F)); W, H = 230, 409; L = Image.new('RGB', (c * W, -(-len(F) // c) * (H + 34)), '#15181d'); g = ImageDraw.Draw(L)
    for i, (x, y, q, a) in enumerate(F):
        p = os.path.join(P, q['gambar']); X, Y = i % c * W, i // c * (H + 34); g.text((X + 5, Y + 3), f"{i + 1}. detik {x:.1f}, {y - x:.1f} dtk", fill='#fff'); g.text((X + 5, Y + 17), os.path.basename(q['gambar'])[:30], fill='#ffd24a')
        if os.path.isfile(p): L.paste(ImageOps.fit(ImageOps.exif_transpose(Image.open(p)).convert('RGB'), (W - 4, H)), (X, Y + 32))
        else: M.append((x, f"{q['gambar']} tidak ada di folder", 'cari fotonya atau ganti'))
    L.save(os.path.join(P, 'REVISI_foto.jpg'), quality=86)
k = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cek_gaya.py'), P], capture_output=True, text=True, encoding='utf-8', errors='replace', env=dict(os.environ, PYTHONUTF8='1')); G = [x for x in k.stdout.splitlines() if x.startswith(('SALAH', 'AWAS'))]
O = [f"# Daftar revisi: {D.get('judul_video') or os.path.basename(os.path.abspath(P))}", '', f'Panjang {T:.1f} detik, {len(D["adegan"])} adegan. Foto selayar **{pf:.0f}%** (batas 20%), benda 3D besar {len(nb)} momen, foto berturut-turut terpanjang {max([y - x for x, y, _ in R] or [0]):.1f} detik (batas 6).', '',
     '## Catatan user (tulis persis kata-katanya, satu baris satu catatan)', '', '| No | Kata user | Detik | Golongan (A gambar / B kalimat / C peta) | Perbaikan | Selesai |', '|---|---|---|---|---|---|', '| 1 |  |  |  |  |  |', '',
     '## Ditemukan alat', '', '| Detik | Masalah | Usul perbaikan | Selesai |', '|---|---|---|---|'] + [f'| {jam(t)} | {a} | {b} |  |' for t, a, b in sorted(M, key=lambda m: m[0])] + ([] if M else ['| - | tidak ada masalah foto |  |  |'])
O += ['', '## Foto yang dipakai (nilai satu-satu dari REVISI_foto.jpg)', '', '| No | Detik | Foto | Lama | Objek | Pertahankan / ganti / buang |', '|---|---|---|---|---|---|'] + [f"| {i + 1} | {jam(x)} | {q['gambar']} | {y - x:.1f} dtk | {q.get('objek') or '?'} |  |" for i, (x, y, q, a) in enumerate(F)]
O += ['', '## Hasil cek_gaya.py', ''] + ([f'- {x}' for x in G] or [f'- {(k.stdout.strip().splitlines() or k.stderr.strip().splitlines() or ["tidak ada keluaran"])[-1]}'])
f = os.path.join(P, 'REVISI.md'); n = 2
while os.path.exists(f): f = os.path.join(P, f'REVISI_{n}.md'); n += 1
open(f, 'w', encoding='utf-8').write('\n'.join(O) + '\n'); print('\n'.join(O[2:3] + ['']) + f'{len(M)} masalah foto, ' + (f'{len(G)} catatan cek_gaya' if 'HASIL:' in k.stdout else 'cek_gaya.py TIDAK JALAN (lihat baris terakhir daftar)') + f' -> {f}'); F and print('lihat juga', os.path.join(P, 'REVISI_foto.jpg'))
