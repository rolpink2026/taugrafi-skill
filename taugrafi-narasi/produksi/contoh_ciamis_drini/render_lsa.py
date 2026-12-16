#!/usr/bin/env python3
"""v2: richer 'Lewat Sini Ajah' style render (photos, stickers, signs, presenter, sfx)."""
import math, os, sys, json, subprocess, random
import numpy as np
import cairo
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import render_base as R
from render_base import (W, H, FPS, F_TITLE, F_BOLD, F_SEMI, YELLOW, RED, WHITE, ORANGE, GREEN, BLUE,
                    clamp, ease, ease_out, back_out, lerp, font, text_img, rich_line, sub_parts, paste_center,
                    cairo_to_pil, rounded_rect, pill_img, TENGAH, PANSELA, P, KM_WONOSARI, KM_KELOK, C_ALL, Z_ALL,
                    offset_center, lerp_cam, fly, proj, draw_pin, pin_label, draw_rider, km_label, progress_bar, appear)

BASE = R.BASE
SCN = R.SCN; TOTAL = R.TOTAL
def S(key): return next(s for s in SCN if s["key"] == key)

# ------------------------------------------------------------------ assets
_img = {}
def img(name):
    if name not in _img:
        p = os.path.join(BASE, name)
        _img[name] = Image.open(p).convert("RGBA" if name.endswith("_rgba.png") else "RGB")
    return _img[name]

def cover(im, w, h, zoom=1.0, fx=0.5, fy=0.5):
    """crop im to aspect w/h (cover), apply zoom about focal point, resize to w,h."""
    r = max(w / im.width, h / im.height) * zoom
    cw, ch = w / r, h / r
    x0 = clamp((im.width - cw) * fx, 0, im.width - cw); y0 = clamp((im.height - ch) * fy, 0, im.height - ch)
    return im.transform((w, h), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BILINEAR)

def full_photo(name, lt, dur, z0=1.0, z1=1.10, fx=0.5, fy=0.5, dark=0.0):
    im = cover(img(name), W, H, lerp(z0, z1, clamp(lt / max(0.1, dur))), fx, fy)
    if dark > 0: im = ImageEnhance.Brightness(im).enhance(1 - dark)
    return im.convert("RGBA")

# ------------------------------------------------------------------ graphics
_c = {}
def cache(key, fn):
    if key not in _c: _c[key] = fn()
    return _c[key]

def badge_icon(ctx, kind, x, y, s):
    """draw simple white glyph centered at x,y of size s."""
    ctx.save(); ctx.translate(x, y); ctx.set_source_rgb(1, 1, 1); ctx.set_line_width(s * 0.11)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    if kind == "wrench":
        ctx.rotate(-0.8); ctx.rectangle(-s * 0.08, -s * 0.05, s * 0.16, s * 0.42); ctx.fill()
        ctx.arc(0, -s * 0.2, s * 0.17, 0, 2 * math.pi); ctx.fill(); ctx.set_source_rgba(0, 0, 0, 0)
        ctx.set_operator(cairo.OPERATOR_CLEAR); ctx.rectangle(-s * 0.06, -s * 0.42, s * 0.12, s * 0.2); ctx.fill()
    elif kind == "rain":
        ctx.arc(0, -s * 0.05, s * 0.3, math.pi, 2 * math.pi); ctx.close_path(); ctx.fill()
        ctx.move_to(0, -s * 0.05); ctx.line_to(0, s * 0.28); ctx.arc_negative(-s * 0.08, s * 0.28, s * 0.08, 0, math.pi); ctx.stroke()
    elif kind == "truck":
        ctx.rectangle(-s * 0.36, -s * 0.18, s * 0.46, s * 0.3); ctx.fill(); ctx.rectangle(s * 0.12, -s * 0.06, s * 0.22, s * 0.18); ctx.fill()
        for xx in (-s * 0.2, s * 0.2): ctx.arc(xx, s * 0.18, s * 0.08, 0, 2 * math.pi); ctx.fill()
    elif kind == "wave":
        for k in range(2):
            yy = -s * 0.08 + k * s * 0.22; ctx.move_to(-s * 0.35, yy)
            ctx.curve_to(-s * 0.2, yy - s * 0.15, -s * 0.05, yy + s * 0.15, s * 0.1, yy); ctx.curve_to(s * 0.2, yy - s * 0.12, s * 0.3, yy + s * 0.1, s * 0.36, yy); ctx.stroke()
    elif kind == "road":
        ctx.move_to(-s * 0.15, -s * 0.35); ctx.line_to(-s * 0.32, s * 0.35); ctx.stroke(); ctx.move_to(s * 0.15, -s * 0.35); ctx.line_to(s * 0.32, s * 0.35); ctx.stroke()
        for k in range(3): ctx.move_to(0, -s * 0.3 + k * s * 0.24); ctx.line_to(0, -s * 0.2 + k * s * 0.24); ctx.stroke()
    elif kind == "food":
        ctx.move_to(-s * 0.18, -s * 0.35); ctx.line_to(-s * 0.18, s * 0.35); ctx.stroke()
        for xx in (-s * 0.28, -s * 0.08): ctx.move_to(xx, -s * 0.35); ctx.line_to(xx, -s * 0.12); ctx.stroke()
        ctx.move_to(s * 0.2, -s * 0.35); ctx.curve_to(s * 0.38, -s * 0.2, s * 0.32, 0, s * 0.2, s * 0.02); ctx.line_to(s * 0.2, s * 0.35); ctx.stroke()
    elif kind == "pin":
        ctx.move_to(0, s * 0.38); ctx.curve_to(-s * 0.36, -s * 0.02, -s * 0.3, -s * 0.38, 0, -s * 0.38); ctx.curve_to(s * 0.3, -s * 0.38, s * 0.36, -s * 0.02, 0, s * 0.38); ctx.fill()
        ctx.set_operator(cairo.OPERATOR_CLEAR); ctx.arc(0, -s * 0.12, s * 0.11, 0, 2 * math.pi); ctx.fill()
    elif kind == "warn":
        ctx.move_to(0, -s * 0.32); ctx.line_to(0, s * 0.1); ctx.stroke(); ctx.arc(0, s * 0.28, s * 0.06, 0, 2 * math.pi); ctx.fill()
    ctx.restore()

def card_chrome(w, h, title, sub, icon, icon_color, credit):
    def make():
        B = 12; Rr = 30; pad = 40
        cw, ch = w + B * 2, h + B * 2
        Wc, Hc = cw + pad * 2, ch + pad * 2 + 70
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, Wc, Hc); ctx = cairo.Context(surf)
        ctx.set_source_rgba(0, 0, 0, 0.45); rounded_rect(ctx, pad + 6, pad + 14, cw, ch, Rr + B); ctx.fill()
        im = cairo_to_pil(surf).filter(ImageFilter.GaussianBlur(14))
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, Wc, Hc); ctx = cairo.Context(surf)
        ctx.set_source_rgb(1, 1, 1); rounded_rect(ctx, pad, pad, cw, ch, Rr + B); ctx.fill()
        ctx.set_operator(cairo.OPERATOR_CLEAR); rounded_rect(ctx, pad + B, pad + B, w, h, Rr); ctx.fill(); ctx.set_operator(cairo.OPERATOR_OVER)
        if icon:
            bs = 96; bx, by = pad - 14, pad - 14
            ctx.set_source_rgba(0, 0, 0, 0.35); rounded_rect(ctx, bx + 4, by + 6, bs, bs, 22); ctx.fill()
            ctx.set_source_rgb(*[c / 255 for c in icon_color]); rounded_rect(ctx, bx, by, bs, bs, 22); ctx.fill()
            ctx.set_source_rgb(1, 1, 1); ctx.set_line_width(5); rounded_rect(ctx, bx, by, bs, bs, 22); ctx.stroke()
            badge_icon(ctx, icon, bx + bs / 2, by + bs / 2, bs * 0.8)
        frame = Image.alpha_composite(im, cairo_to_pil(surf))
        hole = Image.new("L", (Wc, Hc), 0); ImageDraw.Draw(hole).rounded_rectangle((pad + B, pad + B, pad + B + w, pad + B + h), Rr, fill=255)
        # title label (white box, black text) overlapping bottom-left of photo
        if title:
            f = font(F_BOLD, 44); fs = font(F_SEMI, 28)
            tw = max(f.getlength(title), fs.getlength(sub) if sub else 0)
            lab = Image.new("RGBA", (int(tw + 60), 130 if sub else 86), (0, 0, 0, 0)); d = ImageDraw.Draw(lab)
            d.rounded_rectangle((4, 8, lab.width - 2, lab.height - 2), 16, fill=(0, 0, 0, 110))
            d.rounded_rectangle((0, 0, lab.width - 6, lab.height - 10), 16, fill=(255, 255, 255, 255))
            d.rectangle((0, 0, 12, lab.height - 10), fill=icon_color + (255,))
            d.text((30, 10), title, font=f, fill=(20, 20, 20, 255))
            if sub: d.text((30, 70), sub, font=fs, fill=(90, 90, 90, 255))
            frame.alpha_composite(lab, (pad + 30, pad + B + h - lab.height + 40))
        if credit:
            ct = text_img(credit, F_SEMI, 20, color=(235, 235, 235), shadow=True)
            frame.alpha_composite(ct, (int(Wc / 2 - ct.width / 2), pad + ch + 26))
        return frame, hole, (pad + B, pad + B)
    return cache(("chrome", w, h, title, sub, icon, icon_color, credit), make)

def photo_card(name, lt, w, h, title, sub, icon, icon_color, credit=None, zoom=(1.0, 1.08), dur=8.0, fx=0.5, fy=0.5):
    frame, hole, (ox, oy) = card_chrome(w, h, title, sub, icon, icon_color, credit)
    ph = cover(img(name), w, h, lerp(zoom[0], zoom[1], clamp(lt / dur)), fx, fy).convert("RGBA")
    out = Image.new("RGBA", frame.size, (0, 0, 0, 0)); out.paste(ph, (ox, oy), hole.crop((ox, oy, ox + w, oy + h)))
    out.alpha_composite(frame)
    return out

def rotate_rgba(im, deg):
    return im.rotate(deg, resample=Image.BICUBIC, expand=True)

def stamp(text, color, size=64):
    def make():
        f = font(F_BOLD, size); tw = f.getlength(text); asc, desc = f.getmetrics()
        w, h = int(tw + 70), int(asc + desc + 40)
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w + 20, h + 20); ctx = cairo.Context(surf)
        c = [v / 255 for v in color]
        ctx.set_source_rgba(1, 1, 1, 0.92); rounded_rect(ctx, 10, 10, w, h, 14); ctx.fill()
        ctx.set_source_rgb(*c); ctx.set_line_width(8); rounded_rect(ctx, 14, 14, w - 8, h - 8, 12); ctx.stroke()
        ctx.set_line_width(3); rounded_rect(ctx, 24, 24, w - 28, h - 28, 8); ctx.stroke()
        im = cairo_to_pil(surf); d = ImageDraw.Draw(im)
        d.text((10 + 35, 10 + 18), text, font=f, fill=color + (255,))
        # grunge: random transparent specks
        rnd = random.Random(hash(text) & 0xffff); a = im.getchannel("A"); da = ImageDraw.Draw(a)
        for _ in range(60):
            x, y = rnd.randint(0, im.width), rnd.randint(0, im.height); r = rnd.randint(1, 4); da.ellipse((x - r, y - r, x + r, y + r), fill=0)
        im.putalpha(a)
        return rotate_rgba(im, -8)
    return cache(("stamp", text, color, size), make)

def price_tag(top, big, color=(30, 130, 70)):
    def make():
        w, h = 250, 230
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w + 40, h + 120); ctx = cairo.Context(surf)
        ctx.set_source_rgb(0.2, 0.2, 0.2); ctx.set_line_width(4); ctx.move_to(w / 2 + 20, 0); ctx.line_to(w / 2 + 20, 70); ctx.stroke()
        x0, y0 = 20, 60
        ctx.move_to(x0 + w / 2, y0); ctx.line_to(x0 + w, y0 + 50); ctx.line_to(x0 + w, y0 + h); ctx.line_to(x0, y0 + h); ctx.line_to(x0, y0 + 50); ctx.close_path()
        ctx.set_source_rgba(0, 0, 0, 0.3); ctx.save(); ctx.translate(5, 8); ctx.fill_preserve(); ctx.restore(); ctx.new_path()
        ctx.move_to(x0 + w / 2, y0); ctx.line_to(x0 + w, y0 + 50); ctx.line_to(x0 + w, y0 + h); ctx.line_to(x0, y0 + h); ctx.line_to(x0, y0 + 50); ctx.close_path()
        ctx.set_source_rgb(1, 1, 1); ctx.fill_preserve(); ctx.set_source_rgb(*[c / 255 for c in color]); ctx.set_line_width(8); ctx.stroke()
        ctx.set_source_rgb(0.2, 0.2, 0.2); ctx.arc(x0 + w / 2, y0 + 34, 9, 0, 2 * math.pi); ctx.fill()
        im = cairo_to_pil(surf); d = ImageDraw.Draw(im)
        fb = font(F_BOLD, 88 if len(big) <= 3 else 66); fs = font(F_BOLD, 30)
        bw = fb.getlength(big); d.text((x0 + w / 2 - bw / 2, y0 + 60), big, font=fb, fill=color + (255,), features=["lnum"])
        sw = fs.getlength(top); d.text((x0 + w / 2 - sw / 2, y0 + h - 52), top, font=fs, fill=color + (255,))
        return im
    return cache(("tag", top, big, color), make)

def starburst(l1, l2):
    def make():
        Rr = 250; n = 18
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 2 * Rr + 40, 2 * Rr + 40); ctx = cairo.Context(surf); cx = cy = Rr + 20
        def path(rr, off=0):
            for i in range(n * 2):
                a = math.pi * i / n; r = rr if i % 2 == 0 else rr * 0.78
                x, y = cx + off + r * math.cos(a), cy + off + r * math.sin(a)
                (ctx.move_to if i == 0 else ctx.line_to)(x, y)
            ctx.close_path()
        path(Rr - 10, 8); ctx.set_source_rgba(0, 0, 0, 0.35); ctx.fill()
        path(Rr - 10); ctx.set_source_rgb(1, 0.85, 0.15); ctx.fill_preserve(); ctx.set_source_rgb(0.85, 0.15, 0.12); ctx.set_line_width(10); ctx.stroke()
        im = cairo_to_pil(surf); d = ImageDraw.Draw(im)
        for txt, sz, yy in ((l1, 56, cy - 80), (l2, 92, cy - 20)):
            f = font(F_BOLD, sz); tw = f.getlength(txt, features=["lnum"])
            d.text((cx - tw / 2, yy), txt, font=f, fill=(200, 25, 20, 255), stroke_width=3, stroke_fill=(255, 255, 255, 255), features=["lnum"])
        return rotate_rgba(im, -10)
    return cache(("burst", l1, l2), make)

def road_sign(kind, main, sub="", dist=""):
    """kind: green (highway, arrow up), blue (arrow right), warn (yellow diamond)."""
    def make():
        if kind == "warn":
            s = 300
            surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, s + 40, s + 40); ctx = cairo.Context(surf); c = (s + 40) / 2
            def dia(o=0):
                ctx.move_to(c + o, 20 + o); ctx.line_to(s + 20 + o, c + o); ctx.line_to(c + o, s + 20 + o); ctx.line_to(20 + o, c + o); ctx.close_path()
            dia(6); ctx.set_source_rgba(0, 0, 0, 0.35); ctx.fill()
            dia(); ctx.set_source_rgb(1, 0.8, 0.1); ctx.fill_preserve(); ctx.set_source_rgb(0.1, 0.1, 0.1); ctx.set_line_width(12); ctx.stroke()
            badge_icon_dark(ctx, c, c - 20, 150)
            im = cairo_to_pil(surf)
            lab = pill_img(main, (25, 25, 25), size=30, text_color=(255, 214, 60))
            out = Image.new("RGBA", (max(im.width, lab.width) + 20, im.height + lab.height), (0, 0, 0, 0))
            out.alpha_composite(im, ((out.width - im.width) // 2, 0)); out.alpha_composite(lab, ((out.width - lab.width) // 2, im.height - 40))
            return out
        col = (0.05, 0.45, 0.25) if kind == "green" else (0.1, 0.3, 0.75)
        fm = font(F_BOLD, 48); fs = font(F_SEMI, 28)
        w = int(max(fm.getlength(main), fs.getlength(sub)) + 230); h = 170
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w + 30, h + 30); ctx = cairo.Context(surf)
        ctx.set_source_rgba(0, 0, 0, 0.35); rounded_rect(ctx, 16, 20, w, h, 22); ctx.fill()
        ctx.set_source_rgb(*col); rounded_rect(ctx, 10, 10, w, h, 22); ctx.fill()
        ctx.set_source_rgb(1, 1, 1); ctx.set_line_width(6); rounded_rect(ctx, 20, 20, w - 20, h - 20, 16); ctx.stroke()
        # arrow
        ctx.save(); ctx.translate(85, 95)
        if kind == "blue": ctx.rotate(math.pi / 2)
        ctx.move_to(0, -48); ctx.line_to(34, -8); ctx.line_to(12, -8); ctx.line_to(12, 46); ctx.line_to(-12, 46); ctx.line_to(-12, -8); ctx.line_to(-34, -8); ctx.close_path(); ctx.fill(); ctx.restore()
        im = cairo_to_pil(surf); d = ImageDraw.Draw(im)
        d.text((150, 38), main, font=fm, fill=(255, 255, 255, 255)); d.text((152, 104), sub, font=fs, fill=(230, 240, 235, 255))
        if dist:
            fd = font(F_BOLD, 34); dw = fd.getlength(dist)
            d.rounded_rectangle((w - dw - 40, 40, w - 6, 100), 10, fill=(255, 255, 255, 255)); d.text((w - dw - 24, 46), dist, font=fd, fill=(20, 80, 50, 255))
        return im
    return cache(("sign", kind, main, sub, dist), make)

def badge_icon_dark(ctx, x, y, s):
    ctx.save(); ctx.set_source_rgb(0.1, 0.1, 0.1)
    ctx.rectangle(x - s * 0.06, y - s * 0.4, s * 0.12, s * 0.5); ctx.fill(); ctx.arc(x, y + s * 0.28, s * 0.08, 0, 2 * math.pi); ctx.fill(); ctx.restore()

def headline(txt, color=WHITE, size=110, stroke=10):
    def make():
        f = font(F_BOLD, size); l, t, r, b = f.getbbox(txt, stroke_width=stroke, features=["lnum"])
        im = Image.new("RGBA", (r - l + 60, b - t + 60), (0, 0, 0, 0))
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((30 - l + 6, 30 - t + 10), txt, font=f, fill=(0, 0, 0, 200), stroke_width=stroke, stroke_fill=(0, 0, 0, 200), features=["lnum"])
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(4)))
        ImageDraw.Draw(im).text((30 - l, 30 - t), txt, font=f, fill=color + (255,), stroke_width=stroke, stroke_fill=(15, 15, 15, 255), features=["lnum"])
        return im
    return cache(("head", txt, color, size, stroke), make)

def presenter(name, h=760):
    return cache(("pres", name, h), lambda: (lambda im: im.resize((int(im.width * h / im.height), h), Image.LANCZOS))(img(f"ai/{name}_rgba.png")))

def place_presenter(dst, name, t, t_in, x, h=760, t_out=None):
    a = appear(t, t_in, 0.45)
    if a <= 0: return
    if t_out is not None:
        o = clamp((t - t_out) / 0.3)
        if o >= 1: return
    else: o = 0
    im = presenter(name, h); bob = 6 * math.sin((t - t_in) * 2.2)
    y = H - im.height + 40 + (1 - back_out(a)) * 500 + o * 600 + bob
    dst.alpha_composite(im, (int(x - im.width / 2), int(y)))

def pop(dst, im, cx, cy, t, t_in, t_out=None, wobble=0.0):
    a = appear(t, t_in, 0.32)
    if a <= 0: return
    sc = back_out(a) if a < 1 else 1.0
    if t_out is not None and t > t_out:
        o = clamp((t - t_out) / 0.25); sc *= (1 - o)
        if sc <= 0.02: return
    if wobble: im = rotate_rgba(im, wobble * math.sin((t - t_in) * 3))
    paste_center(dst, im, cx, cy, scale=max(0.02, sc * (1.25 - 0.25 * min(1, a * 1.5)) if a < 1 else sc))

def rain(dst, t, strength=1.0):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    rnd = random.Random(7); ctx.set_line_width(2.2)
    for i in range(160):
        x0 = rnd.uniform(-200, W); y0 = rnd.uniform(0, H); sp = rnd.uniform(1400, 2200); ln = rnd.uniform(30, 70)
        y = (y0 + t * sp) % (H + 200) - 100; x = x0 + (y + 100) * 0.18
        ctx.set_source_rgba(0.85, 0.9, 1, 0.22 * strength); ctx.move_to(x, y); ctx.line_to(x + ln * 0.18, y + ln); ctx.stroke()
    dst.alpha_composite(cairo_to_pil(surf))

def confetti(dst, t, t0):
    lt = t - t0
    if lt < 0 or lt > 3.5: return
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf); rnd = random.Random(11)
    cols = [(1, .82, .2), (.9, .25, .3), (.2, .75, .45), (.25, .55, 1), (1, 1, 1), (1, .5, .8)]
    for i in range(140):
        vx = rnd.uniform(-650, 650); vy = rnd.uniform(-1700, -700); x0 = W / 2 + rnd.uniform(-120, 120); y0 = H * 0.55
        x = x0 + vx * lt; y = y0 + vy * lt + 1300 * lt * lt; rot = rnd.uniform(0, 6) + lt * rnd.uniform(-8, 8)
        ctx.save(); ctx.translate(x, y); ctx.rotate(rot); c = cols[i % len(cols)]
        ctx.set_source_rgba(*c, clamp(1.6 - lt / 2.5)); ctx.rectangle(-9, -5, 18, 10); ctx.fill(); ctx.restore()
    dst.alpha_composite(cairo_to_pil(surf))

def info_chips(dst, km, color):
    jam = km / 42.0; hh = int(jam); mm = int((jam - hh) * 60)
    rp = km / 50 * 10000
    items = [(f"{int(round(km))} km", color), (f"{hh}j {mm:02d}m", (255, 170, 40)), (f"bensin Rp{int(round(rp / 1000))}rb", (90, 200, 255))]
    f = font(F_BOLD, 28); xs = []; total = 0
    for txt, c in items: w = f.getlength(txt) + 62; xs.append(w); total += w + 14
    x = W / 2 - total / 2; y = 1585
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, 80); ctx = cairo.Context(surf)
    for (txt, c), w in zip(items, xs):
        ctx.set_source_rgba(0.03, 0.07, 0.1, 0.85); rounded_rect(ctx, x, 10, w, 56, 28); ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 0.85); ctx.set_line_width(2.5); rounded_rect(ctx, x, 10, w, 56, 28); ctx.stroke()
        ctx.set_source_rgb(*[v / 255 for v in c]); ctx.arc(x + 28, 38, 10, 0, 2 * math.pi); ctx.fill()
        x += w + 14
    im = cairo_to_pil(surf); d = ImageDraw.Draw(im); x = W / 2 - total / 2
    for (txt, c), w in zip(items, xs):
        d.text((x + 46, 20), txt, font=f, fill=(255, 255, 255, 255), features=["lnum"]); x += w + 14
    dst.alpha_composite(im, (0, y))

def town_labels(ctx_img, cam, names):
    for n in names:
        x, y = proj(P[n], cam)
        if 30 < x < W - 30 and 150 < y < H - 300:
            ti = text_img(n.title() if n not in ("JOGJA",) else "Jogja", F_SEMI, 24, color=(235, 240, 245), shadow=True)
            ctx_img.alpha_composite(ti, (int(x + 10), int(y - 4)))

def draw_glow_route(ctx, route, cam, km, color):
    if km <= 0.2: return
    lon, lat, z = cam; s = 2 ** z
    X = route.x0 * s - R.wx(lon, z) + W / 2; Y = route.y0 * s - R.wy(lat, z) + H / 2
    n = int(np.searchsorted(route.km, km))
    if n < 2: return
    step = max(1, int(len(X) / 3000 / max(0.25, 2 ** (z - 10))))
    idx = list(range(0, n, step)) + [n - 1]
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    for wdt, a in ((34, 0.10), (24, 0.16), (16, 0.25)):
        ctx.set_source_rgba(*[c / 255 for c in color], a); ctx.set_line_width(wdt)
        ctx.move_to(X[idx[0]], Y[idx[0]])
        for i in idx[1:]: ctx.line_to(X[i], Y[i])
        ctx.stroke()
    R.draw_route(ctx, route, cam, km, color)

def map_base(cam, routes, pins, rider, t, labels=(), dim=0.0):
    im = R.sample_map(cam[0], cam[1], cam[2]).convert("RGBA")
    im.alpha_composite(R.vignette())
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    for r, km, col, ghost in routes:
        if ghost: R.draw_route(ctx, r, cam, r.total, WHITE, ghost=True)
        else: draw_glow_route(ctx, r, cam, km, col)
    pp = []
    for ll, lab, ta, col in pins:
        x, y = proj(ll, cam); sc = back_out(appear(t, ta, 0.4))
        if -100 < x < W + 100 and -100 < y < H + 100: draw_pin(ctx, x, y, sc, col); pp.append((x, y, lab, sc, col))
    if rider: x, y = proj(rider[0], cam); draw_rider(ctx, x, y, t)
    im.alpha_composite(cairo_to_pil(surf))
    town_labels(im, cam, labels)
    for x, y, lab, sc, col in pp:
        if sc > 0.3: paste_center(im, pin_label(lab, col), x, y - 92, alpha=clamp(sc))
    if rider: x, y = proj(rider[0], cam); paste_center(im, km_label(rider[1]), x, y + 58)
    if dim > 0: im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * dim))))
    return im

def title_tg(dst, t, ta, lines, y):
    yy = y
    for j, (txt, col, sz) in enumerate(lines):
        ti = text_img(txt, F_TITLE, sz, color=col, stroke=1, stroke_color=(20, 20, 20))
        f = clamp((t - ta - 0.18 * j) / 0.5)
        if f > 0:
            part = ti if f >= 1 else ti.crop((0, 0, max(1, int(ti.width * f)), ti.height))
            dst.alpha_composite(part, (int(W / 2 - ti.width / 2), int(yy - ti.height / 2)))
        yy += ti.height * 0.78

def pill_at(dst, txt, col, t, ta, y, size=30):
    pi = pill_img(txt, col, size=size if len(txt) < 40 else 26)
    a = back_out(appear(t, ta, 0.35)); paste_center(dst, pi, W / 2, y, alpha=clamp(a * 1.2), scale=0.85 + 0.15 * clamp(a))

def subtitle(dst, t, s, y=1560):
    for a_, b_, c in s["subs"]:
        if a_ <= t < b_ + 0.05:
            li = rich_line(sub_parts(c), size=46)
            if li.width > W - 40: li = li.resize((W - 40, int(li.height * (W - 40) / li.width)), Image.BILINEAR)
            paste_center(dst, li, W / 2, y); return

LABELS_T = ["BANJAR", "MAJENANG", "WANGON", "KEBUMEN", "PURWOREJO", "JOGJA", "WONOSARI", "CILACAP", "KALIPUCANG", "PARANGTRITIS"]

# ------------------------------------------------------------------ scenes
def render(t):
    i, s = R.scene_at(t); k = s["key"]; t0 = s["t0"]; lt = t - t0; sd = s["end"] - t0; u = clamp(lt / sd)
    if k == "hook":
        if lt < 5.3:
            img_ = full_photo("ai/hook.png", lt, 5.3, 1.0, 1.12, 0.5, 0.35)
            g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
            for yy in range(0, 520, 4): gd.rectangle((0, yy, W, yy + 4), fill=(0, 0, 0, int(150 * (1 - yy / 520))))
            img_.alpha_composite(g)
            pop(img_, headline("CIAMIS – DRINI", WHITE, 96), W / 2, 210, t, t0 + 0.15)
            pop(img_, headline("NAIK MOTOR!", YELLOW, 104), W / 2, 330, t, t0 + 0.7)
            pop(img_, price_tag("BENSIN", "70rb"), 860, 700, t, t0 + 2.4, wobble=4)
            pop(img_, stamp("MUSIM HUJAN?!", (40, 110, 230), 58), W / 2, 1180, t, t0 + 4.0)
        else:
            lt2 = lt - 5.3
            cam = (C_ALL[0] + 0.03 * lt2 / 7, C_ALL[1], Z_ALL + 0.15 + 0.15 * lt2 / 7)
            routes = [(TENGAH, TENGAH.total * ease((lt2 - 0.2) / 3.0), ORANGE, False),
                      (PANSELA, PANSELA.total * ease((lt2 - 3.0) / 3.0), GREEN, False)]
            pins = [(P["CIAMIS"], "CIAMIS", t0 + 5.4, RED), (P["PANTAI DRINI"], "PANTAI DRINI", t0 + 5.7, RED)]
            img_ = map_base(cam, routes, pins, None, t, labels=["BANJAR", "KEBUMEN", "JOGJA", "CILACAP"])
            title_tg(img_, t, t0 + 5.5, [("LEWAT JALUR TENGAH", ORANGE, 62), ("ATAU PANSELA?", GREEN, 90)], 330)
            pill_at(img_, "± 360 km · ± 8–9 jam naik motor", BLUE, t, t0 + 6.4, 1300)
            if lt < 5.55:   # flash transition
                img_.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(255 * (1 - (lt - 5.3) / 0.25)))))
        subtitle(img_, t, s, 1560)
    elif k == "persiapan":
        cc = offset_center(P["CIAMIS"][0], P["CIAMIS"][1], 11.4, -60)
        img_ = map_base((cc[0], cc[1], 11.4 + 0.2 * u), [], [], None, t, dim=0.25)
        if lt < 6.6:
            c = photo_card("ai/s_servis.png", lt, 900, 600, "SERVIS DULU!", "cek kampas rem & ban", "wrench", (230, 90, 30), dur=6.6)
            a = ease_out(appear(t, t0 + 0.2, 0.45)); paste_center(img_, c, W / 2 + (1 - a) * 600, 520)
            pop(img_, stamp("WAJIB!", RED, 70), 860, 300, t, t0 + 2.6)
        else:
            c = photo_card("ai/s_jashujan.png", lt - 6.6, 900, 600, "JAS HUJAN DI JOK", "Desember: hujan siang–sore", "rain", (40, 110, 230), dur=6.6)
            a = ease_out(appear(t, t0 + 6.6, 0.45)); paste_center(img_, c, W / 2 - (1 - a) * 600, 520)
            rain(img_, t, clamp((lt - 7.0) / 1.0))
        title_tg(img_, t, t0 + 0.4, [("SEBELUM BERANGKAT", YELLOW, 66)], 1010)
        pill_at(img_, "LEBIH DARI 350 KM!", ORANGE, t, t0 + 1.2, 1105)
        place_presenter(img_, "cut_point", t, t0 + 1.0, 120, 500)
        subtitle(img_, t, s, 1560)
    elif k == "jalur1":
        km = R.rider_km_tengah(t, s, 0, KM_WONOSARI, a=0.12, b=0.95); pos = TENGAH.at(km)
        zz = 10.25 if lt > 2 else lerp(11.4, 10.25, ease(lt / 2)); cc = offset_center(pos[0], pos[1], zz, 120)
        pins = [(P["CIAMIS"], "CIAMIS", t0, RED)] + [(P[n], n, t0, RED) for n in R.PINS_TENGAH if km >= TENGAH.km_of(P[n]) - 6]
        img_ = map_base((cc[0], cc[1], zz), [(TENGAH, TENGAH.total, None, True), (TENGAH, km, ORANGE, False)], pins, (pos, km), t, labels=LABELS_T)
        if u < 0.15: title_tg(img_, t, t0 + 0.1, [("1. JALUR TENGAH", YELLOW, 80)], 1235)
        else: title_tg(img_, t, t0 + 0.1, [("1. JALUR TENGAH", YELLOW, 80)], 1235)
        if u < 0.55: pill_at(img_, "Banjar – Wangon – Kebumen – Jogja – Wonosari", ORANGE, t, t0 + 0.6, 1335)
        elif u < 0.78: pill_at(img_, "LEBAR · SPBU & BENGKEL BANYAK", GREEN, t, t0 + sd * 0.55, 1335)
        else: pill_at(img_, "BUS & TRUK BESAR · JELANG NATARU", RED, t, t0 + sd * 0.78, 1335)
        if 0.16 < u < 0.42: pop(img_, road_sign("green", "LURUS AJA", "arah Majenang · Wangon", "±80 km"), W / 2, 300, t, t0 + sd * 0.16, t0 + sd * 0.42)
        if 0.44 < u < 0.62: pop(img_, road_sign("blue", "MASUK JOGJA", "lalu naik ke Wonosari", ""), W / 2, 300, t, t0 + sd * 0.44, t0 + sd * 0.62)
        if u >= 0.76:
            c = photo_card("ai/s_tengah.png", lt - sd * 0.76, 820, 500, "RAMAI BUS & TRUK", "apalagi jelang libur akhir tahun", "truck", (200, 50, 40), dur=6)
            a = ease_out(appear(t, t0 + sd * 0.76, 0.4)); paste_center(img_, c, W / 2, 440 - (1 - a) * 500)
            pop(img_, stamp("HATI-HATI!", RED, 56), 820, 690, t, t0 + sd * 0.80)
        R.progress_bar(img_, km / KM_WONOSARI, f"±{int(round(km))} km  ·  {int(round(KM_WONOSARI - km))} km lagi ke Wonosari", ORANGE)
        info_chips(img_, km, ORANGE)
        subtitle(img_, t, s, 1470)
    elif k == "jalur2":
        km = lerp(0, KM_KELOK, ease((u - 0.12) / 0.8)); pos = PANSELA.at(km)
        prev_end = TENGAH.at(KM_WONOSARI); c_over = (C_ALL[0], C_ALL[1], Z_ALL + 0.15)
        cf = offset_center(pos[0], pos[1], 10.0, 120); c_follow = (cf[0], cf[1], 10.0)
        pw = offset_center(prev_end[0], prev_end[1], 10.25, 120); c_prev = (pw[0], pw[1], 10.25)
        cam = lerp_cam(c_prev, c_over, lt / 1.4) if lt < 1.4 else (lerp_cam(c_over, c_follow, (lt - 1.4) / 1.6) if lt < 3.0 else c_follow)
        pins = [(P[a], b, t0, RED) for a, b in R.PINS_PANSELA if km >= PANSELA.km_of(P[a]) - 6]
        if km >= KM_KELOK - 8: pins.append((P["KELOK 23"], "KELOK 23 · UJI COBA", t0, (230, 160, 0)))
        img_ = map_base(cam, [(TENGAH, KM_WONOSARI, ORANGE, False), (PANSELA, PANSELA.total, None, True), (PANSELA, km, GREEN, False)], pins, (pos, km), t, labels=LABELS_T)
        title_tg(img_, t, t0 + 0.1, [("2. PANSELA (PINGGIR LAUT)", YELLOW, 70)], 1235)
        if u < 0.45: pill_at(img_, "Kalipucang – Cilacap – Kabanaran – Parangtritis", GREEN, t, t0 + 0.6, 1335)
        elif u < 0.72: pill_at(img_, "MULUS · MINIM LAMPU MERAH · LAUT TERUS", GREEN, t, t0 + sd * 0.45, 1335)
        else: pill_at(img_, "SEPI PENERANGAN · KELOK 23 BARU UJI COBA", RED, t, t0 + sd * 0.72, 1335)
        if 0.45 <= u < 0.70:
            c = photo_card("ai/s_pansela.png", lt - sd * 0.45, 820, 500, "PEMANDANGAN LAUT", "aspal mulus, minim lampu merah", "wave", (30, 150, 90), dur=7)
            a = ease_out(appear(t, t0 + sd * 0.45, 0.4)); paste_center(img_, c, W / 2, 440 - (1 - a) * 500)
            pop(img_, stamp("MULUS!", (30, 150, 90), 60), 830, 690, t, t0 + sd * 0.5)
        if 0.70 <= u < 0.82:
            pop(img_, road_sign("warn", "SEPI PENERANGAN MALAM"), W / 2, 380, t, t0 + sd * 0.70, t0 + sd * 0.82)
        if u >= 0.82:
            c = photo_card("ai/s_kelok.png", lt - sd * 0.82, 820, 500, "KELOK 23", "cek dulu sudah dibuka atau belum", "road", (230, 150, 0), dur=6)
            a = ease_out(appear(t, t0 + sd * 0.82, 0.4)); paste_center(img_, c, W / 2, 440 - (1 - a) * 500)
            pop(img_, stamp("UJI COBA", (230, 130, 0), 56), 830, 690, t, t0 + sd * 0.86)
        R.progress_bar(img_, km / PANSELA.total, f"±{int(round(km))} km  ·  Pansela ±365 km", GREEN)
        info_chips(img_, km, GREEN)
        subtitle(img_, t, s, 1470)
    elif k == "berhenti":
        pos = TENGAH.at(KM_WONOSARI); c1c = offset_center(pos[0], pos[1], 11.7, -60); c1 = (c1c[0], c1c[1], 11.7)
        pk = PANSELA.at(KM_KELOK); pc = offset_center(pk[0], pk[1], 10.0, 120); c0 = (pc[0], pc[1], 10.0)
        cam = fly(c0, c1, lt / 2.0) if lt < 2.0 else (c1[0], c1[1], c1[2] + 0.1 * (lt - 2) / sd)
        img_ = map_base(cam, [(PANSELA, KM_KELOK, GREEN, False), (TENGAH, KM_WONOSARI, ORANGE, False)],
                        [(P["WONOSARI"], "WONOSARI", t0 + 1.6, RED)], (pos, KM_WONOSARI), t, labels=["JOGJA", "PANTAI DRINI"] if False else ["JOGJA"])
        c = photo_card("ai/s_warung.png", lt, 900, 600, "ISTIRAHAT DI WONOSARI", "isi bensin · makan · cek cuaca", "food", (230, 90, 30), dur=sd)
        a = ease_out(appear(t, t0 + 1.4, 0.45)); paste_center(img_, c, W / 2, 470 - (1 - a) * 600)
        rain(img_, t, 0.7)
        title_tg(img_, t, t0 + 2.0, [("WAJIB BERHENTI!", YELLOW, 80)], 1170)
        for j, (txt, tt) in enumerate((("✓ BENSIN PENUH", 2.6), ("✓ MAKAN", 4.6), ("✓ CEK CUACA", 6.4))):
            pi = pill_img(txt.replace("✓ ", ""), (30, 150, 90), size=28)
            pop(img_, pi, W / 2 + (j - 1) * 330, 1275, t, t0 + tt, t0 + 7.9)
        if lt > 8.0: pop(img_, road_sign("green", "PANTAI DRINI", "tinggal sedikit lagi", "25 km"), W / 2, 1310, t, t0 + 8.0)
        subtitle(img_, t, s, 1560)
    elif k == "tiba":
        if lt < 3.2:
            km = lerp(KM_WONOSARI, TENGAH.total, ease(lt / 3.0)); pos = TENGAH.at(km); zz = lerp(11.7, 13.3, ease(lt / 3.2))
            cc = offset_center(pos[0], pos[1], zz, 120)
            img_ = map_base((cc[0], cc[1], zz), [(TENGAH, km, ORANGE, False)], [(P["PANTAI DRINI"], "PANTAI DRINI", t0 + 2.0, RED)], (pos, km), t)
            R.progress_bar(img_, km / TENGAH.total, f"±{int(round(km))} km", ORANGE)
        else:
            lt2 = lt - 3.2
            name = "photos/drini_1.jpg" if lt2 < 6.0 else "photos/drini_3.jpg"
            img_ = full_photo(name, lt2 if lt2 < 6 else lt2 - 6, 6.5, 1.04, 1.14, 0.5, 0.5, dark=0.05)
            g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
            for yy in range(0, 560, 4): gd.rectangle((0, yy, W, yy + 4), fill=(0, 0, 0, int(140 * (1 - yy / 560))))
            for yy in range(H - 700, H, 4): gd.rectangle((0, yy, W, yy + 4), fill=(0, 0, 0, int(200 * ((yy - H + 700) / 700))))
            img_.alpha_composite(g)
            pop(img_, headline("SAMPAI!", YELLOW, 150, 12), W / 2, 300, t, t0 + 3.3)
            pop(img_, pill_img("PANTAI DRINI · GUNUNGKIDUL", (229, 57, 53), size=34), W / 2, 450, t, t0 + 3.6)
            confetti(img_, t, t0 + 3.3)
            pop(img_, price_tag("JEMBATAN", "3rb"), 850, 820, t, t0 + 7.4, wobble=4)
            if lt2 >= 6.0: pop(img_, stamp("PULAU KARANG", (30, 150, 90), 54), 330, 840, t, t0 + 9.4)
            place_presenter(img_, "cut_wave", t, t0 + 3.8, 120, 500)
            cr = "Foto: Lany pirna" if lt2 < 6 else "Foto: Fitri Penyalai"
            ct = text_img(cr + " / Wikimedia Commons · CC BY-SA 4.0", F_SEMI, 20, color=(235, 235, 235), shadow=True)
            img_.alpha_composite(ct, (W - ct.width - 10, 1850))
            if lt2 < 0.2: img_.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(255 * (1 - lt2 / 0.2)))))
        subtitle(img_, t, s, 1560)
    elif k == "aman":
        img_ = full_photo("ai/s_ombak.png", lt, sd, 1.0, 1.12, 0.5, 0.5, dark=0.25)
        shake = 0
        if 3.0 < lt < 3.5: shake = 14 * math.sin(lt * 90)
        if shake: img_ = img_.transform((W, H), Image.AFFINE, (1, 0, shake, 0, 1, 0), Image.BILINEAR)
        title_tg(img_, t, t0 + 0.1, [("AMAN NGGAK?", YELLOW, 100)], 230)
        pop(img_, road_sign("warn", "OMBAK SELATAN TINGGI!"), W / 2 + 230, 560, t, t0 + 2.6)
        items = ["Berangkat pagi, sebelum hujan sore", "Jangan berenang ke tengah", "Ikuti arahan petugas SAR", "Cek peringatan gelombang tinggi"]
        n = (lt > 1.4) + (lt > 3.6) + (lt > 6.4) + (lt > 9.0)
        if n: paste_center(img_, R.check_card("SYARATNYA", items, n_show=n, accent=GREEN), W / 2 + 60, 1110)
        place_presenter(img_, "cut_shock", t, t0 + 2.9, 105, 500)
        subtitle(img_, t, s, 1600)
    elif k == "biaya":
        img_ = map_base((C_ALL[0], C_ALL[1] - 0.55, Z_ALL - 0.15), [(TENGAH, TENGAH.total, ORANGE, False)],
                        [(P["CIAMIS"], "CIAMIS", t0 - 5, RED), (P["PANTAI DRINI"], "PANTAI DRINI", t0 - 5, RED)], None, t, dim=0.35)
        rows = [("Bensin PP (±720 km)", "Rp145rb"), ("Tiket pantai Gunungkidul", "Rp15rb"), ("Jembatan pulau karang", "Rp3rb"), ("Makan + inap 2H1M", "Rp390rb")]
        n = (lt > 1.2) + (lt > 7.0) + (lt > 9.2) + (lt > 11.0)
        ri = R.receipt_card(rows, "± Rp550rb", n, lt > 14.0)
        a = ease_out(appear(t, t0 + 0.5, 0.5)); paste_center(img_, rotate_rgba(ri, 1.5), W / 2, 560 + (1 - a) * 900)
        title_tg(img_, t, t0 + 0.1, [("HABIS BERAPA?", YELLOW, 84)], 150)
        if 11.0 < lt < 14.5:
            c = photo_card("ai/s_ikan.png", lt - 11, 520, 360, "IKAN BAKAR", "", "food", (230, 90, 30), dur=4)
            pop(img_, rotate_rgba(c, 5), 760, 1150, t, t0 + 11.0, t0 + 14.3)
        if lt > 14.0: pop(img_, starburst("TOTAL ±", "Rp550rb"), 720, 1170, t, t0 + 14.0)
        if lt > 19.0: pill_at(img_, "LIBUR AKHIR TAHUN: BOOKING DARI JAUH HARI!", RED, t, t0 + 19.0, 1440)
        place_presenter(img_, "cut_money", t, t0 + 1.5, 115, 500)
        subtitle(img_, t, s, 1560)
    elif k == "penutup":
        if lt < 4.3:
            img_ = Image.new("RGBA", (W, H), (0, 0, 0, 255))
            top = cover(img("ai/s_tengah.png"), W, H // 2 - 6, 1.0 + 0.04 * lt / 4.3).convert("RGBA")
            bot = cover(img("ai/s_pansela.png"), W, H // 2 - 6, 1.0 + 0.04 * lt / 4.3).convert("RGBA")
            a1 = ease_out(appear(t, t0, 0.35)); a2 = ease_out(appear(t, t0 + 0.25, 0.35))
            img_.alpha_composite(top, (int(-(1 - a1) * W), 0)); img_.alpha_composite(bot, (int((1 - a2) * W), H // 2 + 6))
            pop(img_, pill_img("TIM JALUR TENGAH", ORANGE, size=44), W / 2, 820, t, t0 + 0.5)
            pop(img_, pill_img("TIM PANSELA", (30, 150, 90), size=44), W / 2, 1100, t, t0 + 0.9)
            pop(img_, headline("VS", YELLOW, 130, 12), W / 2, H / 2, t, t0 + 0.7, wobble=3)
            pop(img_, stamp("TULIS DI KOMENTAR!", (40, 110, 230), 50), W / 2, 1740, t, t0 + 2.2)
        else:
            lt2 = lt - 4.3
            bg = full_photo("ai/hook.png", lt2, 6, 1.1, 1.16, 0.5, 0.4).filter(ImageFilter.GaussianBlur(10))
            img_ = Image.alpha_composite(bg, Image.new("RGBA", (W, H), (5, 15, 25, 150)))
            title_tg(img_, t, t0 + 4.4, [("FOLLOW", WHITE, 76), ("LEWAT SINI AJAH", YELLOW, 98)], 260)
            pop(img_, pill_img("@lewatsiniajah", BLUE, size=36), W / 2, 470, t, t0 + 4.9)
            for j, (txt, col) in enumerate((("KOMEN", (40, 110, 230)), ("SIMPAN", (30, 150, 90)), ("FOLLOW", (229, 57, 53)))):
                pop(img_, pill_img(txt, col, size=36), W / 2 + (j - 1) * 300, 610, t, t0 + 5.3 + 0.25 * j)
            place_presenter(img_, "cut_wave", t, t0 + 4.6, W / 2, 1100)
        subtitle(img_, t, s, 1560)
    # watermark + attribution
    wm = text_img("@lewatsiniajah", F_SEMI, 26, color=(255, 255, 255), shadow=True)
    paste_center(img_, wm, W - wm.width / 2 - 20, 70, alpha=0.75)
    if k in ("hook", "persiapan", "jalur1", "jalur2", "berhenti", "biaya") and not (k == "hook" and lt < 5.3):
        at = text_img("Citra © EOX Sentinel-2 cloudless 2016 (CC BY 4.0) · Rute © kontributor OpenStreetMap (ODbL)", F_SEMI, 16, color=(220, 220, 220), shadow=True)
        paste_center(img_, at, W / 2, 1890, alpha=0.8)
    if k not in ("tiba",) or True:
        ai = text_img("Ilustrasi AI", F_SEMI, 18, color=(230, 230, 230), shadow=True)
        if k in ("hook", "persiapan", "jalur1", "jalur2", "berhenti", "aman", "biaya", "penutup"):
            img_.alpha_composite(ai, (12, 54))
    fade = min(clamp(t / 0.3), clamp((TOTAL - t) / 0.8))
    rgb = img_.convert("RGB")
    if fade < 1: rgb = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), rgb, fade)
    return rgb

# ------------------------------------------------------------------ sfx events
def sfx_events():
    ev = []
    def at(key, dt, name): ev.append((S(key)["t0"] + dt, name))
    for s in SCN: ev.append((s["t0"] - 0.15, "whoosh"))
    at("hook", 0.15, "pop"); at("hook", 0.7, "pop"); at("hook", 2.4, "pop"); at("hook", 4.0, "pop"); at("hook", 5.3, "whoosh")
    at("persiapan", 2.6, "pop"); at("persiapan", 6.6, "whoosh")
    s = S("jalur1"); sd = s["end"] - s["t0"]
    for f in (0.16, 0.44, 0.76): at("jalur1", sd * f, "pop")
    s = S("jalur2"); sd = s["end"] - s["t0"]
    for f in (0.45, 0.70, 0.82): at("jalur2", sd * f, "pop")
    for dt in (2.6, 4.6, 6.4): at("berhenti", dt, "ding")
    at("berhenti", 8.0, "pop")
    at("tiba", 3.2, "whoosh"); at("tiba", 3.3, "kaching"); at("tiba", 7.4, "pop"); at("tiba", 9.4, "pop")
    at("aman", 2.6, "pop"); at("aman", 2.9, "rise")
    for dt in (1.4, 3.6, 6.4, 9.0): at("aman", dt, "ding")
    for dt in (1.2, 7.0, 9.2, 11.0): at("biaya", dt, "ding")
    at("biaya", 14.0, "kaching"); at("biaya", 19.0, "pop")
    at("penutup", 0.7, "pop"); at("penutup", 2.2, "pop"); at("penutup", 4.3, "whoosh")
    for j in range(3): at("penutup", 5.3 + 0.25 * j, "pop")
    return sorted(ev)

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "still":
        for tt in sys.argv[3:]: render(float(tt)).save(os.path.join(sys.argv[2], f"v2_{float(tt):06.1f}.jpg"), quality=88)
    elif mode == "seg":
        f0, f1, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for fr in range(f0, f1): p.stdin.write(render(fr / FPS).tobytes())
        p.stdin.close(); p.wait()
    elif mode == "sfx":
        print(json.dumps(sfx_events()))
