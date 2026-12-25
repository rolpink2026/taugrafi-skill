#!/usr/bin/env python3
"""Lembar kontak video, untuk dilihat sebelum dikirim.
  python3 lembar.py video.mp4 keluar.jpg [--jumlah 48] [--kolom 12] [--dari 0] [--sampai 60]
  python3 lembar.py --diam <proyek> keluar.jpg [--detik 50.3,53.6]      dari gambar diam <proyek>/pratinjau3d/t_050.30.jpg (hasil render3d.mjs --still)
  python3 lembar.py --banding lama.mp4 baru.mp4 keluar.jpg [--detik 3,9.5,20]     baris atas = lama, bawah = baru, detik yang sama"""
import subprocess, sys
try: sys.stdout.reconfigure(encoding='utf-8')
except Exception: pass
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
import glob, os
A = sys.argv[1:]; opsi = lambda n, d: type(d)(A[A.index(n) + 1]) if n in A else d; b = '--banding' in A; P = [x for i, x in enumerate(A) if not x.startswith('--') and (i == 0 or not A[i - 1].startswith('--') or A[i - 1] in ('--banding', '--diam'))]
if len(P) != (3 if b else 2): sys.exit(__doc__)
if '--diam' in A:
    F = sorted(glob.glob(os.path.join(P[0], 'pratinjau3d', 't_*.jpg'))); q = opsi('--detik', ''); q and (F := [os.path.join(P[0], 'pratinjau3d', f't_{float(x):06.2f}.jpg') for x in q.split(',')]); k = min(opsi('--kolom', 7), len(F)); W, H = 286, 508
    if not F: sys.exit('belum ada gambar diam di ' + os.path.join(P[0], 'pratinjau3d'))
    S = Image.new('RGB', (k * W, -(-len(F) // k) * (H + 18)), '#111'); d = ImageDraw.Draw(S)
    for i, f in enumerate(F): x, y = i % k * W, i // k * (H + 18); S.paste(Image.open(f).convert('RGB').resize((W - 4, H)), (x, y + 16)); d.text((x + 4, y + 3), os.path.basename(f)[2:-4], fill='#fff')
    S.save(P[-1], quality=90); print(P[-1], len(F), 'gambar'); sys.exit(0)
W, H = 192, 341; lama = lambda v: float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', v], capture_output=True, text=True, check=True).stdout)
def gambar(x):
    v, t = x; r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', v, '-frames:v', '1', '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return Image.frombytes('RGB', (W, H), r) if len(r) == W * H * 3 else None
V = P[:-1]; T1 = min(lama(v) for v in V) - .1; n = opsi('--jumlah', 24 if b else 48); k = opsi('--kolom', 12); d0, d1 = opsi('--dari', 0.0), min(opsi('--sampai', T1), T1); dt = opsi('--detik', '')
T = [float(x) for x in dt.split(',')] if dt else [d0 + (d1 - d0) * i / max(1, n - 1) for i in range(n)]; k = min(k, len(T)); m = len(V)
with ThreadPoolExecutor(3) as e: G = [list(e.map(gambar, [(v, t) for t in T])) for v in V]
S = Image.new('RGB', (k * (W + 4), -(-len(T) // k) * m * (H + 14)), '#111'); d = ImageDraw.Draw(S)
for j, L in enumerate(G):
    for i, (t, g) in enumerate(zip(T, L)):
        x, y = i % k * (W + 4), (i // k * m + j) * (H + 14); d.text((x + 2, y + 1), f'{t:.1f}' + (' LAMA' if b and not j else ' BARU' if b else ''), fill='#ffd24a' if b and j else '#fff'); g and S.paste(g, (x, y + 13))
S.save(P[-1], quality=88); print(P[-1], S.size, f'{len(T)} detik' + ('' if all(g for L in G for g in L) else ', ADA YANG KOSONG'))
