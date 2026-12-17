#!/usr/bin/env python3
"""Potong latar hijau (#00FF00) dari pose presenter hasil AI -> PNG transparan.

Pakai:  python3 chroma.py masuk.png keluar_rgba.png
"""
import sys
import numpy as np
from PIL import Image, ImageFilter
a = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(np.float32)
r, g, b = a[..., 0], a[..., 1], a[..., 2]
d = g - np.maximum(r, b)
alpha = np.clip(1 - (d - 25) / 60, 0, 1)
g2 = np.where(d > 0, np.minimum(g, np.maximum(r, b) + 8), g)
im = Image.fromarray(np.dstack([r, g2, b, alpha * 255]).clip(0, 255).astype(np.uint8), "RGBA")
al = im.getchannel("A").filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8)); im.putalpha(al)
im.crop(im.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()).save(sys.argv[2])
