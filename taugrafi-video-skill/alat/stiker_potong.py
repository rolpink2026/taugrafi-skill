#!/usr/bin/env python3
"""Gambar berlatar transparan -> stiker bergaris putih tebal (PNG), untuk popup `poster`, `belah` + `poster`, dan `stiker_gambar`.
  python3 stiker_potong.py mangkok.png foto/bakso_stiker.png [tebal=36] [saturasi=1.1]
Gambar harus sudah transparan (hapus latar di Canva atau remove.bg, ekspor PNG transparan, lebar ≥ 1200 px)."""
import sys
from PIL import Image, ImageFilter, ImageEnhance
masuk, keluar = sys.argv[1:3]; T = int(sys.argv[3]) if len(sys.argv) > 3 else 36; J = float(sys.argv[4]) if len(sys.argv) > 4 else 1.1
im = Image.open(masuk).convert("RGBA"); a = im.getchannel("A")
if a.getextrema()[0] > 20: sys.exit("Latarnya belum transparan: " + masuk)
m = a.point(lambda v: 255 if v > 110 else 0); b = m.getbbox(); p = T + 12
C = Image.new("RGB", (b[2] - b[0] + 2 * p, b[3] - b[1] + 2 * p), "white"); o = Image.new("L", C.size, 0)
C.paste(ImageEnhance.Color(im.convert("RGB")).enhance(J).crop(b), (p, p), a.crop(b)); o.paste(m.crop(b), (p, p))
for _ in range(max(1, round(T / 4))): o = o.filter(ImageFilter.MaxFilter(9))
o = o.filter(ImageFilter.GaussianBlur(12)).point(lambda v: 255 if v > 112 else 0).filter(ImageFilter.GaussianBlur(3)).point(lambda v: max(0, min(255, (v - 90) * 4))); C.putalpha(o); C.save(keluar); print(keluar, C.size)
