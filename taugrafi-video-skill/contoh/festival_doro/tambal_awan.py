"""tambal awan di citra rinci memakai citra lain yang bersih di titik yang sama. python3 tambal_awan.py rinci/selatan.jpg mosaic_esri_z10.jpg lat_atas"""
import sys, math, numpy as np; from PIL import Image, ImageFilter; from scipy import ndimage as N
Image.MAX_IMAGE_PIXELS = None; A, B, LA = sys.argv[1], sys.argv[2], float(sys.argv[3])
za, xa, ya = map(int, open(A + '.meta').read().split()[:3]); zb, xb, yb = map(int, open(B + '.meta').read().split()[:3]); a = Image.open(A).convert('RGB'); k = 2 ** (za - zb); w, h = a.size
x0, y0 = xa * 256 / k - xb * 256, ya * 256 / k - yb * 256; b = Image.open(B).convert('RGB').crop((int(x0), int(y0), int(x0 + w / k) + 1, int(y0 + h / k) + 1)).resize((w, h), Image.BICUBIC)
P, Q = np.asarray(a, np.float32), np.asarray(b, np.float32); mn, mx = P.min(2), P.max(2); M = (mn > 128) & (mx - mn < 60); n = 2 ** za * 256; yy = int((1 - math.asinh(math.tan(math.radians(LA))) / math.pi) / 2 * n - ya * 256); M[:max(0, yy)] = False
M = N.binary_opening(M, iterations=2); M = N.binary_dilation(M, iterations=16); qb = (Q.min(2) > 128); M &= ~qb
m = np.asarray(Image.fromarray((M * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(7)), np.float32)[..., None] / 255
L = N.binary_dilation(M, iterations=60) & ~M; g = P[L].mean(0) / Q[L].mean(0) if L.any() else 1; det = P - np.stack([N.gaussian_filter(P[..., c], 6) for c in range(3)], 2); tek = np.roll(det, (170, 210), (0, 1)); tek = np.clip(tek, -14, 14)
Image.fromarray(np.clip(P * (1 - m) + np.minimum(Q * g + tek, np.array([92, 104, 78], np.float32)) * m, 0, 255).astype('uint8')).save(A, quality=93); print('ditambal', round(float(M.mean() * 100), 2), '% citra, warna x', np.round(g, 2))
