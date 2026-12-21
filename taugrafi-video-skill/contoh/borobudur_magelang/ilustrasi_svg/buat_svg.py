#!/usr/bin/env python3
"""Ilustrasi SVG 1200x900 untuk 8 lokasi + pembuka (tanpa AI, tanpa foto berhak cipta)."""
import math, random, os
W, H = 1200, 900
OUT = os.path.dirname(os.path.abspath(__file__))

def grad(id_, stops, x2=0, y2=1):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id_}" x1="0" y1="0" x2="{x2}" y2="{y2}">{s}</linearGradient>'

def rgrad(id_, stops, cx=.5, cy=.5, r=.5):
    s = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)
    return f'<radialGradient id="{id_}" cx="{cx}" cy="{cy}" r="{r}">{s}</radialGradient>'

def hills(y, amp, col, seed, n=7, op=1):
    rnd = random.Random(seed); pts = [(0, H), (0, y)]
    for i in range(n + 1):
        x = i * W / n; pts.append((x, y - rnd.uniform(0.3, 1) * amp))
    pts += [(W, H)]
    d = f"M{pts[0][0]},{pts[0][1]} L{pts[1][0]},{pts[1][1]} "
    for i in range(2, len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i - 1], pts[i]
        d += f"Q{x0 + (x1 - x0) / 2},{min(y0, y1) - amp * .25} {x1},{y1} "
    d += f"L{W},{H} Z"
    return f'<path d="{d}" fill="{col}" opacity="{op}"/>'

def stars(n, seed, ymax=450):
    rnd = random.Random(seed)
    return "".join(f'<circle cx="{rnd.uniform(0, W):.0f}" cy="{rnd.uniform(0, ymax):.0f}" r="{rnd.uniform(.8, 2.4):.1f}" fill="#fff" opacity="{rnd.uniform(.4, 1):.2f}"/>' for _ in range(n))

def people(y, n, seed, col="#0b0b16", x0=0, x1=W, s=1.0):
    rnd = random.Random(seed); o = ""
    for _ in range(n):
        x = rnd.uniform(x0, x1); h = rnd.uniform(46, 70) * s
        o += f'<g fill="{col}"><circle cx="{x:.0f}" cy="{y - h:.0f}" r="{h * .17:.0f}"/><path d="M{x - h * .22:.0f},{y} Q{x:.0f},{y - h * 1.0:.0f} {x + h * .22:.0f},{y} Z"/></g>'
    return o

def firework(cx, cy, r, col, seed):
    rnd = random.Random(seed); o = f'<g stroke="{col}" stroke-width="4" stroke-linecap="round">'
    for i in range(28):
        a = i / 28 * 6.283 + rnd.uniform(-.05, .05); r0 = r * .25; r1 = r * rnd.uniform(.75, 1)
        o += f'<line x1="{cx + math.cos(a) * r0:.0f}" y1="{cy + math.sin(a) * r0:.0f}" x2="{cx + math.cos(a) * r1:.0f}" y2="{cy + math.sin(a) * r1:.0f}"/>'
    o += '</g>'
    o += "".join(f'<circle cx="{cx + math.cos(i / 28 * 6.283) * r:.0f}" cy="{cy + math.sin(i / 28 * 6.283) * r:.0f}" r="4" fill="#fff"/>' for i in range(28))
    return f'<g opacity=".95">{o}<circle cx="{cx}" cy="{cy}" r="{r * .5}" fill="url(#glowW)" opacity=".5"/></g>'

def stupa_temple(cx, base, w, col, glow=None):
    """Siluet Borobudur: teras bertingkat + stupa induk."""
    o = ""; levels = 9; hstep = w * 0.05
    for i in range(levels):
        ww = w * (1 - i * 0.085); y = base - (i + 1) * hstep
        o += f'<rect x="{cx - ww / 2:.0f}" y="{y:.0f}" width="{ww:.0f}" height="{hstep + 1:.0f}" fill="{col}"/>'
        if i >= 6:   # stupa kecil di teras atas
            k = 9 - i + 4
            for j in range(k):
                sx = cx - ww / 2 + (j + .5) * ww / k
                o += f'<path d="M{sx - hstep * .45:.0f},{y:.0f} Q{sx:.0f},{y - hstep * 1.1:.0f} {sx + hstep * .45:.0f},{y:.0f} Z" fill="{col}"/>'
    top = base - levels * hstep
    o += f'<path d="M{cx - w * .09:.0f},{top:.0f} Q{cx:.0f},{top - w * .16:.0f} {cx + w * .09:.0f},{top:.0f} Z" fill="{col}"/>'
    o += f'<rect x="{cx - w * .008:.0f}" y="{top - w * .2:.0f}" width="{w * .016:.0f}" height="{w * .07:.0f}" fill="{col}"/>'
    if glow:
        o += f'<ellipse cx="{cx}" cy="{base - levels * hstep * .5:.0f}" rx="{w * .62:.0f}" ry="{levels * hstep:.0f}" fill="url(#{glow})"/>'
    return o

def lotus(cx, cy, s, col):
    o = ""
    for a, sc in ((-50, .8), (50, .8), (-25, .95), (25, .95), (0, 1.05)):
        o += f'<path transform="translate({cx},{cy}) rotate({a}) scale({s * sc})" d="M0,0 C-22,-30 -14,-70 0,-88 C14,-70 22,-30 0,0 Z" fill="{col}" opacity=".9"/>'
    return f'<g>{o}<ellipse cx="{cx}" cy="{cy + 6}" rx="{70 * s}" ry="{12 * s}" fill="{col}" opacity=".35"/></g>'

def palm(x, y, s, col="#0b0b16"):
    o = f'<path d="M{x},{y} Q{x + 8 * s},{y - 120 * s} {x + 4 * s},{y - 200 * s}" stroke="{col}" stroke-width="{9 * s}" fill="none"/>'
    for a in (-160, -120, -60, -20, -90):
        r = math.radians(a)
        o += f'<path d="M{x + 4 * s},{y - 200 * s} Q{x + 4 * s + math.cos(r) * 50 * s},{y - 200 * s + math.sin(r) * 40 * s - 20 * s} {x + 4 * s + math.cos(r) * 95 * s},{y - 200 * s + math.sin(r) * 60 * s + 30 * s}" stroke="{col}" stroke-width="{7 * s}" fill="none" stroke-linecap="round"/>'
    return o

def tree(x, y, s, col):
    return f'<rect x="{x - 6 * s}" y="{y - 60 * s}" width="{12 * s}" height="{60 * s}" fill="{col}"/><circle cx="{x}" cy="{y - 90 * s}" r="{50 * s}" fill="{col}"/><circle cx="{x - 38 * s}" cy="{y - 70 * s}" r="{34 * s}" fill="{col}"/><circle cx="{x + 38 * s}" cy="{y - 70 * s}" r="{34 * s}" fill="{col}"/>'

def svg(defs, body):
    base = rgrad("glowW", [(0, "#ffffff", .9), (1, "#ffffff", 0)]) + rgrad("glowY", [(0, "#fff3b0", .95), (.5, "#ffc94a", .35), (1, "#ffb000", 0)])
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs>{base}{defs}</defs>{body}</svg>'

def bukit_rhema():
    d = grad("sky", [(0, "#2b2d6e"), (.45, "#c4506b"), (.75, "#f08a4b"), (1, "#ffc56b")]) + rgrad("sun", [(0, "#fff4c2", 1), (.35, "#ffd27a", .8), (1, "#ff9a4a", 0)])
    b = f'<rect width="{W}" height="{H}" fill="url(#sky)"/><circle cx="880" cy="520" r="230" fill="url(#sun)"/>'
    b += hills(560, 120, "#7a4a6e", 3, op=.8) + hills(640, 110, "#4d2f55", 5) + hills(720, 90, "#2a1d3c", 9)
    # bukit + gereja merpati
    b += '<path d="M180,900 Q420,560 640,600 Q860,640 1050,900 Z" fill="#1a1630"/>'
    b += '<g fill="#e9e3d6" stroke="#2a2236" stroke-width="3">'
    b += '<path d="M330,640 L560,640 Q600,600 580,560 L520,540 Q470,470 420,520 L360,560 Q320,590 330,640 Z"/>'   # badan
    b += '<path d="M520,545 Q560,420 620,430 Q650,440 640,480 Q630,520 590,560 Z"/>'                              # leher+kepala
    b += '<path d="M640,455 L690,470 L640,485 Z" fill="#f2b33d"/>'                                               # paruh
    b += '<path d="M548,438 Q580,380 612,420 Q590,412 570,428 Q556,418 548,438 Z" fill="#c9c2b3"/></g>'          # mahkota
    b += '<circle cx="612" cy="455" r="7" fill="#2a2236"/>'
    b += "".join(f'<rect x="{360 + i * 36}" y="600" width="18" height="26" rx="4" fill="#ffcf6b" opacity=".9"/>' for i in range(5))
    b += tree(160, 900, 1.6, "#120f22") + tree(1110, 900, 1.8, "#120f22") + people(895, 5, 11, x0=700, x1=980, s=.9)
    return svg(d, b)

def candi_storylight():
    d = grad("sky", [(0, "#070a24"), (.6, "#1c1f55"), (1, "#3a2f6b")]) + rgrad("tglow", [(0, "#ffd77a", .55), (1, "#ffd77a", 0)]) + grad("lawn", [(0, "#0f2a2a"), (1, "#081414")])
    b = f'<rect width="{W}" height="{H}" fill="url(#sky)"/>{stars(90, 2, 420)}'
    b += stupa_temple(600, 560, 760, "#6a5c8e", glow="tglow")
    b += "".join(f'<circle cx="{220 + i * 95}" cy="{440 + (i % 3) * 30}" r="3" fill="#ffd77a"/>' for i in range(9))
    b += f'<rect y="560" width="{W}" height="340" fill="url(#lawn)"/>'
    for i, (x, y, s, c) in enumerate([(220, 760, 1.1, "#ff7ab8"), (430, 700, .8, "#ffd04a"), (640, 790, 1.3, "#7af0ff"), (850, 720, .9, "#ff9a4a"), (1030, 780, 1.1, "#c58bff")]):
        b += f'<ellipse cx="{x}" cy="{y}" rx="{120 * s}" ry="{40 * s}" fill="{c}" opacity=".18"/>' + lotus(x, y, s, c)
    b += "".join(f'<circle cx="{60 + i * 120}" cy="{620}" r="7" fill="#ffe08a"/><circle cx="{60 + i * 120}" cy="620" r="22" fill="#ffd77a" opacity=".2"/>' for i in range(10))
    b += people(900, 9, 4, col="#050510", s=1.3)
    return svg(d, b)

def kampung_seni():
    d = grad("sky", [(0, "#0b0d2a"), (1, "#2c2456")])
    b = f'<rect width="{W}" height="{H}" fill="url(#sky)"/>{stars(60, 7, 300)}'
    b += hills(420, 80, "#1b1838", 12)
    for x, w in ((140, 360), (560, 420), (980, 300)):   # joglo
        b += f'<path d="M{x - w * .6},{430} L{x - w * .25},{330} L{x + w * .25},{330} L{x + w * .6},{430} Z" fill="#5a3420"/>'
        b += f'<path d="M{x - w * .3},{335} L{x - w * .12},{280} L{x + w * .12},{280} L{x + w * .3},{335} Z" fill="#6e4228"/>'
        b += f'<rect x="{x - w * .45}" y="430" width="{w * .9}" height="120" fill="#3a2418"/>'
        b += "".join(f'<rect x="{x - w * .4 + i * w * .2}" y="440" width="{w * .12}" height="90" fill="#ffcf7a" opacity=".85"/>' for i in range(4))
    # lampu untai
    for k in range(3):
        y0 = 250 + k * 40
        b += f'<path d="M0,{y0} Q300,{y0 + 70} 600,{y0} Q900,{y0 + 70} 1200,{y0}" stroke="#2b2540" stroke-width="2" fill="none"/>'
        for i in range(25):
            x = i * 50; yy = y0 + 70 * math.sin(math.pi * ((x % 600) / 600)) * .5 + 8
            col = ["#ffd04a", "#ff7ab8", "#7af0ff", "#9cff7a"][(i + k) % 4]
            b += f'<circle cx="{x}" cy="{yy:.0f}" r="6" fill="{col}"/><circle cx="{x}" cy="{yy:.0f}" r="16" fill="{col}" opacity=".25"/>'
    b += f'<rect y="550" width="{W}" height="350" fill="#1a1222"/><ellipse cx="600" cy="660" rx="260" ry="60" fill="#ffcf7a" opacity=".18"/>'
    # penari
    for x, f in ((520, 1), (680, -1)):
        b += f'<g fill="#120a14"><circle cx="{x}" cy="560" r="20"/><path d="M{x - 26},{690} L{x},{580} L{x + 26},{690} Z"/><path d="M{x},{600} L{x + f * 80},{560}" stroke="#120a14" stroke-width="10"/><path d="M{x},{610} L{x - f * 60},{650}" stroke="#120a14" stroke-width="10"/><path d="M{x + f * 80},{560} Q{x + f * 110},{520} {x + f * 95},{600}" stroke="#e0283c" stroke-width="6" fill="none"/></g>'
    b += people(900, 16, 9, col="#07050c", s=1.2)
    return svg(d, b)

def artos():
    d = grad("sky", [(0, "#060818"), (1, "#24154a")]) + grad("mall", [(0, "#3b3560"), (1, "#1c1834")])
    b = f'<rect width="{W}" height="{H}" fill="url(#sky)"/>{stars(40, 5, 260)}'
    b += firework(260, 200, 140, "#ff4fa3", 1) + firework(620, 150, 170, "#ffd23f", 2) + firework(960, 220, 130, "#38e8ff", 3)
    b += f'<rect x="80" y="420" width="1040" height="300" rx="10" fill="url(#mall)"/>'
    b += "".join(f'<rect x="{110 + i * 70}" y="{450 + j * 70}" width="50" height="40" fill="#ffd77a" opacity="{.5 + .4 * ((i + j) % 2)}"/>' for i in range(15) for j in range(3))
    b += '<rect x="380" y="380" width="440" height="60" rx="12" fill="#e0283c"/><rect x="400" y="396" width="400" height="28" rx="8" fill="#ff6a7a" opacity=".6"/>'
    # panggung
    b += '<rect x="330" y="640" width="540" height="90" fill="#121022"/><rect x="330" y="630" width="540" height="14" fill="#ff4fa3"/>'
    for i, c in enumerate(("#ff4fa3", "#7af0ff", "#ffd23f", "#9cff7a")):
        x = 380 + i * 150
        b += f'<path d="M{x},{630} L{x - 120},{300} L{x + 120},{300} Z" fill="{c}" opacity=".13"/>'
    b += people(900, 26, 3, col="#06050d", s=1.2)
    return svg(d, b)

def atria():
    d = grad("bg", [(0, "#14082a"), (1, "#2c0f3a")])
    b = f'<rect width="{W}" height="{H}" fill="url(#bg)"/>'
    for i, c in enumerate(("#ff4fa3", "#38e8ff", "#ffd23f", "#b98bff", "#ff4fa3")):
        x = 120 + i * 240
        b += f'<path d="M{x},0 L{x - 160},{700} L{x + 160},{700} Z" fill="{c}" opacity=".16"/><circle cx="{x}" cy="10" r="26" fill="{c}"/>'
    b += '<rect x="300" y="430" width="600" height="20" fill="#ffd23f"/><rect x="300" y="450" width="600" height="120" fill="#1a0c26"/>'
    for x in (420, 540, 660, 780):   # band
        b += f'<g fill="#07040c"><circle cx="{x}" cy="360" r="18"/><path d="M{x - 24},{440} L{x},{375} L{x + 24},{440} Z"/></g>'
    rnd = random.Random(8)
    b += "".join(f'<rect x="{rnd.uniform(0, W):.0f}" y="{rnd.uniform(0, 650):.0f}" width="10" height="5" fill="{rnd.choice(["#ffd23f", "#ff4fa3", "#38e8ff", "#fff"])}" transform="rotate({rnd.uniform(0, 180):.0f} {rnd.uniform(0, W):.0f} {rnd.uniform(0, 650):.0f})"/>' for _ in range(180))
    for x in (110, 1090):   # meja makan
        b += f'<ellipse cx="{x}" cy="720" rx="90" ry="22" fill="#f4efe6"/><rect x="{x - 6}" y="720" width="12" height="70" fill="#d8d0c2"/><circle cx="{x - 30}" cy="706" r="7" fill="#ffd23f"/><circle cx="{x + 25}" cy="708" r="7" fill="#ffd23f"/>'
    b += people(900, 30, 6, col="#06030a", s=1.25)
    return svg(d, b)

def tkl():
    d = grad("sky", [(0, "#050816"), (1, "#12183a")])
    b = f'<rect width="{W}" height="{H}" fill="url(#sky)"/>{stars(70, 13, 380)}'
    b += tree(120, 640, 2.2, "#0a1020") + tree(1080, 640, 2.4, "#0a1020") + palm(280, 640, 1.4) + palm(930, 640, 1.5)
    # terowongan cahaya (lengkung)
    cols = ["#ff4fa3", "#ffd23f", "#38e8ff", "#9cff7a", "#b98bff", "#ff8a3d"]
    for k in range(7):
        s = 1 - k * .11; w = 820 * s; h = 520 * s; y = 820 - k * 18
        c = cols[k % len(cols)]
        b += f'<path d="M{600 - w / 2},{y} Q{600 - w / 2},{y - h} 600,{y - h} Q{600 + w / 2},{y - h} {600 + w / 2},{y}" fill="none" stroke="{c}" stroke-width="{12 * s:.0f}" opacity=".9"/>'
        b += f'<path d="M{600 - w / 2},{y} Q{600 - w / 2},{y - h} 600,{y - h} Q{600 + w / 2},{y - h} {600 + w / 2},{y}" fill="none" stroke="{c}" stroke-width="{36 * s:.0f}" opacity=".15"/>'
    # patung cahaya: kupu & bunga
    for x, y, c in ((180, 760, "#ff4fa3"), (1020, 770, "#38e8ff")):
        b += f'<g fill="none" stroke="{c}" stroke-width="6"><ellipse cx="{x - 40}" cy="{y - 60}" rx="40" ry="60"/><ellipse cx="{x + 40}" cy="{y - 60}" rx="40" ry="60"/><line x1="{x}" y1="{y - 120}" x2="{x}" y2="{y}"/></g>'
    b += f'<rect y="820" width="{W}" height="80" fill="#0a0d1c"/>'
    b += people(900, 7, 21, col="#04050c", x0=380, x1=820, s=1.1) + people(900, 4, 22, col="#04050c", x0=430, x1=770, s=.65)
    return svg(d, b)

def alun_alun():
    d = grad("sky", [(0, "#060a20"), (1, "#1d2450")]) + rgrad("fnt", [(0, "#7af0ff", .7), (1, "#7af0ff", 0)])
    b = f'<rect width="{W}" height="{H}" fill="url(#sky)"/>{stars(60, 17, 300)}'
    # menara air Magelang (silinder besar di atas kaki)
    b += '<g fill="#cfc6b4"><rect x="820" y="230" width="230" height="250" rx="16"/><rect x="800" y="210" width="270" height="34" rx="10"/><rect x="845" y="480" width="40" height="190"/><rect x="985" y="480" width="40" height="190"/><rect x="915" y="480" width="40" height="190"/></g>'
    b += "".join(f'<rect x="{840 + i * 45}" y="290" width="22" height="120" rx="8" fill="#ffd77a" opacity=".7"/>' for i in range(5))
    b += tree(170, 640, 2.6, "#0a1424") + tree(470, 650, 2.0, "#0c182a")
    b += f'<rect y="640" width="{W}" height="260" fill="#0c1222"/>'
    # air mancur menari
    b += '<ellipse cx="600" cy="740" rx="300" ry="50" fill="#123a55"/><ellipse cx="600" cy="600" rx="260" ry="200" fill="url(#fnt)"/>'
    for i in range(11):
        x = 360 + i * 48; h = 120 + 120 * abs(math.sin(i * .9)); c = ["#7af0ff", "#ff7ab8", "#c58bff", "#ffd23f"][i % 4]
        b += f'<path d="M{x},740 Q{x + 6},{740 - h} {x + 12},740" stroke="{c}" stroke-width="7" fill="none" opacity=".85"/>'
    b += people(900, 22, 31, col="#05070f", s=1.2)
    return svg(d, b)

def punthuk():
    d = grad("sky", [(0, "#3a3f8a"), (.45, "#e98a8a"), (.7, "#ffb36b"), (1, "#ffe2a0")]) + rgrad("sun", [(0, "#fff8d6", 1), (.4, "#ffd98a", .7), (1, "#ffb36b", 0)]) + grad("mist", [(0, "#ffffff"), (1, "#f4dcc8")])
    b = f'<rect width="{W}" height="{H}" fill="url(#sky)"/><circle cx="720" cy="390" r="240" fill="url(#sun)"/>'
    b += '<path d="M480,470 L700,250 Q730,225 760,250 L960,470 Z" fill="#6a5a86" opacity=".85"/>'   # Merapi
    b += '<path d="M760,470 L930,300 Q955,280 980,300 L1200,470 Z" fill="#7d6c97" opacity=".75"/>'   # Merbabu
    b += f'<rect y="470" width="{W}" height="140" fill="url(#mist)" opacity=".85"/>'
    b += stupa_temple(470, 560, 300, "#3c3550")
    b += f'<rect y="545" width="{W}" height="60" fill="#fff" opacity=".5"/>'
    b += '<path d="M0,620 Q300,560 600,640 Q900,700 1200,600 L1200,900 L0,900 Z" fill="#1d1a2c"/>'
    b += tree(80, 900, 1.8, "#141224") + tree(1130, 900, 2.0, "#141224")
    b += '<rect x="300" y="760" width="600" height="14" fill="#2b2536"/>' + people(762, 9, 41, col="#0d0b16", x0=320, x1=880, s=1.15)
    return svg(d, b)

if __name__ == "__main__":
    for nama, f in (("rhema", bukit_rhema), ("candi", candi_storylight), ("kampung", kampung_seni), ("artos", artos),
                    ("atria", atria), ("tkl", tkl), ("alun", alun_alun), ("punthuk", punthuk)):
        open(os.path.join(OUT, f"{nama}.svg"), "w").write(f())
    print("ok")
