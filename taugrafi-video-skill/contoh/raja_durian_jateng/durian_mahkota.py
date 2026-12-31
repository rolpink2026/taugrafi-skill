"""foto/raja_stiker.png = durian utuh + mahkota (permintaan user 30-12-2026: tanpa jubah dan kursi). Bahan: foto/ikat_bahan.png (durian), foto/raja_jubah.png (mahkotanya saja)"""
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd
a = np.array(Image.open('foto/raja_jubah.png').convert('RGBA')); H, W = a.shape[:2]; X = np.arange(W); Y = np.arange(H)[:, None]; cx = 476
rim = 441 - 31 * np.clip(np.abs(X - cx) / 136, 0, 1) ** 2; putih = a[..., :3].min(2) > 243
m = (a[..., 3] > 200) & (Y <= rim[None, :]) & (np.abs(X - cx)[None, :] < 260) & ~putih; lab, n = nd.label(m); m = np.isin(lab, [k for k in range(1, n + 1) if (lab == k).sum() > 400]); m = nd.binary_fill_holes(nd.binary_closing(m, iterations=3))
K = a.copy(); K[..., 3] = m * 255; K = Image.fromarray(K); K = K.crop(K.getbbox())
b = np.array(Image.open('foto/ikat_bahan.png').convert('RGBA')); c = b.astype(int); o = (c[..., 0] > 200) & (c[..., 1] > 60) & (c[..., 1] < 140) & (c[..., 2] < 70); tali = np.flatnonzero(o.sum(1) > 38)[-1]
isi = (b[..., 3] > 200) & ~((c[..., :3].min(2) > 228) & (c[..., :3].max(2) - c[..., :3].min(2) < 20)); isi[:tali + 1] = False; lab, n = nd.label(isi); s = nd.sum(isi, lab, range(1, n + 1)); isi = nd.binary_fill_holes(lab == 1 + int(np.argmax(s)))
B = b.copy(); B[..., 3] = np.array(Image.fromarray((isi * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8))); B = Image.fromarray(B).crop(Image.fromarray(isi).getbbox()); al = np.array(B)[..., 3] > 128; print('durian', B.size, 'mahkota', K.size, 'tali', tali)
kw = round(B.width * .74); K = K.resize((kw, round(kw * K.height / K.width)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.4, 80, 2))
bk = al.sum(1); ya = next(y for y in range(B.height) if bk[y] > kw * .70); tg = np.flatnonzero(al[ya + 60]); px = (tg[0] + tg[-1]) / 2; pad = 60; naik = K.height - ya - 50      # bibir mahkota duduk di puncak badan durian
C = Image.new('RGBA', (B.width + 2 * pad, B.height + naik + 2 * pad)); C.alpha_composite(B, (pad, pad + naik)); pos = (round(pad + px - K.width / 2), pad)
A = np.array(C); atas = pos[1] + K.height - 80; yy = np.arange(A.shape[0])[:, None]; luar = (yy < atas) ; A[..., 3] = np.where(luar, 0, A[..., 3]); C = Image.fromarray(A)
sh = Image.new('RGBA', C.size); g = Image.new('RGBA', K.size, (24, 20, 0, 0)); g.putalpha(K.split()[3].point(lambda v: v * .6)); sh.alpha_composite(g, (pos[0], pos[1] + 24)); sh = np.array(sh.filter(ImageFilter.GaussianBlur(11))); sh[..., 3] = np.minimum(sh[..., 3], np.array(C)[..., 3]); C.alpha_composite(Image.fromarray(sh)); C.alpha_composite(K, pos)
A = np.array(C); d = nd.distance_transform_edt(A[..., 3] < 128); t = np.array(Image.fromarray(((d <= 22) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.3))); L = Image.fromarray(np.dstack([np.full(A.shape[:2] + (3,), 255, np.uint8), t])); L.alpha_composite(C); L = L.crop(L.getbbox()); L.save('foto/raja_stiker.png'); print(L.size)
