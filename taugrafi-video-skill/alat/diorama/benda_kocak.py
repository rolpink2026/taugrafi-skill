from miniatur import *
import miniatur as mn
import benda_alam as A, benda_bangunan as BB
from benda_bangunan import mw, Rajut, camp, kali
from benda_festival import buah, arahkan, pipa, lengkung, bola, janur, marigold, mat_serat, b_gunungan
from benda_warga import warnai, putar_profil, tutup_kepala, kaus, RK, ZK, SAWO, LANGSAT, KUNYIT
from benda_durian import kulit_warna, pongge, daging_emas
from benda_pasar import daun
"""Benda G: adegan jenaka. Kethek memeluk durian, warga metik durian sambil rebahan, dan gunungan yang sudah ludes."""

# ------------------------------------------------------------------ alat bantu
def kosong(induk=None, loc=(0, 0, 0), rot=(0, 0, 0), sk=1.0):
    e = bpy.data.objects.new("e", None); bpy.context.collection.objects.link(e); e.location = loc; e.rotation_euler = rot; e.scale = (sk,) * 3
    if induk: e.parent = induk
    return e
def bola_cat(r, warna, mat, sub=6, geser=None, buang=None, loc=(0, 0, 0), rot=(0, 0, 0), induk=None, nama="bola_cat"):
    """elipsoid bercat: warna(n) -> rgb untuk arah satuan n; geser(n) = pengali jari-jari; buang(n) = titik yang tidak dipakai."""
    bm = bmesh.new(); lay = bm.loops.layers.float_color.new("col"); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); w = {}
    for v in bm.verts:
        n = v.co.normalized(); w[v] = (*warna(n), 1); k = geser(n) if geser else 1; v.co = Vector((n.x * r[0] * k, n.y * r[1] * k, n.z * r[2] * k)); v.tag = bool(buang and buang(n))
    for f in bm.faces:
        for l in f.loops: l[lay] = w[l.vert]
    if buang: bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.tag], context="VERTS")
    o = dari_bm(nama, bm, mat); o.location = loc; o.rotation_euler = rot
    if induk: o.parent = induk
    return o
def cat(o, c, mat, induk=None):
    warnai(o, c); o.data.materials.clear(); o.data.materials.append(mat)
    if induk: o.parent = induk
    return o
def ss(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def arah_(az, el): az, el = math.radians(az), math.radians(el); return Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))      # az 0 = depan (-y)
def di(r, az, el, k=1.0): d = arah_(az, el); return Vector((d.x * r[0], d.y * r[1], d.z * r[2])) * k
def lumer(r, bercak, tebal, mat, loc=(0, 0, 0), rot=(0, 0, 0), induk=None, sub=6, hindar=None):
    """lelehan daging durian yang menempel di permukaan elipsoid r; bercak = [(az, el, jari° mendatar, jari° tegak), ...]."""
    def m(n):
        s = 0
        for az, el, a, b in bercak:
            d = arah_(az, el); u = Vector((math.cos(math.radians(az)), math.sin(math.radians(az)), 0)); w = u.cross(d)
            if n.dot(d) > 0: s += math.exp(-((n.dot(u) / math.sin(math.radians(a))) ** 2 + (n.dot(w) / math.sin(math.radians(b))) ** 2) * .9)
        return s + .10 * noise.noise(n * 9) - (2.5 * ss(-.05, .45, hindar(n)) if hindar else 0)
    kuning = hexl("#ffbe1c")
    return bola_cat(r, lambda n: kuning, mat, sub, lambda n: 1 - .012 + tebal * ss(.30, .85, m(n)) + .02 * ss(.8, 1.6, m(n)), lambda n: m(n) < .22, loc, rot, induk, "lumer")
def mat_lumer(): return mw("lumer", .30, .05, 9, .05, 20, kilap=.6)
def pancar(nama, c, e=1.0):
    m = bahan(nama, hexl(c), .3); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (*hexl(c), 1); b.inputs["Emission Strength"].default_value = e; return m

# ------------------------------------------------------------------ 1. kethek
@benda("kethek", arah=14, miring=76)
def b_kethek():
    bulu = mw("bulu", .62, .07, 7, .35, 55, kilap=.3); CK, CT, KR = map(hexl, ("#a9623a", "#8b4b2a", "#f6d5a6")); cck, ckr = "#a9623a", "#f6d5a6"; rnd = random.Random(3)
    # dahan
    kulit = bahan("kulit_kayu", hexl("#7c6753"), .85, hexl("#a08a72"), 5, .7, 18); kd = [(-1.22, .02, .30), (-.6, .0, .27), (0, 0, .25), (.6, 0, .28), (1.20, .02, .33)]
    pipa(kd, [.25, .23, .235, .24, .27], kulit, 28)
    for (p, q, r) in ((kd[0], kd[1], .25), (kd[-1], kd[-2], .27)):       # penampang potong: lingkar tahun
        d = (Vector(p) - Vector(q)).normalized()
        for k, (f, c) in enumerate(((.90, "#e3bb82"), (.66, "#c89758"), (.56, "#e8c48e"), (.32, "#c89758"), (.22, "#ecca97"))): batang(Vector(p) - d * .02, Vector(p) + d * (.012 + .005 * k), r * f, r * f, bahan(f"cincin{k}", hexl(c), .7), 32)
    pipa([(-.86, .0, .42), (-.95, .0, .62), (-1.06, -.02, .76)], [.085, .06, .045], kulit, 14)         # ranting berdaun
    for (x, z, ry, rz, s) in ((-1.05, .74, -.35, 2.6, .40), (-1.06, .76, -.9, 1.3, .36), (-1.03, .72, -.4, -.1, .34)):
        o = daun(1.0, .50, .35); o.location = (x, -.02, z); o.rotation_euler = (ry * .6, ry, rz); o.scale = (s,) * 3; o.hide_render = False
    # badan
    b = kosong(loc=(0, .06, .46))
    def perut(a, z): e = ss(1.0, .86, math.hypot(a / .95, (z - .36) / .34)); return camp(CK, KR, e)
    o = putar_profil([(.20, .0), (.36, .04), (.415, .20), (.39, .42), (.30, .66), (.22, .82), (.17, .92)], perut, ey=.92); o.data.materials.clear(); o.data.materials.append(bulu); o.parent = b
    # durian terbelah di pelukan
    kulit_warna("#6d7a22", "#97913a", "#c3bd45", "#8d9a30"); g = kosong(loc=(.0, -.52, .93), rot=(math.radians(-16), math.radians(9), 0), sk=.43); bag = durian_belah(3, daging_emas())
    for o in bag: o.parent = g
    # kaki menjuntai, telapak ke depan
    for s in (-1, 1):
        cat(pipa([(s * .20, .02, .60), (s * .42, -.30, .66), (s * .47, -.46, .46), (s * .46, -.46, .26)], [.17, .155, .115, .095], None, 20), cck, bulu)
        f = kosong(loc=(s * .47, -.52, .17), rot=(math.radians(-62), 0, s * .22))
        cat(bola((0, -.03, 0), (.125, .20, .085), None, 4), cck, bulu, f); cat(bola((0, -.035, -.028), (.105, .175, .075), None, 4), ckr, bulu, f)
        for k, x in enumerate((-.085, -.03, .03, .085)): cat(bola((x, -.215 + abs(x) * .45, -.012), (.036, .055, .042), None, 3), ckr, bulu, f)
    # lengan memeluk
    for s in (-1, 1):
        cat(pipa([(s * .22, .02, 1.20), (s * .44, -.12, 1.06), (s * .50, -.40, .86), (s * .37, -.66, .82 + .02 * s)], [.13, .12, .105, .09], None, 20), cck, bulu)
        h = kosong(loc=(s * .325, -.70, .825 + .02 * s), rot=(0, s * -.25, 0))
        cat(bola((0, 0, 0), (.105, .085, .095), None, 4), ckr, bulu, h)
        for k in range(4): cat(pipa([(s * .02, -.02, .062 - k * .042), (s * -.07, -.055, .066 - k * .044), (s * -.135, -.03, .064 - k * .044)], [.033, .034, .028], None, 10, 5), ckr, bulu, h); cat(bola((s * -.135, -.03, .064 - k * .044), .028, None, 2), ckr, bulu, h)
    # ekor melingkar
    P = [Vector((.16, .36, .56)), Vector((.50, .46, .58)), Vector((.82, .36, .74))]; c = Vector((.86, .22, 1.16))
    for k in range(16): a = math.radians(-50 + k * 40); r = .36 * (1 - k / 15 * .78); P.append(c + Vector((r * math.cos(a), -.012 * k, r * math.sin(a))))
    cat(pipa(P, [.095, .088, .082, .078, .074, .07, .064, .055], None, 18, 6), cck, bulu); cat(bola(P[-1], .055, None, 3), cck, bulu)
    # kepala
    K = kosong(loc=(0, -.06, 1.72), rot=(math.radians(4), math.radians(-7), math.radians(4))); RH = (.56, .50, .50)
    def muka(n):
        if n.y > 0: return CK
        az = math.degrees(math.atan2(n.x, -n.y)); el = math.degrees(math.asin(max(-1, min(1, n.z)))); e = max(ss(1.03, .95, math.hypot((abs(az) - 20) / 27, (el - 8) / 27)), ss(1.03, .95, math.hypot(az / 44, (el + 22) / 26))); return camp(CK, KR, e)
    bola_cat(RH, muka, bulu, 6, induk=K, nama="kepala")
    for s in (-1, 1):       # telinga
        t = kosong(K, (s * .575, .03, .06), (0, 0, s * .35)); cat(bola((0, 0, 0), (.20, .085, .215), None, 4), cck, bulu, t); cat(bola((s * .012, -.052, -.005), (.135, .05, .150), None, 4), "#f0b48a", bulu, t)
    for x, z, dx in ((-.05, .47, -.13), (.02, .485, .02), (.08, .465, .15)): cat(pipa([(x, -.04, z - .04), (x + dx * .35, -.07, z + .09), (x + dx, -.13, z + .15)], [.055, .04, .008], None, 12), cck, bulu, K)      # jambul
    RM = (.30, .215, .215); M = Vector((0, -.375, -.165)); gelap, lidah, tepi = map(hexl, ("#6d1c18", "#f0716a", "#8b4b2a"))
    def mulut(n):       # 1 di dalam mulut menganga (D rebah)
        if n.y > 0: return -1
        x = n.x / .56; at = .02 + .16 * x * x; return min((at - n.z) * 7, (1 - math.hypot(x, (at - n.z) / .74)) * 4.5)
    def wm(n):
        q = mulut(n); w = camp(KR, gelap, ss(-.12, .12, q))
        if q > 0 and math.hypot(n.x / .36, (n.z + .66) / .30) < 1: w = camp(w, lidah, ss(0, .5, q))
        return w
    bola_cat(RM, wm, bulu, 7, lambda n: 1 - .10 * ss(.0, .9, mulut(n)), loc=M, induk=K, nama="moncong")
    cat(bola(M + di(RM, 0, 52, 1.0), (.075, .05, .045), None, 4), "#5a2c1a", mw("hidung", .3, .03, kilap=.6), K)
    hitam = bahan("mata", hexl("#1d1410"), .12, kilap=.8); putih = pancar("binar", "#ffffff", .7)
    for s in (-1, 1):       # mata besar berbinar
        d = arah_(s * 21, 9); m = bola(di(RH, s * 21, 9, .955), (.088, .05, .112), hitam, 4); m.rotation_euler = (math.radians(-4), 0, math.radians(s * 21)); m.parent = K
        for dx, dz, r in ((-.030, .042, .033), (.034, -.040, .018), (.030, .030, .012)): o = bola(di(RH, s * 21, 9, 1.0) + Matrix.Rotation(math.radians(s * 21), 3, "Z") @ Vector((dx + (.012 if s < 0 else 0), -.026 - .006 * (r < .03), dz)), (r, r * .5, r), putih, 3); o.parent = K
        cat(pipa([di(RH, s * a, e, 1.01) for a, e in ((10, 37), (20, 39), (31, 32))], [.012, .022, .012], None, 10), "#6b3620", bulu, K)     # alis terangkat
        cat(bola(di(RH, s * 40, -9, .985), (.075, .02, .05), None, 3), "#f59a7a", bulu, K).rotation_euler.z = math.radians(s * 40)
    # belepotan daging durian
    L = mat_lumer(); lumer(RM, [(-54, 2, 22, 15), (-46, -24, 14, 15), (-20, -56, 14, 11), (-30, -72, 9, 14), (14, -57, 11, 9), (46, -36, 15, 17), (54, -2, 24, 17), (36, 14, 11, 8), (-14, 27, 12, 8)], .11, L, M, (0, 0, 0), K, 7, mulut)
    lumer(RH, [(-44, -20, 9, 7), (43, 3, 4, 4), (6, 29, 5, 4.5)], .035, L, (0, 0, 0), (0, 0, 0), K)
    for x, y, z, u, rr in ((.62, -.10, .535, .10, .7),):       # secuil daging jatuh di dahan
        o = pongge((u * .8, u * .8, u * 1.3), 3.3, daging_emas(), 4); o.location = (x, y, z); o.rotation_euler = (1.4, 0, rr)

# ------------------------------------------------------------------ 2. metik durian sambil rebahan
@benda("rebahan", arah=8, miring=71)
def b_rebahan():
    rnd = random.Random(8); BB.R.seed(5); AX, AY, G = 3.20, 2.45, .13
    # alas rumput bundar tipis
    BB.alas(AX, AY, G, 2.15, -3, seed=3); bm = bmesh.new()
    for _ in range(7):
        a = rnd.uniform(0, 6.28); d = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-d.y, d.x, 0)) * .012; b = d * rnd.uniform(0, .03); h = rnd.uniform(.05, .09); c = b + d * .02 + Vector((0, 0, h * .6)); u = b + d * .05 + Vector((0, 0, h))
        v = [bm.verts.new(p) for p in (b - s, b + s, c + s * .8, c - s * .8, u)]; bm.faces.new(v[:4]); bm.faces.new((v[3], v[2], v[4]))
    rp = dari_bm("rumput", bm, bahan("rumput", hexl("#93bb42"), .6, acak_objek=.22)); rp.hide_render = True
    TX, TY, TS = .10, -.50, math.radians(3); tx, ty = 1.02, .43       # tikar: pusat, putaran, setengah ukuran
    for _ in range(1500):
        a = rnd.uniform(0, 6.28); r = math.sqrt(rnd.uniform(0, .93)); x, y = r * math.cos(a) * AX / 2, r * math.sin(a) * AY / 2
        if abs(x - TX) < tx + .04 and abs(y - TY) < ty + .06: continue
        salin(rp, (x, y, G - .012), (0, 0, rnd.uniform(0, 6.28)), rnd.uniform(.7, 1.3))
    # tikar anyaman bergaris tepi
    t = kosong(loc=(TX, TY, G + .035), rot=(0, 0, TS)); W = lambda a, b: (hexl(a), hexl(b))
    for x0, x1, y0, y1, w in ((-tx, tx, -ty + .10, ty - .10, W("#f0d79a", "#d9b468")), (-tx, tx, -ty, -ty + .10, W("#d8452c", "#f0d79a")), (-tx, tx, ty - .10, ty, W("#d8452c", "#f0d79a"))):
        BB.anyaman((x0, y0, 0), (x1 - x0, 0, 0), (0, y1 - y0, 0), round((x1 - x0) / .05), round((y1 - y0) / .05), *w, tebal=.014).parent = t
    # pohon durian cebol
    kayu = bahan("kayu", hexl("#97795a"), .85, hexl("#b89c7c"), 7, .5, 28); PX, PY = .66, .52; ZT = 1.60
    A.lengkung([(PX + .04, PY, G - .03), (PX - .03, PY, .50), (PX + .03, PY, .95), (PX, PY, ZT)], .19, .10, kayu, 20)
    for k in range(6): a = k * math.tau / 6 + .3; A.lengkung([(PX + .08 * math.cos(a), PY + .08 * math.sin(a), G + .34), (PX + .18 * math.cos(a), PY + .18 * math.sin(a), G + .14), (PX + .35 * math.cos(a), PY + .35 * math.sin(a), G - .01)], .06, .025, kayu, 10, 8)
    daun_ = [A.rumpun(s) for s in (1, 2, 3, 4)]; ico = bmesh.new(); bmesh.ops.create_icosphere(ico, subdivisions=3, radius=1); isi = dari_bm("isi", ico, bahan("dalam", hexl("#4a6a22"), .9)); isi.hide_render = True
    tajuk = [(.60, .55, 2.14, .50, .36), (.10, .42, 1.86, .48, .32), (1.12, .40, 1.77, .46, .31), (-.42, .40, 1.63, .42, .27), (1.38, .35, 1.42, .34, .23), (.62, .10, 1.74, .46, .30), (-.88, .50, 1.33, .34, .22), (.2, .95, 1.72, .45, .3), (1.0, .95, 1.66, .42, .28)]
    for x, y, z, r, h in tajuk:
        salin(isi, (x, y, z), (0, 0, 0), (r * .80, r * .80, h * .70)); A.lengkung([(PX, PY, 1.0), (PX + (x - PX) * .45, PY + (y - PY) * .45, min(1.30, z)), (x, y, z - .06)], .07, .03, kayu, 10, 10)
        n_ = round(84 * (r / .5) ** 1.2)
        for i, p in enumerate(titik_bola(n_)):
            if p.z < -.5 and rnd.random() < .7: continue
            q = Vector((p.x * r, p.y * r, p.z * h)) * rnd.uniform(.86, 1.08); nr = Vector((p.x / r, p.y / r, p.z / h + .8)).normalized()
            salin(rnd.choice(daun_), Vector((x, y, z)) + q, arahkan(nr, rnd.uniform(0, 6.28)), rnd.uniform(1.1, 1.45))
    # orang: kerangka boneka direbahkan. Setempat: +z = arah kepala, -y = atas, +x = ke kamera
    S = 1.95; dasar = G + .055; e = kosong(); m = Matrix(((0, 0, 1), (-1, 0, 0), (0, -1, 0))).to_4x4(); e.matrix_world = Matrix.Translation((TX - .62, TY + .02, dasar + .123 * S)) @ Matrix.Rotation(TS, 4, "Z") @ m @ Matrix.Scale(S, 4)
    ku, celana, baju = "#b87848", "#2f6fa8", kaus("#f4583a", "#fff0d0", .325, .375)
    atas = kosong(e, (0, .11, .24)); atas.matrix_local = Matrix.Translation((0, .11, .24)) @ Matrix.Rotation(math.radians(9), 4, "X") @ Matrix.Translation((0, -.11, -.24)); bpy.context.view_layer.update()
    o = putar_profil([(.095, .215), (.130, .222), (.136, .25), (.137, .34), (.130, .41), (.112, .450), (.082, .478), (.055, .490)], baju); o.parent = atas
    warnai(bola((0, .0, .225), (.126, .108, .072), None, 4), celana).parent = e
    # kepala menoleh ke kamera
    ke = kosong(atas, (0, -.045, ZK - .005), (math.radians(2), 0, math.radians(56))); K = [warnai(bola((0, 0, 0), (RK, RK * .97, RK * .97), None, 5), ku)]; mata = bahan("mata", hexl("#1d1410"), .2, kilap=.7); r3 = (RK, RK * .97, RK * .97)
    for s in (-1, 1):
        m_ = bola(di(r3, s * 21, -1, .955), (.0195, .012, .023), mata); m_.rotation_euler.z = math.radians(s * 21); K.append(m_); K.append(warnai(bola((s * RK * .98, .008, -.012), (.022, .024, .032), None), ku))
    K.append(pipa([di(r3, a, el, 1.0) for a, el in ((-13, -21), (-7, -26), (0, -28), (7, -26), (13, -21))], .0052, bahan("senyum", hexl("#6b2f1c"), .5), 8, 4)); rb = mw("rambut_k", .75, .06, 9, .2, 40, kilap=.2)
    for o in tutup_kepala("cepak"): o.data.materials.clear(); o.data.materials.append(rb); K.append(o)
    for o in K: o.parent = ke
    # buah: satu di genggaman, lainnya nyaris menyentuh rumput
    B = [A.buah_durian(s, 120) for s in (0, 5)]; pegang = Vector((.06, -.36, 1.17)); tk = bahan("tangkai_m", hexl("#8a9440"), .7, hexl("#7d6a38"), 6, .2, 40)
    for x, y, z, s, k, zt, yt in ((*pegang, .225, 0, 1.62, .15), (-1.10, .36, G + .245, .22, 1, 1.24, .45), (1.38, .02, G + .245, .225, 1, 1.38, .25), (1.06, .72, G + .30, .215, 0, 1.6, .7), (.22, .84, G + .36, .21, 0, 1.6, .8)):
        salin(B[k], (x, y, z), (rnd.uniform(-.1, .1), rnd.uniform(-.1, .1), rnd.uniform(0, 6.28)), s); A.lengkung([(x + .02, y, z + s * 1.12), (x + .05, y + (yt - y) * .25, z + (zt - z) * .6), (x, yt, zt)], .017, .022, tk, 8, 6)
    # lengan: dekat kamera jadi bantal, yang jauh terulur memegang durian
    im = (atas.matrix_world).inverted(); tg = im @ (pegang + Vector((.055, -.13, -.195))); b = Vector((-.112, 0, .425)); si = b + (tg - b) * .5 + Vector((-.01, .0, .035))
    def lengan(b, si, t):
        d = (si - b).normalized(); p = b + (si - b) * .62
        for o in (warnai(pipa([b, si, t], [.043, .038, .034], None, 14, 8), ku), warnai(bola(t, (.044, .044, .048), None), ku), warnai(pipa([b - d * .02, (b + p) / 2, p], [.050, .053, .053], None, 16, 8), "#f4583a"), warnai(bola(b, .052, None), "#f4583a")): o.parent = atas
    lengan(b, si, tg); lengan(Vector((.112, 0, .425)), Vector((.275, .055, .555)), Vector((.10, .085, .69)))
    # kaki: satu ditekuk menapak, satu disilangkan di atasnya
    def kaki(P, tapak, rot):
        for o in (warnai(bola(P[0], .060, None), celana), warnai(pipa(P, [.052, .046, .034], None, 16, 8), ku), warnai(pipa(lengkung(P, 20)[:15], [.066, .066, .064, .062], None, 20, 1, halus=False), celana)): o.parent = e
        f = kosong(e, tapak, rot); warnai(bola((0, -.028, 0), (.042, .070, .028), None, 4), ku).parent = f
        for k in range(4): warnai(bola((-.028 + k * .019, -.094 + abs(k - 1.2) * .006, .004), (.012, .014, .013), None, 2), ku).parent = f
    kaki([(.058, .012, .235), (.075, -.29, .055), (.075, .06, -.105)], (.075, .095, -.115), (math.radians(0) + math.radians(90), 0, 0))
    kaki([(-.058, .0, .235), (-.020, -.345, .115), (.075, -.365, -.20)], (.080, -.380, -.222), (0, 0, 0))
    # sepasang sandal di rumput dan setengah durian di tepi tikar
    for x, y, a in ((-.46, -1.01, .32), (-.10, -1.04, .08)):
        s = kosong(loc=(x, y, G + .035), rot=(0, 0, a), sk=1.2); biru = bahan("sandal", hexl("#2aa3cf"), .5); o = bola((0, 0, 0), (.135, .062, .022), biru, 3); o.parent = s
        for q in (-1, 1): o = pipa([(.075, 0, .015), (.035, q * .035, .055), (-.035, q * .055, .010)], .012, bahan("tali_s", hexl("#fff0d0"), .5), 8, 5); o.parent = s

# ------------------------------------------------------------------ 3. gunungan ludes
@benda("gunungan_ludes", arah=28, miring=68)
def b_ludes():
    b_gunungan(); bpy.context.view_layer.update(); S_ = bpy.context.scene; rnd = random.Random(21)
    # bingkai kamera disamakan dengan "gunungan": titik terluarnya disimpan sebagai pagar tak tergambar
    T = [o.matrix_world @ v.co for o in S_.objects if o.type == "MESH" and not o.hide_render for v in list(o.data.vertices)[::max(1, len(o.data.vertices) // 400)]]
    bm = bmesh.new(); [bm.verts.new(p) for p in T]; h = bmesh.ops.convex_hull(bm, input=bm.verts[:]); tepi = {v for v in h["geom"] if isinstance(v, bmesh.types.BMVert)}; P = [v.co.copy() for v in tepi]; bm.free()
    for i in range(0, len(P), 380): me = bpy.data.meshes.new("pagar"); me.from_pydata(P[i:i + 380], [], []); obj("pagar", me)
    # buang isi: durian, inti, kenikir, janur puncak; rumbai rontok sebagian
    for o in list(S_.objects):
        if o.type != "MESH" or o.name.startswith("pagar"): continue
        n = o.name; bh = o.data.materials[0].name if o.data.materials else ""
        if o.hide_render: continue
        if n.startswith(("buah", "kenikir")) or bh.startswith("inti"): bpy.data.objects.remove(o); continue
        if n.startswith("janur"):
            z1 = max(v.co.z for v in o.data.vertices)
            if z1 > 1.5 or (z1 < .5 and rnd.random() < .30) or (z1 >= .5 and rnd.random() < .35): bpy.data.objects.remove(o)
    zt, H = .46, 1.80; bb = mat_serat("bambu", "#c79a4c", "#e6c47c", (18, 18, 1.5), .42, .1); bg = mat_serat("bambu_g", "#a8792f", "#cfa052", (18, 18, 1.5), .5, .1); ij = bahan("ijuk", hexl("#5b3a20"), .9)
    R = lambda f: .70 * (1 - f) + .055; n = 10; rs = [math.tau * (i + .35) / n for i in range(n)]
    def tt(a, f, t=0): r = R(f) + t; return Vector((r * math.cos(a), r * math.sin(a), zt + .02 + (H - .05) * f))
    for i, a in enumerate(rs):       # bilah tegak, ujungnya mencuat di puncak
        u = 1.06 + .03 * (i % 3); batang(tt(a, 0), tt(a, u), .030, .022, bb, 12); 
        for f in (.13, .45, .74): p = tt(a, f + .02 * (i % 2)); d = (tt(a, 1) - tt(a, 0)).normalized(); batang(p - d * .012, p + d * .012, .035, .035, bb, 12)
    for j, f in enumerate((.03, .24, .45, .64, .81, .94)):       # gelang bambu, makin ke atas makin miring
        g = Vector((rnd.uniform(-.02, .02), rnd.uniform(-.02, .02), 0)); L = [tt(math.tau * k / 40, f, .028) + Vector((0, 0, (.0, .02, .03, .035, .05, .03)[j] * math.sin(math.tau * k / 40 + j * 1.9))) + g * (j > 0) for k in range(41)]; pipa(L, .024 - .001 * j, bg, 10, 1, halus=False)
        for a in rs: p = tt(a, f, .012); q = tt(a, f + .02, .012); d = (q - p).normalized(); batang(p - d * .022, p + d * .022, .046, .044, ij, 10)      # tali ijuk
    batang((0, 0, zt), (0, 0, zt + H), .035, .03, bg, 14)
    # sisa tali bekas gantungan
    for a, f, l in ((rs[7], .45, .20), (rs[8], .64, .16), (rs[6], .24, .15), (rs[9], .24, .18), (rs[5], .64, .14), (rs[0], .45, .16)):
        p = tt(a, f, .05); pipa([p, p + Vector((.02, -.01, -l * .5)), p + Vector((-.015, -.01, -l))], .011, BB.tali(), 8, 5)
    # janur kusut di puncak: beberapa helai layu ke mana-mana, satu masih tegak dengan ujung patah
    zp = zt + H
    for a, L, e0, e1, w, pt, pk in ((-75, .62, 50, -100, .12, 2.6, .5), (-28, .80, 66, -100, .13, -2.2, .8), (8, .98, 58, -210, .11, 1.5, 1.2), (70, .60, 30, -95, .12, -2.8, .6), (34, .78, 88, -160, .13, .5, 5.0), (172, .72, 12, -95, .12, 3.0, .7), (205, 1.0, 72, -250, .11, -1.4, 1.5), (240, .55, 40, -98, .13, 2.2, .45)):
        a = math.radians(a); janur((.05 * math.cos(a), .05 * math.sin(a), zp - .10), a, L, e0, e1, w, pt, 40, pk)
    # satu durian tersisa, tergelincir ke tepi jodang
    B = buah(1); salin(B, (-.46, -.83, zt + .115), arahkan((-.80, -.30, .60), 1.0), .20)
    # kulit durian kosong di tanah
    for i, (loc, rot, s) in enumerate((((-.92, -1.08, .12), (math.radians(-48), .5, math.radians(24)), .19), ((-.40, -1.07, .13), (math.radians(-62), -.8, math.radians(8)), .16))):
        kulit_warna("#77802a", "#aaa03e", "#b8b346", "#8d9234"); e = kosong(loc=loc, rot=rot, sk=s)
        for o in durian_belah(3 + i):
            if o.name.startswith("pongge"): bpy.data.objects.remove(o)
            else: o.parent = e
    m = marigold()
    for x, y in ((.30, -.62), (.62, -.30), (-.70, .10), (.05, -.45), (-.15, .5), (.70, .45), (-.62, -.60)): salin(m, (x, y, zt + .05), (rnd.uniform(0, 6), rnd.uniform(0, 6), 0), .066)

if __name__ == "__main__": jalankan(sys.argv[1:])
