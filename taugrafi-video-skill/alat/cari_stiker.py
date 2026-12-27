#!/usr/bin/env python3
"""Cari gambar benda yang SUDAH ADA sebelum membuat yang baru (permintaan user 25-12-2026).
  python3 cari_stiker.py kaget mahal            # cari menurut arti, bukan nama berkas
  python3 cari_stiker.py --salin durian_tupai proyek/foto   # salin jadi proyek/foto/durian_tupai_stiker.png (benda diorama otomatis diberi garis putih)
  python3 cari_stiker.py --cek                  # semua gambar harus tercatat di katalog.json
Lihat semuanya sekaligus: stiker/KATALOG.jpg. Menambah gambar baru: simpan PNG transparan (sisi terpanjang <= 1000 px) di stiker/, catat di stiker/katalog.json, lalu jalankan --lembar."""
import glob, json, os, re, sys
D = os.path.dirname(os.path.abspath(__file__)); K = {}; [K.update(json.load(open(os.path.join(D, 'stiker', f), encoding='utf-8'))['gambar']) for f in sorted(os.listdir(os.path.join(D, 'stiker'))) if f.startswith('katalog') and f.endswith('.json')]      # katalog_lokal.json = stiker buatan sendiri di PC, tidak ditimpa perbarui.py
def berkas(n): return next((p for p in (os.path.join(D, 'stiker', n + '.png'), os.path.join(D, 'diorama/benda', n + '.png')) if os.path.exists(p)), None)
def semua(): return [p for p in sorted(glob.glob(D + '/stiker/*.png')) + sorted(glob.glob(D + '/diorama/benda/*.png')) if not p.endswith('_b.png')]
a = sys.argv[1:]
if not a: sys.exit(__doc__)
if a[0] == '--cek':
    ada = {os.path.basename(p)[:-4] for p in semua()}; k = sorted(ada - set(K)); h = sorted(set(K) - ada)
    print('belum dicatat:', k or '-', '\ntercatat tapi berkasnya hilang:', h or '-'); sys.exit(bool(k or h))
from PIL import Image
if a[0] == '--lembar':
    from PIL import ImageDraw, ImageFont
    F = semua(); W, c = 200, 10; o = Image.new('RGB', (c * W, -(-len(F) // c) * (W + 24)), (38, 84, 60)); g = ImageDraw.Draw(o)
    f = next((x for x in (os.path.join(os.getcwd(), 'fonts/Poppins-SemiBold.ttf'), '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') if os.path.exists(x)), None); ft = ImageFont.truetype(f, 12) if f else ImageFont.load_default()
    for i, p in enumerate(F):
        im = Image.open(p).convert('RGBA'); im.thumbnail((W - 16, W - 16)); x, y = i % c * W, i // c * (W + 24); o.paste(im, (x + (W - im.width) // 2, y + (W - im.height) // 2), im); g.text((x + W / 2, y + W + 8), os.path.basename(p)[:-4][:27], font=ft, fill='white', anchor='mm')
    o.save(D + '/stiker/KATALOG.jpg', quality=84); sys.exit(print('KATALOG.jpg', len(F), 'gambar'))
if a[0] == '--salin':
    n, t = a[1], a[2]; p = berkas(n) or sys.exit(f'{n} tidak ada; cari dulu'); im = Image.open(p).convert('RGBA'); os.makedirs(t, exist_ok=True); q = os.path.join(t, n + '_stiker.png')
    if '/diorama/' in p:      # benda diorama belum bergaris putih
        import numpy as np
        from PIL import ImageFilter
        from scipy import ndimage as nd
        r = max(12, round(max(im.size) * .022)); im = im.crop(im.getbbox()); c = Image.new('RGBA', (im.width + 2 * r + 8, im.height + 2 * r + 8)); c.paste(im, (r + 4, r + 4)); m = nd.binary_fill_holes(nd.distance_transform_edt(np.array(c)[..., 3] < 90) <= r)
        w = np.full((*m.shape, 4), 255, np.uint8); w[..., 3] = m * 255; w = Image.fromarray(w).filter(ImageFilter.GaussianBlur(1.2)); w.alpha_composite(c); im = w
    im.save(q); sys.exit(print(q, im.size))
kata = [w.lower() for w in a]; N = []
for n, d in K.items():
    t = ' '.join([n.replace('_', ' '), d['isi'], ' '.join(d['cocok'])]).lower(); s = sum((3 if re.search(r'\b' + re.escape(w) + r'\b', t) else 1 if w in t else 0) for w in kata)
    if s and berkas(n): N.append((s, n, d))      # versi klik tidak memuat semua gambar
for s, n, d in sorted(N, key=lambda x: -x[0])[:8]: print(f"{n:32s} {d['isi']}  |  cocok: {', '.join(d['cocok'])}  |  dipakai: {', '.join(d.get('dipakai', [])) or 'belum pernah'}")
T_ = [n for n, d in K.items() if not berkas(n) and any(re.search(r'\b' + re.escape(w) + r'\b', ' '.join([n.replace('_', ' '), d['isi'], ' '.join(d['cocok'])]).lower()) for w in kata)]
if T_: print('Ada di versi lengkap (python3 alat/perbarui.py --pasang ~/taugrafi):', ', '.join(T_))
if not N and not T_: print('Tidak ada yang cocok. Coba kata lain, lihat stiker/KATALOG.jpg, gabungkan dua gambar yang ada; kalau tetap tidak ada baru buat baru, lalu simpan ke koleksi ini.')
