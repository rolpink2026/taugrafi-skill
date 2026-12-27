#!/usr/bin/env python3
"""Lembar kontak video, untuk dilihat sebelum dikirim.
  python3 lembar.py video.mp4 keluar.jpg [--jumlah 48] [--kolom 12] [--dari 0] [--sampai 60]
  python3 lembar.py --diam <proyek> keluar.jpg [--detik 50.3,53.6]      dari gambar diam <proyek>/pratinjau3d/t_050.30.jpg (hasil render3d.mjs --still)
  python3 lembar.py --banding lama.mp4 baru.mp4 keluar.jpg [--detik 3,9.5,20]     baris atas = lama, bawah = baru, detik yang sama
  python3 lembar.py --video masukan.mp4 foto/vid_x.jpg --dari 9.5 --lama 3.2     potongan video user jadi lembar bingkai untuk popup "susun" ("video": isi vid_x.json yang ikut ditulis)
  python3 lembar.py --halus masukan.mp4 foto/vid_x.jpg --dari 2.1 --lama 2.4 --kartu 860x600 [--fokus 0.5,0.4] [--zoom 1.1] [--redam 8] [--lambat 1.8]
     gaya 14: 30 gambar/detik penuh (tidak patah-patah), gambar kembar/berhenti dari rekaman aslinya dibuang lalu diisi, goyangan tangan diredam (--redam 0 kalau ada pergantian sudut),
     dipotong pas ukuran kartu. --kartu = w x h kartu "susun" berjudul; di kartunya tulis "zoom": 1, "fokus": [0.5, 0.5]. detik HASIL yang dicetak (bukan --lama) harus >= durasi kartunya. Dijalankan ulang = susun ulang storyboard"""
import subprocess, sys
try: sys.stdout.reconfigure(encoding='utf-8')
except Exception: pass
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
import glob, os
A = sys.argv[1:]; opsi = lambda n, d: type(d)(A[A.index(n) + 1]) if n in A else d; b = '--banding' in A; P = [x for i, x in enumerate(A) if not x.startswith('--') and (i == 0 or not A[i - 1].startswith('--') or A[i - 1] in ('--banding', '--diam', '--video', '--halus'))]
if len(P) != (3 if b else 2): sys.exit(__doc__)
if '--halus' in A:
    import json, math, numpy as np, shutil, tempfile
    kw, kh = map(int, opsi('--kartu', '640x560').split('x')); iw, ih = kw - 32, kh - 100; fx, fy = map(float, opsi('--fokus', '0.5,0.5').split(',')); z, redam, lambat = opsi('--zoom', 1.0), opsi('--redam', 8), opsi('--lambat', 1.0); a, l = opsi('--dari', 0.0), opsi('--lama', 3.0); T = tempfile.mkdtemp(); MA, KE = os.path.abspath(P[0]), os.path.abspath(P[1])
    os.makedirs(os.path.dirname(KE), exist_ok=True); a_, b_ = map(int, subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=avg_frame_rate', '-of', 'csv=p=0', MA], capture_output=True, text=True, check=True).stdout.strip().strip(',').split('/')); FR = a_ / b_
    def ff(*x, **k): return subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', *x], check=True, cwd=T, **k)
    def kembar(f, *pra):      # nomor gambar yang sama persis dengan gambar sebelumnya
        q = np.frombuffer(ff(*pra, '-i', f, '-vf', 'scale=160:160,format=gray', '-fps_mode', 'passthrough', '-f', 'rawvideo', '-', capture_output=True).stdout, np.uint8).reshape(-1, 160 * 160).astype(np.int16); d = np.abs(np.diff(q, axis=0)).mean(1); return [int(i) + 1 for i in np.flatnonzero(d < .35)], len(q)
    K, n0 = kembar(MA, '-ss', str(a), '-t', str(l)); run, diam = [], []; n0 or sys.exit('tidak ada gambar: --dari melewati akhir video?')
    for i in K + [10 ** 9]:
        if run and i != run[-1] + 1: diam += [(run[0], run[-1])] if len(run) >= 6 else []; run = []
        run.append(i)
    sisa = [i for i in K if not any(p <= i <= q for p, q in diam)]; isi = len(sisa) > .05 * n0; pra = ([f"select='not({'+'.join(f'between(n,{p},{q})' for p, q in diam)})'", f'setpts=N/{FR:.5f}/TB'] if diam else []) + (['mpdecimate=hi=64*6:lo=64*3:frac=0.2'] if isi else [])
    ff('-ss', str(a), '-t', str(l), '-i', MA, '-vf', ','.join(pra + ['scale=iw*2:-2:flags=lanczos', 'setpts=PTS-STARTPTS']), '-fps_mode', 'vfr', '-an', '-c:v', 'libx264', '-crf', '8', '-preset', 'veryfast', 'a.mp4'); s = []
    if redam: ff('-i', 'a.mp4', '-vf', 'vidstabdetect=shakiness=6:accuracy=12:result=g.trf', '-f', 'null', '-'); s = [f'vidstabtransform=input=g.trf:smoothing={redam}:optzoom=1:zoomspeed=0.1:interpol=bicubic']
    s += [f'setpts={lambat}*PTS'] if lambat != 1 else []; s += ['minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none' if isi or lambat != 1 else 'fps=30']
    W0, H0 = map(int, subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', os.path.join(T, 'a.mp4')], capture_output=True, text=True, check=True).stdout.strip().split(',')[:2]); r = iw / ih; cw, ch = (H0 * r, H0) if W0 / H0 > r else (W0, W0 / r); cw /= z; ch /= z
    s += [f'crop={int(cw)}:{int(ch)}:{int(min(max(W0 * fx - cw / 2, 0), W0 - cw))}:{int(min(max(H0 * fy - ch / 2, 0), H0 - ch))}', f'scale={iw}:{ih}:flags=lanczos', 'hqdn3d=1.2:1.2:2:2', 'unsharp=5:5:0.7', opsi('--saring', 'eq=saturation=1.12:contrast=1.04')]
    ff('-i', 'a.mp4', '-vf', ','.join(s), '-r', '30', '-c:v', 'libx264', '-crf', '8', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', 'b.mp4'); K2, n = kembar(os.path.join(T, 'b.mp4')); kol = max(1, round(math.sqrt(n * ih / iw))); bar = math.ceil(n / kol)
    ff('-i', 'b.mp4', '-vf', f'tile={kol}x{bar}', '-frames:v', '1', '-q:v', '3', KE); shutil.rmtree(T); o = dict(lembar=os.path.join(os.path.basename(os.path.dirname(KE)), os.path.basename(KE)), kolom=kol, baris=bar, n=n, fps=30); json.dump(o, open(os.path.splitext(KE)[0] + '.json', 'w'))
    print(o, f'{n / 30:.2f} detik, {os.path.getsize(KE) / 1e6:.1f} MB; rekaman asli: {len(sisa)} gambar kembar{" (diisi)" if isi else ""}, bagian berhenti dibuang: {diam or "-"}; sisa kembar: {len(K2)}'); sys.exit(0)
if '--video' in A:      # 14 bingkai/detik, tinggi 720: cukup tajam untuk kartu, ringan di memori
    import json, math
    fps = opsi('--fps', 14); n = max(2, round(opsi('--lama', 3.0) * fps)); w0, h0 = map(int, subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', P[0]], capture_output=True, text=True, check=True).stdout.strip().split(',')[:2]); kol = math.ceil(math.sqrt(n * 720 / (720 * w0 / h0)) if h0 > w0 else math.sqrt(n * h0 / w0)); bar = math.ceil(n / kol); uk = '-2:720' if h0 > w0 else '880:-2'
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', str(opsi('--dari', 0.0)), '-i', P[0], '-vf', f"fps={fps},scale={uk}:flags=lanczos,hqdn3d=1.5:1.5:3:3,unsharp=5:5:0.8,{opsi('--saring', 'eq=saturation=1.12:contrast=1.04')},tile={kol}x{bar}", '-frames:v', '1', '-q:v', '3', P[1]], check=True)
    o = dict(lembar=os.path.join(os.path.basename(os.path.dirname(os.path.abspath(P[1]))), os.path.basename(P[1])), kolom=kol, baris=bar, n=n, fps=fps); json.dump(o, open(os.path.splitext(P[1])[0] + '.json', 'w')); print(o, Image.open(P[1]).size, f'{os.path.getsize(P[1]) / 1e6:.1f} MB'); sys.exit(0)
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
