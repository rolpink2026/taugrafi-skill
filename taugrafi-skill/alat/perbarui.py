#!/usr/bin/env python3
"""Perbarui skill dari GitHub TANPA menghapus apa pun: berkas baru ditambah, berkas yang berubah ditimpa setelah versi lamanya dicadangkan,
berkas lain (proyek video, node_modules, foto, rekaman suara) tidak disentuh.
  python perbarui.py                      perbarui skill di tempat berkas ini berada
  python perbarui.py --lihat              hanya melihat apa yang akan berubah
  python perbarui.py --pasang ~/taugrafi  pemasangan pertama di folder itu (atau perbarui kalau sudah ada)
  python perbarui.py --ke <folder>        folder yang berisi taugrafi-video-skill (mis. C:\\Users\\NAMA\\.claude\\skills)
  python perbarui.py --dari <folder|zip>  pakai salinan yang sudah diunduh (hasil git clone atau ZIP), tanpa internet"""
import filecmp, os, re, shutil, stat, sys, tempfile, time, urllib.request, zipfile
try: sys.stdout.reconfigure(encoding='utf-8')
except Exception: pass
URL = 'https://github.com/rolpink2026/taugrafi-skill/archive/HEAD.zip'; ISI = ('taugrafi-skill', 'taugrafi-video-skill'); LEWATI = {'node_modules', '__pycache__', '.git'}
A = sys.argv[1:]; opsi = lambda n: A[A.index(n) + 1] if n in A and A.index(n) + 1 < len(A) else None
if '-h' in A or '--help' in A: sys.exit(__doc__)
salah = [x for i, x in enumerate(A) if x not in ('--lihat', '--ke', '--dari', '--pasang') and (i == 0 or A[i - 1] not in ('--ke', '--dari', '--pasang'))]
if salah or any(n in A and not opsi(n) for n in ('--ke', '--dari', '--pasang')): sys.exit(f'tidak dikenal atau kurang isi: {salah or A}\n\n{__doc__}')
KE = os.path.abspath(os.path.expanduser(opsi('--pasang') or opsi('--ke') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')))
if os.path.basename(KE) in ISI and not os.path.isdir(os.path.join(KE, 'taugrafi-video-skill')): KE = os.path.dirname(KE)
if re.search(r'[\\/]\.claude[\\/](skills[\\/]synced|plugins)([\\/]|$)', KE): sys.exit('Folder itu milik akun Claude dan bisa ditimpa kapan saja. Pasang di tempat tetap: python perbarui.py --pasang ~/taugrafi')
if opsi('--pasang'): os.makedirs(KE, exist_ok=True)
elif not any(os.path.isfile(os.path.join(KE, s, 'SKILL.md')) for s in ISI): sys.exit(f'Tidak ada taugrafi-skill di {KE}. Tunjukkan folder yang berisi taugrafi-video-skill lewat --ke <folder>.')
def salin(a, t):      # tulis ke berkas sementara lalu tukar, supaya pemasangan yang terputus tidak meninggalkan berkas setengah jadi
    if os.path.exists(t) and not os.access(t, os.W_OK): os.chmod(t, stat.S_IWRITE | stat.S_IREAD)
    shutil.copyfile(a, t + '.baru'); os.replace(t + '.baru', t)
    if os.name != 'nt' and t.endswith('.sh'): os.chmod(t, 0o755)      # ZIP tidak membawa izin jalan
with tempfile.TemporaryDirectory() as T:
    D = opsi('--dari')
    if not D: print('mengunduh', URL); D = os.path.join(T, 'baru.zip'); urllib.request.urlretrieve(URL, D)
    D = os.path.abspath(os.path.expanduser(D))
    if os.path.isfile(D):
        X = os.path.join(T, 'isi'); z = zipfile.ZipFile(D); rusak = z.testzip()
        if rusak or any(os.path.isabs(n) or '..' in n.replace('\\', '/').split('/') for n in z.namelist()): sys.exit(f'ZIP rusak atau tidak wajar: {rusak}')
        z.extractall(X); D = X; atas = os.listdir(X)
        if 'taugrafi-video-skill' not in atas and len(atas) == 1: D = os.path.join(X, atas[0])
    if not all(os.path.isfile(os.path.join(D, s, 'SKILL.md')) for s in ISI): sys.exit('Sumbernya tidak berisi dua folder skill, tidak ada yang diubah.')
    if os.path.realpath(D) == os.path.realpath(KE): sys.exit('Sumber dan tujuan sama. Kalau skill ini hasil git clone, jalankan: git pull')
    baru, ubah, sama = [], [], 0
    for s in ISI:
        for r, d, f in os.walk(os.path.join(D, s)):
            d[:] = [x for x in d if x not in LEWATI]
            for n in f:
                p = os.path.relpath(os.path.join(r, n), D); t = os.path.join(KE, p)
                if not os.path.exists(t): baru.append(p)
                elif filecmp.cmp(os.path.join(D, p), t, shallow=False): sama += 1
                else: ubah.append(p)
    print(f'{len(baru)} berkas baru, {len(ubah)} berubah, {sama} sudah sama. Tujuan: {KE}')
    if len(baru) > 60: print('  (pemasangan baru, daftar berkas tidak ditampilkan)')
    else: [print('  baru   ', p) for p in baru]
    for p in ubah: print('  berubah', p)
    if '--lihat' in A: sys.exit('Baru dilihat, belum ada yang diubah.' if baru or ubah else 0)
    if not baru and not ubah: sys.exit('Sudah versi terbaru.')
    C = os.path.join(os.path.dirname(KE), time.strftime('taugrafi-cadangan-%Y%m%d-%H%M%S'))      # di luar folder skill, supaya tidak terbaca sebagai skill kedua
    for p in ubah: os.makedirs(os.path.dirname(os.path.join(C, p)), exist_ok=True); shutil.copy2(os.path.join(KE, p), os.path.join(C, p))
    for p in baru + ubah: t = os.path.join(KE, p); os.makedirs(os.path.dirname(t), exist_ok=True); salin(os.path.join(D, p), t)
    gagal = [p for p in baru + ubah if not filecmp.cmp(os.path.join(D, p), os.path.join(KE, p), shallow=False)]
print('GAGAL disalin: ' + ', '.join(gagal) if gagal else 'Selesai. ' + (f'Versi lama {len(ubah)} berkas ada di {C}. ' if ubah else '') + ('' if os.path.isdir(os.path.join(KE, 'taugrafi-video-skill', 'alat', 'sangar', 'node_modules')) else 'Alat videonya belum dipasang: ikuti PASANG.md bagian 2. ') + f"Baca {os.path.join(KE, 'taugrafi-video-skill', 'SKILL.md')} sebelum lanjut."); sys.exit(bool(gagal))
