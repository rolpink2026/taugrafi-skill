#!/usr/bin/env python3
"""Tanda air tipis yang berpindah-pindah (susah dipotong orang yang mengunggah ulang). Dipasang saat penggabungan akhir, tanpa render ulang.
  ffmpeg -i video.mp4 -vf "$(python3 tanda_air.py --saring)" ...        # dipakai di selesai.sh, satu kali encode bersama suara
  python3 tanda_air.py masuk.mp4 keluar.mp4                             # atau langsung ke video jadi (suara disalin)
Pilihan: --teks @lewatsiniajah --alfa 0.36 --ukuran 36 --ganti 7 (detik per tempat) --mulai 2.2 (poster pembuka dibiarkan bersih)
  --proyek proyek3d.json   membaca kartu, papan daftar, stiker, pil, dan judul, lalu hanya memakai tempat yang TIDAK menimpa tulisan (25-12-2026: sebelumnya menimpa papan daftar)
Tempatnya (1080x1920) menghindari judul (y 380-520), pil (y 1296), dan subtitle (y 1480-1640), dan tidak masuk ke deretan tombol TikTok di kanan bawah."""
import argparse, os, subprocess, sys
A = argparse.ArgumentParser(); A.add_argument('berkas', nargs='*'); A.add_argument('--saring', action='store_true')
A.add_argument('--teks', default='@lewatsiniajah'); A.add_argument('--alfa', type=float, default=.36); A.add_argument('--ukuran', type=int, default=36); A.add_argument('--ganti', type=float, default=7); A.add_argument('--mulai', type=float, default=2.2)
A.add_argument('--huruf', default=None); A.add_argument('--proyek', default=None); A.add_argument('--laporan', action='store_true', help='cetak jadwal dan sisa tumpukan, tanpa memasang'); a = A.parse_args()
def cari():
    d = os.path.dirname(os.path.abspath(__file__))
    for f in (a.huruf, os.path.join(os.getcwd(), 'fonts/Poppins-SemiBold.ttf'), os.path.join(d, 'fonts/Poppins-SemiBold.ttf')):
        if f and os.path.exists(f): return f
    sys.exit('Poppins-SemiBold.ttf tidak ketemu: jalankan di folder proyek, atau beri --huruf')
KIRI, KANAN, KANAN2, TENGAH = '48', 'w-tw-150', 'w-tw-60', '(w-tw)/2'
TEMPAT = [(KIRI, 640), (KANAN, 1130), (KIRI, 1190), (KANAN2, 590), (TENGAH, 1408), (KIRI, 900), (KANAN2, 820)]      # urutannya melompat jauh
n = f"mod(floor((t-{a.mulai})/{a.ganti}),{len(TEMPAT)})"
pilih = lambda k: ''.join(f"if(eq({n},{i}),{p[k]}," for i, p in enumerate(TEMPAT[:-1])) + str(TEMPAT[-1][k]) + ')' * (len(TEMPAT) - 1)
f_ = f"mod(t-{a.mulai},{a.ganti})"; pudar = f"min(1,min({f_}/0.7,({a.ganti}-{f_})/0.7))"
S = (f"drawtext=fontfile='{cari()}':text='{a.teks}':fontsize={a.ukuran}:fontcolor=white:borderw=2:bordercolor=black@0.45:"
     f"x='{pilih(0)}+16*sin(t*0.55)':y='{pilih(1)}+10*cos(t*0.43)':alpha='if(lt(t,{a.mulai}),0,{a.alfa}*{pudar})'")
def jadwal(berkas):
    """[(mulai, selesai, x, y, detik tertimpa)]: tiap ±ganti detik pindah ke tempat yang bebas dari tulisan selama tanda airnya terlihat"""
    import json
    from PIL import ImageFont
    D = json.load(open(berkas)); lb = ImageFont.truetype(cari(), a.ukuran * 10).getlength(a.teks) / 10; tg = a.ukuran * 1.25; K = []; AD = D['adegan']
    def kotak(t0, t1, x0, y0, x1, y1): K.append((t0 - .15, t1 + .45, x0, y0, x1, y1))
    for i, q in enumerate(AD):
        akhir = q['t1']; ps = q.get('pil') or []; ps = [ps] if isinstance(ps, dict) else ps
        if q.get('judul') and q.get('judul_t') is not None: y = q.get('judul_y') or (D.get('gaya') or {}).get('judul_y_peta', 400); kotak(q['judul_t'], akhir, 0, y - 75, 1080, y + 75)
        kotak(q['t0'], akhir, 0, 1478, 1080, 1645)                                    # subtitle
        for j, r in enumerate(ps):
            if r and r.get('t') is not None: y = r.get('y', 1300); L = min(1020, len(r['teks']) * 25 + 84) / 2; kotak(r['t'], ps[j + 1]['t'] if j + 1 < len(ps) else q['t0'] + r['sampai'] if r.get('sampai') is not None else akhir, 540 - L, y - 42, 540 + L, y + 42)
        for f in q.get('info') or []:
            h = max(272 if f.get('foto') else 0, 132 + (78 if f.get('rating') is not None else 0) + -(-len(f.get('baris') or []) // 2) * 62); y = f.get('y', 1000); kotak(f['t'], f['t'] + f.get('durasi', 4.6), 30, y - 34, 1050, y + h)
        for r in q.get('popup') or []:
            t0, t1, y, j = r['t'], r['t'] + r.get('durasi', 5), r.get('y'), r['jenis']
            if r.get('kredit') and j in ('layar', 'cek', 'kilat'): ky = r.get('kredit_y') or 300; kl = len(r['kredit']) * 11.5 + 30; kotak(t0, t1, 540 - kl / 2 if r.get('kredit_y') else 1044 - kl, ky - 6, 540 + kl / 2 if r.get('kredit_y') else 1050, ky + 42)      # kredit foto
            if r.get('catatan'): kl = len(r['catatan']) * 13.2 + 40; ky = (y or 850) + 492; kotak(t0, t1, 540 - kl / 2, ky - 26, 540 + kl / 2, ky + 26)
            if j == 'susun':
                for v in r['isi']: s = v.get('kecil', 1.6) if v.get('masuk') == 'penuh' else 0; kotak(v['t'] + s, t1, v.get('x', 540) - v.get('w', 520) / 2 - 20, v.get('y', 860) - v.get('h', 680) / 2 - 20, v.get('x', 540) + v.get('w', 520) / 2 + 20, v.get('y', 860) + v.get('h', 680) / 2 + 20)
            if j == 'kilat': h = 122 + len(r['isi']) * r.get('tinggi_baris', 88); y = (y or 940) - h / 2; kotak(t0, t1, 48, y, 1032, y + h)
            elif j == 'cek': h = 164 + r.get('tinggi_foto', 330) + len(r['isi']) * 122; y = (y or 830) - h / 2; kotak(t0, t1, 100, y, 980, y + h)
            elif j == 'ulasan': h = 90 + 27 * (1 + len(r['teks']) // 42); kotak(t0, t1, 50, (y or 1080) - h, 1030, (y or 1080) + h)
            elif j == 'bukti': h = 210 if r.get('isi') else 160; kotak(t0, t1, 80, min(y or 900, r.get('y_naik', 560) if r.get('naik') is not None else 9999) - h, 1000, (y or 900) + h)
            elif j in ('kipas', 'duel', 'lotre'): kotak(t0, t1, 150, (y or 850) - 430, 930, (y or 850) + 430)
            elif j == 'stiker' and y:
                B = r['teks'].split('|'); fs = [float(v) for v in str(r.get('fs', 80)).split('|')]; fs = (fs + fs[-1:] * len(B))[:len(B)]; h = sum(fs) * 1.12 / 2 + 14; L = max(len(b) * v for b, v in zip(B, fs)) * .66 / 2 + 20; kotak(t0, t1, r.get('x', 540) - L, y - h, r.get('x', 540) + L, y + h)
            elif j == 'poster' and r.get('baris'):                                    # judul besar: penuh lalu mengecil ke atas
                y = r.get('y_kecil', 318); kotak(t0, t1, 200, y - 200, 880, y + 200); kotak(t0, t0 + r.get('kecil', 0) + 1, 0, 0, 1080, 1700)
    T = D['T']; kotak(T - max(4.6, (D.get('gaya') or {}).get('cta_durasi', 3) + .4), T, 105, 815, 975, 1380)      # ajakan follow (kartunya y 830-1170)
    TP = [(48, 640), (1080 - lb - 60, 1130), (48, 1190), (1080 - lb - 60, 590), ((1080 - lb) / 2, 1410), (48, 900), (1080 - lb - 60, 820), (48, 1410), (1080 - lb - 60, 1410), (48, 560), (1080 - lb - 60, 1000), (48, 1060), (1080 - lb - 60, 250), ((1080 - lb) / 2, 245), (48, 780), (1080 - lb - 60, 700)]
    def nabrak(p, t0, t1):      # detik x bagian yang tertutup (goyangan 16 px ke samping, 10 px ke atas-bawah ikut dihitung)
        x0, y0, x1, y1 = p[0] - 18, p[1] - 14, p[0] + lb + 18, p[1] + tg + 12; return sum(max(0, min(t1, k[1]) - max(t0, k[0])) for k in K if k[2] < x1 and k[4] > x0 and k[3] < y1 and k[5] > y0)
    J = []; t = a.mulai; pakai = {}
    while t < T - .8:
        best = None
        for d in (a.ganti, a.ganti - 1, a.ganti - 2, a.ganti - 3, a.ganti - 4):
            e = min(T, t + d); C = []
            for i, p in enumerate(TP):
                if J and abs(p[0] - J[-1][2]) < 200 and abs(p[1] - J[-1][3]) < 300: continue      # harus benar-benar pindah
                C.append((round(nabrak(p, t, e), 2), pakai.get(i, 0), i))
            c = min(C); best = min(best, (c[0], -d, c, e)) if best else (c[0], -d, c, e)
            if c[0] == 0: break
        n_, _, c, e = best; pakai[c[2]] = pakai.get(c[2], 0) + 1; J.append((round(t, 2), round(e, 2), round(TP[c[2]][0]), TP[c[2]][1], n_)); t = e
    return J
if a.proyek:
    J = jadwal(a.proyek)
    if a.laporan: [print(f"{q[0]:6.1f}-{q[1]:6.1f}  x {q[2]:4d} y {q[3]:4d}  {'bersih' if not q[4] else f'menimpa tulisan {q[4]} detik'}") for q in J]; sys.exit()
    rantai = lambda f, akhir: ''.join(f"if(lt(t,{q[1]}),{f(q)}," for q in J) + akhir + ')' * len(J)
    S = (f"drawtext=fontfile='{cari()}':text='{a.teks}':fontsize={a.ukuran}:fontcolor=white:borderw=2:bordercolor=black@0.45:x='{rantai(lambda q: q[2], '0')}+16*sin(t*0.55)':y='{rantai(lambda q: q[3], '0')}+10*cos(t*0.43)':"
         f"alpha='if(lt(t,{a.mulai}),0,{a.alfa}*{rantai(lambda q: f'max(0,min(1,min((t-{q[0]})/0.7,({q[1]}-t)/0.7)))' if q[4] < .5 else '0', '0')})'")
if a.saring: print(S); sys.exit()
if len(a.berkas) != 2: sys.exit(__doc__)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a.berkas[0], '-vf', S, '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-maxrate', '20M', '-bufsize', '40M', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', a.berkas[1]], check=True); print(a.berkas[1])
