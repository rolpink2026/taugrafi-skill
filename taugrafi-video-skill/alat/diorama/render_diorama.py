#!/usr/bin/env python3
"""Mesin gaya "Peta Diorama": peta satelit tegak dari atas, wilayah bergaris menyala, satu benda miniatur 3D per adegan.

  PROJECT=/path/proyek python3 render_diorama.py storyboard.json cek                     # tabrakan, teks keluar layar, jeda kosong
  PROJECT=/path/proyek python3 render_diorama.py storyboard.json still <folder> 1 5.4 20
  PROJECT=/path/proyek python3 render_diorama.py storyboard.json render hasil.mp4 [proses=3]
  PROJECT=/path/proyek python3 render_diorama.py storyboard.json sampul sampul.png       # thumbnail 1080x1920

Butuh: numpy, opencv-python-headless, pycairo, pillow, ffmpeg, faster-whisper (waktu kata; tanpa itu diperkirakan).
Format storyboard & ukuran bakunya: references/gaya-peta-diorama.md. Benda: miniatur.py.
"""
import difflib, hashlib, json, math, os, re, subprocess, sys
import cairo, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
cv2.setNumThreads(1)

PROJ = os.environ.get("PROJECT", os.getcwd()); W, H, FPS = 1080, 1920, 30
P = lambda p: p if os.path.isabs(p) else os.path.join(PROJ, p)
WARNA = dict(biru="#1a6ecf", oranye="#d86f0a", hijau="#2b8e38", merah="#c72928", ungu="#7b409f", emas="#c98a06", tosca="#0f8f86", pink="#c43a72")        # pil
TERANG = dict(biru="#4ba0df", oranye="#f1981b", hijau="#5fc05e", merah="#e2606a", ungu="#b277ee", emas="#f2b32b", tosca="#40bead", pink="#ef7fae", kuning="#dcc84b", putih="#ffffff")   # wilayah, label, alas
KUNING, PUTIH = "#fbd142", "#fbfef8"
def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def pil_warna(w): return rgb(WARNA.get(w, w))
def terang(w): return rgb(TERANG.get(w, w))
clamp = lambda x, a=0.0, b=1.0: max(a, min(b, x))
halus = lambda t: (lambda u: u * u * (3 - 2 * u))(clamp(t))
keluar3 = lambda t: 1 - (1 - clamp(t)) ** 3
def tengah3(t): t = clamp(t); return 4 * t ** 3 if t < .5 else 1 - (-2 * t + 2) ** 3 / 2
def pantul(t): t = clamp(t); return 1 + 2.9 * (t - 1) ** 3 + 1.9 * (t - 1) ** 2        # lewat 12% lalu kembali
POP, HILANG = .45, .14

# ------------------------------------------------------------------ waktu
SB = json.load(open(sys.argv[1])) if len(sys.argv) > 1 else {}
def dur(p): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout)
norm = lambda w: re.sub(r"[^0-9a-zà-ž]", "", w.lower())
def kata_adegan(S):
    f = P("vo/_kata_simpan.json"); sim = json.load(open(f)) if os.path.exists(f) else {}; model = None
    for s in S:
        sd = hashlib.sha1(open(s["wav"], "rb").read() + s["vo"].encode()).hexdigest(); toks = s["vo"].split()
        if sd not in sim:
            tm = [None] * len(toks)
            try:
                if model is None:
                    from faster_whisper import WhisperModel; model = WhisperModel("small", device="cpu", compute_type="int8")
                a = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", s["wav"], "-f", "f32le", "-ac", "1", "-ar", "16000", "-"]), np.float32)
                rec = [(w.word, w.start, w.end) for g in model.transcribe(a, language="id", word_timestamps=True, initial_prompt=s["vo"])[0] for w in g.words]
                for b in difflib.SequenceMatcher(None, [norm(x) for x in toks], [norm(x[0]) for x in rec], autojunk=False).get_matching_blocks():
                    for k in range(b.size): tm[b.a + k] = rec[b.b + k][1:]
            except Exception as e: print("[info] waktu kata diperkirakan:", e)
            i = 0
            while i < len(toks):
                if tm[i]: i += 1; continue
                j = i
                while j < len(toks) and not tm[j]: j += 1
                a, b = tm[i - 1][1] if i else 0, tm[j][0] if j < len(toks) else s["vo_d"]; L = sum(len(x) + 1 for x in toks[i:j]); c = 0
                for k in range(i, j): x0 = a + (b - a) * c / L; c += len(toks[k]) + 1; tm[k] = (x0, a + (b - a) * c / L)
                i = j
            sim[sd] = [[w, round(a, 3), round(b, 3)] for w, (a, b) in zip(toks, tm)]
            json.dump(sim, open(f, "w"), ensure_ascii=False)       # disimpan per adegan
        s["kata"] = sim[sd]
def susun():
    t = SB.get("mulai", .15); S = []; gap = SB.get("jeda_antar_adegan", .45)
    for i, s in enumerate(SB["adegan"]):
        w = P(s["wav"]); d = dur(w); S.append(dict(s, i=i, t0=t, vo_d=d, wav=w)); jd = s.get("jeda", gap); t += d + jd
    for a, b in zip(S, S[1:]): a["t1"] = b["t0"]
    S[-1]["t1"] = t - jd + SB.get("ekor", 1.6)
    for s in S[1:]: s["t0"] -= .12           # gambar mendahului suara sedikit
    for a, b in zip(S, S[1:]): a["t1"] = b["t0"]
    kata_adegan(S)
    for s in S: s["geser"] = .12 if s["i"] else 0
    return S
def detik(s, p, bawaan=0.0):
    """detik absolut: angka = detik dari awal adegan, teks = saat kata itu mulai diucapkan (kata#2 = kemunculan kedua)."""
    if p is None: p = bawaan
    if isinstance(p, (int, float)): return s["t0"] + p
    m = re.match(r"(.*?)(?:#(\d+))?([+-][\d.]+)?$", p); q = [norm(x) for x in m[1].split()]; K = [norm(k[0]) for k in s["kata"]]; ke = int(m[2] or 1)
    for i in range(len(K) - len(q) + 1):
        if K[i:i + len(q)] == q:
            ke -= 1
            if not ke: return s["t0"] + s["geser"] + s["kata"][i][1] - .10 + float(m[3] or 0)
    print(f"[peringatan] adegan {s['i']}: kata '{p}' tidak ada di naskah"); return s["t0"]

# ------------------------------------------------------------------ peta & kamera (koordinat dunia = mercator 0..1)
def dunia(lon, lat): r = math.radians(lat); return (lon + 180) / 360, (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2
KM = lambda lat: 40075.017 * math.cos(math.radians(lat))                 # km per satuan dunia
def berkas_wilayah(f):
    g = json.load(open(P(f))); g = g["features"][0]["geometry"] if g.get("type") == "FeatureCollection" else g.get("geometry", g.get("geojson", g))
    return [np.array([dunia(x, y) for x, y, *_ in r]) for p in ([g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]) for r in p[:1]]
WIL, PIN = {}, {}
def muat_peta():
    k = SB["peta"]
    for n, w in k.get("wilayah", {}).items():
        R = berkas_wilayah(w["berkas"]); R.sort(key=len, reverse=True); a = np.concatenate(R)
        besar = max(R, key=lambda r: np.ptp(r[:, 0]) * np.ptp(r[:, 1])); WIL[n] = dict(w, cincin=R, pusat=((besar[:, 0].min() + besar[:, 0].max()) / 2, (besar[:, 1].min() + besar[:, 1].max()) / 2), kotak=(a.min(0), a.max(0)))
    for n, p in k.get("penanda", {}).items(): PIN[n] = dunia(*p["lonlat"])
def titik(d):
    if isinstance(d, (list, tuple)): return dunia(*d)
    if d in PIN: return PIN[d]
    if d in WIL: return WIL[d]["pusat"]
    sys.exit(f"tempat '{d}' tidak ada di peta.penanda atau peta.wilayah")

CITRA = []
def muat_citra():
    """tiap tingkat citra disamakan warnanya dengan tingkat di atasnya (sambungan petak hilang), digelapkan, lalu dibuat mip."""
    c = SB["peta"].get("citra", {}); f = P("citra_siap.npz"); tanda = json.dumps([SB["peta"]["mosaic"], c, 5])
    if os.path.exists(f):
        z = np.load(f, allow_pickle=False)
        if str(z["tanda"]) == tanda: CITRA.extend(dict(z=int(z[f"m{i}"][0]), x=int(z[f"m{i}"][1]), y=int(z[f"m{i}"][2]), a=z[f"a{i}"]) for i in range(int(z["n"])))
    if not CITRA:
        L = []
        for n in SB["peta"]["mosaic"]:
            z, x, y = map(int, open(P(n) + ".meta").read().split()); L.append(dict(z=z, x=x * 256, y=y * 256, a=cv2.cvtColor(cv2.imread(P(n)), cv2.COLOR_BGR2RGB)))
        L.sort(key=lambda l: l["z"])
        for i, l in enumerate(L):
            if i:
                b = L[i - 1]; s = 2 ** (b["z"] - l["z"]); h, w = l["a"].shape[:2]; n = 160; m = max(8, int(n * h / w))
                M = np.float32([[w * s / n, 0, l["x"] * s - b["x"]], [0, h * s / m, l["y"] * s - b["y"]]])
                kasar = cv2.warpAffine(cv2.GaussianBlur(b["a"], (0, 0), max(.6, w * s / n / 2)), M, (n, m), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
                hal = cv2.resize(l["a"], (n, m), interpolation=cv2.INTER_AREA).astype(np.float32); sg = c.get("samakan_blur", 5)
                r = (cv2.GaussianBlur(kasar, (0, 0), sg) + 8) / (cv2.GaussianBlur(hal, (0, 0), sg) + 8); r = np.clip(r, .45, 2.0) ** c.get("samakan", .85)
                for y0 in range(0, h, 1024):      # per irisan supaya hemat memori
                    y1 = min(h, y0 + 1024); MM = np.float32([[n / w, 0, 0], [0, m / h, y0 * m / h]])
                    l["a"][y0:y1] = np.clip(l["a"][y0:y1] * cv2.warpAffine(r, MM, (w, y1 - y0), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE), 0, 255).astype(np.uint8)
        for l in L:
            kuat = c.get("terang", 1.08) * (1 + .035 * clamp(l["z"] - 11, 0, 3)); a = l["a"]; g = cv2.cvtColor(cv2.cvtColor(a, cv2.COLOR_RGB2GRAY), cv2.COLOR_GRAY2RGB); a = cv2.addWeighted(a, c.get("jenuh", 1.12), g, 1 - c.get("jenuh", 1.12), 0)
            x = np.arange(256) / 255; lut = np.clip(255 * (x ** c.get("gamma", .94)) * kuat, 0, 255); l["a"] = np.dstack([lut.astype(np.uint8)[a[..., 0]], np.clip(lut * 1.02, 0, 255).astype(np.uint8)[a[..., 1]], np.clip(lut * .98 + 3, 0, 255).astype(np.uint8)[a[..., 2]]])
            CITRA.append(l)
        np.savez(f, tanda=tanda, n=len(L), **{f"m{i}": np.array([l["z"], l["x"], l["y"]]) for i, l in enumerate(L)}, **{f"a{i}": l["a"] for i, l in enumerate(L)})
    for l in CITRA:
        l["mip"] = [l["a"]]
        while min(l["mip"][-1].shape[:2]) > 400 and len(l["mip"]) < 6: q = l["mip"][-1]; l["mip"].append(cv2.resize(q, (q.shape[1] // 2, q.shape[0] // 2), interpolation=cv2.INTER_AREA))
def latar(kam):
    """kam = (x, y, z): pusat dunia di titik (W/2, FY) layar, z = zoom web mercator pecahan."""
    x, y, z = kam; out = None; pw = 2 ** z * 256
    for i, l in enumerate(CITRA):
        berat = 1.0 if i == 0 else halus((z - (CITRA[i - 1]["z"] + SB["peta"].get("ganti_tingkat", .55))) / .9)
        if berat <= 0: continue
        if i + 1 < len(CITRA) and z > CITRA[i]["z"] + 3.4: continue
        sk = 2 ** (l["z"] - z); m = min(len(l["mip"]) - 1, max(0, int(math.floor(math.log2(max(1, sk)) + .35)))); a = l["mip"][m]; sk /= 2 ** m
        cx = (x * 2 ** l["z"] * 256 - l["x"]) / 2 ** m; cy = (y * 2 ** l["z"] * 256 - l["y"]) / 2 ** m
        M = np.float32([[sk, 0, cx - W / 2 * sk], [0, sk, cy - FY * sk]]); h, w = a.shape[:2]
        im = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT_101)
        if out is None: out = im; continue
        dalam = M[0, 2] >= 0 and M[1, 2] >= 0 and M[0, 2] + W * sk <= w and M[1, 2] + H * sk <= h
        if dalam: out = im if berat >= 1 else cv2.addWeighted(im, berat, out, 1 - berat, 0)
        else:
            xs = (np.arange(W) * sk + M[0, 2]); ys = (np.arange(H) * sk + M[1, 2]); t = 90 * sk
            mx = np.clip(np.minimum(xs, w - xs) / t, 0, 1); my = np.clip(np.minimum(ys, h - ys) / t, 0, 1); q = (berat * np.outer(my, mx)).astype(np.float32)[..., None]
            out = (out * (1 - q) + im * q).astype(np.uint8)
    return out
FY = 960
def zoom_km(lebar, lat): return math.log2(KM(lat) / lebar * W / 256)
def susun_kamera(S):
    akhir = None
    for s in S:
        k = s.get("kamera", {}); d = s["t1"] - s["t0"]
        def buka(q, bawaan):
            if q is None: return bawaan
            c = titik(q["pusat"]) if "pusat" in q else bawaan[:2]; lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * c[1])))); z = zoom_km(q["lebar_km"], lat) if "lebar_km" in q else bawaan[2]
            pw = 2 ** z * 256; return (c[0] - q.get("dx", 0) / pw, c[1] - q.get("dy", 0) / pw, z)       # dx, dy: letak pusat di layar relatif ke tengah
        a = buka(k.get("dari"), akhir); b = buka(k.get("ke"), a); m = detik(s, k["mulai"]) - s["t0"] if isinstance(k.get("mulai"), str) else k.get("mulai", 0.0); s["kam"] = (a, b, m, k.get("lama", clamp(d - .4, 1.5, 7.5))); akhir = b
        if s["i"] == 0 and "dari" not in k: sys.exit("adegan 0 butuh kamera.dari")
def kamera(s, t):
    a, b, m, l = s["kam"]; e = tengah3((t - s["t0"] - m) / l); z = a[2] + (b[2] - a[2]) * e; r = 2 ** (b[2] - a[2])
    f = e if abs(b[2] - a[2]) < .02 else (1 - 2 ** (a[2] - z)) / (1 - 1 / r)       # geser menyatu dengan zoom: titik tetap di layar
    return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, z)
def layar(p, kam): pw = 2 ** kam[2] * 256; return (p[0] - kam[0]) * pw + W / 2, (p[1] - kam[1]) * pw + FY

# ------------------------------------------------------------------ gambar kecil (RGBA terkali alfa, float32)
_c = {}
def simpan(k, f):
    if k not in _c: _c[k] = f()
    return _c[k]
def font(nama, sz): return simpan(("f", nama, sz), lambda: ImageFont.truetype(P("fonts/" + nama), sz))
F_JUDUL = SB.get("huruf", {}).get("judul", "AbrilFatface-Regular.ttf"); F_TEBAL, F_SEMI = "Poppins-ExtraBold.ttf", "Poppins-SemiBold.ttf"; F_SUB = SB.get("huruf", {}).get("teks", "Poppins-Bold.ttf")
def pra(im): a = np.asarray(im.convert("RGBA")).astype(np.float32); a[..., :3] *= a[..., 3:] / 255; return a
def tempel(dst, spr, cx, cy, sk=1.0, al=1.0, rot=0.0):
    """tempel gambar berpusat (cx, cy) dengan ketelitian di bawah satu piksel; rot dalam derajat."""
    if al <= .004 or sk <= .01: return
    if abs(rot) > .05:
        h, w = spr.shape[:2]; r = math.hypot(w, h) * sk / 2 + 2; x0, y0, x1, y1 = max(0, int(cx - r)), max(0, int(cy - r)), min(W, int(cx + r) + 1), min(H, int(cy + r) + 1)
        if x1 <= x0 or y1 <= y0: return
        s2 = spr; f = 1.0
        if sk < .5: f = sk * 1.4; s2 = cv2.resize(spr, (max(1, int(w * f)), max(1, int(h * f))), interpolation=cv2.INTER_AREA)
        M = cv2.getRotationMatrix2D((s2.shape[1] / 2, s2.shape[0] / 2), -rot, sk / f); M[0, 2] += cx - s2.shape[1] / 2 - x0; M[1, 2] += cy - s2.shape[0] / 2 - y0
        im = cv2.warpAffine(s2, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); d = dst[y0:y1, x0:x1].astype(np.float32); dst[y0:y1, x0:x1] = np.clip(d * (1 - im[..., 3:] * (al / 255)) + im[..., :3] * al + .5, 0, 255).astype(np.uint8); return
    h, w = spr.shape[:2]; hw, hh = w * sk / 2, h * sk / 2; x0, y0 = max(0, math.floor(cx - hw) - 1), max(0, math.floor(cy - hh) - 1); x1, y1 = min(W, math.ceil(cx + hw) + 1), min(H, math.ceil(cy + hh) + 1)
    if x1 <= x0 or y1 <= y0: return
    if abs(sk - 1) < 1e-3 and abs(cx - hw - round(cx - hw)) < .02 and abs(cy - hh - round(cy - hh)) < .02:
        ox, oy = round(cx - hw), round(cy - hh); im = np.zeros((y1 - y0, x1 - x0, 4), np.float32); sx0, sy0 = max(0, x0 - ox), max(0, y0 - oy); dx0, dy0 = max(0, ox - x0), max(0, oy - y0)
        q = spr[sy0:sy0 + (y1 - y0 - dy0), sx0:sx0 + (x1 - x0 - dx0)]; im[dy0:dy0 + q.shape[0], dx0:dx0 + q.shape[1]] = q
    else:
        s2 = spr
        if sk < .5: s2 = cv2.resize(spr, (max(1, int(w * sk * 1.3)), max(1, int(h * sk * 1.3))), interpolation=cv2.INTER_AREA)
        fx, fy = s2.shape[1] / (w * sk), s2.shape[0] / (h * sk)
        im = cv2.warpAffine(s2, np.float32([[fx, 0, (x0 - (cx - hw)) * fx + (fx - 1) / 2], [0, fy, (y0 - (cy - hh)) * fy + (fy - 1) / 2]]), (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_CONSTANT)
    d = dst[y0:y1, x0:x1].astype(np.float32); d = d * (1 - im[..., 3:] * (al / 255)) + im[..., :3] * al; dst[y0:y1, x0:x1] = np.clip(d + .5, 0, 255).astype(np.uint8)
def g_teks(txt, nama, sz, warna, tepi=0, bayang=(0, 5, 6, .75), maks=None):
    def f():
        s = sz
        while maks and font(nama, s).getlength(txt) > maks and s > 18: s -= 1
        ft = font(nama, s); l, t, r, b = ft.getbbox(txt, stroke_width=tepi); p = 26; im = Image.new("RGBA", (int(r - l) + 2 * p, int(b - t) + 2 * p))
        if bayang:
            sh = Image.new("RGBA", im.size); ImageDraw.Draw(sh).text((p - l + bayang[0], p - t + bayang[1]), txt, font=ft, fill=(0, 0, 0, int(255 * bayang[3])), stroke_width=tepi + 1, stroke_fill=(0, 0, 0, int(255 * bayang[3]))); im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(bayang[2])))
        ImageDraw.Draw(im).text((p - l, p - t), txt, font=ft, fill=warna + (255,), stroke_width=tepi, stroke_fill=(16, 18, 14, 235)); return im, s, p - l, p - t
    return simpan(("t", txt, nama, sz, warna, tepi, maks), f)
def g_pil(txt, warna, sz=34, tinggi=84, r=20, tepi=3, isi=(255, 255, 255), maks=900, pad=40):
    def f():
        s = sz
        while font(F_TEBAL, s).getlength(txt) > maks - 2 * pad and s > 20: s -= 1
        ft = font(F_TEBAL, s); w = int(ft.getlength(txt) + 2 * pad); q = 3; im = Image.new("RGBA", ((w + 40) * q, (tinggi + 44) * q)); d = ImageDraw.Draw(im); b = [20 * q, 16 * q, (20 + w) * q, (16 + tinggi) * q]
        sh = Image.new("RGBA", im.size); ImageDraw.Draw(sh).rounded_rectangle([b[0], b[1] + 8 * q, b[2], b[3] + 8 * q], r * q, fill=(0, 0, 0, 120)); im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(7 * q))); d = ImageDraw.Draw(im)
        d.rounded_rectangle(b, r * q, fill=(255, 255, 255, 255)); e = tepi * q; d.rounded_rectangle([b[0] + e, b[1] + e, b[2] - e, b[3] - e], (r - tepi) * q, fill=warna + (255,))
        im = im.resize((w + 40, tinggi + 44), Image.LANCZOS); l, t, rr, bb = ft.getbbox("H"); ImageDraw.Draw(im).text((20 + pad, 16 + tinggi / 2 - (t + bb) / 2), txt, font=ft, fill=isi + (255,)); return im, w
    return simpan(("p", txt, warna, sz, tinggi, maks, isi), f)
def g_label(txt, warna):       # tulisan gelap di warna muda supaya terbaca
    muda = warna in ("kuning", "emas", "putih"); return g_pil(txt, tuple(int(c * (1 if muda else .86)) for c in terang(warna)), sz=31, tinggi=54, r=13, tepi=3, pad=20, maks=620, isi=(38, 32, 12) if muda else (255, 255, 255))
def g_benda(f, uk):
    def k():
        im = Image.open(P(f)).convert("RGBA"); s = uk / max(im.size); a = pra(im); a = cv2.resize(a, (max(1, round(im.width * s * 1.12)), max(1, round(im.height * s * 1.12))), interpolation=cv2.INTER_AREA); h, w = a.shape[:2]; p = 34      # pendar tipis di belakang benda supaya terpisah dari peta
        a = np.clip(a, 0, 255); q = np.zeros((h + 2 * p, w + 2 * p, 4), np.float32); q[p:-p, p:-p] = a; g = cv2.GaussianBlur(cv2.dilate(q[..., 3], np.ones((5, 5), np.uint8)), (0, 0), 9) * .62
        q += (np.dstack([g, g * .99, g * .90, g]) * (1 - q[..., 3:] / 255)); return q, im.width * s, im.height * s, (w, h)
    return simpan(("b", f, uk), k)
def g_alas(uk, warna):
    def f():
        w, h = int(uk * 1.12), int(uk * .40); q = Image.new("RGBA", (w + 80, h + 80)); d = ImageDraw.Draw(q); d.ellipse([40, 40, 40 + w, 40 + h], fill=warna + (150,)); q = q.filter(ImageFilter.GaussianBlur(20)); g = Image.new("RGBA", ((w + 80) * 2, (h + 80) * 2)); d = ImageDraw.Draw(g)
        for k, al in ((.72, 235), (.98, 110)): a, b = w * k, h * k; d.ellipse([w + 80 - a, h + 80 - b, w + 80 + a, h + 80 + b], outline=(255, 255, 255, al), width=5)
        q.alpha_composite(g.resize(q.size, Image.LANCZOS)); return pra(q)
    return simpan(("a", uk, warna), f)
def g_bayang(uk):
    def f(): w, h = int(uk * .62), int(uk * .17); q = Image.new("RGBA", (w + 80, h + 80)); ImageDraw.Draw(q).ellipse([40, 40, 40 + w, 40 + h], fill=(0, 0, 0, 170)); return pra(q.filter(ImageFilter.GaussianBlur(13)))
    return simpan(("by", uk), f)
def g_sub(txt):
    """teks bawah: *kata* = kuning."""
    def f():
        pot = [p for p in re.split(r"(\*[^*]+\*)", txt) if p]; s = SB.get("teks_ukuran", 40)
        while sum(font(F_SUB, s).getlength(p.strip("*")) for p in pot) > 960 and s > 26: s -= 1
        ft = font(F_SUB, s); w = sum(ft.getlength(p.strip("*")) for p in pot); im = Image.new("RGBA", (int(w) + 60, 110)); sh = Image.new("RGBA", im.size); x = 30
        for p in pot: ImageDraw.Draw(sh).text((x, 26 + 3), p.strip("*"), font=ft, fill=(0, 0, 0, 230), stroke_width=5, stroke_fill=(0, 0, 0, 230)); x += ft.getlength(p.strip("*"))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(5))); d = ImageDraw.Draw(im); x = 30
        for p in pot: k = p.startswith("*"); d.text((x, 26), p.strip("*"), font=ft, fill=rgb(KUNING if k else "#ffffff") + (255,), stroke_width=2, stroke_fill=(14, 16, 12, 220)); x += ft.getlength(p.strip("*"))
        return pra(im), w
    return simpan(("s", txt), f)

def g_cap(txt, warna, sz):
    def f():
        ft = font(F_TEBAL, sz * 2); w = int(ft.getlength(txt)); h = int(sz * 2.1); p = 60; im = Image.new("RGBA", (w + 2 * p + 60, h + 2 * p)); d = ImageDraw.Draw(im); d.rounded_rectangle([p - 30, p - 10, p + w + 90, p + h + 10], 34, fill=(255, 252, 244, 250), outline=warna + (255,), width=14); d.rounded_rectangle([p - 8, p + 12, p + w + 68, p + h - 12], 22, outline=warna + (255,), width=5)
        l, t, r, b = ft.getbbox("H"); d.text((p + 30, p + h / 2 - (t + b) / 2), txt, font=ft, fill=warna + (255,)); im = im.resize((im.width // 2, im.height // 2), Image.LANCZOS); sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(im.getchannel("A").point(lambda v: v * .55)); q = Image.new("RGBA", im.size); q.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)), (0, 8)); q.alpha_composite(im); return pra(q)
    return simpan(("cap", txt, warna, sz), f)
def g_balon(txt, sz, ekor=-1):
    """balon ucapan; ekor -1 = lancip di kiri bawah, 1 = kanan bawah."""
    def f():
        ft = font(F_TEBAL, sz * 2); B = txt.split("|"); w = max(int(ft.getlength(b)) for b in B) + 110; lh = int(sz * 2.35); h = lh * len(B) + 64; p = 50; im = Image.new("RGBA", (w + 2 * p, h + 2 * p + 80)); d = ImageDraw.Draw(im); x = p + (w * .24 if ekor < 0 else w * .76)
        for g, c in ((9, (28, 26, 22, 255)), (0, (255, 255, 255, 255))): d.rounded_rectangle([p - g, p - g, p + w + g, p + h + g], 58 + g, fill=c); d.polygon([(x - 44 - g * .6, p + h - 6), (x + 44 + g * .6, p + h - 6), (x + ekor * 56, p + h + 74 + g * 1.4)], fill=c)
        for i, b in enumerate(B): l, t, r, bb = ft.getbbox("H"); d.text((p + w / 2 - ft.getlength(b) / 2, p + 32 + lh * i + lh / 2 - (t + bb) / 2), b, font=ft, fill=(28, 26, 22, 255))
        im = im.resize((im.width // 2, im.height // 2), Image.LANCZOS); q = Image.new("RGBA", im.size); sh = Image.new("RGBA", im.size); sh.putalpha(im.getchannel("A").point(lambda v: v * .45)); q.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)), (0, 7)); q.alpha_composite(im); return pra(q)
    return simpan(("bl", txt, sz, ekor), f)
def g_ledak(txt, warna, sz):
    """stiker ledakan komik."""
    def f():
        ft = font(F_TEBAL, sz * 2); B = txt.split("|"); w = max(ft.getlength(b) for b in B); lh = sz * 2.2; rx, ry = w / 2 + sz * 1.5, lh * len(B) / 2 + sz * 1.5; W2, H2 = int(rx * 2.7), int(ry * 2.7); im = Image.new("RGBA", (W2, H2)); d = ImageDraw.Draw(im); R = np.random.default_rng(len(txt)); n = 17
        for g, c in ((1.13, (28, 26, 22, 255)), (1.06, (255, 255, 255, 255)), (.95, warna + (255,))):
            R = np.random.default_rng(len(txt)); d.polygon([(W2 / 2 + math.cos(k * math.pi / n) * rx * g * (1.18 + R.uniform(-.06, .10) if k % 2 == 0 else .88), H2 / 2 + math.sin(k * math.pi / n) * ry * g * (1.18 + R.uniform(-.06, .10) if k % 2 == 0 else .88)) for k in range(2 * n)], fill=c)
        for i, b in enumerate(B): l, t, r, bb = ft.getbbox("H"); d.text((W2 / 2 - ft.getlength(b) / 2, H2 / 2 - lh * len(B) / 2 + lh * i + lh / 2 - (t + bb) / 2), b, font=ft, fill=(255, 255, 255, 255), stroke_width=8, stroke_fill=(28, 26, 22, 255))
        return pra(im.resize((W2 // 2, H2 // 2), Image.LANCZOS))
    return simpan(("ld", txt, warna, sz), f)
def g_teriak(txt, sz, warna):
    """kata raksasa bertepi hitam dan putih."""
    def f():
        ft = font(SB.get("huruf", {}).get("teriak", "ArchivoBlack-Regular.ttf"), sz); B = txt.split("|"); w = max(ft.getlength(b) for b in B); k = min(1, 960 / w); ft = font(SB.get("huruf", {}).get("teriak", "ArchivoBlack-Regular.ttf"), int(sz * k)); lh = sz * k * 1.02; w = max(ft.getlength(b) for b in B)
        im = Image.new("RGBA", (int(w + 150), int(lh * len(B) + 150))); d = ImageDraw.Draw(im)
        for tb, c in ((int(sz * k * .15) + 8, (20, 14, 8, 255)), (int(sz * k * .07) + 4, (255, 255, 255, 255)), (int(sz * k * .035) + 1, (20, 14, 8, 255)), (0, rgb(KUNING if warna == "kuning" else PUTIH if warna == "putih" else TERANG.get(warna, warna)) + (255,))):
            for i, b in enumerate(B): d.text((im.width / 2, 75 + lh * (i + .5)), b, font=ft, anchor="mm", fill=c, stroke_width=tb, stroke_fill=c)
        return pra(im)
    return simpan(("tk", txt, sz, warna), f)
def g_kejut():
    """garis kejut komik."""
    def f():
        im = Image.new("RGBA", (1500, 1500)); d = ImageDraw.Draw(im); R = np.random.default_rng(4)
        for k in range(46):
            a = k * math.tau / 46 + R.uniform(-.03, .03); r0, l = R.uniform(330, 430), R.uniform(.012, .034); d.polygon([(750 + r0 * math.cos(a), 750 + r0 * math.sin(a))] + [(750 + 745 * math.cos(a + e), 750 + 745 * math.sin(a + e)) for e in (-l, l)], fill=(255, 255, 255, 215))
        return pra(im)
    return simpan("kejut", f)
def buka_mulut(s, t):
    """0..1: keras suara saat ini, dibaca 15 kali per detik supaya mulut tidak berkedip."""
    def f():
        a = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", s["wav"], "-f", "f32le", "-ac", "1", "-ar", "16000", "-"]), np.float32); n = 16000 // 30; e = np.sqrt(np.convolve(a ** 2, np.ones(n * 2) / (n * 2), "same")[::n]); return np.clip(e / max(1e-6, np.percentile(e, 88)), 0, 1.2)
    e = simpan(("mulut", s["i"]), f); u = math.floor((t - s["t0"] - s["geser"]) * 15) / 15; k = int(u * 30); return float(e[k]) if 0 <= k < len(e) else 0.0
def g_bintang():
    def f(): im = Image.new("RGBA", (120, 120)); d = ImageDraw.Draw(im); d.polygon([(60 + math.cos(k * math.pi / 4 - math.pi / 2) * (56 if k % 2 == 0 else 13), 60 + math.sin(k * math.pi / 4 - math.pi / 2) * (56 if k % 2 == 0 else 13)) for k in range(8)], fill=(255, 250, 215, 255)); q = im.filter(ImageFilter.GaussianBlur(6)); q.alpha_composite(im); return pra(q)
    return simpan("bintang", f)
def g_tanda(j, uk):
    def f():
        u = uk * 2; im = Image.new("RGBA", (u + 40, u + 40)); d = ImageDraw.Draw(im); c = (214, 40, 40) if j == "silang" else (43, 160, 70); d.ellipse([20, 20, 20 + u, 20 + u], fill=(255, 255, 255, 255)); d.ellipse([20 + u * .06, 20 + u * .06, 20 + u * .94, 20 + u * .94], fill=c + (255,)); g = int(u * .13); q = lambda x, y: (20 + u * x, 20 + u * y)
        for L in ([[q(.32, .32), q(.68, .68)], [q(.68, .32), q(.32, .68)]] if j == "silang" else [[q(.28, .52), q(.44, .68), q(.73, .36)]]):
            d.line(L, fill=(255, 255, 255, 255), width=g, joint="curve"); [d.ellipse([x - g / 2, y - g / 2, x + g / 2, y + g / 2], fill=(255, 255, 255, 255)) for x, y in L]
        return pra(im.resize((im.width // 2, im.height // 2), Image.LANCZOS))
    return simpan(("td", j, uk), f)

# ------------------------------------------------------------------ susun adegan jadi unsur berwaktu
def siapkan():
    S = susun(); muat_peta(); susun_kamera(S)
    for s in S:
        s["wil"] = [dict(w, t=detik(s, w.get("pemicu"), .0)) for w in s.get("wilayah", [])]
        J = s.get("judul"); J = J if isinstance(J, list) else [J] if J else []; s["jds"] = [dict(j, t=detik(s, j.get("pemicu"), .35)) for j in J]; s["jd"] = s["jds"][0] if J else None      # judul boleh daftar: berganti di tengah adegan
        s["tk"] = detik(s, s["kilat"]) if isinstance(s.get("kilat"), str) else s["t0"] if s.get("kilat") else None                       # kilat: true = awal adegan, "kata" = saat kata itu
        s["pl"] = [dict(p, t=detik(s, p.get("pemicu"), .7 + .5 * i), y=p.get("y", (456 if J else 340) + 104 * i), t2=detik(s, p["sampai"]) if "sampai" in p else 1e9) for i, p in enumerate(s.get("pil", []))]
        s["bd"] = [dict(b, t=detik(s, b.get("pemicu"), .8), uk=b.get("ukuran", 300), z_akhir=s["kam"][1][2]) for b in s.get("benda", [])]
        for b in s["bd"]:
            if "sampai" in b: b["t2"] = detik(s, b["sampai"])
            if "sorot" in b: b["ts"] = detik(s, b["sorot"])
            if "mulut_saat" in b: b["ms"] = [(detik(s, p), detik(s, q)) for p, q in b["mulut_saat"]]      # dialog: tokoh ini hanya bicara di rentang ini
            b["g1"], b["g2"] = detik(s, b.get("gerak_dari"), b["t"] - s["t0"]), detik(s, b["gerak_sampai"]) if "gerak_sampai" in b else 1e9
            if "jalan" in b: b["jalan"] = dict(b["jalan"], t=detik(s, b["jalan"].get("mulai"), b["t"] - s["t0"]))
        s["cp"] = [dict(c, t=detik(s, c.get("pemicu")), t2=detik(s, c["sampai"]) if "sampai" in c else 1e9) for c in s.get("cap", [])]
        s["sb"] = [dict(c, t=detik(s, c.get("pemicu"))) for c in s.get("sebar", [])]
        s["zm"] = [dict(z, t=detik(s, z.get("pemicu")), t2=detik(s, z["sampai"]) if "sampai" in z else detik(s, z.get("pemicu")) + z.get("lama", .9)) for z in s.get("zoom", [])]
        s["hk"] = [detik(s, x) for x in s.get("hentak", [])]; s["kb"] = [(detik(s, a), detik(s, b)) for a, b in s.get("kelabu", [])]; s["bn"] = [dict(b, t=detik(s, b.get("pemicu"))) for b in s.get("bunyi", [])]
        s["kl"] = [dict(c, t=detik(s, c.get("pemicu"))) for c in s.get("kilau", [])]; s["kf"] = [detik(s, x) for x in s.get("konfeti", [])]
        s["lb"] = [dict(l, t=detik(s, l.get("pemicu"), .2), t2=detik(s, l["sampai"]) if "sampai" in l else 1e9) for l in s.get("label", [])]
        s["pn"] = [dict(p, t=detik(s, p.get("pemicu"), .1)) for p in s.get("panah", [])]
        T = [dict(x, t=detik(s, x.get("pemicu"), .25 if s["i"] else 0)) for x in s.get("teks_bawah", [])]; s["tb"] = T
        for a, b in zip(T, T[1:]): a["t1"] = b["t"]
        if T: T[-1]["t1"] = s["t1"] + 1
        A = s.get("ajakan"); s["aj"] = dict(A, t=detik(s, A.get("pemicu"), 1.5)) if A else None
    return S
def tempat(c, kam): return tuple(c["layar"]) if "layar" in c else layar(titik(c["di"]), kam)        # "layar": [x, y] = tetap di layar, "di" = ikut peta
def letak_benda(b, kam, t=None):
    """titik alas benda di layar. ikut_zoom: jarak dx, dy ikut skala peta. jalan: benda bergerak di peta dari tempat lain ke `di`."""
    r = max(.3, 2 ** (kam[2] - b["z_akhir"])) if b.get("ikut_zoom") else 1; x, y = b["layar"] if "layar" in b else layar(titik(b["di"]), kam); x += b.get("dx", 0) * r; y += b.get("dy", 0) * r; j = b.get("jalan")
    if j and t is not None:
        e = halus((t - j["t"]) / j.get("lama", 1.6)); d = j["dari"]
        if isinstance(d, list) and max(map(abs, d)) > 180: x0, y0 = x + d[0], y + d[1]        # [dx, dy] piksel
        else: x0, y0 = layar(titik(d), kam); x0 += b.get("dx", 0) * r; y0 += b.get("dy", 0) * r
        L = math.hypot(x - x0, y - y0); nx, ny = -(y - y0) / max(1, L), (x - x0) / max(1, L); q = 4 * e * (1 - e) * L * j.get("lengkung", .15) ; x, y = x0 + (x - x0) * e + nx * q, y0 + (y - y0) * e + ny * q
        if 0 < e < 1: y -= abs(math.sin((t - j["t"]) * math.pi * j.get("langkah", 3))) * j.get("goyang", 9)
    return x, y
def letak_label(l, s, kam):
    """label tidak pernah menutupi benda: 'atas'/'bawah' dihitung dari tinggi benda di tempat yang sama."""
    x, y = layar(titik(l["di"]), kam); lw = g_label(l["teks"], l.get("warna", "emas"))[1] * l.get("skala", 1); B = next((b for b in s["bd"] if b.get("di") == l["di"]), None); pos = l.get("posisi", "bawah")
    if B:
        bx, by = letak_benda(B, kam, B["t"] + 99); _, bw, bh, _ = g_benda(B["gambar"], B["uk"]); y = by + B["uk"] * .20 + 36 if pos == "bawah" else by + B["uk"] * .10 - bh - 44 if pos == "atas" else by - bh * .35; x = bx + (0 if pos in ("bawah", "atas") else (bw / 2 + lw / 2 + 16) * (1 if pos == "kanan" else -1))
    else: j = l.get("jarak", 46); x += (0 if pos in ("bawah", "atas") else (lw / 2 + 24) * (1 if pos == "kanan" else -1)); y += j if pos == "bawah" else -j if pos == "atas" else 0
    x += l.get("dx", 0); y = min(y + l.get("dy", 0), SB.get("teks_y", 1500) - 78)      # tidak pernah turun ke teks bawah
    return (clamp(x, lw / 2 + 24, W - lw / 2 - 24), y, lw) if l.get("tahan", True) and -200 < x < W + 200 else (x, y, lw)

_ov = np.zeros((H, W, 4), np.uint8); _sf = cairo.ImageSurface.create_for_data(_ov, cairo.FORMAT_ARGB32, W, H)
def jalur(c, R, kam):
    pw = 2 ** kam[2] * 256
    for r in R:
        q = (r - kam[:2]) * pw + (W / 2, FY)
        if q[:, 0].max() < -80 or q[:, 0].min() > W + 80 or q[:, 1].max() < -80 or q[:, 1].min() > H + 80: continue
        k = np.concatenate([[True], np.abs(np.diff(q, axis=0)).sum(1) > .6]); q = q[k]; c.move_to(*q[0]); [c.line_to(x, y) for x, y in q[1:]]; c.close_path()
def lapisan_peta(img, s, S, t, kam, hil):
    _ov[:] = 0; c = cairo.Context(_sf); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND); lalu = {w["nama"]: w for w in S[s["i"] - 1]["wil"]} if s["i"] else {}
    ut = lambda ws: next((w for w in ws if w.get("redup_luar", 0)), None); baru, lama = ut(s["wil"]), ut(lalu.values()); e = halus((t - (baru["t"] if baru else s["t0"])) / .4)      # luar wilayah diredupkan; berpindah halus antaradegan
    for w, a in (((baru, (lama["redup_luar"] if lama else 0) * (1 - e) + baru["redup_luar"] * e),) if baru and (not lama or lama["nama"] == baru["nama"]) else ((lama, lama["redup_luar"] * (1 - e) if lama else 0), (baru, baru["redup_luar"] * e if baru else 0))):
        if w and a > .003: c.new_path(); c.rectangle(0, 0, W, H); jalur(c, WIL[w["nama"]]["cincin"], kam); c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.set_source_rgba(.01, .03, .03, a); c.fill(); c.set_fill_rule(cairo.FILL_RULE_WINDING)
    for w in s["wil"]:
        W0 = lalu.get(w["nama"]); e = keluar3((t - w["t"]) / .28); col = np.array(terang(w.get("warna", WIL[w["nama"]].get("warna", "emas")))) / 255; isi, garis = w.get("isi", .28), w.get("garis", 1.0)
        if W0: c0 = np.array(terang(W0.get("warna", WIL[w["nama"]].get("warna", "emas")))) / 255; col = c0 + (col - c0) * e; isi = W0.get("isi", .28) + (isi - W0.get("isi", .28)) * e; garis = W0.get("garis", 1.0) + (garis - W0.get("garis", 1.0)) * e; al = 1.0       # wilayah yang berlanjut hanya berganti warna
        else: al = e
        if al <= 0: continue
        den = 1 + .10 * math.sin(t * 2.2); c.new_path(); jalur(c, WIL[w["nama"]]["cincin"], kam); c.set_source_rgba(*col, isi * al); c.fill_preserve()
        for lw, a in ((30, .05), (21, .08), (13, .15)): c.set_source_rgba(1, 1, .94, a * al * garis * den); c.set_line_width(lw); c.stroke_preserve()
        c.set_source_rgba(1, .985, .95, .97 * al * garis); c.set_line_width(4.6 * w.get("tebal", 1)); c.stroke()
    for p in s["pn"]:
        e = keluar3((t - p["t"]) / .55)
        if e <= 0: continue
        a, b = np.array(layar(titik(p["dari"]), kam)), np.array(layar(titik(p["ke"]), kam)); d = b - a; L = np.hypot(*d); n = np.array([-d[1], d[0]]) / max(1, L); m = (a + b) / 2 + n * L * p.get("lengkung", .18); pot = p.get("potong", 40) / max(80, L); u1 = pot + (1 - 2 * pot) * e; U = np.linspace(pot, u1, 40)[:, None]
        q = (1 - U) ** 2 * a + 2 * U * (1 - U) * m + U ** 2 * b; ar = q[-1] - q[-3]; ar = ar / max(1e-6, np.hypot(*ar)); nn = np.array([-ar[1], ar[0]])
        for warna, lw, kp in (((0, 0, 0, .45), 13, 21), ((.984, .82, .26, 1), 7, 17)):
            c.set_source_rgba(*warna[:3], warna[3] * hil); c.set_line_width(lw); c.move_to(*q[0]); [c.line_to(*v) for v in q[1:]]; c.stroke(); u = q[-1] + ar * kp * 1.2; c.move_to(*u); c.line_to(*(q[-1] - ar * kp * .5 + nn * kp)); c.line_to(*(q[-1] - ar * kp * .5 - nn * kp)); c.close_path(); c.fill()
    for b in s["bd"]:
        j = b.get("jalan")
        if not j or not j.get("jejak", True) or t <= j["t"]: continue
        al = hil * (1 - halus((t - j["t"] - j.get("lama", 1.6) - .5) / .5)); g = b.get("goyang", 0); q = []
        if al <= 0: continue
        for k in range(31):
            u = j["t"] + (min(t, j["t"] + j.get("lama", 1.6)) - j["t"]) * k / 30; x, y = letak_benda(dict(b, jalan=dict(j, goyang=0)), kam, u); q.append((x, y))
        c.new_path(); c.move_to(*q[0]); [c.line_to(*v) for v in q[1:]]; c.set_dash([22, 16]); c.set_source_rgba(0, 0, 0, .4 * al); c.set_line_width(12); c.stroke_preserve(); c.set_source_rgba(1, 1, 1, .95 * al); c.set_line_width(7); c.stroke(); c.set_dash([])
    for l in s["lb"]:
        if l.get("titik") and t > l["t"]:
            x, y = layar(titik(l["di"]), kam); e = max(0, pantul((t - l["t"]) / POP)) * hil; r, g, b = [v / 255 for v in terang(l.get("warna", "emas"))]
            c.arc(x, y, 15 * e, 0, 7); c.set_source_rgba(0, 0, 0, .35); c.fill(); c.arc(x, y, 12 * e, 0, 7); c.set_source_rgb(1, 1, 1); c.fill(); c.arc(x, y, 7.5 * e, 0, 7); c.set_source_rgb(r, g, b); c.fill()
    _sf.flush()
    def topeng():
        y = np.arange(H, dtype=np.float32); a = 1 - .80 * np.clip((640 - y) / 270, 0, 1) if s["jd"] or s["pl"] else np.ones(H); a = a * (1 - .60 * np.clip(1 - np.abs(y - SB.get("teks_y", 1500)) / 75, 0, 1) ** .5); return np.dstack([(np.repeat(a[:, None], W, 1) * 255).astype(np.uint8)] * 4)
    ov = cv2.multiply(_ov, simpan(("tp", bool(s["jd"] or s["pl"])), topeng), scale=1 / 255); ia = 255 - ov[..., 3]; o = cv2.multiply(img, cv2.merge([ia, ia, ia]), scale=1 / 255); return cv2.add(o, cv2.cvtColor(ov[..., :3], cv2.COLOR_BGR2RGB))

def vinyet():
    def f():
        y = np.linspace(-1, 1, H)[:, None]; x = np.linspace(-1, 1, W)[None, :]; v = 1 - .24 * np.clip((x ** 2 * .55 + y ** 2 * .75), 0, 1) ** 1.5; v *= 1 - .16 * np.clip((-.42 - y) / .58, 0, 1); v *= 1 - .16 * np.clip((y - .46) / .54, 0, 1); return cv2.merge([(v * 255).astype(np.uint8)] * 3)
    return simpan("vin", f)

def isi_hitung(J, t):
    """"hitung": [awal, akhir, lama] mengganti {n} di "teks"; sesudah selesai memakai "teks_akhir" bila ada."""
    if not J.get("hitung"): return J["teks"]
    a, b, l = J["hitung"]; u = clamp((t - J["t"]) / l)
    if u >= 1 and J.get("teks_akhir"): return J["teks_akhir"]
    return J["teks"].replace("{n}", f"{int(round(a + (b - a) * (1 - (1 - u) ** 2.2))):,}".replace(",", "."))
def bingkai(S, t):
    s = next((x for x in S if t < x["t1"]), S[-1]); kam = kamera(s, min(t, s["t1"])); akhir = s is S[-1]; hil = 1.0 if akhir else clamp((s["t1"] - t) / HILANG); sk0 = .86 + .14 * hil
    hentak = [c["t"] + .13 for c in s["cp"] if "teks" in c and "gaya" not in c] + [b["t"] + .42 for b in s["bd"] if b.get("masuk") == "jatuh" and b["uk"] >= 200]; g = sum(math.exp(-(t - h) * 13) * math.sin((t - h) * 62) for h in hentak if 0 < t - h < .5); kam = (kam[0], kam[1] + g * 9 / (2 ** kam[2] * 256), kam[2])
    img = cv2.multiply(latar(kam), vinyet(), scale=1 / 255); img = lapisan_peta(img, s, S, t, kam, hil)
    for c in s["cp"]:                                                    # garis kejut di belakang benda, di atas peta
        u = t - c["t"]
        if c.get("gaya") == "teriak" and c.get("garis", True) and 0 < u and t < c["t2"] + .15: x, y = tempat(c, kam); tempel(img, g_kejut(), x + c.get("dx", 0), y + c.get("dy", 0), .75 + .25 * keluar3(u / .2), hil * clamp(1 - (t - c["t2"]) / .15) * .55 * clamp(u / .08), 14 * u)
    for b in s["bd"]:                                                    # benda miniatur
        if t <= b["t"] or t > b.get("t2", 1e9) + .45: continue
        lt = t - b["t"]; e = pantul(lt / POP); a, bw, bh, asli = g_benda(b["gambar"], b["uk"]); x, y = letak_benda(b, kam, t); uk = b["uk"]; ap = b.get("apung", 6) * math.sin(lt * math.tau / 3.7 + b.get("fase", 0)); al = halus(lt / .25) * hil; rot = 0; angkat = 0; sk = 1.0; ab = hil
        if b.get("masuk") == "jatuh":                                    # jatuh dari atas, memantul dua kali
            g = lt / .42; e = 1; angkat = 0 if g >= 2.1 else (1 - min(1, g) ** 2) * b.get("tinggi", 900) if g < 1 else 95 * (1 - ((g - 1.35) / .35) ** 2) if g < 1.7 else 28 * (1 - ((g - 1.9) / .2) ** 2); al = clamp(g) * hil; rot = b.get("putar", 14) * (1 - min(1, g / 2.1)) * (1 if b.get("fase", 0) < 2 else -1); ap *= clamp((g - 2.1) / 1.5)
            if 1 <= g < 1.18: sk = 1 + .10 * math.sin((g - 1) / .18 * math.pi)
        if "ts" in b: u = t - b["ts"]; sk *= 1 + (.26 * pantul(u / .35) * (1 - .55 * halus((u - .9) / .5)) if u > 0 else 0)          # namanya disebut: membesar
        if t > b.get("t2", 1e9):                                         # keluar sebelum adegan habis
            u = clamp((t - b["t2"]) / .42); k = b.get("keluar", "pop")
            if k == "pop": e *= 1 - keluar3(u); al *= 1 - u
            else: s_ = -1 if k.endswith("kiri") else 1; x += s_ * u ** 1.6 * 900; angkat += 260 * math.sin(math.pi * min(1, u * .9)); rot = s_ * 70 * u; al *= 1 - u; ab *= 1 - max(0, u - .6) / .4
        if b.get("mulut"):                                               # tokoh bicara: gambar mulut terbuka mengikuti kerasnya suara
            v = buka_mulut(s, t) if "ms" not in b or any(p <= t < q for p, q in b["ms"]) else 0.0; sk *= 1 + .022 * v
            if v > .42: a = g_benda(b["mulut"], b["uk"])[0]
        if b.get("gerak") and b["g1"] < t < b["g2"]:
            u = t - b["g1"]; k = b["gerak"]; m = halus(u / .2) * halus((b["g2"] - t) / .2)
            if k == "joget": rot += 7 * math.sin(u * 13.5) * m; angkat += 17 * abs(math.sin(u * 13.5)) * m; x += 12 * math.sin(u * 6.75) * m
            elif k == "lompat": q = abs(math.sin(u * 7.2)); angkat += 46 * q * m; sk *= 1 - .05 * (1 - q) * m
            elif k == "getar": x += 6 * math.sin(u * 95) * m; rot += 1.6 * math.sin(u * 80) * m
            elif k == "ngakak": angkat += 11 * abs(math.sin(u * 19)) * m; rot += 3.4 * math.sin(u * 9.5) * m
        if b.get("cermin"): a0 = a; a = simpan(("cm", b["gambar"], b["uk"], a is not g_benda(b["gambar"], b["uk"])[0]), lambda: a0[:, ::-1].copy())
        if b.get("alas", "emas"): tempel(img, g_alas(uk, terang(b.get("alas", "emas"))), x, y + uk * .06, .7 + .3 * keluar3(lt / .5), al)
        tempel(img, g_bayang(uk), x, y + uk * .07, e * (1 - ap * .012) * (1 - min(.5, angkat / 1200)), al * .9 * (1 - min(.6, angkat / 900)))
        tempel(img, a, x, y + uk * .10 - bh * e * sk * sk0 / 2 + (8 - ap) * -1 * min(1, e) - angkat, e * sk * sk0 * bw / asli[0], ab if e > 0 else 0, rot)
    for c in s["sb"]:                                                    # benda kecil berhamburan
        u = t - c["t"]
        if not 0 < u < c.get("lama", 1.9): continue
        R = np.random.default_rng(c.get("bibit", 5)); a, bw, bh, asli = g_benda(c["gambar"], c.get("ukuran", 90)); x, y = tempat(c, kam); y += c.get("dy", -200); x += c.get("dx", 0)
        for k in range(c.get("n", 14)):
            m = k * c.get("jeda", .035); v = u - m; ang = R.uniform(-2.75, -.4); kc = R.uniform(520, 980); pt = R.uniform(-260, 260); uks = R.uniform(.75, 1.15)
            if v > 0: tempel(img, a, x + math.cos(ang) * kc * v, y + math.sin(ang) * kc * v + 1150 * v * v, uks * min(1, v / .1) * bw / asli[0], clamp((c.get("lama", 1.9) - u) / .3) * hil, pt * v)
    for l in s["lb"]:
        if t <= l["t"] or t > l["t2"] + .15: continue
        x, y, _ = letak_label(l, s, kam); tempel(img, simpan(("lp", l["teks"], l.get("warna", "emas")), lambda: pra(g_label(l["teks"], l.get("warna", "emas"))[0])), x, y + 6, pantul((t - l["t"]) / POP) * sk0 * l.get("skala", 1), hil * clamp(1 - (t - l["t2"]) / .15))
    if s.get("efek") == "abu":                                           # abu berjatuhan di sekitar gunung (penanda "abu_di")
        R = np.random.default_rng(3); d = simpan("abu", lambda: pra((lambda q: (ImageDraw.Draw(q).ellipse([8, 8, 24, 24], fill=(196, 190, 182, 235)), q.filter(ImageFilter.GaussianBlur(2.2)))[1])(Image.new("RGBA", (32, 32))))); ax, ay = layar(titik(s.get("abu_di", s["bd"][0]["di"])), kam); m = detik(s, s.get("abu_pemicu"), 0); kt = halus((t - m) / .5)
        for k in range(110): dx, u0, v, f, u_ = R.normal(0, 210), R.uniform(0, 1), R.uniform(.28, .5), R.uniform(0, 6.3), R.uniform(.5, 1.5); p = (u0 + v * t) % 1; tempel(img, d, ax + 30 + dx * (.35 + .65 * p) + 22 * math.sin(t * 1.6 + f), ay - 470 + 640 * p, u_, .85 * hil * kt * min(1, p / .12) * min(1, (1 - p) / .22))
    for c in s["kl"]:                                                    # bintang berkilau di sekitar benda
        u = t - c["t"]; R = np.random.default_rng(c.get("bibit", 2)); x, y = tempat(c, kam); x += c.get("dx", 0); y += c.get("dy", -120); r = c.get("jari", 190)
        for k in range(c.get("n", 9)):
            m = R.uniform(0, 1.5); p = (u - m) / R.uniform(.5, .9); a, q = R.uniform(0, 6.28), R.uniform(.45, 1)
            if 0 < p < 1 and u < c.get("lama", 2.4): tempel(img, g_bintang(), x + math.cos(a) * r * q, y + math.sin(a) * r * q * .8, math.sin(p * math.pi) * R.uniform(.35, .8), hil, 40 * p)
            else: R.uniform(.35, .8)
    for c in s["cp"]:                                                    # cap menghantam / tanda silang & centang
        u = t - c["t"]
        if u <= 0 or t > c["t2"] + .15: continue
        x, y = tempat(c, kam); x += c.get("dx", 0); y += c.get("dy", 0); al = hil * clamp(1 - (t - c["t2"]) / .15)      # "layar": [x, y] = tetap di layar
        if c.get("gaya") in ("balon", "ledak"):                          # popup ucapan / stiker komik: memantul, sedikit bergoyang
            g = g_balon(c["teks"], c.get("ukuran", 40), c.get("ekor", -1)) if c["gaya"] == "balon" else g_ledak(c["teks"], pil_warna(c.get("warna", "oranye")), c.get("ukuran", 56)); tempel(img, g, x, y + 4 * math.sin(u * 2.6), pantul(u / .38) * (1 + (.03 * math.sin(u * 9) if c["gaya"] == "ledak" else 0)), al, c.get("rot", 0 if c["gaya"] == "balon" else -7) + 1.6 * math.sin(u * 3.1))
        elif c.get("gaya") == "teriak":                                  # kata raksasa menghantam, garis kejut berputar di belakangnya
            q = clamp(u / .13); g = 6 * math.exp(-u * 7) * math.sin(u * 70)
            tempel(img, g_teriak(c["teks"], c.get("ukuran", 190), c.get("warna", "kuning")), x + g, y, 2.3 - 1.3 * keluar3(q) + .035 * math.sin(u * 8), al * clamp(u / .05), c.get("rot", -5))
        elif "tanda" in c: tempel(img, g_tanda(c["tanda"], c.get("ukuran", 130)), x, y, pantul(u / .35), al)
        else: q = clamp(u / .15); tempel(img, g_cap(c["teks"], pil_warna(c.get("warna", "merah")), c.get("ukuran", 74)), x, y, 2.5 - 1.5 * keluar3(q) + .05 * math.sin(min(1, u / .3) * math.pi), al * clamp(u / .06), c.get("rot", -9))
    for t0 in s["kf"]:                                                   # konfeti
        u = t - t0
        if 0 < u < 3:
            R = np.random.default_rng(8)
            for k in range(70):
                w = ("#ffd23f", "#ef4444", "#22c55e", "#3b82f6", "#ec4899", "#ffffff")[k % 6]; g = simpan(("kf", w), lambda: pra(Image.new("RGBA", (26, 14), rgb(w) + (255,)))); x0, y0, v, f = R.uniform(0, W), R.uniform(-900, -40), R.uniform(520, 900), R.uniform(0, 6.3); tempel(img, g, x0 + 50 * math.sin(u * 3 + f), y0 + v * u, abs(math.cos(u * 6 + f)) * .7 + .35, clamp((3 - u) / .6) * hil, u * 260 + f * 57)
    for a, b in s["kb"]:                                                 # peta jadi kelabu sesaat (hening lucu)
        k = .92 * halus((t - a) / .15) * halus((b - t) / .15)
        if k > .01: y_ = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY); img = cv2.addWeighted(img, 1 - k, cv2.cvtColor((y_ * .82).astype(np.uint8), cv2.COLOR_GRAY2RGB), k, 0)
    z = 1.0; cx, cy = W / 2, FY
    for h in s["hk"]:
        if 0 < t - h < .7: z *= 1 + .11 * math.exp(-(t - h) * 7)         # hentakan
    for q in s["zm"]:                                                    # zoom mendadak ke muka
        e = keluar3((t - q["t"]) / q.get("cepat", .16)) * (1 - keluar3((t - q["t2"]) / .2))
        if e > 0: cx, cy = (layar(titik(q["di"]), kam) if "di" in q else (W / 2, FY)); cx += q.get("dx", 0); cy += q.get("dy", 0); z *= 1 + (q.get("skala", 1.5) - 1) * e
    if z > 1.001: img = cv2.warpAffine(img, np.float32([[z, 0, cx - z * cx], [0, z, cy - z * cy]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if s["jd"] and t > s["jd"]["t"]:                                     # judul diketik
        J = [j for j in s["jds"] if j["t"] < t][-1]; txt = isi_hitung(J, t); n = len(txt) if J.get("hitung") or J.get("sekaligus") else min(len(txt), int((t - J["t"]) * SB.get("ketik_per_detik", 24)) + 1); w = rgb(KUNING if J.get("warna", "kuning") == "kuning" else PUTIH); im, sz, ox, oy = g_teks(txt, F_JUDUL, J.get("ukuran", 92), w, 3, maks=940)
        def ketik():
            if n >= len(txt): return pra(im)
            q = im.copy(); x = int(ox + font(F_JUDUL, sz).getlength(txt[:n]) + 1); d = np.asarray(q).copy(); d[:, x:] = 0; return pra(Image.fromarray(d))
        tempel(img, simpan(("jk", txt, n, w), ketik), W / 2, J.get("y", 340), 1, hil)
    for p in s["pl"]:
        if p["t"] < t < p["t2"]: q = isi_hitung(p, t); tempel(img, simpan(("pp", q, p.get("warna", "biru")), lambda: pra(g_pil(q, pil_warna(p.get("warna", "biru")))[0])), W / 2, p["y"] + 6, pantul((t - p["t"]) / POP) * sk0, hil)
    for x in s["tb"]:
        a = min(keluar3((t - x["t"]) / .38), clamp((x["t1"] - t) / .13)) * hil
        if a > 0: tempel(img, g_sub(x["teks"])[0], W / 2, SB.get("teks_y", 1500), 1, a)
    if s["aj"] and t > s["aj"]["t"]:
        q = s["aj"]["teks"]; n = min(len(q), int((t - s["aj"]["t"]) * 24) + 1); im, sz, ox, oy = g_teks(q, F_SUB, 44, rgb(KUNING), 2, maks=900); d = np.asarray(im).copy(); d[:, int(ox + font(F_SUB, sz).getlength(q[:n]) + 1):] = 0 if n < len(q) else d[:, int(ox + font(F_SUB, sz).getlength(q[:n]) + 1):]; tempel(img, pra(Image.fromarray(d)), W / 2, s["aj"].get("y", 1280))
    tempel(img, simpan("merek", lambda: pra(g_teks(SB.get("merek", ""), F_SEMI, 27, (235, 235, 228), 0, (0, 2, 4, .6))[0])), SB.get("merek_x", 210), SB.get("merek_y", 186), 1, .78)
    tempel(img, simpan("kredit", lambda: pra(g_teks(SB.get("kredit", ""), F_SEMI, 19, (225, 228, 222), 0, (0, 1, 3, .7), maks=1010)[0])), W / 2, 1880, 1, .62)
    if s["tk"] is not None and 0 <= t - s["tk"] < .27: k = .92 * (1 - (t - s["tk"]) / .27); img = cv2.addWeighted(img, 1 - k, np.full_like(img, 255), k, 0)
    f = clamp((S[-1]["t1"] - t) / .40); return img if f >= 1 else (img * f).astype(np.uint8)

# ------------------------------------------------------------------ suara: pop di unsur, desir di gerak besar
def bunyi(S):
    E = []
    for s in S:
        d = abs(s["kam"][1][2] - s["kam"][0][2])
        if s["i"] and (d > .8 or s.get("kilat")): E.append((s["t0"] + s["kam"][2] + .05, "desir", .9))
        for k, v in (("pl", 1.0), ("lb", .75), ("bd", .9)): E += [(x["t"], "pop" if k != "bd" else "jatuh", v) for x in s[k] if not x.get("senyap")]
        E = [e for e in E if not any(b.get("masuk") == "jatuh" and abs(e[0] - b["t"]) < 1e-6 for b in s["bd"])]
        for b in s["bd"]:
            if b.get("senyap"): continue
            if b.get("masuk") == "jatuh": E += [(b["t"], "sapu", .5), (b["t"] + .42, "gedebuk", min(1, b["uk"] / 300))]
            if "t2" in b: E.append((b["t2"], "sapu", .8))
            if "ts" in b: E.append((b["ts"], "pop", .9))
            if b.get("jalan", {}).get("bunyi"): E.append((b["jalan"]["t"], b["jalan"]["bunyi"], .8))
        for c in s["cp"]: E.append((c["t"] + (.12 if "teks" in c and "gaya" not in c else 0), "hantam" if "teks" in c and c.get("gaya", "teriak") == "teriak" else "pop", 1))
        for c in s["kl"]: E.append((c["t"], "kilau", 1))
        for x in s["kf"]: E += [(x, "sapu", .9), (x + .1, "kilau", .8)]
        E += [(b["t"], b["nama"], b.get("keras", 1)) for b in s["bn"]] + [(h, "hantam", .7) for h in s["hk"]] + [(z["t"], "sapu", 1) for z in s["zm"]]
        for c in s["sb"]: E += [(c["t"], "sapu", 1)] + [(c["t"] + k * .07, "pop", .45) for k in range(8)]
        E += [(J["t"] + i / 24, "tik", .5) for J in s["jds"][1:] if not J.get("hitung") for i in range(0, len(J["teks"]), 2)]
        if s["tk"] and s["tk"] > s["t0"]: E.append((s["tk"], "desir", 1))
        for J in s["jds"] + s["pl"]:
            if J and J.get("hitung"): E += [(J["t"] + J["hitung"][2] * (k / 22) ** 1.5, "tik", 1.5) for k in range(22)] + [(J["t"] + J["hitung"][2], "kilau", .8)]
        for p in s["pn"]: E.append((p["t"], "sapu", .7))
        for k, J in (("jd", s["jd"]), ("aj", s["aj"])):
            if J and not J.get("hitung"): E += [(J["t"] + i / 24, "tik", .5) for i in range(0, len(J["teks"]), 2)]
    E.sort(); out = []
    for e in E:
        if not any(o[1] == e[1] and e[0] - o[0] < .055 for o in out[-4:]): out.append(e)
    return out
def buat_audio(S, keluar):
    SR = 48000; T = S[-1]["t1"]; x = np.zeros(int(T * SR) + SR, np.float32); R = np.random.default_rng(4); w = lambda d: np.arange(int(SR * d)) / SR
    def pop(): t = w(.13); f = 1220 * 2 ** (-np.minimum(t, .06) / .06); return np.sin(math.tau * np.cumsum(f) / SR) * np.exp(-t * 34) * np.minimum(1, t / .002) * .20
    def jatuh(): t = w(.26); f = 150 + 230 * np.exp(-t * 34); return np.sin(math.tau * np.cumsum(f) / SR) * np.exp(-t * 15) * np.minimum(1, t / .003) * .34 + np.pad(pop() * .5, (0, len(t) - len(w(.13))))
    def desir(d=.55, k=.11):
        t = w(d); n = R.standard_normal(len(t)); o = np.zeros_like(t); lp = 0.0; bp = 0.0
        g = 2 * np.sin(math.pi * np.minimum(.24, (700 + 4200 * np.sin(math.pi * t / d) ** 2) / SR))
        for i in range(len(t)): hp = n[i] - lp - .9 * bp; bp += g[i] * hp; lp += g[i] * bp; o[i] = bp
        return o / np.abs(o).max() * np.sin(math.pi * t / d) ** 1.6 * k
    def tik(): t = w(.028); return R.standard_normal(len(t)) * np.exp(-t * 260) * .035
    def gedebuk(): t = w(.32); f = 62 + 120 * np.exp(-t * 26); return np.sin(math.tau * np.cumsum(f) / SR) * np.exp(-t * 12) * .55 + R.standard_normal(len(t)) * np.exp(-t * 60) * .05
    def hantam(): t = w(.30); f = 95 + 260 * np.exp(-t * 40); return np.sin(math.tau * np.cumsum(f) / SR) * np.exp(-t * 14) * .50 + R.standard_normal(len(t)) * np.exp(-t * 45) * .12
    def kilau(): t = w(.7); return sum(np.where(t > d, np.sin(math.tau * f * (t - d)) * np.exp(-np.maximum(0, t - d) * 9), 0) * .05 for f, d in ((1568, 0), (1976, .06), (2349, .12), (3136, .18)))
    def motor(): t = w(1.5); f = 58 + 26 * np.sin(math.pi * t / 1.5); ph = np.cumsum(f) / SR; return (np.maximum(0, np.sin(math.tau * ph)) ** 3 - .2) * (1 + .3 * np.sin(math.tau * ph * 2)) * np.sin(math.pi * t / 1.5) ** .5 * .10
    lp = lambda n, k: np.convolve(n, np.ones(k) / k, "same")                # tapis rendah sederhana
    def boing(): t = w(.75); f = (170 + 330 * np.exp(-t * 5)) * (1 + .22 * np.exp(-t * 3.2) * np.sin(math.tau * 11 * t)); return (np.sin(math.tau * np.cumsum(f) / SR) + .3 * np.sin(math.tau * 2 * np.cumsum(f) / SR)) * np.exp(-t * 4.6) * np.minimum(1, t / .004) * .30
    def kreek():                                                                                             # piringan hitam digesek berhenti
        o = np.zeros(int(SR * .62))
        for d, l, a, b in ((0, .16, 500, 2600), (.17, .13, 2400, 700), (.31, .30, 1900, 180)): t = w(l); f = a + (b - a) * (t / l) ** .8; i = int(d * SR); q = np.sign(np.sin(math.tau * np.cumsum(f) / SR)) * .35 + R.standard_normal(len(t)) * .5; o[i:i + len(t)] += lp(q, 5) * np.sin(math.pi * np.minimum(1, t / l)) ** .6 * .20
        return o
    def badum():                                                                                             # ba-dum-tss
        o = np.zeros(int(SR * 1.25))
        for d, f0, v in ((0, 165, .5), (.15, 118, .6)): t = w(.26); i = int(d * SR); o[i:i + len(t)] += np.sin(math.tau * np.cumsum(f0 * (1 + .7 * np.exp(-t * 40))) / SR) * np.exp(-t * 15) * v + R.standard_normal(len(t)) * np.exp(-t * 90) * .10
        t = w(.85); n = R.standard_normal(len(t)); i = int(.38 * SR); o[i:i + len(t)] += (n - lp(n, 7)) * np.exp(-t * 5.2) * .15; return o
    def jangkrik():
        t = w(1.7); p = t % .62; return np.sin(math.tau * 4350 * t) * (np.sin(math.tau * 31 * p) > 0) * ((p < .30) & (t < 1.6)) * np.sin(math.pi * np.minimum(1, p / .30)) * .055
    def peluit(a, b, d): t = w(d); f = a * (b / a) ** (t / d) * (1 + .012 * np.sin(math.tau * 7 * t)); return np.sin(math.tau * np.cumsum(f) / SR) * np.sin(math.pi * np.minimum(1, t / d)) ** .35 * np.minimum(1, (d - t) / .04) * .13
    def teng(): t = w(1.1); return sum(np.sin(math.tau * f * t) * a * np.exp(-t * k) for f, a, k in ((1046, .13, 4), (2093 * 1.005, .07, 6), (3140, .04, 9))) * np.minimum(1, t / .002)
    def jeng(): t = w(.95); q = sum(((f * t) % 1 - .5) * a for f, a in ((98, .5), (98.6, .4), (147, .28), (196.5, .25), (233, .22))); return lp(q, 40) * np.exp(-t * 3.3) * np.minimum(1, t / .006) * .55 + np.pad(hantam() * .6, (0, len(t) - len(w(.30))))
    G = dict(boing=boing(), kreek=kreek(), badum=badum(), jangkrik=jangkrik(), turun=peluit(1500, 330, .62), naik=peluit(420, 1700, .48), teng=teng(), jeng=jeng(), gedebuk=gedebuk(), hantam=hantam(), kilau=kilau(), motor=motor(), pop=pop(), jatuh=jatuh(), desir=desir(), sapu=desir(.38, .07), tik=tik())
    if SB.get("suasana"):                                                  # latar kebun yang sangat pelan supaya jeda tidak terdengar putus
        n = R.standard_normal(len(x)).astype(np.float32); n = lp(n, 24) - lp(n, 400); x += n / np.sqrt((n ** 2).mean()) * .0045 * SB["suasana"]; q = 1.2
        while q < T - 1:
            for k in range(R.integers(2, 5)): t = w(.11); f = R.uniform(2300, 3300) * (1 + .22 * np.sin(math.pi * t / .11)); i = int((q + k * .16) * SR); x[i:i + len(t)] += (np.sin(math.tau * np.cumsum(f) / SR) * np.sin(math.pi * t / .11) ** 2 * .010 * SB["suasana"])[:max(0, len(x) - i)]
            q += R.uniform(2.6, 5.2)
    for t, j, v in bunyi(S): i = int(t * SR); g = G[j]; x[i:i + len(g)] += (g * v)[:max(0, len(x) - i)]
    for s in S:
        a = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", s["wav"], "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]), np.float32); i = int((s["t0"] + s["geser"]) * SR); x[i:i + len(a)] += a[:len(x) - i] * SB.get("volume_vo", 1.0)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"atrim=0:{T:.3f},loudnorm=I=-14:TP=-1.5:LRA=7", "-ar", str(SR), "-ac", "2", keluar], input=x.tobytes(), check=True)

# ------------------------------------------------------------------ pemeriksa sebelum render
def kotak_unsur(s, t, kam):
    K = []
    for b in s["bd"]:
        if b["t"] + .3 < t < b.get("t2", 1e9) and not b.get("longgar") and not ("jalan" in b and t < b["jalan"]["t"] + b["jalan"].get("lama", 1.6)): _, bw, bh, _ = g_benda(b["gambar"], b["uk"]); x, y = letak_benda(b, kam, t); y += b["uk"] * .10; K.append(("benda " + os.path.basename(b["gambar"])[:-4], x - bw * .42, y - bh * .95, x + bw * .42, y - bh * .04, "benda"))
    for l in s["lb"]:
        if l["t"] + .3 < t < l["t2"]: x, y, lw = letak_label(l, s, kam); K.append(("label " + l["teks"], x - lw / 2, y - 27, x + lw / 2, y + 27, "label"))
    if s["jd"] and t > s["jd"]["t"]: im, sz, *_ = g_teks(s["jd"]["teks"], F_JUDUL, s["jd"].get("ukuran", 92), rgb(KUNING if s["jd"].get("warna", "kuning") == "kuning" else PUTIH), 3, maks=940); w = font(F_JUDUL, sz).getlength(s["jd"]["teks"]); y = s["jd"].get("y", 340); K.append(("judul", W / 2 - w / 2, y - 40, W / 2 + w / 2, y + 40, "atas"))
    for p in s["pl"]:
        if p["t"] + .3 < t < p["t2"]: w = g_pil(p["teks"], pil_warna(p.get("warna", "biru")))[1]; K.append(("pil " + p["teks"], W / 2 - w / 2, p["y"] - 42, W / 2 + w / 2, p["y"] + 42, "atas"))
    for x in s["tb"]:
        if x["t"] < t < x["t1"]: w = g_sub(x["teks"])[1]; y = SB.get("teks_y", 1500); K.append(("teks bawah", W / 2 - w / 2, y - 30, W / 2 + w / 2, y + 30, "bawah"))
    if s["aj"] and t > s["aj"]["t"]: w = font(F_SUB, 44).getlength(s["aj"]["teks"]); y = s["aj"].get("y", 1280); K.append(("ajakan", W / 2 - w / 2, y - 28, W / 2 + w / 2, y + 28, "bawah"))
    return K
def cek(S):
    M = {}; catat = lambda k, t: M.setdefault(k, []).append(t)
    for s in S:
        t = s["t0"] + .3
        while t < s["t1"] - .15:
            kam = kamera(s, t); K = kotak_unsur(s, t, kam)
            for i, a in enumerate(K):
                if a[5] in ("label", "benda") and (a[1] < 14 or a[3] > W - 14 or a[2] < 60 or a[4] > 1850): catat(f"{a[0]} keluar layar", t)
                for b in K[i + 1:]:
                    ox, oy = min(a[3], b[3]) - max(a[1], b[1]), min(a[4], b[4]) - max(a[2], b[2])
                    if ox > 6 and oy > 6 and not (a[5] == b[5] == "benda" and a[0] == b[0]): catat(f"{a[0]} menabrak {b[0]}", t)
            t += .2
        ev = sorted([s["t0"]] + [x["t"] for k in ("pl", "bd", "lb", "pn", "tb", "wil", "cp", "sb", "kl") for x in s[k]] + [b[k] for b in s["bd"] for k in ("t2", "ts") if k in b] + [b["jalan"]["t"] + b["jalan"].get("lama", 1.6) for b in s["bd"] if "jalan" in b] + [j["t"] for j in s["jds"]] + ([s["aj"]["t"]] if s["aj"] else [])) + [s["t1"]]
        for a, b in zip(ev, ev[1:]):
            gerak = s["t0"] + s["kam"][2] + s["kam"][3]
            if b - max(a, min(b, gerak)) > 2.2 or b - a > 4.5: catat(f"adegan {s['i']}: tidak ada hal baru selama {b - a:.1f} dtk", a)
        teks = " ".join([l["teks"] for l in s["lb"]] + [p["teks"] for p in s["pl"]] + [j["teks"] for j in s["jds"]]).lower()
        for n in SB["peta"].get("wajib_ditandai", []):
            if re.search(r"\b" + re.escape(n.lower()) + r"\b", s["vo"].lower()) and n.lower() not in teks: catat(f"adegan {s['i']}: '{n}' disebut tetapi tidak ditandai", s["t0"])
    for k, v in M.items(): print(f"[cek] {v[0]:.1f}" + (f"-{v[-1]:.1f}" if len(v) > 1 else "") + f"  {k}")
    print(f"{len(S)} adegan, {S[-1]['t1']:.1f} dtk, {sum(len(s['vo'].split()) for s in S)} kata, {len(M)} temuan"); return M

# ------------------------------------------------------------------ sampul
def sampul(keluar):
    c = SB["sampul"]; muat_peta(); muat_citra(); k = c["kamera"]; p = titik(k["pusat"]); lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * p[1])))); z = zoom_km(k["lebar_km"], lat); pw = 2 ** z * 256; kam = (p[0] - k.get("dx", 0) / pw, p[1] - k.get("dy", 0) / pw, z)
    img = (latar(kam) * c.get("gelap", .66)).astype(np.uint8); y = np.linspace(0, 1, H)[:, None, None]; img = (img * (1 - .55 * np.clip((.30 - y) / .30, 0, 1) - .75 * np.clip((y - .62) / .38, 0, 1))).astype(np.uint8)
    _ov[:] = 0; q = cairo.Context(_sf); q.set_line_join(cairo.LINE_JOIN_ROUND); R = WIL[c["wilayah"]]["cincin"]; r, g, b = [v / 255 for v in rgb(c.get("warna_garis", "#ffc21a"))]; jalur(q, R, kam); q.set_source_rgba(r, g * .8, b * .3, c.get("isi", .30)); q.fill_preserve()
    for lw, a in ((64, .05), (46, .07), (30, .12), (18, .22)): q.set_source_rgba(r, g, b, a); q.set_line_width(lw); q.stroke_preserve()
    q.set_source_rgba(1, .9, .45, 1); q.set_line_width(7); q.stroke()
    for n in c.get("pin", []):
        x, y_ = layar(titik(n), kam); q.arc(x, y_, 30, 0, 7); q.set_source_rgba(r, g, b, .30); q.fill(); q.arc(x, y_ - 44, 23, math.pi * .85, math.pi * 2.15); q.line_to(x, y_); q.close_path(); q.set_source_rgb(1, 1, 1); q.fill_preserve(); q.set_line_width(4); q.set_source_rgba(0, 0, 0, .55); q.stroke(); q.arc(x, y_ - 46, 10, 0, 7); q.set_source_rgb(.85, .33, .05); q.fill()
    _sf.flush(); ia = 255 - _ov[..., 3]; img = cv2.add(cv2.multiply(img, cv2.merge([ia] * 3), scale=1 / 255), cv2.cvtColor(_ov[..., :3], cv2.COLOR_BGR2RGB))
    gl = Image.new("RGBA", (W, 900)); ImageDraw.Draw(gl).ellipse([W / 2 - 430, 250, W / 2 + 430, 650], fill=(255, 190, 60, 70)); tempel(img, pra(gl.filter(ImageFilter.GaussianBlur(90))), W / 2, 1420)
    for b_ in (c["benda"] if isinstance(c["benda"], list) else [c["benda"]]):
        a, bw, bh, asli = g_benda(b_["gambar"], b_.get("ukuran", 640)); x, y_ = b_.get("x", 540), b_.get("y", 1380); by = Image.new("RGBA", (int(bw * 1.3), 200)); ImageDraw.Draw(by).ellipse([60, 50, bw * 1.3 - 60, 150], fill=(0, 0, 0, 200)); tempel(img, pra(by.filter(ImageFilter.GaussianBlur(26))), x, y_ + bh * .47); tempel(img, a, x, y_, bw / asli[0], 1, b_.get("rot", 0))
    y_ = c.get("judul_y", 400)
    for txt, w, sz in ((c["judul"][0], (255, 255, 255), c.get("ukuran", [104, 150])[0]), (c["judul"][1], rgb("#ffc91f"), c.get("ukuran", [104, 150])[1])):
        im, s_, *_ = g_teks(txt, SB.get("huruf", {}).get("sampul", "ArchivoBlack-Regular.ttf"), sz, w, 9, (0, 10, 12, .85), maks=990); tempel(img, pra(im), W / 2, y_); y_ += s_ * .62 + c.get("ukuran", [104, 150])[1] * .58
    for k in c.get("stiker", []): tempel(img, g_ledak(k["teks"], pil_warna(k.get("warna", "merah")), k.get("ukuran", 44)), k["x"], k["y"], 1, 1, k.get("rot", -8))
    m = SB.get("merek_sampul");
    if m: im, w = g_pil(m, rgb(c.get("warna_merek", "#f26b1d")), sz=34, tinggi=70, r=35, tepi=5, pad=34); tempel(img, pra(im), W / 2, c.get("merek_y", 276))
    Image.fromarray(img).save(keluar, quality=94); print("sampul:", keluar)

# ------------------------------------------------------------------ perintah
if __name__ == "__main__":
    if len(sys.argv) < 3: sys.exit(__doc__)
    mode = sys.argv[2]
    if mode == "sampul": sampul(P(sys.argv[3])); sys.exit()
    S = siapkan()
    if mode == "cek": [print(f"{s['i']:2d} {s['t0']:6.2f}-{s['t1']:6.2f}  {len(s['vo'].split()):2d} kata  {s['vo'][:80]}") for s in S]; cek(S)
    elif mode == "still":
        muat_citra(); d = P(sys.argv[3]); os.makedirs(d, exist_ok=True)
        for x in sys.argv[4:]: Image.fromarray(bingkai(S, float(x))).save(f"{d}/t_{float(x):05.1f}.jpg", quality=90)
    elif mode == "seg":
        muat_citra(); a, b, f = int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-maxrate", "12M", "-bufsize", "24M", "-pix_fmt", "yuv420p", f], stdin=subprocess.PIPE)
        for k in range(a, b): p.stdin.write(bingkai(S, k / FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
    elif mode == "render":
        out = P(sys.argv[3]); n = int(sys.argv[4]) if len(sys.argv) > 4 else 3; cek(S); muat_citra(); CITRA.clear(); N = int(S[-1]["t1"] * FPS); q = (N + n - 1) // n; d = P("seg_diorama"); os.makedirs(d, exist_ok=True)
        pr = [subprocess.Popen([sys.executable, os.path.abspath(__file__), os.path.abspath(sys.argv[1]), "seg", str(i * q), str(min(N, (i + 1) * q)), f"{d}/s{i}.mp4"]) for i in range(n)]
        buat_audio(S, P("audio_diorama.wav"))
        if any([p.wait() for p in pr]): sys.exit("render gagal")
        open(f"{d}/daftar.txt", "w").write("".join(f"file 's{i}.mp4'\n" for i in range(n)))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{d}/daftar.txt", "-i", P("audio_diorama.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True); print("selesai:", out, N, "frame")
    else: sys.exit(__doc__)
