"""posisi titik peta di layar untuk kamera (lon, lat, d km, miring, arah, off): sama dengan web/kamera.js (tanah dianggap datar)"""
import math
F = 960 / math.tan(math.radians(20))
def layar(p, cam):
    lon, lat, d, m, a, off = cam; x = (p[0] - lon) * 110.3; z = -(p[1] - lat) * 110.574; t, b = math.radians(m), math.radians(a)
    f = (math.sin(t) * math.sin(b), -math.cos(t), -math.sin(t) * math.cos(b)); r = (math.cos(b), 0, math.sin(b)); u = (r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0])
    v = (x + f[0] * d, f[1] * d, z + f[2] * d); v = (x + d * f[0], 0 + d * f[1], z + d * f[2]); k = sum(i * j for i, j in zip(v, f))
    if k <= 0: return None
    return 540 + F * sum(i * j for i, j in zip(v, r)) / k, 960 - F * sum(i * j for i, j in zip(v, u)) / k + off * 1920
