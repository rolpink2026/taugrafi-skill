#!/usr/bin/env python3
"""Render video DAERAH gaya Tau Grafi dari storyboard JSON.

Pakai:
  PROJECT=/path/proyek python3 render_daerah.py storyboard.json still <folder> 5 20 40
  PROJECT=/path/proyek python3 render_daerah.py storyboard.json render hasil.mp4 [proses=4]

Folder proyek berisi: fonts/ (fonts.sh), mosaic_z*.jpg + .meta (tiles.py), vo/<i>.wav (tts),
ai/*.png (kartu foto), dan file geojson wilayah. Lihat references/produksi-video.md bagian
"Video daerah gaya Tau Grafi".

Gaya yang ditiru (video Durian Simimang & Domba Batur):
  - peta satelit penuh; kabupaten disorot emas transparan bergaris putih
  - kecamatan = gumpalan bulat warna (hijau/biru/ungu) + pin & label kotak putih kecil
  - sungai = garis tosca + label
  - kartu foto berbingkai putih membulat di atas, label kecil "ILUSTRASI AI"
  - judul serif kuning (Playfair) di tengah, pil berwarna, subtitle putih kata kunci kuning
  - elemen muncul pas kata pemicu di VO; tanpa potongan keras
"""
import json, math, os, re, subprocess, sys
import numpy as np
import cairo
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

PROJ = os.environ.get("PROJECT", os.getcwd())
W, H, FPS = 1080, 1920, 30
F_TITLE = os.path.join(PROJ, "fonts/PlayfairDisplay-ExtraBold.ttf")
F_BOLD = os.path.join(PROJ, "fonts/Poppins-ExtraBold.ttf")
F_SEMI = os.path.join(PROJ, "fonts/Poppins-SemiBold.ttf")
COL = {"oranye": (224, 112, 32), "hijau": (52, 168, 83), "biru": (40, 110, 225), "merah": (214, 48, 49),
       "ungu": (150, 90, 200), "kuning": (255, 206, 58), "putih": (255, 255, 255), "tosca": (64, 208, 192)}
BLOB = {"hijau": (110, 200, 120), "biru": (110, 170, 230), "ungu": (190, 120, 210), "oranye": (240, 170, 80), "merah": (235, 100, 100)}

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(t): t = clamp(t); return t * t * (3 - 2 * t)
def ease_out(t): t = clamp(t); return 1 - (1 - t) ** 3
def back_out(t):
    t = clamp(t); c1 = 1.70158; c3 = c1 + 1; return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2
def lerp(a, b, t): return a + (b - a) * t
def wx(lon, z): return (lon + 180) / 360 * 256 * 2 ** z
def wy(lat, z):
    r = math.radians(lat); return (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * 256 * 2 ** z

# ------------------------------------------------------------------ storyboard + timeline
SB = json.load(open(sys.argv[1])); SBDIR = os.path.dirname(os.path.abspath(sys.argv[1]))
def P(p): return p if os.path.isabs(p) else os.path.join(PROJ, p)
def dur(p): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout)
GAP = SB.get("jeda_antar_adegan", 0.3)
t = SB.get("mulai", 0.3); SC = []
for i, s in enumerate(SB["adegan"]):
    wav = P(s.get("wav", f"vo/{i}.wav")); d = dur(wav)
    SC.append(dict(s, i=i, t0=t, vo_d=d, wav=wav)); t += d + GAP
for i in range(len(SC) - 1): SC[i]["t1"] = SC[i + 1]["t0"]
SC[-1]["t1"] = t + SB.get("ekor", 1.2)
TOTAL = SC[-1]["t1"]

def word_time(s, phrase):
    """detik saat frasa diucapkan (perkiraan proporsional huruf)."""
    if phrase is None: return s["t0"]
    if isinstance(phrase, (int, float)): return s["t0"] + phrase
    txt = s["vo"]; k = txt.lower().find(phrase.lower())
    if k < 0: return s["t0"]
    return s["t0"] + s["vo_d"] * k / max(1, len(txt)) - 0.25

def chunks(text):
    words = text.split(); out = []; cur = []
    for w in words:
        cur.append(w)
        if (w.endswith((",", ".", "?", "!", ":")) and len(cur) >= 3) or len(cur) >= 7: out.append(" ".join(cur)); cur = []
    if cur:
        if out and len(cur) <= 2: out[-1] += " " + " ".join(cur)
        else: out.append(" ".join(cur))
    return out
for s in SC:
    ch = chunks(s["vo"]); L = sum(len(c) for c in ch); acc = 0; s["subs"] = []
    for c in ch:
        a = s["t0"] + s["vo_d"] * acc / L; acc += len(c); s["subs"].append((a, s["t0"] + s["vo_d"] * acc / L, c))
KW = [k.lower() for k in SB.get("kata_kunci", [])]

# ------------------------------------------------------------------ map
def load_layer(name):
    im = Image.open(P(name)).convert("RGB")
    z, x0, y0 = map(int, open(P(name) + ".meta").read().split())
    im = ImageEnhance.Brightness(im).enhance(SB.get("kecerahan_peta", 1.0)); im = ImageEnhance.Color(im).enhance(1.1)
    return dict(img=im, z=z, ox=x0 * 256, oy=y0 * 256)
LAY = [load_layer(n) for n in SB["peta"]["mosaic"]]
def sample(lon, lat, z):
    out = None
    for L in LAY:
        if out is not None and z < L["z"] - 2.6: continue
        s = 2 ** (L["z"] - z); cx = wx(lon, L["z"]) - L["ox"]; cy = wy(lat, L["z"]) - L["oy"]
        box = (cx - W / 2 * s, cy - H / 2 * s, cx + W / 2 * s, cy + H / 2 * s)
        part = L["img"].transform((W, H), Image.EXTENT, box, Image.BILINEAR, fillcolor=(14, 36, 50))
        if out is None: out = part; continue
        iw, ih = L["img"].size
        fx0 = max(0, -box[0] / s); fy0 = max(0, -box[1] / s); fx1 = min(W, (iw - box[0]) / s); fy1 = min(H, (ih - box[1]) / s)
        if fx1 - fx0 > 4 and fy1 - fy0 > 4:
            m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rectangle((fx0, fy0, fx1, fy1), fill=255); out.paste(part, (0, 0), m)
    return out.convert("RGBA")

def proj(lon, lat, cam):
    clon, clat, z = cam; return (wx(lon, z) - wx(clon, z) + W / 2, wy(lat, z) - wy(clat, z) + H / 2)

def load_region(f):
    g = json.load(open(P(f))); g = g.get("geojson", g)
    polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
    return [p[0] for p in polys]
REGION = load_region(SB["peta"]["wilayah"]) if SB["peta"].get("wilayah") else []
MARK = SB["peta"].get("penanda", {})
RIVERS = SB["peta"].get("sungai", [])

def cam_for(s):
    c = SB["peta"]["kamera"]; m = s.get("peta", {})
    return (m.get("lon", c["lon"]), m.get("lat", c["lat"]), m.get("zoom", c["zoom"]))

# ------------------------------------------------------------------ text/graphics helpers
_c = {}
def font(p, sz):
    k = (p, sz)
    if k not in _c: _c[k] = ImageFont.truetype(p, sz)
    return _c[k]
def cairo_img(w, h, fn):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(s); fn(c); s.flush()
    return Image.frombuffer("RGBa", (w, h), bytes(s.get_data()), "raw", "BGRa", 0, 1).convert("RGBA")
def rrect(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()

def text_img(txt, path, size, color, stroke=0, shadow=True):
    k = ("t", txt, path, size, color, stroke)
    if k in _c: return _c[k]
    f = font(path, size); l, t_, r, b = f.getbbox(txt, stroke_width=stroke, features=["lnum"]); pad = 24
    im = Image.new("RGBA", (r - l + pad * 2, b - t_ + pad * 2), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((pad - l + 3, pad - t_ + 5), txt, font=f, fill=(0, 0, 0, 200), stroke_width=stroke + 2, stroke_fill=(0, 0, 0, 200), features=["lnum"])
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(6)))
    ImageDraw.Draw(im).text((pad - l, pad - t_), txt, font=f, fill=color + (255,), stroke_width=stroke, stroke_fill=(20, 20, 20, 255), features=["lnum"])
    _c[k] = im; return im

def pill(txt, color, size=30):
    k = ("p", txt, color, size)
    if k in _c: return _c[k]
    f = font(F_BOLD, size); tw = f.getlength(txt, features=["lnum"]); asc, desc = f.getmetrics(); w, h = int(tw + 64), int(asc + desc + 24)
    def d(c):
        c.set_source_rgba(0, 0, 0, .35); rrect(c, 15, 21, w, h, 14); c.fill()
        c.set_source_rgb(*[v / 255 for v in color]); rrect(c, 15, 15, w, h, 14); c.fill()
        c.set_source_rgba(1, 1, 1, .9); c.set_line_width(3); rrect(c, 15, 15, w, h, 14); c.stroke()
    im = cairo_img(w + 30, h + 30, d); ImageDraw.Draw(im).text((47, 27), txt, font=f, fill=(255, 255, 255, 255), features=["lnum"])
    _c[k] = im; return im

def small_label(txt):
    k = ("sl", txt)
    if k in _c: return _c[k]
    f = font(F_BOLD, 22); tw = f.getlength(txt); w, h = int(tw + 22), 36
    im = Image.new("RGBA", (w + 8, h + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 6, 4 + w, 6 + h), 8, fill=(0, 0, 0, 90)); d.rounded_rectangle((4, 4, 4 + w, 4 + h), 8, fill=(255, 255, 255, 245))
    d.text((15, 9), txt, font=f, fill=(30, 30, 40, 255)); _c[k] = im; return im

def card(path, lt, dur_):
    w, h, B = SB.get("kartu_ukuran", [760, 560])[0], SB.get("kartu_ukuran", [760, 560])[1], 12
    k = ("cframe",)
    if k not in _c:
        fr = Image.new("RGBA", (w + B * 2 + 60, h + B * 2 + 110), (0, 0, 0, 0))
        sh = Image.new("RGBA", fr.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((30, 40, 30 + w + 2 * B, 40 + h + 2 * B), 40, fill=(0, 0, 0, 170))
        fr = Image.alpha_composite(fr, sh.filter(ImageFilter.GaussianBlur(14)))
        ImageDraw.Draw(fr).rounded_rectangle((30, 30, 30 + w + 2 * B, 30 + h + 2 * B), 40, fill=(255, 255, 255, 255))
        lab = text_img("ILUSTRASI AI", F_SEMI, 18, (235, 235, 235))
        fr.alpha_composite(lab, (int(fr.width / 2 - lab.width / 2), 30 + h + 2 * B - 4))
        mask = Image.new("L", (w, h), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, w, h), 30, fill=255)
        _c[k] = (fr, mask)
    fr, mask = _c[k]
    src = _c.setdefault(("img", path), Image.open(P(path)).convert("RGB"))
    z = 1.0 + 0.06 * clamp(lt / max(1, dur_)); r = max(w / src.width, h / src.height) * z
    cw, ch = w / r, h / r; x0 = (src.width - cw) / 2; y0 = (src.height - ch) / 2
    ph = src.transform((w, h), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BILINEAR)
    out = fr.copy(); out.paste(ph, (30 + B, 30 + B), mask); return out

def paste_c(dst, im, cx, cy, a=1.0, sc=1.0, clip=1.0):
    if a <= 0.01 or sc <= 0.01: return
    if clip < 1.0: im = im.crop((0, 0, max(1, int(im.width * clip)), im.height)); full = True
    if sc != 1.0: im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BILINEAR)
    if a < 1.0: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
    dst.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def subtitle(dst, t, s, y, mul=1.0):
    """potongan subtitle: memudar keluar 0,1 dtk, jeda singkat, potongan baru memudar masuk 0,12 dtk."""
    for a, b, c in s["subs"]:
        al = min(ease((t - a) / 0.12), ease((b - 0.02 - t) / 0.1)) * mul
        if al <= 0.01: continue
        k = ("sub", c)
        if k not in _c:
            f = font(F_SEMI, SB.get("subtitle_ukuran", 38)); parts = []; low = c.lower(); spans = []
            for kw in sorted(KW, key=len, reverse=True):
                for m in re.finditer(re.escape(kw), low):
                    if not any(not (m.end() <= x or m.start() >= y_) for x, y_ in spans): spans.append(m.span())
            spans.sort(); i0 = 0
            for x, y_ in spans:
                if x > i0: parts.append((c[i0:x], (255, 255, 255)))
                parts.append((c[x:y_], (255, 214, 74))); i0 = y_
            if i0 < len(c): parts.append((c[i0:], (255, 255, 255)))
            tw = sum(f.getlength(p_) for p_, _ in parts); im = Image.new("RGBA", (int(tw) + 50, 90), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 25
            for p_, col in parts: d.text((x, 18), p_, font=f, fill=col + (255,), stroke_width=4, stroke_fill=(10, 10, 10, 255)); x += f.getlength(p_)
            if im.width > W - 40: im = im.resize((W - 40, int(im.height * (W - 40) / im.width)), Image.BILINEAR)
            _c[k] = im
        paste_c(dst, _c[k], W / 2, y, a=al)

def title_typed(dst, txt, n, y, size, alpha):
    """judul diketik huruf demi huruf; huruf muncul di posisi akhirnya (rata kiri terhadap posisi akhir)."""
    full = text_img(txt, F_TITLE, size, (255, 206, 58), stroke=1)
    x0 = int(W / 2 - full.width / 2)
    part = text_img(txt[:n], F_TITLE, size, (255, 206, 58), stroke=1) if n < len(txt) else full
    if alpha < 1: part = part.copy(); part.putalpha(part.getchannel("A").point(lambda v: int(v * alpha)))
    dst.alpha_composite(part, (x0, int(y - full.height / 2)))

def pill_grow(dst, im, cx, cy, sx, alpha):
    """pil melebar dari tengah (skala horizontal), sedikit memantul."""
    if sx <= 0.02 or alpha <= 0.01: return
    w = max(2, int(im.width * sx)); im2 = im.resize((w, im.height), Image.BILINEAR)
    if alpha < 1: im2.putalpha(im2.getchannel("A").point(lambda v: int(v * alpha)))
    dst.alpha_composite(im2, (int(cx - w / 2), int(cy - im.height / 2)))

# ------------------------------------------------------------------ frame
def blob_path(c, x, y, rx, ry, seed):
    rnd = np.random.default_rng(seed); n = 9; ang = np.linspace(0, 2 * np.pi, n, endpoint=False)
    rr = 1 + rnd.uniform(-0.12, 0.12, n)
    pts = [(x + rx * rr[i] * math.cos(a), y + ry * rr[i] * math.sin(a)) for i, a in enumerate(ang)]
    m = [((pts[i][0] + pts[(i + 1) % n][0]) / 2, (pts[i][1] + pts[(i + 1) % n][1]) / 2) for i in range(n)]
    c.move_to(*m[-1])
    for i in range(n): c.curve_to(pts[i][0], pts[i][1], pts[i][0], pts[i][1], m[i][0], m[i][1])
    c.close_path()

OUT, CAM = 0.2, 0.3   # lama memudar keluar di akhir adegan, lama kamera pindah di awal adegan

def frame(t):
    s = next((x for x in SC if t < x["t1"]), SC[-1]); lt = t - s["t0"]; sd = s["t1"] - s["t0"]; i = s["i"]
    prev = SC[i - 1] if i > 0 else None; nxt = SC[i + 1] if i + 1 < len(SC) else None
    fo = clamp((s["t1"] - t) / OUT) if nxt else 1.0                     # elemen adegan memudar keluar
    c1 = cam_for(s); c0 = cam_for(prev) if prev else c1
    cam_moves_in = prev is not None and c0 != c1
    cam_moves_out = nxt is not None and cam_for(nxt) != c1
    e = ease(lt / CAM)
    cam = (lerp(c0[0], c1[0], e), lerp(c0[1], c1[1], e), lerp(c0[2], c1[2], e) + 0.03 * clamp(lt / sd))
    img = sample(*cam)
    if "vig" not in _c:
        y = np.linspace(-1, 1, H)[:, None]; x = np.linspace(-1, 1, W)[None, :]
        a = np.clip((x ** 2 * .5 + y ** 2) * .5, 0, 1) ** 1.6 * SB.get("vinyet", 70) + np.clip((np.linspace(0, 1, H)[:, None] - .80) / .2, 0, 1) * SB.get("vinyet_bawah", 90)
        v = np.zeros((H, W, 4), np.uint8); v[..., 3] = np.clip(np.broadcast_to(a, (H, W)), 0, 220); v[..., :3] = (6, 14, 22)
        _c["vig"] = Image.fromarray(v, "RGBA")
    img.alpha_composite(_c["vig"])
    # lapisan peta (wilayah, sungai, gumpalan): muncul ulang setelah kamera pindah
    if prev is None: ov = ease((t - 0.3) / 0.25)
    else: ov = ease((lt - 0.08) / 0.22) if cam_moves_in else 1.0
    if cam_moves_out: ov *= fo
    m = s.get("peta", {})
    def draw(c):
        c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND)
        if m.get("wilayah", True) and REGION and ov > 0:
            for ring in REGION:
                pts = [proj(lon, lat, cam) for lon, lat in ring]
                c.move_to(*pts[0]); [c.line_to(*p_) for p_ in pts[1:]]; c.close_path()
                c.set_source_rgba(*SB.get("warna_wilayah", [.72, .60, .26]), SB.get("alpha_wilayah", .46) * ov); c.fill_preserve(); c.set_source_rgba(1, 1, 1, .9 * ov); c.set_line_width(4); c.stroke()
        if m.get("sungai"):
            tr = word_time(s, m.get("sungai_pemicu")) if m.get("sungai_pemicu") is not None else s["t0"]
            pr = ease((t - tr) / 0.9)
            for rv in RIVERS:
                pts = [proj(lon, lat, cam) for lon, lat in rv["titik"]]
                if pr <= 0 or len(pts) < 2: continue
                seg = [math.dist(pts[k], pts[k + 1]) for k in range(len(pts) - 1)]; L = sum(seg) * pr; acc = 0; path = [pts[0]]
                for k, d_ in enumerate(seg):
                    if acc + d_ >= L: f_ = (L - acc) / d_ if d_ else 0; path.append((lerp(pts[k][0], pts[k + 1][0], f_), lerp(pts[k][1], pts[k + 1][1], f_))); break
                    path.append(pts[k + 1]); acc += d_
                for wdt, a_ in ((18, .15), (8, .9)):
                    c.set_source_rgba(.25, .82, .75, a_ * ov); c.set_line_width(wdt); c.move_to(*path[0]); [c.line_to(*p_) for p_ in path[1:]]; c.stroke()
        for j, b in enumerate(m.get("gumpalan", [])):
            mk = MARK[b["penanda"]]; x, y = proj(*mk["lonlat"], cam); ta = word_time(s, b.get("pemicu"))
            sc = ease_out((t - ta - 0.05) / 0.25)
            if sc <= 0: continue
            col = BLOB[mk.get("warna", "hijau")]; rx = mk.get("rx", SB.get("gumpalan_rx", 120)) * sc; ry = mk.get("ry", SB.get("gumpalan_ry", 95)) * sc
            blob_path(c, x, y, rx, ry, j + 3); c.set_source_rgba(*[v_ / 255 for v_ in col], .55 * ov); c.fill_preserve(); c.set_source_rgba(1, 1, 1, .9 * ov); c.set_line_width(3); c.stroke()
    img.alpha_composite(cairo_img(W, H, draw))
    if m.get("sungai"):
        for rv in RIVERS:
            x, y = proj(*rv.get("label_di", rv["titik"][0]), cam); paste_c(img, text_img(rv["nama"], F_SEMI, 26, (225, 240, 240)), x, y - 26, a=ov)
    for b in m.get("gumpalan", []):
        mk = MARK[b["penanda"]]; x, y = proj(*mk["lonlat"], cam); ta = word_time(s, b.get("pemicu"))
        dot = ease((t - ta) / 0.1) * ov; lab = ease((t - ta - 0.45) / 0.15) * ov
        if b.get("label", True) is not False:
            if dot > 0:
                dd = ImageDraw.Draw(img); dd.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(40, 120, 220, int(255 * dot)), outline=(255, 255, 255, int(255 * dot)), width=3)
            if lab > 0: paste_c(img, small_label((b.get("label") if isinstance(b.get("label"), str) else b["penanda"]).upper()), x, y - 44, a=lab)
    # kartu: masuk memudar + mengecil 108%->100%; keluar memudar bila adegan berikut ganti kartu
    if s.get("kartu"):
        changed_in = prev is None or prev.get("kartu") != s.get("kartu")
        k_in = ease_out((lt - (0.0 if prev is None else 0.2)) / 0.25) if changed_in else 1.0
        if prev is None: k_in = ease_out((t - 0.15) / 0.25)
        k_out = fo if (nxt and nxt.get("kartu") != s.get("kartu")) else 1.0
        a = k_in * k_out
        if a > 0: paste_c(img, card(s["kartu"], lt, sd), W / 2, SB.get("kartu_y", 585), a=a, sc=1.08 - 0.08 * k_in)
    # judul: diketik huruf demi huruf
    if s.get("judul"):
        ta = word_time(s, s.get("judul_pemicu")); n = int((t - ta) * SB.get("ketik_huruf_per_detik", 25))
        if n > 0:
            title_typed(img, s["judul"], min(n, len(s["judul"])), s.get("judul_y", 945 if s.get("kartu") else 520), s.get("judul_ukuran", 74), fo)
    # pil: melebar dari tengah
    if s.get("pil"):
        p_ = s["pil"]; ta = word_time(s, p_.get("pemicu")); sx = back_out((t - ta) / 0.28) if t > ta else 0
        pill_grow(img, pill(p_["teks"], COL[p_.get("warna", "oranye")]), W / 2, p_.get("y", 1300), sx, fo)
    subtitle(img, t, s, SB.get("subtitle_y", 1495), mul=1.0)
    cr = SB.get("kredit")
    if cr and i == 0: paste_c(img, text_img(cr, F_SEMI, 18, (220, 220, 220)), W / 2, 1880, a=0.8 * fo)
    fade = min(clamp(t / 0.3), clamp((TOTAL - t) / SB.get("fade_akhir", 0.45)))
    out = img.convert("RGB")
    if fade < 1: out = Image.blend(Image.new("RGB", (W, H)), out, fade)
    return out

if __name__ == "__main__":
    mode = sys.argv[2]
    if mode == "still":
        os.makedirs(sys.argv[3], exist_ok=True)
        for tt in sys.argv[4:]: frame(float(tt)).save(os.path.join(sys.argv[3], f"d_{float(tt):05.1f}.jpg"), quality=88)
    elif mode == "seg":
        f0, f1, out = int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-maxrate", "8M", "-bufsize", "16M", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for fr in range(f0, f1): p.stdin.write(frame(fr / FPS).tobytes())
        p.stdin.close(); p.wait()
    elif mode == "render":
        out = os.path.abspath(sys.argv[3]); npr = int(sys.argv[4]) if len(sys.argv) > 4 else 4
        N = int(TOTAL * FPS); Q = (N + npr - 1) // npr; seg = os.path.join(PROJ, "seg_daerah"); os.makedirs(seg, exist_ok=True)
        procs = [subprocess.Popen([sys.executable, __file__, sys.argv[1], "seg", str(w * Q), str(min(N, (w + 1) * Q)), f"{seg}/s{w}.mp4"]) for w in range(npr)]
        [p.wait() for p in procs]
        open(f"{seg}/list.txt", "w").write("".join(f"file 's{w}.mp4'\n" for w in range(npr)))
        inp = []; fl = []
        for k, s in enumerate(SC):
            d = int(s["t0"] * 1000); inp += ["-i", s["wav"]]; fl.append(f"[{k+1}:a]aformat=sample_rates=48000:channel_layouts=mono,adelay={d}|{d}[a{k}]")
        mix = "".join(f"[a{k}]" for k in range(len(SC))) + f"amix=inputs={len(SC)}:normalize=0:duration=longest,apad,atrim=0:{TOTAL:.2f},loudnorm=I=-14:TP=-1.5[out]"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{seg}/list.txt"] + inp +
                       ["-filter_complex", ";".join(fl) + ";" + mix, "-map", "0:v", "-map", "[out]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-ar", "48000", "-ac", "2", "-shortest", "-movflags", "+faststart", out], check=True)
        print("Selesai:", out, round(TOTAL, 1), "detik")
    elif mode == "info":
        for s in SC: print(s["i"], round(s["t0"], 2), round(s["t1"], 2), s["vo"][:50])
