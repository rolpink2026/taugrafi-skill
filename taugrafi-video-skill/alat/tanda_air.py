#!/usr/bin/env python3
"""Tanda air tipis yang berpindah-pindah (susah dipotong orang yang mengunggah ulang). Dipasang saat penggabungan akhir, tanpa render ulang.
  ffmpeg -i video.mp4 -vf "$(python3 tanda_air.py --saring)" ...        # dipakai di selesai.sh, satu kali encode bersama suara
  python3 tanda_air.py masuk.mp4 keluar.mp4                             # atau langsung ke video jadi (suara disalin)
Pilihan: --teks @lewatsiniajah --alfa 0.36 --ukuran 36 --ganti 7 (detik per tempat) --mulai 2.2 (poster pembuka dibiarkan bersih)
Tempatnya (1080x1920) menghindari judul (y 380-520), pil (y 1296), dan subtitle (y 1480-1640), dan tidak masuk ke deretan tombol TikTok di kanan bawah."""
import argparse, os, subprocess, sys
A = argparse.ArgumentParser(); A.add_argument('berkas', nargs='*'); A.add_argument('--saring', action='store_true')
A.add_argument('--teks', default='@lewatsiniajah'); A.add_argument('--alfa', type=float, default=.36); A.add_argument('--ukuran', type=int, default=36); A.add_argument('--ganti', type=float, default=7); A.add_argument('--mulai', type=float, default=2.2)
A.add_argument('--huruf', default=None); a = A.parse_args()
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
if a.saring: print(S); sys.exit()
if len(a.berkas) != 2: sys.exit(__doc__)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a.berkas[0], '-vf', S, '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-maxrate', '20M', '-bufsize', '40M', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', a.berkas[1]], check=True); print(a.berkas[1])
