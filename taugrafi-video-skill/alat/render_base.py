#!/usr/bin/env python3
"""Render 'Ciamis ke Pantai Drini' map video (1080x1920) — gaya Tau Grafi x Lewat Sini Ajah."""
import json, math, os, re, subprocess, sys
import numpy as np
import cairo
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter

# Folder proyek video (isi: fonts/, mosaic_*.jpg, places.json, routes.json, scenes_vo.json, vo/, ai/, photos/)
BASE = os.environ.get("PROJECT", os.getcwd())
W, H, FPS = 1080, 1920, 30
F_TITLE = os.path.join(BASE, "fonts/PlayfairDisplay-ExtraBold.ttf")
F_BOLD = os.path.join(BASE, "fonts/Poppins-ExtraBold.ttf")
F_SEMI = os.path.join(BASE, "fonts/Poppins-SemiBold.ttf")
YELLOW = (255, 206, 58); RED = (229, 57, 53); WHITE = (255, 255, 255)
ORANGE = (255, 140, 26); GREEN = (46, 204, 113); BLUE = (41, 128, 255)

# ---------------------------------------------------------------- geo
def wx(lon, z): return (lon + 180) / 360 * 256 * 2 ** z
def wy(lat, z):
    r = math.radians(lat); return (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * 256 * 2 ** z
def hav(a, b):
    R = 6371; la1, la2 = math.radians(a[1]), math.radians(b[1]); dl = la2 - la1; do = math.radians(b[0] - a[0])
    h = math.sin(dl / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin(do / 2) ** 2
    return 2 * R * math.asin(math.sqrt(h))

P = {k: tuple(v) for k, v in json.load(open(os.path.join(BASE, "places.json"))).items()}
RJ = json.load(open(os.path.join(BASE, "routes.json")))
class Route:
    def __init__(self, coords):
        self.c = np.array(coords, dtype=float)
        d = [0.0] + [hav(self.c[i - 1], self.c[i]) for i in range(1, len(self.c))]
        self.km = np.cumsum(d); self.total = self.km[-1]
        # world coords at z0 (scale later)
        self.x0 = (self.c[:, 0] + 180) / 360 * 256
        r = np.radians(self.c[:, 1]); self.y0 = (1 - np.log(np.tan(r) + 1 / np.cos(r)) / np.pi) / 2 * 256
    def at(self, km):
        km = max(0, min(km, self.total)); i = int(np.searchsorted(self.km, km))
        if i <= 0: return tuple(self.c[0])
        t = (km - self.km[i - 1]) / max(1e-9, self.km[i] - self.km[i - 1])
        return tuple(self.c[i - 1] + (self.c[i] - self.c[i - 1]) * t)
    def km_of(self, lonlat):
        d = (self.c[:, 0] - lonlat[0]) ** 2 + (self.c[:, 1] - lonlat[1]) ** 2
        return float(self.km[int(np.argmin(d))])
TENGAH = Route(RJ["tengah"]["coords"]); PANSELA = Route(RJ["pansela"]["coords"])
KM_WONOSARI = TENGAH.km_of(P["WONOSARI"])
KM_KELOK = PANSELA.km_of(P["KELOK 23"])

# ---------------------------------------------------------------- map layers
def load_layer(name):
    img = Image.open(os.path.join(BASE, name)).convert("RGB")
    z, x0, y0 = map(int, open(os.path.join(BASE, name + ".meta")).read().split())
    img = ImageEnhance.Brightness(img).enhance(0.78)
    img = ImageEnhance.Contrast(img).enhance(1.12)
    img = ImageEnhance.Color(img).enhance(1.15)
    return dict(img=img, z=z, ox=x0 * 256, oy=y0 * 256)
LAYERS = None
def layers():
    global LAYERS
    if LAYERS is None:
        LAYERS = [load_layer("mosaic_z10.jpg"), load_layer("mosaic_z12.jpg")]
        if os.path.exists(os.path.join(BASE, "detail_z15.jpg")): LAYERS.append(load_layer("detail_z15.jpg"))
    return LAYERS
OCEAN = (12, 34, 48)

def sample_map(lon, lat, zoom):
    LS = layers(); L10, L12 = LS[0], LS[1]; L15 = LS[2] if len(LS) > 2 else None
    cands = [L10]
    if zoom > 9.6: cands.append(L12)
    if zoom > 12.6 and L15 is not None: cands.append(L15)
    out = None
    for L in cands:
        s = 2 ** (L["z"] - zoom)
        cx = wx(lon, L["z"]) - L["ox"]; cy = wy(lat, L["z"]) - L["oy"]
        box = (cx - W / 2 * s, cy - H / 2 * s, cx + W / 2 * s, cy + H / 2 * s)
        iw, ih = L["img"].size
        if out is None:
            out = L["img"].transform((W, H), Image.EXTENT, box, Image.BILINEAR, fillcolor=OCEAN)
        else:
            # paste only the part covered by this layer
            fx0 = max(0, (0 - box[0]) / s); fy0 = max(0, (0 - box[1]) / s)
            fx1 = min(W, (iw - box[0]) / s); fy1 = min(H, (ih - box[1]) / s)
            if fx1 - fx0 < 4 or fy1 - fy0 < 4: continue
            part = L["img"].transform((W, H), Image.EXTENT, box, Image.BILINEAR, fillcolor=OCEAN)
            mask = Image.new("L", (W, H), 0)
            ImageDraw.Draw(mask).rectangle((fx0 + 2, fy0 + 2, fx1 - 2, fy1 - 2), fill=255)
            mask = mask.filter(ImageFilter.GaussianBlur(6)) if zoom < 12.6 else mask
            out.paste(part, (0, 0), mask)
    return out

VIGNETTE = None
def vignette():
    global VIGNETTE
    if VIGNETTE is None:
        y = np.linspace(-1, 1, H)[:, None]; x = np.linspace(-1, 1, W)[None, :]
        a = np.clip((x ** 2 * 0.5 + y ** 2) * 0.55, 0, 1) ** 1.6
        top = np.clip(1 - (np.linspace(0, 1, H) / 0.18), 0, 1)[:, None] * 0.55
        bot = np.clip((np.linspace(0, 1, H) - 0.72) / 0.28, 0, 1)[:, None] * 0.75
        al = np.clip(a * 160 + top * 255 + bot * 255, 0, 230).astype(np.uint8)
        al = np.broadcast_to(al, (H, W))
        rgba = np.zeros((H, W, 4), np.uint8); rgba[..., 3] = al; rgba[..., :3] = (6, 14, 22)
        VIGNETTE = Image.fromarray(rgba, "RGBA")
    return VIGNETTE

# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(t): t = clamp(t); return t * t * (3 - 2 * t)
def ease_out(t): t = clamp(t); return 1 - (1 - t) ** 3
def back_out(t):
    t = clamp(t); c1 = 1.70158; c3 = c1 + 1; return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2
def lerp(a, b, t): return a + (b - a) * t

# ---------------------------------------------------------------- text cache
_fonts = {}
def font(path, size):
    k = (path, size)
    if k not in _fonts: _fonts[k] = ImageFont.truetype(path, size)
    return _fonts[k]
_cache = {}
def text_img(text, path, size, color=WHITE, stroke=0, stroke_color=(0, 0, 0), shadow=True, max_w=None):
    k = ("t", text, path, size, color, stroke, shadow, max_w)
    if k in _cache: return _cache[k]
    f = font(path, size)
    l, t, r, b = f.getbbox(text, stroke_width=stroke, features=['lnum'])
    pad = 24
    im = Image.new("RGBA", (r - l + pad * 2, b - t + pad * 2), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((pad - l + 3, pad - t + 5), text, font=f, fill=(0, 0, 0, 190), stroke_width=stroke + 2, stroke_fill=(0, 0, 0, 190), features=['lnum'])
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(6)))
    ImageDraw.Draw(im).text((pad - l, pad - t), text, font=f, fill=color + (255,), stroke_width=stroke, stroke_fill=stroke_color + (255,), features=['lnum'])
    _cache[k] = im
    return im

def rich_line(parts, size=44, path=F_SEMI):
    """parts: list of (text, color). returns RGBA image."""
    k = ("rich", tuple(parts), size, path)
    if k in _cache: return _cache[k]
    f = font(path, size); pad = 26
    widths = [f.getlength(t) for t, _ in parts]; tw = int(sum(widths)); asc, desc = f.getmetrics()
    im = Image.new("RGBA", (tw + pad * 2, asc + desc + pad * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh); d = ImageDraw.Draw(im)
    x = pad
    for (t, c), w in zip(parts, widths):
        ds.text((x + 2, pad + 4), t, font=f, fill=(0, 0, 0, 220), stroke_width=6, stroke_fill=(0, 0, 0, 220)); x += w
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(5))); d = ImageDraw.Draw(im); x = pad
    for (t, c), w in zip(parts, widths):
        d.text((x, pad), t, font=f, fill=c + (255,), stroke_width=2, stroke_fill=(10, 10, 10, 255)); x += w
    _cache[k] = im
    return im

def paste_center(dst, im, cx, cy, alpha=1.0, scale=1.0, clip_frac=1.0):
    if alpha <= 0.01 or scale <= 0.01: return
    if clip_frac < 1.0:
        w = max(1, int(im.width * clip_frac)); im = im.crop((0, 0, w, im.height)); full_w = _w = None
        x = int(cx - (im.width / clip_frac) / 2) if clip_frac > 0 else int(cx)
    else:
        x = None
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BILINEAR)
    if alpha < 1.0:
        a = im.getchannel("A").point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
    if x is None: x = int(cx - im.width / 2)
    dst.alpha_composite(im, (x, int(cy - im.height / 2)))

# ---------------------------------------------------------------- components (PIL / cairo)
def rounded_rect(ctx, x, y, w, h, r):
    ctx.new_sub_path(); ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); ctx.close_path()

def pill_img(text, color, size=30, text_color=WHITE):
    k = ("pill", text, color, size, text_color)
    if k in _cache: return _cache[k]
    f = font(F_BOLD, size); tw = f.getlength(text); asc, desc = f.getmetrics()
    w, h = int(tw + 64), int(asc + desc + 26)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w + 30, h + 30); ctx = cairo.Context(surf)
    ctx.set_source_rgba(0, 0, 0, 0.35); rounded_rect(ctx, 15, 21, w, h, h / 2); ctx.fill()
    ctx.set_source_rgb(*[c / 255 for c in color]); rounded_rect(ctx, 15, 15, w, h, h / 2); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.9); ctx.set_line_width(3); rounded_rect(ctx, 15, 15, w, h, h / 2); ctx.stroke()
    im = cairo_to_pil(surf)
    ImageDraw.Draw(im).text((15 + 32, 15 + 13), text, font=f, fill=text_color + (255,))
    _cache[k] = im
    return im

def cairo_to_pil(surf):
    surf.flush(); w, h = surf.get_width(), surf.get_height()
    return Image.frombuffer("RGBa", (w, h), bytes(surf.get_data()), "raw", "BGRa", 0, 1).convert("RGBA")

def photo_card(path, credit, w=920, h=600):
    k = ("photo", path, w, h)
    if k in _cache: return _cache[k]
    im = Image.open(os.path.join(BASE, path)).convert("RGB")
    r = max(w / im.width, h / im.height); im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    l = (im.width - w) // 2; t = (im.height - h) // 2; im = im.crop((l, t, l + w, t + h))
    B = 12; R = 30; cw, ch = w + B * 2, h + B * 2
    card = Image.new("RGBA", (cw + 60, ch + 110), (0, 0, 0, 0))
    sh = Image.new("RGBA", card.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((30, 40, 30 + cw, 40 + ch), R + B, fill=(0, 0, 0, 170))
    card = Image.alpha_composite(card, sh.filter(ImageFilter.GaussianBlur(14)))
    ImageDraw.Draw(card).rounded_rectangle((30, 30, 30 + cw, 30 + ch), R + B, fill=(255, 255, 255, 255))
    mask = Image.new("L", (w, h), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, w, h), R, fill=255)
    card.paste(im, (30 + B, 30 + B), mask)
    ct = text_img(credit, F_SEMI, 20, color=(235, 235, 235), shadow=True)
    card.alpha_composite(ct, (int(30 + cw / 2 - ct.width / 2), 30 + ch - 6))
    _cache[k] = card
    return card

def check_card(title, items, w=920, n_show=None, accent=GREEN):
    """dark glass card with title + checklist (n_show items visible)."""
    n_show = len(items) if n_show is None else n_show
    k = ("check", title, tuple(items), w, n_show)
    if k in _cache: return _cache[k]
    rowh = 86; h = 120 + rowh * len(items) + 30
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w + 60, h + 60); ctx = cairo.Context(surf)
    ctx.set_source_rgba(0, 0, 0, 0.35); rounded_rect(ctx, 30, 40, w, h, 34); ctx.fill()
    ctx.set_source_rgba(0.04, 0.09, 0.13, 0.88); rounded_rect(ctx, 30, 30, w, h, 34); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.95); ctx.set_line_width(5); rounded_rect(ctx, 30, 30, w, h, 34); ctx.stroke()
    for i in range(min(n_show, len(items))):
        cy = 30 + 120 + rowh * i + rowh / 2 - 8
        ctx.set_source_rgb(*[c / 255 for c in accent]); rounded_rect(ctx, 78, cy - 24, 48, 48, 12); ctx.fill()
        ctx.set_source_rgb(1, 1, 1); ctx.set_line_width(7); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.move_to(89, cy + 1); ctx.line_to(99, cy + 11); ctx.line_to(116, cy - 10); ctx.stroke()
    im = cairo_to_pil(surf); d = ImageDraw.Draw(im)
    tf = font(F_TITLE, 52); tw = tf.getlength(title)
    d.text((30 + w / 2 - tw / 2, 30 + 34), title, font=tf, fill=YELLOW + (255,), features=['lnum'])
    f = font(F_SEMI, 38)
    for i in range(min(n_show, len(items))):
        cy = 30 + 120 + rowh * i + rowh / 2 - 8
        d.text((150, cy - 26), items[i], font=f, fill=(255, 255, 255, 255))
    _cache[k] = im
    return im

def receipt_card(rows, total, n_show, show_total, w=900):
    k = ("rcpt", tuple(rows), total, n_show, show_total)
    if k in _cache: return _cache[k]
    rowh = 66; h = 170 + rowh * len(rows) + 150
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w + 60, h + 60); ctx = cairo.Context(surf)
    ctx.set_source_rgba(0, 0, 0, 0.35); rounded_rect(ctx, 30, 42, w, h, 18); ctx.fill()
    ctx.set_source_rgb(1, 0.99, 0.96); rounded_rect(ctx, 30, 30, w, h, 18); ctx.fill()
    # zigzag bottom edge
    ctx.set_source_rgba(0, 0, 0, 0);
    ctx.set_source_rgb(0.85, 0.85, 0.82); ctx.set_line_width(3); ctx.set_dash([10, 8])
    for yy in (30 + 128, 30 + 128 + rowh * len(rows) + 14):
        ctx.move_to(70, yy); ctx.line_to(30 + w - 40, yy); ctx.stroke()
    ctx.set_dash([])
    im = cairo_to_pil(surf); d = ImageDraw.Draw(im)
    tf = font(F_BOLD, 40); title = "RINCIAN MODAL (HONDA BeAT)"; tw = tf.getlength(title)
    d.text((30 + w / 2 - tw / 2, 30 + 40), title, font=tf, fill=(25, 25, 25, 255))
    sf = font(F_SEMI, 22); st = "perkiraan · Desember 2026"; d.text((30 + w / 2 - sf.getlength(st) / 2, 30 + 92), st, font=sf, fill=(120, 120, 120, 255))
    f = font(F_SEMI, 34); fb = font(F_BOLD, 34)
    for i in range(min(n_show, len(rows))):
        lab, val = rows[i]; y = 30 + 150 + rowh * i
        d.text((70, y), lab, font=f, fill=(40, 40, 40, 255))
        vw = fb.getlength(val)
        d.rounded_rectangle((30 + w - 50 - vw - 16, y - 4, 30 + w - 50 + 6, y + 46), 10, fill=(255, 214, 74, 255))
        d.text((30 + w - 50 - vw - 5, y), val, font=fb, fill=(25, 25, 25, 255))
    if show_total:
        y = 30 + 150 + rowh * len(rows) + 40
        d.text((70, y + 14), "TOTAL", font=fb, fill=(25, 25, 25, 255))
        tf2 = font(F_BOLD, 58); tv = total; tw2 = tf2.getlength(tv)
        d.rounded_rectangle((30 + w - 50 - tw2 - 24, y - 6, 30 + w - 40, y + 82), 14, fill=(229, 57, 53, 255))
        d.text((30 + w - 50 - tw2 - 10, y), tv, font=tf2, fill=(255, 255, 255, 255))
    _cache[k] = im
    return im

# ---------------------------------------------------------------- scene timeline
VO = json.load(open(os.path.join(BASE, "scenes_vo.json")))
GAP = 0.35
def wav_dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout)
SCN = []
t = 0.4
for i, (k, txt) in enumerate(VO):
    d = wav_dur(os.path.join(BASE, f"vo/{i}_{k}.wav"))
    SCN.append(dict(key=k, text=txt, t0=t, vo=d, wav=f"vo/{i}_{k}.wav"))
    t += d + GAP
SCN[-1]["end"] = t + 1.8
for i in range(len(SCN) - 1): SCN[i]["end"] = SCN[i + 1]["t0"]
TOTAL = SCN[-1]["end"]

KEYWORDS = ["Ciamis", "Pantai Drini", "Drini", "Jogja", "70 ribu", "musim hujan", "jalur tengah", "Pansela", "350 kilometer", "servis",
            "kampas rem", "ban", "jas hujan", "Desember", "Alun-alun Ciamis", "2 pilihan jalur", "Banjar", "Majenang", "Wangon", "Kebumen",
            "Purworejo", "Wonosari", "360 kilometer", "SPBU", "bengkel", "bus", "truk besar", "libur akhir tahun", "Jalur Pantai Selatan",
            "Kalipucang", "Cilacap", "Jembatan Kabanaran", "Parangtritis", "Gunungkidul", "365 kilometer", "mulus", "minim lampu merah",
            "laut terus", "sepi penerangan", "Kelok 23", "diuji coba", "wajib berhenti", "bensin penuh", "makan", "ramalan cuaca",
            "25 kilometer", "pasir putih", "pulau karang", "jembatan", "3 ribu", "Aman nggak?", "berangkat pagi", "hujan sore",
            "jangan berenang", "ombak selatan", "petugas SAR", "gelombang tinggi", "Habis berapa?", "Honda BeAT", "50 kilometer per liter",
            "145 ribuan", "25 ribu", "ikan bakar", "2 hari 1 malam", "560 ribuan", "booking", "ramai tapi pasti", "pinggir laut",
            "komentar", "follow Lewat Sini Ajah", "pulang-pergi"]
RED_WORDS = ["truk besar", "sepi penerangan", "jangan berenang", "gelombang tinggi", "ombak selatan"]
# Proyek baru: taruh keywords.json {"kuning": [...], "merah": [...]} di folder proyek
_kw = os.path.join(BASE, "keywords.json")
if os.path.exists(_kw):
    _k = json.load(open(_kw)); KEYWORDS = _k.get("kuning", KEYWORDS); RED_WORDS = _k.get("merah", RED_WORDS)

def chunks_for(text):
    words = text.split(); out = []; cur = []
    for w in words:
        cur.append(w)
        n = len(cur)
        if (w.endswith((",", ".", "?", "!")) and n >= 3) or n >= 7:
            out.append(" ".join(cur)); cur = []
    if cur:
        if out and len(cur) <= 2: out[-1] += " " + " ".join(cur)
        else: out.append(" ".join(cur))
    return out

def sub_parts(chunk):
    s = chunk.rstrip(",")
    spans = []
    low = s.lower()
    for kw in sorted(KEYWORDS, key=len, reverse=True):
        for m in re.finditer(re.escape(kw.lower()), low):
            a, b = m.span()
            if any(not (b <= x or a >= y) for x, y in spans): continue
            spans.append((a, b))
    spans.sort(); parts = []; i = 0
    for a, b in spans:
        if a > i: parts.append((s[i:a], WHITE))
        col = RED if any(s[a:b].lower() == r.lower() for r in RED_WORDS) else YELLOW
        parts.append((s[a:b], col)); i = b
    if i < len(s): parts.append((s[i:], WHITE))
    return parts

for s in SCN:
    ch = chunks_for(s["text"]); L = sum(len(c) for c in ch); acc = 0; s["subs"] = []
    for c in ch:
        a = s["t0"] + s["vo"] * acc / L; acc += len(c); b = s["t0"] + s["vo"] * acc / L
        s["subs"].append((a, b, c))

def scene_at(t):
    for i, s in enumerate(SCN):
        if t < s["end"]: return i, s
    return len(SCN) - 1, SCN[-1]

# ---------------------------------------------------------------- per-scene camera & content
BBOX_ALL = (108.30, -7.25, 110.65, -8.18)
def fit_zoom(bbox, margin=1.18):
    lon0, lat0, lon1, lat1 = bbox
    for z in np.arange(12, 6, -0.02):
        w = abs(wx(lon1, z) - wx(lon0, z)) * margin; h = abs(wy(lat1, z) - wy(lat0, z)) * margin
        if w <= W and h <= H * 0.45: return float(z)
    return 7.0
Z_ALL = fit_zoom(BBOX_ALL)
C_ALL = ((BBOX_ALL[0] + BBOX_ALL[2]) / 2, (BBOX_ALL[1] + BBOX_ALL[3]) / 2 - 0.02)

def lerp_cam(a, b, t):
    t = ease(t)
    return (lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t))

def fly(a, b, t):
    """zoom out-then-in fly between two cams."""
    t = clamp(t); e = ease(t)
    zmid = min(a[2], b[2]) - 0.6 * min(1.0, hav(a[:2], b[:2]) / 60)
    z = lerp(a[2], b[2], e) - (zmid - min(a[2], b[2])) * -1 * math.sin(math.pi * e) * 0.0
    z = lerp(a[2], b[2], e) + (zmid - lerp(a[2], b[2], e)) * math.sin(math.pi * e)
    return (lerp(a[0], b[0], e), lerp(a[1], b[1], e), z)

def offset_center(lon, lat, zoom, dy_px):
    """camera center so that (lon,lat) appears dy_px below frame center."""
    y = wy(lat, zoom) - dy_px; n = math.pi - 2 * math.pi * (y / (256 * 2 ** zoom))
    return (lon, math.degrees(math.atan(math.sinh(n))))

def rider_km_tengah(t, s, k0, k1, a=0.08, b=0.92):
    u = (t - s["t0"]) / max(0.1, s["end"] - s["t0"]); return lerp(k0, k1, ease((u - a) / (b - a)))

# ---------------------------------------------------------------- frame renderer
PINS_TENGAH = ["BANJAR", "MAJENANG", "WANGON", "KEBUMEN", "PURWOREJO", "JOGJA", "WONOSARI"]
PINS_PANSELA = [("KALIPUCANG", "KALIPUCANG"), ("CILACAP", "CILACAP"), ("PANTAI SUWUK", "KEBUMEN (SUWUK)"),
                ("JEMBATAN KABANARAN", "JEMBATAN KABANARAN"), ("PARANGTRITIS", "PARANGTRITIS")]

def draw_route(ctx, route, cam, km_to, color, width=9, alpha=1.0, ghost=False):
    lon, lat, z = cam; s = 2 ** z
    X = route.x0 * s - wx(lon, z) + W / 2; Y = route.y0 * s - wy(lat, z) + H / 2
    n = int(np.searchsorted(route.km, km_to))
    if n < 2: return
    step = max(1, int(len(X) / 3000 / max(0.25, 2 ** (z - 10))))
    idx = list(range(0, n, step)) + [n - 1]
    pts = [(X[i], Y[i]) for i in idx]
    end = route.at(km_to); ex = wx(end[0], z) - wx(lon, z) + W / 2; ey = wy(end[1], z) - wy(lat, z) + H / 2
    pts.append((ex, ey))
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    def path():
        ctx.move_to(*pts[0])
        for p in pts[1:]: ctx.line_to(*p)
    if ghost:
        ctx.set_source_rgba(1, 1, 1, 0.28 * alpha); ctx.set_line_width(4); ctx.set_dash([2, 10]); path(); ctx.stroke(); ctx.set_dash([]); return
    ctx.set_source_rgba(0, 0, 0, 0.35 * alpha); ctx.set_line_width(width + 12); path(); ctx.stroke()
    ctx.set_source_rgba(1, 1, 1, 0.95 * alpha); ctx.set_line_width(width + 6); path(); ctx.stroke()
    ctx.set_source_rgba(*[c / 255 for c in color], alpha); ctx.set_line_width(width); path(); ctx.stroke()

def proj(lonlat, cam):
    lon, lat, z = cam
    return (wx(lonlat[0], z) - wx(lon, z) + W / 2, wy(lonlat[1], z) - wy(lat, z) + H / 2)

def draw_pin(ctx, x, y, sc=1.0, color=RED):
    if sc <= 0.01: return
    ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc)
    ctx.set_source_rgba(0, 0, 0, 0.35); ctx.arc(3, 4, 10, 0, 2 * math.pi); ctx.fill()
    ctx.move_to(0, 0); ctx.curve_to(-20, -26, -20, -56, 0, -58); ctx.curve_to(20, -56, 20, -26, 0, 0)
    ctx.set_source_rgb(*[c / 255 for c in color]); ctx.fill_preserve(); ctx.set_source_rgb(1, 1, 1); ctx.set_line_width(4); ctx.stroke()
    ctx.set_source_rgb(1, 1, 1); ctx.arc(0, -38, 7, 0, 2 * math.pi); ctx.fill()
    ctx.restore()

def pin_label(text, color=RED):
    k = ("plab", text, color)
    if k in _cache: return _cache[k]
    f = font(F_BOLD, 28); tw = f.getlength(text); w, h = int(tw + 30), 46
    im = Image.new("RGBA", (w + 16, h + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 11, 8 + w, 11 + h), 10, fill=(0, 0, 0, 90))
    d.rounded_rectangle((8, 8, 8 + w, 8 + h), 10, fill=(255, 255, 255, 255))
    d.text((8 + 15, 8 + 6), text, font=f, fill=color + (255,))
    _cache[k] = im
    return im

def draw_rider(ctx, x, y, t):
    ctx.set_source_rgba(1, 0.81, 0.23, 0.25 + 0.15 * math.sin(t * 6)); ctx.arc(x, y, 40 + 6 * math.sin(t * 6), 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0, 0, 0, 0.4); ctx.arc(x + 2, y + 4, 25, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgb(1, 1, 1); ctx.arc(x, y, 25, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgb(1, 0.78, 0.15); ctx.arc(x, y, 19, 0, 2 * math.pi); ctx.fill()
    # helmet + body glyph
    ctx.set_source_rgb(1, 1, 1); ctx.arc(x, y - 6, 7, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgb(0.95, 0.45, 0.6); ctx.rectangle(x - 6, y + 2, 12, 4); ctx.fill()
    ctx.set_source_rgb(0.15, 0.15, 0.15); ctx.rectangle(x - 9, y + 7, 18, 5); ctx.fill()

def km_label(km):
    return pill_img(f"{int(round(km))} km", RED, size=26)

def progress_bar(img, frac, label, color):
    k = ("pbar_bg",)
    w, h = 900, 64; x0, y0 = (W - w) // 2, 1745
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w + 20, h + 20); ctx = cairo.Context(surf)
    ctx.set_source_rgba(0.03, 0.07, 0.1, 0.82); rounded_rect(ctx, 10, 10, w, h, h / 2); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.9); ctx.set_line_width(3); rounded_rect(ctx, 10, 10, w, h, h / 2); ctx.stroke()
    bx0, bx1, by = 10 + 70, 10 + w - 70, 10 + h / 2
    ctx.set_source_rgba(1, 1, 1, 0.25); ctx.set_line_width(10); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.move_to(bx0, by); ctx.line_to(bx1, by); ctx.stroke()
    ctx.set_source_rgb(*[c / 255 for c in color]); ctx.move_to(bx0, by); ctx.line_to(lerp(bx0, bx1, clamp(frac)), by); ctx.stroke()
    ctx.set_source_rgb(1, 0.81, 0.23); ctx.arc(lerp(bx0, bx1, clamp(frac)), by, 13, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgb(1, 1, 1); ctx.set_line_width(3); ctx.arc(lerp(bx0, bx1, clamp(frac)), by, 13, 0, 2 * math.pi); ctx.stroke()
    for xx, c in ((bx0 - 38, (0.9, 0.22, 0.2)), (bx1 + 38, (0.18, 0.8, 0.44))):
        ctx.set_source_rgb(*c); ctx.arc(xx, by, 16, 0, 2 * math.pi); ctx.fill()
    im = cairo_to_pil(surf)
    img.alpha_composite(im, (x0 - 10, y0 - 10))
    lab = text_img(label, F_BOLD, 24, color=WHITE, shadow=True)
    img.alpha_composite(lab, (int(W / 2 - lab.width / 2), y0 - 52))

def appear(t, t0, dur=0.35): return clamp((t - t0) / dur)

TITLE_Y = 1235; PILL_Y = 1335; SUB_Y = 1560; CARD_Y = 470

def render(t):
    i, s = scene_at(t); k = s["key"]; lt = t - s["t0"]; sd = s["end"] - s["t0"]; u = clamp(lt / sd)
    routes = []      # (route, km, color, ghost)
    pins = []        # (lonlat, label, t_appear, color)
    rider = None     # (lonlat, km_value)
    cam = None; title = None; pills = []; card = None; pbar = None; big = []
    tengah_km_all = TENGAH.total
    if k == "hook":
        z = Z_ALL; cam = (C_ALL[0] + 0.05 * u, C_ALL[1], z + 0.25 * u)
        routes.append((TENGAH, TENGAH.total * ease((lt - 1.0) / 6.5), RED, False))
        pins += [(P["CIAMIS"], "CIAMIS", s["t0"] + 0.4, RED), (P["PANTAI DRINI"], "PANTAI DRINI", s["t0"] + 1.0, RED)]
        title = [("CIAMIS – PANTAI DRINI", WHITE, 64), ("BENSIN CUMA 70RB?", YELLOW, 84)]
        if lt > 7.5: pills.append(("MUSIM HUJAN · AMAN NGGAK?", BLUE, s["t0"] + 7.5))
    elif k == "persiapan":
        target = (P["CIAMIS"][0], P["CIAMIS"][1], 11.6)
        c0 = (C_ALL[0], C_ALL[1], Z_ALL + 0.25)
        cc = offset_center(target[0], target[1], target[2], 120); c1 = (cc[0], cc[1], target[2])
        cam = lerp_cam(c0, c1, lt / 1.6)
        pins.append((P["CIAMIS"], "ALUN-ALUN CIAMIS", s["t0"] + 0.9, RED))
        n = 0 + (lt > 3.0) + (lt > 6.0) + (lt > 9.0)
        card = ("check", ("SEBELUM BERANGKAT", ["Servis motor", "Cek kampas rem & ban", "Jas hujan di jok"], n), s["t0"] + 0.5)
        title = [("SERVIS & JAS HUJAN!", YELLOW, 76)]
        pills.append(("DESEMBER: HUJAN SIANG–SORE", BLUE, s["t0"] + 1.2))
    elif k == "jalur1":
        km = rider_km_tengah(t, s, 0, KM_WONOSARI, a=0.12, b=0.95)
        pos = TENGAH.at(km); zz = 10.25 if lt > 2 else lerp(11.6, 10.25, ease(lt / 2))
        cc = offset_center(pos[0], pos[1], zz, 120); cam = (cc[0], cc[1], zz)
        routes.append((TENGAH, tengah_km_all, None, True)); routes.append((TENGAH, km, ORANGE, False))
        rider = (pos, km)
        pins.append((P["CIAMIS"], "CIAMIS", s["t0"], RED))
        for name in PINS_TENGAH:
            kk = TENGAH.km_of(P[name])
            if km >= kk - 6: pins.append((P[name], name, s["t0"] + 0.0, RED))
        title = [("1. JALUR TENGAH", YELLOW, 76)]
        if u < 0.55: pills.append(("Banjar – Wangon – Kebumen – Jogja – Wonosari", ORANGE, s["t0"] + 0.6))
        elif u < 0.78: pills.append(("LEBAR · SPBU & BENGKEL BANYAK", GREEN, s["t0"] + sd * 0.55))
        else: pills.append(("BUS & TRUK BESAR · JELANG NATARU", RED, s["t0"] + sd * 0.78))
        pbar = (km / KM_WONOSARI, f"±{int(round(km))} km  ·  {int(round(KM_WONOSARI - km))} km lagi ke Wonosari", ORANGE)
    elif k == "jalur2":
        prev_end = TENGAH.at(KM_WONOSARI)
        c_over = (C_ALL[0], C_ALL[1], Z_ALL + 0.15)
        km = PANSELA.total * 0 + lerp(0, KM_KELOK, ease((u - 0.12) / 0.8))
        pos = PANSELA.at(km)
        zz = 10.0; cc = offset_center(pos[0], pos[1], zz, 120); c_follow = (cc[0], cc[1], zz)
        pw = offset_center(prev_end[0], prev_end[1], 10.25, 120); c_prev = (pw[0], pw[1], 10.25)
        if lt < 1.4: cam = lerp_cam(c_prev, c_over, lt / 1.4)
        elif lt < 3.0: cam = lerp_cam(c_over, c_follow, (lt - 1.4) / 1.6)
        else: cam = c_follow
        routes.append((TENGAH, tengah_km_all, ORANGE, False) if False else (TENGAH, KM_WONOSARI, ORANGE, False))
        routes.append((PANSELA, PANSELA.total, None, True)); routes.append((PANSELA, km, GREEN, False))
        rider = (pos, km)
        for key, lab in PINS_PANSELA:
            kk = PANSELA.km_of(P[key])
            if km >= kk - 6: pins.append((P[key], lab, s["t0"], RED))
        if km >= KM_KELOK - 8: pins.append((P["KELOK 23"], "KELOK 23 · UJI COBA", s["t0"], (230, 160, 0)))
        title = [("2. PANSELA (PINGGIR LAUT)", YELLOW, 70)]
        if u < 0.5: pills.append(("Kalipucang – Cilacap – Kabanaran – Parangtritis", GREEN, s["t0"] + 0.6))
        elif u < 0.72: pills.append(("MULUS · MINIM LAMPU MERAH · LAUT TERUS", GREEN, s["t0"] + sd * 0.5))
        else: pills.append(("SEPI PENERANGAN · KELOK 23 BARU UJI COBA", RED, s["t0"] + sd * 0.72))
        pbar = (km / PANSELA.total, f"±{int(round(km))} km  ·  Pansela ±365 km", GREEN)
    elif k == "berhenti":
        pos = TENGAH.at(KM_WONOSARI)
        c1c = offset_center(pos[0], pos[1], 11.7, 120); c1 = (c1c[0], c1c[1], 11.7)
        prev = SCN[i - 1]; pk = PANSELA.at(KM_KELOK); pc = offset_center(pk[0], pk[1], 10.0, 120); c0 = (pc[0], pc[1], 10.0)
        cam = fly(c0, c1, lt / 2.0) if lt < 2.0 else (c1[0], c1[1], c1[2] + 0.1 * (lt - 2) / sd)
        routes.append((PANSELA, KM_KELOK, GREEN, False)); routes.append((TENGAH, KM_WONOSARI, ORANGE, False))
        rider = (pos, KM_WONOSARI)
        pins.append((P["WONOSARI"], "WONOSARI", s["t0"] + 1.6, RED))
        n = (lt > 2.5) + (lt > 4.6) + (lt > 6.4)
        card = ("check", ("ISTIRAHAT DI WONOSARI", ["Isi bensin penuh", "Makan dulu", "Cek ramalan cuaca"], n), s["t0"] + 1.8)
        title = [("WAJIB BERHENTI!", YELLOW, 76)]
        if lt > 8.0: pills.append(("±25 KM LAGI KE PANTAI DRINI", ORANGE, s["t0"] + 8.0))
        pbar = (KM_WONOSARI / TENGAH.total, f"±{int(round(KM_WONOSARI))} km  ·  {int(round(TENGAH.total - KM_WONOSARI))} km lagi", ORANGE)
    elif k == "tiba":
        km = lerp(KM_WONOSARI, TENGAH.total, ease(lt / 3.2)); pos = TENGAH.at(km)
        zz = lerp(11.7, 13.4, ease(lt / 3.4))
        cc = offset_center(pos[0], pos[1], zz, 120); cam = (cc[0], cc[1], zz)
        routes.append((TENGAH, km, ORANGE, False)); rider = (pos, km)
        pins.append((P["PANTAI DRINI"], "PANTAI DRINI", s["t0"] + 3.0, RED))
        card = ("photo", ("photos/drini_1.jpg", "Foto: Lany pirna / Wikimedia Commons · CC BY-SA 4.0"), s["t0"] + 3.0)
        title = [("TIBA DI PANTAI DRINI!", YELLOW, 74)]
        if lt > 3.2: pills.append(("PASIR PUTIH · PULAU KARANG · JEMBATAN Rp3RB", GREEN, s["t0"] + 3.2))
        pbar = (km / TENGAH.total, f"±{int(round(km))} km  ·  sampai!" if km > TENGAH.total - 0.5 else f"±{int(round(km))} km", ORANGE)
    elif k == "aman":
        d = P["PANTAI DRINI"]; cc = offset_center(d[0], d[1], 13.4 - 0.2 * u, 120); cam = (cc[0], cc[1], 13.4 - 0.2 * u)
        routes.append((TENGAH, TENGAH.total, ORANGE, False))
        pins.append((P["PANTAI DRINI"], "PANTAI DRINI", s["t0"] - 5, RED))
        card = ("photo", ("photos/drini_6.jpg", "Foto: Fitri Penyalai / Wikimedia Commons · CC BY-SA 4.0", 920, 470), s["t0"] + 0.2)
        title = [("AMAN NGGAK?", YELLOW, 84)]
        items = ["Berangkat pagi, sebelum hujan sore", "Jangan berenang ke tengah", "Ikuti arahan petugas SAR", "Cek peringatan gelombang tinggi"]
        n = (lt > 2.0) + (lt > 5.0) + (lt > 7.6) + (lt > 9.6)
        big.append(("checks", items, n))
    elif k == "biaya":
        c0p = P["PANTAI DRINI"]; cc = offset_center(c0p[0], c0p[1], 13.2, 120); c0 = (cc[0], cc[1], 13.2)
        c1 = (C_ALL[0], C_ALL[1] - 0.55, Z_ALL - 0.15)
        cam = lerp_cam(c0, c1, lt / 2.2)
        routes.append((TENGAH, TENGAH.total, ORANGE, False))
        pins += [(P["CIAMIS"], "CIAMIS", s["t0"] + 1.5, RED), (P["PANTAI DRINI"], "PANTAI DRINI", s["t0"] - 5, RED)]
        rows = [("Bensin PP (±720 km)", "Rp145rb"), ("Tiket pantai Gunungkidul", "Rp25rb"), ("Jembatan pulau karang", "Rp3rb"), ("Makan + inap 2H1M", "Rp390rb")]
        n = (lt > 1.2) + (lt > 7.0) + (lt > 9.2) + (lt > 11.0)
        big.append(("receipt", rows, n, lt > 14.0))
        if lt > 19.0: pills.append(("LIBUR AKHIR TAHUN: BOOKING DARI JAUH HARI!", RED, s["t0"] + 19.0))
        title = [("HABIS BERAPA?", YELLOW, 80)] if lt < 14.0 else [("± Rp560 RIBUAN!", YELLOW, 86)]
    elif k == "penutup":
        cam = (C_ALL[0], C_ALL[1] - 0.3, Z_ALL - 0.05 + 0.1 * u)
        routes += [(TENGAH, TENGAH.total, ORANGE, False), (PANSELA, PANSELA.total, GREEN, False)]
        pins += [(P["CIAMIS"], "CIAMIS", s["t0"] - 5, RED), (P["PANTAI DRINI"], "PANTAI DRINI", s["t0"] - 5, RED)]
        if lt < 4.2:
            title = [("TIM JALUR TENGAH", ORANGE, 66), ("ATAU PANSELA?", GREEN, 84)]
        else:
            title = [("FOLLOW", WHITE, 70), ("LEWAT SINI AJAH", YELLOW, 92)]
            pills.append(("@lewatsiniajah", BLUE, s["t0"] + 4.2))

    # ------------------------------------------------ compose
    img = sample_map(cam[0], cam[1], cam[2]).convert("RGBA")
    img.alpha_composite(vignette())
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    for r, km, col, ghost in routes:
        if ghost: draw_route(ctx, r, cam, r.total, WHITE, ghost=True)
        elif km > 0.2: draw_route(ctx, r, cam, km, col)
    pin_pos = []
    for ll, lab, ta, col in pins:
        x, y = proj(ll, cam); sc = back_out(appear(t, ta, 0.4))
        if -100 < x < W + 100 and -100 < y < H + 100:
            draw_pin(ctx, x, y, sc, col); pin_pos.append((x, y, lab, sc, col))
    if rider:
        x, y = proj(rider[0], cam); draw_rider(ctx, x, y, t)
    over = cairo_to_pil(surf); img.alpha_composite(over)
    for x, y, lab, sc, col in pin_pos:
        if sc > 0.3:
            li = pin_label(lab, col if col != RED else RED); paste_center(img, li, x, y - 92, alpha=clamp(sc))
    if rider:
        x, y = proj(rider[0], cam); paste_center(img, km_label(rider[1]), x, y + 58)

    # card
    if card:
        typ, data, ta = card; a = ease_out(appear(t, ta, 0.45)); sc = 0.9 + 0.1 * a
        ci = photo_card(*data) if typ == "photo" else check_card(data[0], data[1], n_show=data[2])
        paste_center(img, ci, W / 2, (420 if k == "aman" else CARD_Y) + (1 - a) * -40, alpha=a, scale=sc if a < 1 else 1.0)
    for b in big:
        if b[0] == "checks":
            ci = check_card("SYARATNYA", b[1], n_show=b[2], accent=GREEN)
            paste_center(img, ci, W / 2, 1130)
        elif b[0] == "receipt":
            ri = receipt_card(b[1], "± Rp560rb", b[2], b[3])
            a = ease_out(appear(t, s["t0"] + 0.8, 0.5)); paste_center(img, ri, W / 2, 640 + (1 - a) * 60, alpha=a)

    # title (wipe-in)
    if title:
        ta = s["t0"] + 0.15
        if k == "penutup" and lt >= 4.2: ta = s["t0"] + 4.2
        if k == "biaya" and lt >= 14.0: ta = s["t0"] + 14.0
        ty = TITLE_Y
        if k in ("hook",): ty = 300
        if k == "aman": ty = 800
        if k == "biaya": ty = 1215
        if k == "penutup": ty = 330
        yy = ty
        for j, (txt, col, sz) in enumerate(title):
            ti = text_img(txt, F_TITLE, sz, color=col, stroke=1, stroke_color=(20, 20, 20))
            f = clamp((t - ta - 0.18 * j) / 0.55)
            if f > 0:
                if f < 1:
                    w = int(ti.width * f); part = ti.crop((0, 0, max(1, w), ti.height))
                    img.alpha_composite(part, (int(W / 2 - ti.width / 2), int(yy - ti.height / 2)))
                else:
                    img.alpha_composite(ti, (int(W / 2 - ti.width / 2), int(yy - ti.height / 2)))
            yy += ti.height * 0.78
        title_bottom = yy
    # pills
    py = PILL_Y
    if k == "hook": py = 470
    if k == "aman": py = 1460
    if k == "biaya": py = 1330
    if k == "penutup": py = 560
    for txt, col, ta in pills[-1:]:
        pi = pill_img(txt, col, size=30 if len(txt) < 40 else 26)
        a = back_out(appear(t, ta, 0.35)); paste_center(img, pi, W / 2, py, alpha=clamp(a * 1.2), scale=0.85 + 0.15 * clamp(a))
    # progress bar
    if pbar: progress_bar(img, *pbar)
    # subtitle
    for a_, b_, c in s["subs"]:
        if a_ <= t < b_ + 0.05:
            li = rich_line(sub_parts(c), size=46)
            if li.width > W - 40: li = li.resize((W - 40, int(li.height * (W - 40) / li.width)), Image.BILINEAR)
            paste_center(img, li, W / 2, SUB_Y if k not in ("aman",) else 1600)
            break
    # watermark + attribution
    wm = text_img("@lewatsiniajah", F_SEMI, 26, color=(255, 255, 255), shadow=True)
    paste_center(img, wm, W - wm.width / 2 - 20, 70, alpha=0.75)
    at = text_img("Citra © EOX Sentinel-2 cloudless 2016 (CC BY 4.0) · Rute © kontributor OpenStreetMap (ODbL) · Ilustrasi peta, bukan skala", F_SEMI, 16, color=(220, 220, 220), shadow=True)
    paste_center(img, at, W / 2, 1890, alpha=0.8)
    # global fades
    fade = min(clamp(t / 0.4), clamp((TOTAL - t) / 0.8))
    rgb = img.convert("RGB")
    if fade < 1: rgb = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), rgb, fade)
    return rgb

# ---------------------------------------------------------------- main
if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "info":
        print(json.dumps([(s["key"], round(s["t0"], 2), round(s["end"], 2)) for s in SCN])); print("TOTAL", TOTAL, "Z_ALL", Z_ALL)
        print("KM_WONOSARI", KM_WONOSARI, "TENGAH", TENGAH.total, "PANSELA", PANSELA.total, "KM_KELOK", KM_KELOK)
    elif mode == "still":
        for tt in sys.argv[3:]:
            render(float(tt)).save(os.path.join(sys.argv[2], f"still_{float(tt):06.1f}.jpg"), quality=88)
    elif mode == "seg":
        f0, f1, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for fr in range(f0, f1):
            p.stdin.write(render(fr / FPS).tobytes())
        p.stdin.close(); p.wait()
