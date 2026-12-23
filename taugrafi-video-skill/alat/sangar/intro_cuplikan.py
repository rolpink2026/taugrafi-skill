#!/usr/bin/env python3
"""Intro cuplikan: ±6 detik potongan PALING MENARIK video diulang di depan sebagai pembuka (menahan penonton),
dengan judul & kalimat pembuka sendiri, lalu masuk ke video aslinya lewat transisi. Potongan aslinya tetap di tempatnya.

Isi blok "intro" di storyboard.json:
  "intro": {
    "adegan": 3,                      urutan adegan yang dicuplik di daftar "adegan" (hook = 0, jadi minimal 1); seluruh adegan dipakai, pilih yang 4-5 detik
    "mundur": 1.6,                    mulai sekian detik SEBELUM adegan itu (kamera mundur dulu, baru pin jatuh)
    "judul": "MUSIM DURIAN!",         judul untuk bagian sebelum adegan (judul adegannya sendiri tetap)
    "teks": "Lagi musim durian!|Ini lima titik pilihan|di Candimulyo, Magelang.",   kalimat pembuka; | = ganti baris subtitle
    "transisi": "lingkaran",          lingkaran = membesar dari titik `pusat`; tutup = mengecil ke `pusat`; pudar; potong
    "transisi_detik": 0.7,
    "pusat": "1 · MANTENAN",          nama penanda atau [x, y] piksel; bawaan tengah layar
    "warna": "#ffd23f",
    "mbps": 14                        opsional; wajib untuk peta tajam (bawaan 5 Mbps meremukkan detail)
  }

Pakai (sesudah siapkan3d.py dan video utama selesai dirender):
  python3 intro_cuplikan.py <proyek> video_utama.mp4 keluar.mp4      # VO intro -> render cuplikan -> audio -> sambung
  python3 intro_cuplikan.py <proyek> --siap                          # hanya VO + berkas proyek bantu (tanpa render)
Path video yang tidak absolut dihitung dari folder proyek (sama dengan render3d.mjs).
VO intro dibuat tts.py ke vo/intro.wav dengan aturan yang sama (gratis; Cartesia hanya bila VO_FINAL=1). Dibuat ulang hanya bila teksnya
berubah atau bila draf gratis naik ke VO_FINAL=1; vo/intro.wav buatan sendiri (tanpa vo/intro.json) dipakai apa adanya.
Proyek bantu ada di <proyek>/_intro. Butuh sfx3d.json (ditulis render3d.mjs) untuk efek suara.
"""
import copy, json, os, re, shutil, subprocess, sys
import numpy as np

SINI = os.path.dirname(os.path.abspath(__file__)); W, H = 1080, 1920
run = lambda c, **k: subprocess.run(c, check=True, **k)
arg = [a for a in sys.argv[1:] if not a.startswith('--')]; siap_saja = '--siap' in sys.argv
if not arg or (not siap_saja and len(arg) < 3): sys.exit(__doc__)
P = os.path.abspath(arg[0]); I = P + '/_intro'; GB = I + '/gabung'
SB = json.load(open(P + '/storyboard.json')); K = SB.get('intro') or sys.exit('blok "intro" belum ada di storyboard.json')
d = json.load(open(P + '/proyek3d.json')); FPS = d['FPS']; A = d['adegan']
if not 1 <= K['adegan'] < len(A): sys.exit(f'intro.adegan harus 1..{len(A) - 1} (hook = 0 tidak perlu dicuplik)')
ad = A[K['adegan']]
if ad['t0'] < 25: print(f"[peringatan] adegan yang dicuplik sudah mulai di detik {ad['t0']:.0f}: terlalu dekat dari depan, penonton melihatnya dua kali. Lewati intro atau pilih adegan yang lebih jauh.")
DARI = max(0, round((ad['t0'] - K.get('mundur', 1.6)) * FPS)) / FPS; SAMPAI = round(ad['t1'] * FPS) / FPS; G = SAMPAI - DARI
JENIS = K.get('transisi', 'lingkaran'); NT = 0 if JENIS == 'potong' else round(K.get('transisi_detik', 0.7) * FPS); GESER = G - NT / FPS
WARNA = dict(oranye='#f26b1d', hijau='#16a34a', biru='#1e6fe8', merah='#e11d48', kuning='#f5b400', ungu='#8b3fd9', tosca='#0fb5ae', pink='#ec4899', emas='#f7b733', putih='#ffffff')
CINCIN = WARNA.get(K.get('warna', '#ffd23f'), K.get('warna', '#ffd23f'))
if JENIS not in ('lingkaran', 'tutup', 'pudar', 'potong'): sys.exit(f'transisi "{JENIS}" tidak ada; pilihan: lingkaran, tutup, pudar, potong')
if not re.fullmatch('#[0-9a-fA-F]{6}', CINCIN): sys.exit(f'warna "{CINCIN}" tidak dikenal; pakai #rrggbb atau: {", ".join(WARNA)}')
if not siap_saja:
    utama, keluar = (os.path.join(P, x) for x in arg[1:3])
    if not os.path.exists(utama): sys.exit(f'video utama tidak ditemukan: {utama}')
if not os.path.exists(P + '/sfx3d.json'): sys.exit('sfx3d.json belum ada; jalankan dulu render3d.mjs --still atau --render')
potong = [c.split() for c in K['teks'].split('|') if c.strip()]; teks = ' '.join(k for c in potong for k in c)


def siapkan():
    wav = P + '/vo/intro.wav'; cap = P + '/vo/intro.json'; final = os.environ.get('VO_FINAL') == '1'
    lama = json.load(open(cap)) if os.path.exists(cap) else None
    if os.path.exists(wav) and (lama is None or (lama['teks'] == teks and (lama['final'] or not final))):
        print('memakai vo/intro.wav yang sudah ada' + ('' if lama else ' (tanpa catatan teks: pastikan isinya masih cocok, hapus kalau tidak)'))
    else:
        T = I + '/vo_intro'; os.makedirs(T + '/vo', exist_ok=True); json.dump([['intro', teks]], open(T + '/scenes_vo.json', 'w'), ensure_ascii=False)
        if os.path.exists(P + '/ucapan.json'): shutil.copy(P + '/ucapan.json', T)
        run([sys.executable, os.path.join(SINI, '..', 'tts.py')], env=dict(os.environ, PROJECT=T)); shutil.copy(T + '/vo/0_intro.wav', wav)
        json.dump(dict(teks=teks, final=final), open(cap, 'w'), ensure_ascii=False)
    from faster_whisper import WhisperModel
    x = np.frombuffer(run(['ffmpeg', '-v', 'error', '-i', wav, '-ar', '16000', '-ac', '1', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
    m = WhisperModel('small', device='cpu', compute_type='int8', cpu_threads=3)
    kata = [(float(w.start), float(w.end)) for s in m.transcribe(x, language='id', word_timestamps=True)[0] for w in s.words]; n = sum(map(len, potong))
    if len(kata) != n:      # salah satu kata terdengar terpisah/menyatu: bagi menurut panjang huruf
        print(f'[peringatan] terdengar {len(kata)} kata, teks {n} kata; waktu subtitle intro diperkirakan')
        L = np.cumsum([0] + [len(k) + 1 for c in potong for k in c]) / sum(len(k) + 1 for c in potong for k in c) * len(x) / 16000; kata = list(zip(L[:-1], L[1:]))
    # cari waktu mulai VO supaya tidak ada baris subtitle yang melintasi pergantian adegan
    kena = [s for s in A if s['t0'] < SAMPAI and s['t1'] > DARI]; batas = [s['t0'] for s in kena if s['t0'] > DARI]
    def susun(m0):
        it = iter(kata); return [[[k, *(round(m0 + v, 3) for v in next(it))] for k in c] for c in potong]
    panjang, ruang = len(x) / 16000, G - NT / FPS - 0.1
    if panjang > ruang: print(f'[peringatan] VO intro {panjang:.1f} dtk, ruang sebelum transisi {ruang:.1f} dtk: pendekkan teks atau perbesar "mundur"')
    for m0 in np.arange(DARI + 0.1, max(DARI + 0.11, SAMPAI - NT / FPS - panjang), 0.01):
        sub = susun(float(m0))
        if not any(c[0][1] < b - 1e-6 < c[-1][2] - .05 for c in sub for b in batas): break
    else: m0 = DARI + 0.1; sub = susun(m0); print('[peringatan] baris subtitle intro melintasi pergantian adegan; pendekkan baris atau ubah "mundur"')
    m0 = float(m0); utama = copy.deepcopy(d)
    for s in kena: s['sub'] = [c for c in sub if s['t0'] <= c[0][1] < s['t1']]
    if K.get('judul') and kena[0] is not ad: kena[0]['judul'] = K['judul']; kena[0].setdefault('judul_t', DARI)
    for s in kena:
        if s is not ad:
            for k in ('popup', 'info', 'foto'): s.pop(k, None)      # kartu & foto milik adegan sebelumnya tidak ikut ke intro (pil tetap)
    if os.path.isdir(GB): shutil.rmtree(GB)
    os.makedirs(GB + '/vo')
    for f in os.listdir(P):
        if f in ('_intro', 'proyek3d.json', 'sfx3d.json', 'audio3d.wav', 'seg3d', 'pratinjau3d') or f.endswith(('.mp4', '.log')): continue
        if os.path.islink(f'{I}/{f}'): os.remove(f'{I}/{f}')         # proyek bisa saja disalin dari draf: tautan lama dibuat ulang
        elif os.path.exists(f'{I}/{f}'): continue
        os.symlink(f'{P}/{f}', f'{I}/{f}')
    json.dump(d, open(I + '/proyek3d.json', 'w'), ensure_ascii=False)
    # audio utuh: intro di depan, seluruh video digeser
    utama['T'] += GESER
    for s in utama['adegan']:
        s['t0'] += GESER; s['t1'] += GESER; tj = f"vo/{s['i']}_{os.path.basename(s['wav'])}"; shutil.copy(os.path.join(P, s['wav']), f'{GB}/{tj}'); s['wav'] = tj
    utama['adegan'].insert(0, dict(i=-1, t0=m0 - DARI, t1=G, kartu=None, wav='vo/intro.wav')); shutil.copy(wav, GB + '/vo/')
    json.dump(utama, open(GB + '/proyek3d.json', 'w'), ensure_ascii=False)
    E = json.load(open(P + '/sfx3d.json')); tr = GESER
    E = [dict(e, t=e['t'] - DARI) for e in E if DARI <= e['t'] < DARI + tr] + [dict(j='hantam', t=.02, v=.6)] + \
        ([dict(j='pop', t=tr, v=.9), dict(j='whoosh', t=tr + .06, v=1)] if NT else []) + [dict(e, t=e['t'] + GESER) for e in E]
    json.dump(sorted(E, key=lambda e: e['t']), open(GB + '/sfx3d.json', 'w'))
    print(f'intro siap: detik {DARI:.2f}-{SAMPAI:.2f} ({G:.2f} dtk), VO mulai {m0 - DARI:.2f}, transisi {JENIS} {NT} frame; audio total {utama["T"]:.1f} dtk')


def baca(f, dari, n):
    b = run(['ffmpeg', '-v', 'error', '-i', f, '-vf', f'trim=start_frame={dari}:end_frame={dari + n},setpts=PTS-STARTPTS', '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE).stdout
    return np.frombuffer(b, np.uint8).reshape(-1, H, W, 3)


def pusat(shot_t):
    c = K.get('pusat')
    if isinstance(c, list): return c
    if c:                      # tanya posisi pin di layar ke mesin render
        o = run(['node', 'render3d.mjs', I, '--posisi', c, '--detik', f'{shot_t:.3f}'], cwd=SINI, capture_output=True, text=True).stdout
        for l in o.splitlines():
            if l.startswith('posisi '): x, y = map(float, l.split()[1:3]); return [min(W - 120, max(120, x)), min(H - 300, max(300, y))]
        print('[peringatan] posisi pin tidak didapat; transisi dari tengah layar')
    return [W / 2, H / 2]


def transisi(a, b, out):
    """a = frame akhir cuplikan, b = frame awal video utama (jumlah sama)."""
    n = len(a); warna = np.array([int(CINCIN[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32); c0 = pusat(SAMPAI - NT / FPS) if JENIS in ('lingkaran', 'tutup') else [0, 0]
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(n):
        u = (i + 1) / (n + 1); fa, fb = a[i].astype(np.float32), b[i].astype(np.float32)
        if JENIS == 'pudar': f = fa * (1 - u) + fb * u
        else:
            tutup = JENIS == 'tutup'; v = 1 - u if tutup else u
            # membesar: muncul memantul sebesar pin (30%), lalu membuka cepat menutupi layar
            r = 130 * min(1, v / .22) * (1 + .18 * np.sin(np.pi * min(1, v / .30))) if v < .30 else 130 + 1400 * ((v - .30) / .70) ** 2.2
            m = min(1, max(0, (v - .30) / .70)); cx, cy = c0[0] * (1 - m) + W / 2 * m, c0[1] * (1 - m) + H / 2 * m
            D = np.hypot(X - cx, Y - cy); dalam, luar = (fa, fb) if tutup else (fb, fa); teb = 16 + 14 * m
            k = lambda R: np.clip(R - D + .5, 0, 1)[..., None]
            f = luar * (1 - .55 * np.clip(1 - (D - r - teb) / 90, 0, 1)[..., None])          # bayangan lembut di luar cincin
            f = f * (1 - k(r + teb + 8)) + 255 * k(r + teb + 8); f = f * (1 - k(r + teb)) + warna * k(r + teb); f = f * (1 - k(r)) + dalam * k(r)
        ff.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
    ff.stdin.close()
    if ff.wait(): sys.exit('gagal menulis transisi')


siapkan()
if siap_saja: sys.exit()
ada = I + '/intro.mp4'; nI = round(G * FPS)
MB = K.get('mbps')      # kualitas berkas akhir: kosong = 5 Mbps (cukup untuk peta lama); peta tajam butuh 14, kalau tidak jalan & atap remuk saat kamera bergerak
hitung = lambda f: int(run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=nb_frames', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip().strip(',') or 0)
if '--pakai-cuplikan' not in sys.argv or not os.path.exists(ada):
    run(['node', 'render3d.mjs', I, '--render', ada, '--workers', '3', '--dari', f'{DARI:.4f}', '--sampai', f'{SAMPAI:.4f}'], cwd=SINI, stdout=open(I + '/render.log', 'w'), stderr=subprocess.STDOUT)
nI = hitung(ada); audio = run([sys.executable, SINI + '/audio3d.py', GB], capture_output=True, text=True).stdout.strip(); print(audio)
if NT: transisi(baca(ada, nI - NT, NT), baca(utama, 0, NT), I + '/transisi.mp4')
F = f'[0:v]trim=end_frame={nI - NT},setpts=PTS-STARTPTS[a];[1:v]trim=start_frame={NT},setpts=PTS-STARTPTS[c];'
F += '[2:v]setpts=PTS-STARTPTS[b];[a][b][c]concat=n=3:v=1:a=0[v]' if NT else '[a][c]concat=n=2:v=1:a=0[v]'
run(['ffmpeg', '-v', 'error', '-y', '-i', ada, '-i', utama, *(['-i', I + '/transisi.mp4'] if NT else []), '-i', GB + '/audio3d.wav', '-filter_complex', F, '-map', '[v]', '-map', f'{3 if NT else 2}:a',
     '-c:v', 'libx264', *(['-preset', 'medium', '-crf', '20', '-maxrate', f'{MB}M', '-bufsize', f'{2 * MB}M'] if MB else ['-preset', 'veryfast', '-crf', '23', '-maxrate', '5M', '-bufsize', '10M']), '-pix_fmt', 'yuv420p', '-r', str(FPS), '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', keluar])
print('selesai:', keluar, hitung(keluar), 'frame')
