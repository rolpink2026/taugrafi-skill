#!/usr/bin/env python3
"""Bantu memilih foto selayar: lembar bernomor + ukuran, terang, tajam. Tetap HARUS dilihat sendiri; angka cuma menyaring yang jelas gagal.
  python3 nilai_foto.py <folder foto> [lembar.jpg]
Lalu pilih menurut references/selera-user.md bagian 1: dalam 1 detik harus kelihatan duriannya."""
import glob, os, sys
try: sys.stdout.reconfigure(encoding='utf-8')
except Exception: pass
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps
if len(sys.argv) < 2: sys.exit(__doc__)
D = sys.argv[1]; F = sorted(f for f in glob.glob(os.path.join(glob.escape(D), '**', '*'), recursive=True) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))); O = sys.argv[2] if len(sys.argv) > 2 else os.path.join(D, '_lembar_pilih.jpg'); F = [f for f in F if os.path.abspath(f) != os.path.abspath(O) and '.dalam.' not in f]
if not F: sys.exit('tidak ada foto di ' + D)
W, H, c = 270, 480, 7; r = -(-len(F) // c); L = Image.new('RGB', (c * W, r * (H + 46)), (24, 28, 34)); g = ImageDraw.Draw(L); ff = next((x for x in ('fonts/Poppins-SemiBold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') if os.path.exists(x)), None); ft = ImageFont.truetype(ff, 15) if ff else ImageFont.load_default()
for i, f in enumerate(F):
    im = ImageOps.exif_transpose(Image.open(f)).convert('RGB'); w, h = im.size; lebar = min(w, h * 9 / 16); q = ImageOps.fit(im, (W, H)); a = np.asarray(ImageOps.fit(im, (540, 960)).convert('L'), float)
    lap = a[1:-1, 1:-1] * 4 - a[:-2, 1:-1] - a[2:, 1:-1] - a[1:-1, :-2] - a[1:-1, 2:]; tajam, terang = float(lap.var()), float(a.mean()); S = []
    if lebar < 600: S.append(f'kekecilan {lebar:.0f}px')
    if terang < 80: S.append('gelap')
    if tajam < 60: S.append('kurang tajam')
    x, y = i % c * W, i // c * (H + 46); L.paste(q, (x, y + 46)); g.text((x + 6, y + 4), f'{i + 1}. {os.path.basename(f)[:26]}', font=ft, fill='white'); g.text((x + 6, y + 24), ', '.join(S) or f'lolos ukuran · terang {terang:.0f}', font=ft, fill='#ff8a7a' if S else '#8fe39a'); print(f"{i + 1:3d} {os.path.relpath(f, D):40s} lebar tegak {lebar:5.0f}  terang {terang:5.0f}  tajam {tajam:6.0f}  {', '.join(S) or 'lolos ukuran, lihat isinya'}")
L.save(O, quality=86); print('lembar:', O, '-> buka dan pilih yang duriannya jelas')
