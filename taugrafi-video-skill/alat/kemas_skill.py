#!/usr/bin/env python3
"""Buat DUA berkas yang tinggal diklik "simpan" di aplikasi Claude: taugrafi-skill.skill dan taugrafi-video-skill.skill. Kirim dua-duanya kalau user minta "skill yang tinggal klik".
  python3 kemas_skill.py <folder_keluaran>
Akun Claude membatasi 30 MB (belum dikompres); skill user yang terbukti tersimpan berisi 187 berkas. Karena itu di versi klik taugrafi-video-skill, panduan bergambar dan sebagian
besar contoh tidak ikut. Lengkapnya diambil dari GitHub oleh perbarui.py --pasang, jadi push dulu sebelum mengirim."""
import os, re, sys, zipfile
if len(sys.argv) != 2: sys.exit(__doc__)
AKAR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); K = sys.argv[1]; os.makedirs(K, exist_ok=True); BATAS_MB, BATAS_BERKAS = 28, 187
LENGKAP = {'README.md', 'RINCIAN.md', 'buat_storyboard.py', 'scenes_vo.json', 'fakta.json', 'sampul.json', 'selesai.sh', 'laju.py'}      # dua patokan ikut lengkap (Karanganyar = versi pendeknya); contoh lain cuma kalimat pembukanya, di pembuka_terpakai.json
CONTOH = {'wonogiri_durian': LENGKAP, 'karanganyar_durian': {'README.md', 'kecilkan.py'}, 'karanganyar_durian/pendek': {'RINCIAN.md', 'buat_storyboard.py', 'scenes_vo.json'}, 'semarang_durian': {'README.md', 'buat_storyboard.py', 'scenes_vo.json'}, 'madiun_ulasan': {'README.md', 'buat_storyboard.py', 'scenes_vo.json'}, 'raja_durian_jateng': {'README.md', 'buat_storyboard.py', 'scenes_vo.json'}, '': {'pembuka_terpakai.json'}}      # semarang = patokan gaya 13, madiun_ulasan = gaya 14, raja_durian_jateng = patokan gaya 15
TINGGAL = {'durian_boling.png', 'pohon_penangkal_petir.png', 'lori_tebu_durian.png', 'durian_kusam_medali.png', 'durian_udang.png', 'durian_ratu_bambu.png', 'durian_latolato.png', 'gerbang_desa_duren.png', 'durian_roti.png', 'landak_durian.png', 'fosil_kerang.png', 'kepalan_durian.png', 'durian_permen_karet.png', 'tiga_lapak_durian.png', 'durian_jingga.png', 'kain_batik.png', 'gunungan_ludes.png', 'gunungan_diarak.png'}      # stiker yang jarang terpakai, lengkapnya dari GitHub
def ikut(s, r): b = r.split('/'); return b[-1] not in TINGGAL and (s == 'taugrafi-skill' or b[0] != 'panduan' and b[:2] != ['references', 'target'] and (b[0] != 'contoh' or b[-1] in CONTOH.get('/'.join(b[1:-1]), ())))
for s in ('taugrafi-skill', 'taugrafi-video-skill'):
    A = os.path.join(AKAR, s); F = []
    for r, d, f in os.walk(A): d[:] = sorted(x for x in d if x not in ('node_modules', '__pycache__', '.git')); F += [os.path.relpath(os.path.join(r, n), A).replace(os.sep, '/') for n in sorted(f) if not n.endswith('.pyc')]
    F = [x for x in F if ikut(s, x)]; m = re.match(r'---\n(.*?)\n---', open(os.path.join(A, 'SKILL.md'), encoding='utf-8').read(), re.S)[1]; n = len(re.search(r'^description: *(.+)$', m, re.M)[1]); mb = sum(os.path.getsize(os.path.join(A, x)) for x in F) / 1e6
    if n > 1024 or mb > BATAS_MB or len(F) > BATAS_BERKAS or 'alat/perbarui.py' not in F: sys.exit(f'{s}: tidak memenuhi syarat akun Claude (deskripsi {n} huruf, {mb:.1f} MB, {len(F)} berkas)')
    o = os.path.join(K, s + '.skill')
    with zipfile.ZipFile(o, 'w', zipfile.ZIP_DEFLATED) as z: [z.write(os.path.join(A, x), f'{s}/{x}') for x in F]
    print(f'{o}: {len(F)} berkas, {mb:.1f} MB, deskripsi {n} huruf')
