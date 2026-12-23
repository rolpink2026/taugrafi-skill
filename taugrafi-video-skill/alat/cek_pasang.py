#!/usr/bin/env python3
"""Cek komputer baru: apa yang sudah siap, apa yang kurang, dan perintah untuk memasangnya.   python alat/cek_pasang.py
Kunci API hanya dilaporkan ada atau tidak, nilainya tidak pernah ditampilkan."""
import importlib.util as cari, json, os, shutil, subprocess, sys, tempfile
ALAT = os.path.dirname(os.path.abspath(__file__)); SANGAR = os.path.join(ALAT, 'sangar'); WIN = os.name == 'nt'; kurang = []
try: sys.stdout.reconfigure(encoding='utf-8')
except Exception: pass
def baris(ok, nama, obat='', wajib=True):
    print(('  OK      ' if ok else '  KURANG  ' if wajib else '  pilihan ') + nama + ('' if ok or not obat else '  ->  ' + obat)); ok or not wajib or kurang.append(nama)
def modul(*m): return [x for x in m if cari.find_spec(x) is None]
def jalan(*c, **k):
    try: return subprocess.run(c, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=240, **k)
    except Exception as e: return subprocess.CompletedProcess(c, 1, '', str(e))

print('Dasar'); baris(sys.version_info >= (3, 10), 'Python %d.%d' % sys.version_info[:2], 'pasang Python 3.13')
k = modul('numpy', 'scipy', 'PIL', 'cairo', 'cv2', 'shapely', 'rasterio', 'mapbox_vector_tile', 'faster_whisper', 'gtts', 'aiohttp', 'soundfile')
baris(not k, 'pustaka Python' + (' (belum ada: ' + ', '.join(k) + ')' if k else ''), 'pip install -r syarat.txt')
baris('libx264' in jalan('ffmpeg', '-hide_banner', '-encoders').stdout and bool(shutil.which('ffprobe')), 'ffmpeg + ffprobe', 'winget install Gyan.FFmpeg' if WIN else 'pasang ffmpeg')
baris(jalan('python3', '-c', 'print(1)').stdout.strip() == '1', 'perintah python3', 'lihat PASANG.md bagian Windows'); baris(bool(shutil.which('bash')), 'bash', 'winget install Git.Git' if WIN else '')
if WIN:
    baris(sys.flags.utf8_mode == 1, 'PYTHONUTF8=1', 'setx PYTHONUTF8 1, lalu buka terminal baru')
    with tempfile.TemporaryDirectory() as d:
        try: os.symlink(ALAT, os.path.join(d, 't'), target_is_directory=True); ok = True
        except OSError: ok = False
    baris(ok, 'Developer Mode (dipakai intro cuplikan)', 'Settings > System > For developers > Developer Mode', wajib=False)

print('Mesin 3D'); baris(bool(shutil.which('node')), 'Node.js', 'winget install OpenJS.NodeJS.LTS' if WIN else 'pasang Node.js 22')
baris(os.path.isdir(os.path.join(SANGAR, 'node_modules', 'three')), 'three.js', 'di folder alat/sangar: npm install')
with tempfile.TemporaryDirectory() as d:                                      # uji sungguhan: menggambar satu Tugu 3D
    json.dump([dict(keluar='uji.png', suasana='senja', objek=[dict(jenis='tugu_pal_putih', pos=[0, 0, 0])], kamera=dict(pos=[2, 7.5, 40], lihat=[0, 8, 0], fov=40))], open(os.path.join(d, 'uji.json'), 'w'))
    r = jalan('node', os.path.join(SANGAR, 'render3d.mjs'), d, '--ilustrasi', 'uji.json'); f = os.path.join(d, 'uji.png'); ok = os.path.exists(f) and os.path.getsize(f) > 20000
    baris(ok, 'uji gambar 3D (Playwright + Chromium)', 'di folder alat/sangar: npm install --no-save playwright, lalu npx playwright install chromium')
    if not ok: print('          pesan:', ((r.stderr or r.stdout).strip().split('\n') or [''])[-1][:200])

print('Tambahan'); baris(not modul('torch', 'transformers'), 'foto bergerak 3D untuk Bumi 3D', 'pip install torch transformers', wajib=False)
baris(not modul('voxcpm'), 'suara gratis Gokil dan Ibu pasar', 'lihat PASANG.md', wajib=False)
baris(any(os.environ.get(n) for n in os.environ if n.startswith('CARTESIA_API_KEY')), 'kunci suara final Cartesia', 'lihat PASANG.md', wajib=False)
print('\nSIAP DIPAKAI.' if not kurang else '\nBelum siap, yang kurang: ' + ', '.join(kurang)); sys.exit(bool(kurang))
