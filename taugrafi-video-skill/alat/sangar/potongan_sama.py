#!/usr/bin/env python3
"""Revisi hemat waktu: potongan render lama yang gambarnya PASTI tidak berubah disalin ke proyek baru, sisanya saja yang dirender.
  python3 potongan_sama.py <proyek_lama> <proyek_baru> [--bagian bagian1] [--salin] [--mesin-sama] [--proyek-sama]
Tanpa --salin hanya melapor. Sesudah --salin: BAGIAN=<bagian> render_bertahap.sh <proyek_baru> utama.mp4 11 <pekerja>  (angka detik per potong harus sama dengan render lama)
Aturannya hati-hati. Panjang, waktu adegan, peta, atau setelan berubah -> render ulang semua. Kamera/pin satu adegan berubah -> dari adegan sebelumnya sampai akhir.
Popup, kartu, pil, judul, atau gambar berubah -> hanya potongan yang memuatnya."""
import glob, hashlib, json, os, re, shutil, sys
A = sys.argv[1:]; P = [x for i, x in enumerate(A) if not x.startswith('--') and (i == 0 or A[i - 1] != '--bagian')]; BG = A[A.index('--bagian') + 1] if '--bagian' in A else 'bagian1'
if len(P) != 2: sys.exit(__doc__)
L, B = P; baca = lambda p: json.load(open(os.path.join(p, 'proyek3d.json'), encoding='utf-8')); O, N = baca(L), baca(B); LOKAL = {'popup', 'info', 'pil', 'judul', 'judul_t', 'judul_y', 'judul_sampai', 'sub', 'kata', 'vo', 'wav', 'foto', 'kartu'}
for D in (O, N): [D['gaya'].pop(k, None) for k in ('pembuka_lama', 'foto_lama', 'waktu_lama', 'peningkatan', 'jenis_isi')]      # hanya dibaca cek_gaya.py, gambarnya tidak berubah
def semua(a): sys.exit(f'RENDER ULANG SEMUA: {a}')
if os.path.realpath(L) == os.path.realpath(B): sys.exit('Proyek lama dan baru sama. Revisi dikerjakan di salinan (daftar_revisi.py --salin).')
beda = [k for k in sorted(set(O) | set(N)) if k not in ('adegan', 'kata_kunci') and O.get(k) != N.get(k)]
if beda: semua('yang berlaku untuk seluruh video berubah: ' + ', '.join(beda))
if list(O['peta'].get('penanda') or {}) != list(N['peta'].get('penanda') or {}): semua('urutan titik di peta berubah (gumpalan hanya untuk 6 titik pertama)')
if [(a['t0'], a['t1']) for a in O['adegan']] != [(a['t0'], a['t1']) for a in N['adegan']]: semua('waktu adegan bergeser (suara atau jumlah adegan berubah)')
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'web'); K = sorted(glob.glob(os.path.join(glob.escape(os.path.join(L, BG)), 'b_*_*_*.mp4')))
if not K: sys.exit(f'Tidak ada potongan lama di {os.path.join(L, BG)}. Cari foldernya (bagian, bagian1, …) lalu pakai --bagian.')
akhir = max(int(re.search(r'_(\d+)\.mp4$', f).group(1)) for f in K); NB = round(O['T'] * O['FPS'])
if akhir != NB: semua(f'potongan di {BG} berakhir di gambar ke-{akhir}, videonya {NB} gambar. Potongan itu dari versi lain; pilih folder lain lewat --bagian')
if os.path.getmtime(os.path.join(L, 'proyek3d.json')) > min(map(os.path.getmtime, K)) and '--proyek-sama' not in A: semua(f'proyek3d.json proyek lama lebih baru dari potongan di {BG}, jadi potongannya bisa dari versi sebelumnya. Kalau yakin sama, ulangi dengan --proyek-sama')
waktu = lambda f: max(os.stat(f).st_mtime, os.stat(f).st_ctime)      # ctime: unzip & git archive memasang mtime lama
mesin = [f for f in glob.glob(W + '/*') + glob.glob(os.path.join(os.path.dirname(W), 'fonts_pilihan', '*')) + [os.path.join(os.path.dirname(W), 'render3d.mjs')] if waktu(f) > min(map(os.path.getmtime, K))]
if mesin and '--mesin-sama' not in A: semua('berkas mesin lebih baru dari potongan lama (' + ', '.join(map(os.path.basename, mesin[:4])) + '). Kalau yakin isinya tidak berubah (mis. hanya diunduh ulang), ulangi dengan --mesin-sama lalu bandingkan satu potongan')
def sidik(p, f):
    f = os.path.join(p, f)
    if not os.path.isfile(f): return None
    return hashlib.sha1(json.dumps(json.load(open(f, encoding='utf-8')), sort_keys=True).encode() if f.lower().endswith(('.json', '.geojson')) else open(f, 'rb').read()).hexdigest()      # JSON: urutan kunci tidak dihitung
def berkas(x):
    if isinstance(x, dict): return set().union(*map(berkas, x.values())) if x else set()
    if isinstance(x, list): return set().union(*map(berkas, x)) if x else set()
    return {x} if isinstance(x, str) and re.search(r'\.(png|jpe?g|webp|bin|json|geojson)$', x, re.I) else set()
GANTI = {f for f in berkas(O) | berkas(N) if sidik(L, f) != sidik(B, f)}; GANTI |= {f for f in berkas(N) if sidik(L, f.rsplit('.', 1)[0] + '.dalam.png') != sidik(B, f.rsplit('.', 1)[0] + '.dalam.png')}
u = [f for k in N if k != 'adegan' for f in berkas(N[k]) if f in GANTI] + [f for f in ('dem_near.bin', 'dem_far.bin', 'jalan_dekat.png', 'jalan_jauh.png', 'fonts/PlayfairDisplay-ExtraBold.ttf', 'fonts/Poppins-ExtraBold.ttf', 'fonts/Poppins-SemiBold.ttf') if sidik(L, f) != sidik(B, f)]
if u: semua('berkas peta berubah: ' + ', '.join(sorted(set(u))[:5]))
BAWAAN = {'kilat': 12, 'kipas': 8}      # durasi bawaan di web/popup.js yang lebih dari 6
panjang = lambda q: max(q.get('durasi') or BAWAAN.get(q.get('jenis'), 6), (q.get('iris') or 0) + 1) + .5      # .5: hujan masih jatuh 1,4 detik sesudah durasinya
J = []; lama = lambda a: [(q['t'], q['t'] + panjang(q)) for q in (a.get('popup') or []) + (a.get('info') or []) + (a.get('foto') or []) if q.get('t') is not None]
# poster menyembunyikan panel koordinat & kompas dari detik 0 sampai poster TERAKHIR selesai (hud() di web/hamparan.js)
ujung = lambda D: max([q['t'] + (6 if q.get('durasi') is None else q['durasi']) for a in D['adegan'] for q in a.get('popup') or [] if q['jenis'] == 'poster'] or [0])
if ujung(O) != ujung(N) and (N.get('gaya') or {}).get('hud') is not False: J.append((min(ujung(O), ujung(N)) - 1, max(ujung(O), ujung(N)) + 1, 'poster: panel koordinat ikut muncul/hilang'))
for i, (a, b) in enumerate(zip(O['adegan'], N['adegan'])):
    k = {x for x in set(a) | set(b) if a.get(x) != b.get(x)}
    if bool(a.get('kartu')) != bool(b.get('kartu')): k.add('ada/tidaknya kartu')      # kamera.js: jalur kamera sampai akhir video ikut berubah
    if k - LOKAL: J.append((min([O['adegan'][max(0, i - 1)]['t0']] + [q['t'] for c in (a, b) for n in ('gumpalan', 'kamera3d') for q in c.get(n) or [] if q.get('t') is not None]) - 1, N['T'] + 1, f"adegan {i}: {', '.join(sorted(k - LOKAL))} berubah")); continue
    if k or berkas(b) & GANTI: R = lama(a) + lama(b); J.append((min([b['t0']] + [r[0] for r in R]) - 1, max([b['t1']] + [r[1] for r in R]) + 1, f"adegan {i}: {', '.join(sorted(k) or ['gambar'])}"))
Ka, Kb = [sorted(json.dumps(x, sort_keys=True) for x in (D.get('kata_kunci') or [])) for D in (O, N)]
for x in set(Ka) ^ set(Kb):
    x = json.loads(x); t = x.get('t') if isinstance(x, dict) else x[0] if isinstance(x, list) and x and isinstance(x[0], (int, float)) else x if isinstance(x, (int, float)) else None
    if t is None: semua('kata kunci berubah')
    J.append((t - 1, t + 3, 'kata kunci'))
F = N['FPS']; pakai, ulang = [], []
for f in K:
    a, b = map(int, re.search(r'_(\d+)_(\d+)\.mp4$', f).groups()); (ulang if any(x < b / F and y > a / F for x, y, _ in J) else pakai).append((f, a, b))
for x, y, s in J: print(f'  berubah detik {max(0, x):.1f}-{min(N["T"], y):.1f}  ({s})')
print(f'{len(pakai)} dari {len(K)} potongan bisa dipakai lagi; yang dirender ulang: ' + (', '.join(f'{a / F:.0f}-{b / F:.0f} dtk' for _, a, b in ulang) or 'tidak ada'))
if '--salin' in A:
    T = os.path.join(B, BG); os.makedirs(T, exist_ok=True); sisa = [f for f in glob.glob(os.path.join(glob.escape(T), 'b_*.mp4'))]
    if sisa: sys.exit(f'{T} sudah berisi {len(sisa)} potongan. Pakai nama folder lain atau kosongkan dulu, supaya potongan lama dan baru tidak tercampur.')
    [shutil.copy2(f, T) for f, _, _ in pakai]; print(f'disalin ke {T}. Lanjut: BAGIAN={BG} render_bertahap.sh {B} utama.mp4')
