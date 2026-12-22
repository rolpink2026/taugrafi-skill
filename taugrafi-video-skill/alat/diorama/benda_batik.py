from miniatur import *
import miniatur as mn
import numpy as np, tempfile
from benda_bangunan import mw, Rajut, camp, kali, alas, rumpun, tanam
from benda_festival import buah, arahkan, pipa, bola, mat_serat, mat_logam, mat_cat, loft, lembar
from benda_durian import putar, persegi, dinding
import benda_bangunan as benda_b
"""Benda G: kain batik pesisir di gawangan, empat pohon durian kecele, dan pikap tua kelebihan muatan durian."""

# ------------------------------------------------------------------ bantu
def pagar_semua(n=160):
    """titik lepas di ujung-ujung terluar semua benda supaya bingkai potret() tidak memotong apa pun."""
    bpy.context.view_layer.update(); D = np.array([tuple(p) for p in titik_bola(n)]); best = np.full(n, -1e9); P = np.zeros((n, 3)); simpan = {}
    for o in bpy.context.scene.objects:
        if o.type != "MESH" or o.hide_render: continue
        if o.data.name not in simpan: a = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", a); simpan[o.data.name] = a.reshape(-1, 3)
        M = np.array(o.matrix_world); q = simpan[o.data.name] @ M[:3, :3].T + M[:3, 3]; s = q @ D.T; i = s.argmax(0); v = s[i, np.arange(n)]; g = v > best; best[g] = v[g]; P[g] = q[i[g]]
    me = bpy.data.meshes.new("pagar"); me.from_pydata([tuple(map(float, p)) for p in P], [], []); return obj("pagar", me)
def kosong(loc=(0, 0, 0), rot=(0, 0, 0), sk=1.0):
    e = bpy.data.objects.new("e", None); bpy.context.collection.objects.link(e); e.location = loc; e.rotation_euler = rot; e.scale = (sk,) * 3; return e
def induk(L, e):
    for o in L: o.parent = e
    return e
def tertutup(P): return list(P) + [P[0]]

# ================================================================== 1. KAIN BATIK
MERAH, BIRU, KUNING, HIJAU, KREM, NILA = "#c9271f", "#1c6fb8", "#f8c02c", "#2c9150", "#fff0cf", "#173f7a"
def tekstur_pesisir(berkas, kx=5, ky=6, T=300):
    """motif buatan sendiri: lingkaran dan bintang delapan berulang; warna berselang-seling, tumpal di dua ujung kain."""
    from PIL import Image, ImageDraw
    S = 2; t = T * S; sm, hm = int(.17 * t), int(.62 * t); W, H = kx * t + 2 * sm, ky * t + 2 * hm; im = Image.new("RGB", (W, H), MERAH); d = ImageDraw.Draw(im)
    bulat = lambda x, y, r, c: d.ellipse((x - r, y - r, x + r, y + r), fill=c)
    def bintang(x, y, R1, R2, c, n=8, a0=0.): d.polygon([(x + (R1 if k % 2 == 0 else R2) * math.sin(a0 + k * math.pi / n), y - (R1 if k % 2 == 0 else R2) * math.cos(a0 + k * math.pi / n)) for k in range(2 * n)], fill=c)
    for j in range(-1, ky + 2):
        for i in range(-1, kx + 2):
            x, y = sm + i * t, hm + j * t          # pengisi di sudut petak: ketupat lengkung
            bintang(x, y, .27 * t, .105 * t, KREM, 4); bintang(x, y, .225 * t, .080 * t, HIJAU if (i + j) % 2 else BIRU, 4); bulat(x, y, .062 * t, KUNING); bulat(x, y, .028 * t, MERAH)
    for j in range(ky + 1):
        for i in range(kx + 1):
            for u, v in ((.5, 0), (0, .5)): bulat(sm + (i + u) * t, hm + (j + v) * t, .026 * t, KUNING)
    for j in range(ky):
        for i in range(kx):
            x, y = sm + (i + .5) * t, hm + (j + .5) * t
            a, b, c, e = (BIRU, KUNING, MERAH, KREM) if (i + j) % 2 == 0 else (KREM, HIJAU, KUNING, MERAH)
            bulat(x, y, .465 * t, KUNING if a == KREM else KREM); bulat(x, y, .425 * t, a)
            for k in range(8): g = (k + .5) * math.pi / 4; bulat(x + .33 * t * math.sin(g), y - .33 * t * math.cos(g), .034 * t, KREM if a == BIRU else MERAH)
            bintang(x, y, .405 * t, .205 * t, b); bintang(x, y, .245 * t, .125 * t, c, 8, math.pi / 8); bulat(x, y, .085 * t, e); bulat(x, y, .040 * t, NILA)
    for s in (0, 1):        # tumpal
        y = lambda v: v if s == 0 else H - v
        kt = lambda a, b, c: d.rectangle((0, min(y(a), y(b)), W, max(y(a), y(b))), fill=c)
        kt(0, hm, KREM); kt(0, .07 * t, NILA); kt(.07 * t, .11 * t, KUNING); kt(hm - .06 * t, hm, NILA); kt(hm - .10 * t, hm - .06 * t, KUNING); n = 2 * kx; w = W / n
        for i in range(n):
            x = (i + .5) * w; c = (MERAH, BIRU, HIJAU)[i % 3]; q = lambda f, a, b: [(x - w * f, y(a)), (x + w * f, y(a)), (x, y(b))]
            d.polygon(q(.46, .11 * t, .50 * t), fill=c); d.polygon(q(.20, .16 * t, .34 * t), fill=KUNING); bulat(x + w / 2, y(.40 * t), .030 * t, MERAH)
    for x0 in (0, W - sm):
        d.rectangle((x0, 0, x0 + sm, H), fill=NILA); xi = x0 + sm if x0 == 0 else x0; d.rectangle((xi - .012 * t, 0, xi + .018 * t, H), fill=KUNING)
        for j in range(int(H / (.17 * t)) + 1): bulat(x0 + sm / 2, j * .17 * t + .085 * t, .042 * t, KREM)
    im = im.resize((W // S, H // S), Image.LANCZOS); im.save(berkas); return W / H
def mat_kain(berkas):
    m = bpy.data.materials.new("kain"); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .72; b.inputs["Specular IOR Level"].default_value = .25
    g = t.nodes.new("ShaderNodeTexImage"); g.image = bpy.data.images.load(berkas); g.image.pack(); t.links.new(g.outputs["Color"], b.inputs["Base Color"]); b.inputs["Sheen Weight"].default_value = .15; return m
def kain(L, zr, rr, depan, mat, banding, x0=0.0):
    """kain tersampir di palang (sumbu x, tinggi zr, jari-jari rr); makin ke bawah makin bergelombang."""
    panjang = L / banding; lengk = math.pi * rr; belakang = panjang - depan - lengk; nu, nv = 150, 150; bm = bmesh.new(); uv = bm.loops.layers.uv.new("uv"); V = []
    def gel(u, q, s):        # lipatan: sinus beda panjang yang saling menyatu ke bawah
        a = u * math.tau; r = q ** .75
        return r * (.078 * math.sin(a * 3.1 + .6 + s) + .046 * math.sin(a * 5.3 + 1.9 + .5 * q + s) + .020 * math.sin(a * 9.2 + .3)) + .006 * math.sin(a * 12 + s)
    for j in range(nv + 1):
        v = j / nv * panjang; B = []
        for i in range(nu + 1):
            u = i / nu; x = (u - .5) * L
            if v < depan: q = (depan - v) / depan; y, z = -rr, zr - (depan - v); s = 0
            elif v < depan + lengk: a = (v - depan) / rr; y, z, q, s = -rr * math.cos(a), zr + rr * math.sin(a), 0, 0
            else: q = (v - depan - lengk) / belakang; y, z, s = rr, zr - (v - depan - lengk), 2.2
            g = gel(u, q, s); g1 = (gel(u + .004, q, s) - gel(u - .004, q, s)) / .008 / L
            y += (g - .055 * q if s == 0 else g + .05 * q); z += .022 * q * math.sin(u * 7 + 1) + .05 * q * q * (abs(u - .5) * 2) ** 3 * (-1) + .25 * q * (q > 0) * max(0, abs(g1) - .3) * .05
            B.append((bm.verts.new((x0 + x * (1 - .045 * q ** .8) + .02 * q * math.sin(u * 9), y, z)), (u, v / panjang)))
        V.append(B)
    for a, b in zip(V, V[1:]):
        for k in range(nu):
            sd = (a[k], a[k + 1], b[k + 1], b[k]); f = bm.faces.new([p[0] for p in sd])
            for l, p in zip(f.loops, sd): l[uv].uv = p[1]
    o = dari_bm("kain", bm, mat); m = o.modifiers.new("t", "SOLIDIFY"); m.thickness = .010; m.offset = 0; return o

@benda("kain_batik", arah=20, miring=74)
def b_kain():
    G = .07; benda_b.R.seed(3); AX, AY = 2.62, 1.34; e0 = alas(AX, AY, G, 3.2, .80, seed=2); e0.location = (.06, -.10, 0)
    rp = [rumpun(14, .11, .045) for _ in range(3)]
    for a, x, y in ((0, -1.12, -.42), (1, -1.02, .30), (2, 1.20, .22), (0, .34, -.66), (1, -.62, -.62)): salin(rp[a], (x, y, G - .01), (0, 0, a * 2.), 1.1)
    jati = mat_serat("jati", "#8a4e24", "#c07a3e", (16, 16, 1.6), .45, .2, .45); jati2 = mat_serat("jati2", "#7a431e", "#ad6b34", (16, 2, 16), .75, .2, .12); XT, ZR = 1.03, 1.60
    def tiang(x):
        p = [(0, 0), (.055, 0), (.055, .26), (.074, .28), (.074, .31), (.046, .335), (.040, .50), (.047, .80), (.040, 1.12), (.046, 1.20), (.070, 1.225), (.070, 1.255), (.050, 1.28), (.050, 1.55)]
        o = putar(p, jati, 28, "tiang"); o.location = (x, 0, G + .02)
        kotak(x, 0, G + .055, .115, .72, .085, jati2, bevel=.03)          # kaki
        for s in (-1, 1): bola((x, s * .345, G + .05), (.068, .062, .05), jati); batang((x, s * .24, G + .09), (x, s * .035, G + .34), .024, .024, jati, 12)
    for s in (-1, 1): tiang(s * XT)
    batang((-XT, 0, G + .23), (XT, 0, G + .23), .030, .030, jati, 16)
    batang((-1.20, 0, ZR), (1.20, 0, ZR), .044, .044, jati, 24)
    for s in (-1, 1): bola((s * 1.225, 0, ZR), (.060, .072, .072), jati); batang((s * 1.165, 0, ZR), (s * 1.185, 0, ZR), .060, .060, jati, 24)
    berkas = os.path.join(tempfile.mkdtemp(), "tekstur_pesisir.png"); bd = tekstur_pesisir(berkas); kain(1.80, ZR, .056, 1.23, mat_kain(berkas), bd)
    # anglo, wajan malam, canting
    X, Y = .90, -.50; tl = bahan("gerabah", hexl("#c4602f"), .7, hexl("#dc8048"), 5, .2, 30, kilap=.3)
    a = putar([(0, 0), (.150, 0), (.160, .02), (.130, .05), (.115, .085), (.135, .13), (.185, .20), (.205, .255), (.212, .285), (.195, .295), (.175, .27), (.12, .20), (0, .17)], tl, 56, "anglo"); a.location = (X, Y, G)
    bara = bahan("bara", hexl("#f2541a"), .8); bb = bara.node_tree.nodes["Principled BSDF"]; bb.inputs["Emission Color"].default_value = (*hexl("#ff4a08"), 1); bb.inputs["Emission Strength"].default_value = .75; jl = bahan("jelaga", hexl("#2c1a12"), .9)
    g = math.radians(-90 + 6); q = Vector((math.cos(g), math.sin(g), 0))       # mulut anglo dengan bara
    o = bola(Vector((X, Y, G + .150)) + q * .150, (.022, .085, .050), jl, 4); o.rotation_euler.z = g
    for u, z, r, m in ((-.046, .136, .036, bara), (.0, .131, .040, bara), (.045, .137, .036, bara), (-.024, .160, .032, jl), (.022, .162, .033, bara)):
        o = bola(Vector((X, Y, G + z)) + q * .158 + Vector((-q.y, q.x, 0)) * u, (r * .8, r * .72, r * .55), m, 1); o.rotation_euler = (u * 9, z * 7, u * 20)
    besi = mat_logam("besi", "#4a4642", .38, .75); ZW = G + .285
    w = putar([(0, 0), (.09, .008), (.17, .040), (.235, .092), (.262, .128), (.268, .134), (.262, .140), (.252, .132), (.22, .092), (.16, .05), (0, .02)], besi, 64, "wajan"); w.location = (X, Y, ZW)
    malam = bahan("malam", hexl("#8a4a12"), .14, hexl("#b86c1e"), 6, kilap=.7); o = putar([(0, .098), (.12, .098), (.225, .100), (.232, .096)], malam, 64, "malam"); o.location = (X, Y, ZW)
    for s in (-1, 1): pipa([(X + s * .255, Y - .062, ZW + .130), (X + s * .315, Y - .050, ZW + .155), (X + s * .330, Y, ZW + .162), (X + s * .315, Y + .050, ZW + .155), (X + s * .255, Y + .062, ZW + .130)], .0135, besi, 10)
    # canting: gagang bambu, wadah tembaga, cucuk melengkung; bersandar di bibir wajan
    e = kosong((X - .16, Y - .13, ZW + .200), (0, math.radians(-24), math.radians(-6)), 1.30); tb = mat_logam("tembaga", "#e08a40", .28, .8); gg = mat_serat("gagang", "#dba953", "#f6d68c", (20, 20, 3), .45, .1)
    L = [pipa([(.05, 0, 0), (.16, 0, .004), (.30, 0, .002), (.44, 0, 0)], [.018, .025, .028, .024, .018], gg, 16), pipa([(-.02, 0, .0), (.07, 0, 0)], .015, tb, 12)]
    L += [bola((-.065, 0, .0), (.066, .050, .046), tb, 4), pipa([(-.110, 0, .012), (-.165, 0, .020), (-.205, 0, .0), (-.215, 0, -.045)], [.016, .013, .011, .009], tb, 12)]; L.append(bola((-.217, 0, -.066), (.014, .014, .020), malam)); induk(L, e)
    pagar_semua()

# ================================================================== 2. POHON KECELE
def helai(mat, L=.24, W=.075, turun=.42, nama="helai"):
    """selembar daun lonjong berujung lancip, pangkal di (0,0,0), menjulur ke +x dan melengkung turun."""
    bm = bmesh.new(); B = []; n = 9
    for i in range(n + 1):
        t = i / n; w = W * (math.sin(math.pi * t ** .80) ** .75 * (1 - .30 * t) + .02 if i < n else .02); c = Vector((L * t * (1 - .10 * t), 0, -L * turun * t ** 2))
        B.append([bm.verts.new(c + Vector((0, k * w, abs(k) * w * .32))) for k in (-1, -.5, 0, .5, 1)])
    for a, b in zip(B, B[1:]):
        for k in range(4): bm.faces.new((a[k], b[k], b[k + 1], a[k + 1]))
    o = dari_bm(nama, bm, mat); m = o.modifiers.new("t", "SOLIDIFY"); m.thickness = .007; o.hide_render = True; return o
def pohon_kurus(loc, P, dahan, daun, bh, sk=1.0, rz=0.0, buah_di=None, bibit=0):
    """P = titik batang; dahan = [(t 0..1 di batang, azimut°, elevasi°, panjang, jumlah daun)]"""
    rnd = random.Random(bibit); e = kosong(loc, (0, 0, math.radians(rz)), sk); kl = bahan("batang_kurus", hexl("#8f6a45"), .85, hexl("#ad8860"), 8, .5, 30); kp = bahan("kapur", hexl("#f4efe2"), .9, hexl("#e2dccb"), 6, .2, 30); L = []
    Q = [Vector(p) for p in P]; from_ = lambda t: (lambda f: Q[min(int(f), len(Q) - 2)].lerp(Q[min(int(f), len(Q) - 2) + 1], f - min(int(f), len(Q) - 2)))(t * (len(Q) - 1))
    L.append(pipa(Q, [.036, .030, .025, .020, .013], kl, 16)); L.append(pipa([Q[0], Q[0].lerp(Q[1], .5), Q[1]], [.0395, .0365, .034], kp, 16))         # pangkal dikapur putih
    def pasang(p, az, el, s=1.0, d=None): o = salin(d or rnd.choice(daun[:3]), p, (rnd.uniform(-.3, .3), -math.radians(el), math.radians(az)), s); L.append(o)
    for t, az, el, pj, n in dahan:
        a, l = math.radians(az), math.radians(el); p = from_(t); q = p + Vector((math.cos(a) * math.cos(l), math.sin(a) * math.cos(l), math.sin(l))) * pj; tg = (p + q) / 2 + Vector((0, 0, .03)); L.append(pipa([p, tg, q], [.014, .011, .007], kl, 10))
        for k in range(n):
            f = 1 - .42 * k / max(1, n - 1) if n > 1 else 1; pasang(p.lerp(q, f) + Vector((0, 0, .02 * math.sin(math.pi * f))), az + (0 if k == 0 else (62 if k % 2 else -62)) + rnd.uniform(-10, 10), el * .3 + rnd.uniform(-8, 14), rnd.uniform(.88, 1.08), daun[3] if (rnd.random() < .10) else None)
    if buah_di:
        t, dx, dy, tr, s = buah_di; p = from_(t); g = p + Vector((dx, dy, .02)); c = g + Vector((0, 0, -tr)); L.append(pipa([p, (p + g) / 2 + Vector((0, 0, .025)), g, c], [.015, .012, .010, .010], kl, 10)); L.append(salin(bh, c + Vector((0, 0, -s * 1.12)), (.06, -.05, rnd.uniform(0, 6)), s))
    induk(L, e); return e

@benda("pohon_kecele", arah=8, miring=72)
def b_kecele():
    rnd = random.Random(9); SX, SY, Z = 1.62, .56, .12
    sm = bahan("semen", hexl("#b9b2a4"), .9, hexl("#cfc8ba"), 5, .25, 40, kilap=.2); sm2 = bahan("semen_tepi", hexl("#aaa496"), .9, hexl("#bdb7a9"), 5, .25, 40, kilap=.15); tn = bahan("tanah_pot", hexl("#7a5233"), .95, hexl("#99693f"), 9, .6, 30, kilap=.1)
    dinding([persegi(SX - .02, SY - .02, 0, .16), persegi(SX, SY, .02, .17), persegi(SX, SY, Z - .02, .17), persegi(SX - .02, SY - .02, Z - .005, .155), persegi(SX - .10, SY - .10, Z - .005, .09), persegi(SX - .10, SY - .10, Z - .03, .09), persegi(.1, .1, Z - .03, .05)], sm2, alas=True)
    kotak(0, 0, Z - .03, .3, .3, .01, sm)
    # paving: bata semen berselang-seling
    pv = [kotak(0, 0, -9, .190, .092, .035, bahan(f"paving{k}", hexl(a), .85, hexl(b), 4, .25, 40, kilap=.2, acak_objek=.09), bevel=.012) for k, (a, b) in enumerate((("#a8a196", "#bab3a6"), ("#bd7a54", "#cc8d66")))]
    for o in pv: o.hide_render = True
    X = (-1.28, -.62, .62, 1.28); YT = .06; pot = .165; nx, ny = 15, 10; px, py = 2 * (SX - .10) / nx, 2 * (SY - .10) / ny
    for j in range(ny):
        for i in range(-1, nx + 1):
            x = -(SX - .10) + (i + .5 + (.5 if j % 2 else 0)) * px - (px / 4); y = -(SY - .10) + (j + .5) * py; a, b = max(x - px / 2, -SX + .105), min(x + px / 2, SX - .105)
            if b - a < .03 or any(abs((a + b) / 2 - q) < pot + .02 and abs(y - YT) < pot for q in X): continue
            if abs(x) > SX - .2 and abs(y) > SY - .16 and b - a < .06: continue
            salin(pv[1 if j in (1, 8) else 0], ((a + b) / 2, y, Z - .018 + rnd.uniform(-.003, .003)), (0, 0, 0), ((b - a - .008) / .190, (py - .008) / .092, 1))
    benda_b.R.seed(5); rp = rumpun(9, .09, .03)
    for q in X:
        c = persegi(pot, pot, Z + .008, .03); o = pipa(tertutup(c), .022, sm2, 10, 1, halus=False); o.location = (q, YT, 0); bola((q, YT, Z - .02), (pot - .01, pot - .01, .045), tn)
        for k in range(2): a = rnd.uniform(0, 6.28); salin(rp, (q + .10 * math.cos(a), YT + .10 * math.sin(a), Z), (0, 0, a), rnd.uniform(.6, .9))
    # daun: tiga hijau, satu menguning
    hj = bahan("daun_segar", hexl("#7db038"), .62, hexl("#a6cc4a"), 4, kilap=.25, acak_objek=.16); kn = bahan("daun_layu", hexl("#d8a63a"), .6, hexl("#c98a34"), 4, kilap=.3, acak_objek=.1)
    dn = [helai(hj, .27, .080, .45), helai(hj, .25, .076, .80), helai(hj, .29, .078, .25), helai(kn, .24, .072, .6)]; bh = buah(1, 110, 1.55)
    pohon_kurus((X[0], YT, Z), [(0, 0, 0), (.015, 0, .26), (-.02, 0, .52), (.02, 0, .78), (.08, 0, .98)], [(.62, 160, 38, .20, 3), (.80, -35, 30, .16, 3), (1, 70, 60, .07, 3)], dn, bh, 1.12, 0, (.70, .13, -.07, .05, .098), 1)
    pohon_kurus((X[1], YT, Z), [(0, 0, 0), (-.02, 0, .30), (.02, 0, .60), (.0, 0, .90), (-.06, 0, 1.12)], [(.66, 15, 40, .20, 3), (.82, 215, 30, .13, 3), (1, 110, 50, .06, 3)], dn, bh, 1.12, 0, (.62, -.12, -.08, .05, .098), 2)
    pohon_kurus((X[2], YT, Z), [(0, 0, 0), (-.02, 0, .24), (.01, 0, .48), (-.04, 0, .72), (-.14, 0, .88)], [(.60, 10, 42, .19, 3), (.80, 35, 60, .14, 2), (1, 170, 5, .09, 3)], dn, bh, 1.12, 0, (.80, -.13, -.06, .06, .098), 3)
    pohon_kurus((X[3], YT, Z), [(0, 0, 0), (-.015, 0, .28), (.03, 0, .56), (.0, 0, .84), (.03, 0, 1.06)], [(.64, 10, 36, .20, 3), (.80, 215, 38, .14, 3), (1, 60, 60, .07, 3)], dn, bh, 1.12, 0, (.66, -.12, -.08, .05, .098), 4)
    for x, y, a, k in ((-.92, -.32, 40, 3), (-.34, -.42, 200, 3), (.95, -.26, 100, 3), (1.30, -.38, 10, 0), (.30, -.46, 300, 3)): salin(dn[k], (x, y, Z + .035), (0, 0, math.radians(a)), .62).rotation_euler.x = .1      # daun gugur
    # lampu jalan di belakang bangku
    bs = mat_cat("besi_lampu", "#2f4a4c"); lk = bahan("kaca_lampu", hexl("#f2d99a"), .3); n = lk.node_tree.nodes["Principled BSDF"]; n.inputs["Emission Color"].default_value = (*hexl("#ffd27a"), 1); n.inputs["Emission Strength"].default_value = .55
    o = putar([(0, 0), (.095, 0), (.095, .03), (.07, .05), (.055, .13), (.035, .17), (.026, .22), (.022, 1.05), (.036, 1.07), (.036, 1.09), (.020, 1.11), (.018, 1.36), (.030, 1.38), (.060, 1.40), (.066, 1.42), (0, 1.42)], bs, 32, "tiang_lampu"); XL, YL = 0, .28; o.location = (XL, YL, Z)
    bola((XL, YL, Z + 1.53), (.125, .125, .125), lk, 4); o = putar([(0, .13), (.02, .125), (.035, .10), (.075, .085), (.085, .072), (0, .072)], bs, 32, "tutup"); o.location = (XL, YL, Z + 1.56)
    # bangku taman kosong
    e = kosong((0, -.13, Z), (0, 0, 0)); py_ = mat_serat("papan_bangku", "#b06a34", "#d8924e", (2, 18, 18), .5, .15); L = []
    for y, z in ((-.10, .205), (-.035, .21), (.03, .21)): L.append(kotak(0, y, z, .62, .055, .024, py_, bevel=.01))
    for y, z in ((.082, .30), (.098, .37)): L.append(kotak(0, y, z, .62, .022, .055, py_, (.22, 0, 0), bevel=.01))
    for s in (-1, 1):
        x = s * .24; L += [pipa([(x, -.10, .19), (x, -.12, .10), (x, -.14, .0)], .016, bs, 10), pipa([(x, .10, .40), (x, .065, .22), (x, .08, .10), (x, .10, 0)], .016, bs, 10), pipa([(x, -.10, .188), (x, .06, .195)], .014, bs, 10)]
    induk(L, e); pagar_semua()

# ================================================================== 3. PIKAP DURIAN
def ban_mobil(x, y, R, w, turun=0.0):
    """roda mobil berporos y; turun > 0 = ban kempes: telapak rata dan pinggang ban menggembung."""
    kr = bahan("ban", hexl("#38342f"), .8, hexl("#4a453e"), 8, .3, 60); vl = mat_cat("pelek", "#f6e7c4"); kr2 = mat_logam("krom", "#e2ded6", .2); L = []; h = R - turun; bm = bmesh.new(); N, K = 96, 20; V = []
    for i in range(N):
        a = math.tau * i / N; B = []
        for k in range(K):
            b = math.tau * k / K; c, s = math.cos(b), math.sin(b); r = R - .085 + .085 * math.copysign(abs(c) ** .7, c); yy = w / 2 * math.copysign(abs(s) ** .62, s)
            if c > .8 and i % 4 < 1: r -= .010
            z = r * math.sin(a); xx = r * math.cos(a)
            if turun: f = max(0, min(1, (-z - h * .45) / (h * .55))); f = f * f * (3 - 2 * f); luar = max(0, c + .75) / 1.75; yy *= 1 + .80 * f * (abs(s) ** .5) * luar; xx *= 1 + .16 * f; z = max(z, -h)
            B.append(bm.verts.new((xx, yy, z)))
        V.append(B)
    for i in range(N):
        for k in range(K): bm.faces.new((V[i][k], V[(i + 1) % N][k], V[(i + 1) % N][(k + 1) % K], V[i][(k + 1) % K]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); L.append(dari_bm("ban", bm, kr)); s = math.copysign(1, y); q = R - .155
    o = putar([(0, .0), (q * .45, .0), (q * .62, -.018), (q * .92, -.010), (q + .008, .018), (q + .022, .010), (q + .022, -.05), (0, -.05)], vl, 48, "pelek"); o.rotation_euler.x = -s * math.pi / 2; o.location.y = s * (w / 2 - .012); L.append(o)
    o = putar([(q * .52, 0), (q * .50, .022), (q * .36, .042), (0, .050)], kr2, 40, "dop"); o.rotation_euler.x = -s * math.pi / 2; o.location.y = s * (w / 2 - .012); L.append(o)
    for o in L: o.location += Vector((x, y, h))
    return L
def busur(cx, cz, y, R, a0, a1, hw, ht, mat, n=44, lancip=.35):
    """spatbor gemuk: penampang membulat yang disapu mengelilingi roda."""
    bm = bmesh.new(); C = []; m = 20
    for i in range(n + 1):
        t = i / n; a = math.radians(a0 + (a1 - a0) * t); u = min(t, 1 - t) / .10; f = 1 if u >= 1 else lancip + (1 - lancip) * math.sin(u * math.pi / 2); c = []
        for k in range(m):
            b = math.tau * k / m; cs, sn = math.cos(b), math.sin(b); rr = R + ht * f * math.copysign(abs(cs) ** .8, cs) - .030 * abs(sn) ** 3 * (cs > -.2); yy = y + hw * (.86 + .14 * f) * math.copysign(abs(sn) ** .7, sn); c.append(bm.verts.new((cx + rr * math.cos(a), yy, cz + rr * math.sin(a))))
        C.append(c)
    for a, b in zip(C, C[1:]):
        for k in range(m): bm.faces.new((a[k], a[(k + 1) % m], b[(k + 1) % m], b[k]))
    bm.faces.new(C[0]); bm.faces.new(C[-1][::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return dari_bm("spatbor", bm, mat)
def ceruk(x, z, y0, y1, R, mat):
    """dinding dalam ceruk roda: setengah cakram atas saja."""
    P = [(x + R * math.cos(math.pi * k / 28), z + R * math.sin(math.pi * k / 28)) for k in range(29)]; bm = bmesh.new(); A, B = [[bm.verts.new((p, y, q)) for p, q in P] for y in (y0, y1)]; n = len(A)
    for k in range(n): bm.faces.new((A[k], A[(k + 1) % n], B[(k + 1) % n], B[k]))
    bm.faces.new(A); bm.faces.new(B[::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return dari_bm("ceruk", bm, mat, halus=False)
class Kabin:
    """kabin membulat dari irisan mendatar (z, cx, hx, hy, r); permukaannya bisa ditempeli kaca, pintu, dan garis."""
    def __init__(s, T):
        s.T = np.array(T, float); z = s.T[:, 0]; s.zz = np.linspace(z[0], z[-1], 90); s.K = [s._mulus(z, s.T[:, k]) for k in range(1, 5)]
    def _mulus(s, z, v):       # hermite monoton sederhana
        d = np.gradient(v, z); out = []
        for x in s.zz:
            i = min(max(np.searchsorted(z, x) - 1, 0), len(z) - 2); h = z[i + 1] - z[i]; t = (x - z[i]) / h; m = (v[i + 1] - v[i]) / h; d0, d1 = [0 if m == 0 else np.clip(q / m, 0, 2.2) * m for q in (d[i], d[i + 1])]
            out.append((2 * t ** 3 - 3 * t ** 2 + 1) * v[i] + (t ** 3 - 2 * t ** 2 + t) * h * d0 + (3 * t ** 2 - 2 * t ** 3) * v[i + 1] + (t ** 3 - t ** 2) * h * d1)
        return np.array(out)
    def g(s, z): return [float(np.interp(z, s.zz, k)) for k in s.K]
    def badan(s, m1, m2, z2, n=9):
        bm = bmesh.new(); C = []
        for z in s.zz: cx, hx, hy, r = s.g(z); C.append([bm.verts.new((p.x + cx, p.y, z)) for p in persegi(hx, hy, z, min(r, hx * .98, hy * .98), n)])
        N = len(C[0])
        for j, (a, b) in enumerate(zip(C, C[1:])):
            for k in range(N): f = bm.faces.new((a[k], a[(k + 1) % N], b[(k + 1) % N], b[k])); f.material_index = 1 if s.zz[j] > z2 else 0
        bm.faces.new(C[0][::-1]); f = bm.faces.new(C[-1]); f.material_index = 1; o = dari_bm("kabin", bm, m1); o.data.materials.append(m2); return o
    def depan(s, u, z, off=0):          # muka -x; u sepanjang y, membelok di sudut
        cx, hx, hy, r = s.g(z); h = hy - r; q = math.copysign(1, u); a = max(0, (abs(u) - h) / r); n = Vector((-math.cos(a), q * math.sin(a), 0))
        return Vector((cx - hx + r - r * math.cos(a), q * (min(abs(u), h) + r * math.sin(a)), z)) + (n + Vector((0, 0, .3))) * off
    def samping(s, sisi, acu):           # muka y; u sepanjang x, mengecil mengikuti lebar kabin
        def f(u, z, off=0): cx, hx, hy, r = s.g(z); return Vector((cx + u * hx / acu, sisi * hy, z)) + Vector((0, sisi, .12)) * off
        return f
def garis(cu, cz, hu, hz, e=5, n=64):
    P = []
    for k in range(n): t = math.tau * k / n; c, s = math.cos(t), math.sin(t); P.append((cu + hu * math.copysign(abs(c) ** (2 / e), c), cz + hz * math.copysign(abs(s) ** (2 / e), s)))
    return P
def tempel(f, cu, cz, hu, hz, mat, off=.012, e=5):
    G = garis(cu, cz, hu, hz, e); bm = bmesh.new(); C = []
    for r, o in ((.02, 1), (.3, 1), (.6, 1), (.85, 1), (.96, .95), (1, .6), (1.01, -.6)): C.append([bm.verts.new(f(cu + (u - cu) * r, cz + (z - cz) * r, off * o)) for u, z in G])
    n = len(G)
    for a, b in zip(C, C[1:]):
        for k in range(n): bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    bm.faces.new(C[0]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return dari_bm("tempel", bm, mat)
def gunung_buah(n, rr, z0, cx, ax, ay, zs, puncak, bibit=1):
    """jatuhkan bola satu per satu ke tempat terendah; hasil tumpukan menggunung yang saling menyangga."""
    rnd = random.Random(bibit); B = []
    for _ in range(n):
        best = None
        for _ in range(420):
            x, y = rnd.uniform(-1, 1), rnd.uniform(-1, 1); X, Y = cx + x * ax, y * ay; z = z0 + rr
            for b in B:
                d = (X - b[0]) ** 2 + (Y - b[1]) ** 2
                if d < 4 * rr * rr: z = max(z, b[2] + math.sqrt(4 * rr * rr - d))
            for t, b_ in ((abs(X - cx), ax), (abs(Y), ay)):        # bertumpu di bibir bak, tidak menembus papan
                if t > b_ - rr: z = max(z, zs + math.sqrt(max(0, rr * rr - (b_ - t) ** 2)))
            v = z + (puncak * (.55 * x * x + .45 * y * y + .25 * (x * y) ** 2) if z > zs else 0)       # dasar bak penuh dulu, baru menggunung
            if best is None or v < best[0]: best = (v, X, Y, z)
        B.append(best[1:])
    return B
def tali_ikat(B, r, x0, y0, z0, mat, tb=.017, dx=0.0):
    """tali kencang melintang (arah y) di atas tumpukan pada x0: selubung cembung irisan buah."""
    P = [(-y0, z0), (y0, z0)]
    for b in B:
        d = r * r - (b[0] - x0) ** 2
        if d > 0: q = math.sqrt(d); P += [(b[1] + q * math.cos(k * math.tau / 40), b[2] + q * math.sin(k * math.tau / 40)) for k in range(40) if b[2] + q * math.sin(k * math.tau / 40) > z0 + .02]
    P = sorted(set(P)); H = []
    lintas = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    def rantai(Q):
        h = []
        for p in Q:
            while len(h) > 1 and lintas(h[-2], h[-1], p) <= 0: h.pop()
            h.append(p)
        return h
    h = rantai(P)[:-1] + rantai(P[::-1])[:-1]; i = h.index((y0, z0)); h = h[i:] + h[:i]; j = h.index((-y0, z0)); h = h[:j + 1]; T = [Vector((x0 + dx * math.sin(k * 1.3), y, z)) for k, (y, z) in enumerate(h)]; Q = []
    for a, b in zip(T, T[1:]):
        m = max(1, int((b - a).length / .05)); Q += [a.lerp(b, k / m) for k in range(m)]
    for q in (T[0], T[-1]): bola(q, (tb * 2.0, tb * 1.7, tb * 2.2), mat)          # simpul
    return pipa(Q + [T[-1]], tb, mat, 8, 1, halus=False)

@benda("pikap_durian", arah=-24, miring=72)
def b_pikap():
    cat = mat_cat("cat_biru", "#63b9d6"); krem = mat_cat("cat_krem", "#fbeecb"); tua = bahan("garis_biru", hexl("#2f7f9e"), .5); krom = mat_logam("krom", "#e2ded6", .2); gelap = bahan("gelap", hexl("#2f2b29"), .75)
    kaca = bahan("kaca_mobil", hexl("#35505c"), .10, kilap=.8); kayu_ = mat_serat("papan_bak", "#a8632c", "#d6924c", (1.6, 20, 20), .8, .2, .15); kayu_t = mat_serat("tiang_bak", "#7d4620", "#a86432", (18, 18, 2), .8, .2, .15); tl = bahan("tali_merah", hexl("#e8402a"), .7)
    XF, XB, R, YR, W = -.86, .88, .34, .60, .19; roda = []
    for s in (-1, 1): roda += ban_mobil(XF, s * YR, R, W, .012) + ban_mobil(XB, s * YR, R, W + .02, .115)
    lama = set(roda)
    # rangka, kap mesin, kabin
    kotak(.05, 0, .43, 2.45, .78, .14, gelap, bevel=.03); kotak(-1.17, 0, .455, .16, .92, .20, cat, bevel=.06)
    loft([(-1.335, .63, 0, .09, .22, 2.6), (-1.32, .635, 0, .19, .33, 2.8), (-1.26, .65, 0, .255, .405, 3), (-1.10, .67, 0, .295, .45, 3.2), (-.80, .69, 0, .325, .505, 3.4), (-.50, .70, 0, .34, .56, 3.8), (-.40, .70, 0, .34, .56, 3.8)], cat, 28)
    K = Kabin([(.34, -.18, .33, .55, .10), (.42, -.18, .375, .605, .12), (.70, -.18, .39, .63, .13), (.98, -.18, .38, .62, .14), (1.06, -.172, .365, .60, .15), (1.44, -.105, .29, .53, .15), (1.54, -.095, .265, .50, .16), (1.61, -.095, .215, .43, .15), (1.645, -.095, .12, .30, .10), (1.655, -.095, .05, .15, .045)]); K.badan(cat, krem, 1.50)
    tempel(K.depan, 0, 1.265, .475, .185, krom, .008, 6); tempel(K.depan, 0, 1.265, .445, .160, kaca, .016, 6); pipa([K.depan(0, z, .018) for z in (1.10, 1.26, 1.43)], .010, krom, 8)
    kilau = bahan("kilau", hexl("#86aebb"), .12, kilap=.8); serong = lambda f, k: (lambda u, z, o=0: f(u + (z - 1.265) * k, z, o))
    for u, w in ((-.27, .040), (-.19, .016), (.20, .040), (.28, .016)): tempel(serong(K.depan, -.55), u, 1.265, w, .125, kilau, .019, 9)
    for s in (-1, 1):
        f = K.samping(s, .38); tempel(f, .015, 1.265, .275, .175, krom, .008, 6); tempel(f, .015, 1.265, .248, .150, kaca, .016, 6); tempel(serong(f, .55), -.05, 1.265, .036, .115, kilau, .019, 9); tempel(serong(f, .55), .025, 1.265, .014, .115, kilau, .019, 9)
        pipa(tertutup([f(u, z, .002) for u, z in garis(.015, .94, .315, .515, 9, 80)]), .0065, tua, 8, 1, halus=False)          # garis pintu
        batang(f(.16, .93, .035), f(.27, .93, .035), .014, .014, krom, 12); batang(f(.17, .93, 0), f(.17, .93, .035), .010, .010, krom, 8)
        pipa([f(-.30, 1.02, .0), f(-.34, 1.08, .10), f(-.36, 1.17, .14)], .010, krom, 8); o = bola(f(-.36, 1.21, .15), (.020, .060, .070), krom)       # spion
        kotak(.02, s * .655, .335, .92, .15, .045, gelap, bevel=.02)          # pijakan
        for x in (XF, XB): ceruk(x, R, s * .40, s * .505, R + .068, gelap)
        busur(XF, R, s * .61, R + .100, -8, 190, .145, .058, cat); busur(XB, R + .055, s * .61, R + .090, -5, 185, .140, .050, cat)
        # lampu depan: dua mata bulat
        bola((-1.17, s * .475, .80), (.150, .118, .118), cat, 4); batang((-1.27, s * .475, .80), (-1.315, s * .475, .80), .122, .114, krom, 40); bola((-1.312, s * .475, .80), (.040, .098, .098), bahan("lensa", hexl("#fff4cc"), .12, kilap=.8), 4)
        bola((-1.265, s * .60, .64), (.035, .034, .034), bahan("sein", hexl("#f58a1a"), .25))
    # muka: kisi senyum dan bemper
    bola((-1.318, 0, .605), (.030, .245, .105), gelap, 4)
    for z, w, d in ((.655, .200, .0), (.605, .235, .0), (.555, .190, .0)): pipa([(-1.335, -w, z + .012), (-1.356, 0, z - .012), (-1.335, w, z + .012)], .0145, krom, 10)
    pipa([(-1.22, -.72, .365), (-1.39, -.60, .36), (-1.455, 0, .355), (-1.39, .60, .36), (-1.22, .72, .365)], .046, krom, 16)
    for s in (-1, 1): bola((-1.45, s * .26, .39), (.035, .035, .075), krom)
    pipa([(-1.15, 0, .965), (-.85, 0, 1.012), (-.56, 0, 1.040)], .011, krom, 8)
    # bak kayu
    x0, x1, YB, ZB, HB = .24, 1.52, .655, .70, .40; kotak((x0 + x1) / 2, 0, ZB - .035, x1 - x0 + .04, 2 * YB, .06, kayu_, bevel=.012); kotak((x0 + x1) / 2, 0, ZB - .09, x1 - x0, 1.0, .07, gelap)
    for k in range(3):
        z = ZB + .066 + k * .134
        for s in (-1, 1): kotak((x0 + x1) / 2, s * YB, z, x1 - x0 + .02, .034, .120, kayu_, (0, 0, 0), bevel=.012)
        for x in (x0, x1): kotak(x, 0, z, .034, 2 * YB - .03, .120, bahan("papan_l", hexl("#bb7638"), .55, hexl("#d08a46"), 5, .2, 30, kilap=.12), bevel=.012)
    for s in (-1, 1):
        for x, t in ((x0 + .05, .40), ((x0 + x1) / 2, .26), (x1 - .05, .40)): kotak(x, s * (YB + .030), ZB + .415 - t / 2, .060, .032, t, kayu_t, bevel=.010)
    for s in (-1, 1): kotak(x1 + .030, s * .40, ZB + .185, .032, .060, .46, kayu_t, bevel=.010)
    for s in (-1, 1): bola((x1 + .02, s * .56, ZB - .09), (.03, .045, .035), bahan("lampu_blk", hexl("#e2361f"), .25))
    # durian menggunung, tali, gantungan
    bh = [buah(i, 150, 1.45) for i in range(3)]; rnd = random.Random(4); sk = .205; rr = .186; B = gunung_buah(52, rr, ZB, (x0 + x1) / 2 + .01, .67, .68, ZB + HB, .95, 3)
    for b in B: salin(bh[rnd.choice((0, 1, 1, 2, 2))], b, arahkan((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-.1, 1)), rnd.uniform(0, 6)), sk * rnd.uniform(.94, 1.06))
    for x in (.60, 1.17): tali_ikat(B, sk * 1.05, x, YB + .04, ZB + .24, tl)
    for x, z in ((.42, .86), (1.36, .84)):      # dua buah digantung di sisi bak
        for s in (-1,): pipa([(x, s * (YB + .02), ZB + HB + .02), (x, s * (YB + .07), ZB + HB + .01), (x, s * (YB + .15), z + .20)], .012, tl, 8); salin(bh[1], (x, s * (YB + .18), z), (.12, .1, x * 3), .150)
    p = (-.12, -.02, 1.81); salin(bh[2], p, arahkan((-.55, -.35, .7), 1), .185); tali_ikat([p], .200, -.12, .47, 1.55, tl, .015)            # satu lagi di atap
    # seluruh bodi menukik ke belakang karena beban; roda tetap di tanah
    e = kosong((-.45, 0, .40), (0, math.radians(9.5), 0)); bpy.context.view_layer.update(); balik = Matrix.Translation((.45, 0, -.40))
    for o in list(bpy.context.scene.objects):
        if o is e or o in lama or o.hide_render or o.parent: continue
        o.parent = e; o.matrix_parent_inverse = balik
    pagar_semua()

if __name__ == "__main__": jalankan(sys.argv[1:])
