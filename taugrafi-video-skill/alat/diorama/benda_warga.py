from miniatur import *
from benda_bangunan import mw, Rajut, camp, kali, alas, rumpun, tanam
from benda_festival import buah, arahkan, pipa, bola, mat_serat, b_gunungan
import benda_bangunan as benda_b
"""Benda D: warga desa (boneka kayu) berebut durian, dan gunungan durian yang diarak dengan dipikul."""

# ------------------------------------------------------------------ boneka kayu
# Boneka berdiri di z=0 menghadap -y, tinggi ±0,75. Baju dan kain dicat per muka: fungsi warna(sudut, z); sudut 0 = depan, + = kanan layar.
SAWO, LANGSAT, KUNYIT = "#b87848", "#dba271", "#cb8e5a"
RAMBUT = "#2a1f1b"
def cat_kayu(): return mw("cat_kayu", .42, .05, 7, .0, kilap=.45)
def polos(c): c = hexl(c); return lambda a, z: c
def kaus(c, strip=None, z0=.0, z1=.0):
    c, s = hexl(c), hexl(strip or c); return lambda a, z: s if z0 < z < z1 else c
def lurik(c1, c2, c3, n=22):
    """surjan lurik: garis tegak rapat, belahan depan berkancing."""
    c1, c2, c3 = map(hexl, (c1, c2, c3))
    def f(a, z):
        if abs(a) < .035: return kali(c1, .45)
        t = (a / math.tau * n) % 1; return c2 if t < .30 else (c3 if .46 < t < .56 else c1)
    return f
def kebaya(c, dalam, selendang=None):
    """kebaya kerah V dengan kemben, tepi emas, dan selendang menyilang."""
    c, d, e = hexl(c), hexl(dalam), hexl("#f3cf6a"); s = hexl(selendang) if selendang else None
    def f(a, z):
        if s:
            t = z - .385 - .085 * math.sin(a)
            if abs(t) < .030: return s
        v = .62 * max(0, (z - .325) / .15); 
        if abs(a) < v: return d
        return e if abs(a) < v + .10 or z < .275 else c
    return f
def parang(c1, c2, n=7, k=15):
    """kain batik bergaris miring (parang) dengan titik-titik di antaranya."""
    c1, c2 = hexl(c1), hexl(c2); m = camp(c1, c2, .45)
    def f(a, z):
        t = (a / math.tau * n + z * k * .6) % 1; u = (a / math.tau * n * 3 - z * k * 1.4) % 1
        return c2 if t < .34 else (m if .55 < t < .80 and u < .5 else c1)
    return f
def kotak2(c1, c2, c3, n=11, k=19):
    """sarung kotak-kotak."""
    c1, c2, c3 = map(hexl, (c1, c2, c3))
    def f(a, z):
        p, q = (a / math.tau * n) % 1 < .26, (z * k) % 1 < .26
        return c3 if p and q else (c2 if p or q else c1)
    return f

def putar_profil(prof, warna, N=150, halus=8, ey=.90, geser=None, nama="badan"):
    """badan bubut: prof = [(r, z)], diperhalus catmull-rom; warna(sudut, z)."""
    P = [Vector((r, z)) for r, z in prof]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; q = []
    for i in range(1, len(P) - 2):
        for k in range(halus):
            t = k / halus; a, b, c, d = P[i - 1:i + 3]; q.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    q.append(P[-2]); J = Rajut()
    def p(j, k):
        a = math.tau * k / N; r, z = max(q[j].x, 0), q[j].y; v = Vector((r * math.sin(a), -r * math.cos(a) * ey, z)); return v + geser(v) if geser else v
    for j in range(len(q) - 1):
        for k in range(N):
            sd = [math.tau * i / N - (math.tau if i > N / 2 else 0) for i in (k, k + 1)]; za, zb = q[j].y, q[j + 1].y
            J.muka((p(j, k), p(j, k + 1), p(j + 1, k + 1), p(j + 1, k)), [warna(sd[0], za), warna(sd[1], za), warna(sd[1], zb), warna(sd[0], zb)])
    J.muka([p(0, k) for k in range(N)][::-1], warna(3, q[0].y)); return J.jadi(nama, cat_kayu(), halus=True, lebur=True)
def topong(r, no, co, warna, nama="rambut", sk=(1, 1, 1)):
    """kulit bola terpotong bidang (rambut, blangkon); sisi searah `no` dibuang. warna(n) -> rgb."""
    bm = bmesh.new(); lay = bm.loops.layers.float_color.new("col"); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=r)
    for v in bm.verts: v.co = Vector((v.co.x * sk[0], v.co.y * sk[1], v.co.z * sk[2]))
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, clear_outer=True)
    for f in bm.faces:
        w = warna(f.calc_center_median() / r)
        for l in f.loops: l[lay] = (*w, 1)
    o = dari_bm(nama, bm, cat_kayu()); m = o.modifiers.new("t", "SOLIDIFY"); m.thickness = .012; m.offset = -1; return o
def warnai(o, c):
    me = o.data; at = me.color_attributes.new("col", "FLOAT_COLOR", "CORNER"); c = (*hexl(c), 1)
    for d in at.data: d.color = c
    me.materials.clear(); me.materials.append(cat_kayu()); return o

RK = .137; ZK = .605           # jari-jari dan tinggi pusat kepala
def tutup_kepala(jenis, warna=None):
    L = []
    if jenis in ("rambut", "sanggul", "cepak"):
        no, co = dict(rambut=((0, -.66, -.75), (0, -.060, .030)), sanggul=((0, -.80, -.60), (0, -.062, .040)), cepak=((0, -.58, -.81), (0, -.055, .050)))[jenis]; h = lambda n: hexl(RAMBUT)
        L.append(topong(RK * 1.10, Vector(no).normalized(), Vector(co), h, sk=(1, 1, 1.02 if jenis != "cepak" else 1.08)))
        if jenis == "rambut":      # poni belah dan jambul kecil bocah
            for x, u in ((-.070, -.35), (-.022, -.15), (.030, .15), (.076, .35)): o = warnai(bola((x, -.098 + abs(x) * .32, .080), (.034, .034, .044), None), RAMBUT); o.rotation_euler.y = u; L.append(o)
        if jenis == "cepak":       # jambul pemuda
            for x, y, z in ((-.045, -.070, .128), (.0, -.080, .135), (.045, -.070, .128)): L.append(warnai(bola((x, y, z), (.040, .042, .034), None), RAMBUT))
        if jenis == "sanggul":
            for s in (-1, 1): o = warnai(bola((s * .062, -.062, .092), (.072, .056, .040), None), RAMBUT); o.rotation_euler = (.5, s * .62, 0); L.append(o)     # belahan tengah
            L.append(warnai(bola((0, .095, .130), (.075, .068, .062), None), RAMBUT)); L.append(warnai(bola((.082, .030, .118), .032, None), "#ffd23e")); L.append(warnai(bola((.112, .034, .085), .024, None), "#fff3d6"))
    if jenis == "blangkon":
        c1, c2 = map(hexl, warna or ("#6b3a1e", "#efd095")); cg = kali(c1, .55)
        def w(n):
            if n.y < .15:
                t = n.z - (.52 + .42 * abs(n.x + .10))          # lipatan menyilang di dahi
                if abs(t) < .035: return c2
                if t < -.035: return c1 if abs(((n.x * 5.5 + (n.z if n.x < -.10 else -n.z) * 4) % 1) - .5) > .16 else c2
            a = math.atan2(n.y, n.x) * 9 / math.tau; return c2 if ((a % 1) - .5) ** 2 * .5 + ((n.z * 4.6) % 1 - .5) ** 2 < .030 else c1
        no = Vector((0, -.45, -.89)).normalized(); co = Vector((0, -.03, .030)); L.append(topong(RK * 1.14, no, co, w, sk=(1, 1.03, .93)))
        u = Vector((1, 0, 0)); v = no.cross(u); d = no.dot(co); r = math.sqrt((RK * 1.11) ** 2 - d * d); L.append(warnai(pipa([no * d + (u * math.cos(i * math.tau / 24) + v * math.sin(i * math.tau / 24)) * r for i in range(25)], .013, None, 8, 2), "#4a2613"))
        L.append(warnai(bola((0, .162, .004), (.044, .038, .042), None), "#5a2f18"))        # mondolan
    if jenis == "caping":
        a, b, c = hexl("#ecc987"), hexl("#c9964c"), hexl("#fae3ae"); J = Rajut(); N, M = 60, 14; Rc, Tc = .245, .150
        P = lambda i, k, dz=0: Vector((Rc * (i / M) * math.sin(math.tau * k / N), -Rc * (i / M) * math.cos(math.tau * k / N), Tc * (1 - (i / M) ** .86) + dz))
        for i in range(M):
            for k in range(N):
                w = b if i in (4, 9) else (c if (k // 2 + i) % 2 else a); q = (P(i, k), P(i + 1, k), P(i + 1, k + 1), P(i, k + 1)); J.muka(q if i else (q[0], q[1], q[2]), w); q = tuple(p - Vector((0, 0, .012)) for p in q); J.muka((q[::-1]) if i else (q[2], q[1], q[0]), kali(b, .8))
        o = J.jadi("caping", mw("caping", .7, .08, 6, .15, 60, kilap=.3), halus=True, lebur=True); o.location = (0, .012, .062); L.append(o)
        o = warnai(pipa([(Rc * math.cos(i * math.tau / 32), Rc * math.sin(i * math.tau / 32), 0) for i in range(33)], .012, None, 8, 2), "#c08a42"); o.location = (0, .012, .058); L.append(o)
        L.append(topong(RK * 1.05, Vector((0, -.70, -.70)), Vector((0, -.045, .035)), lambda n: hexl(RAMBUT)))
    return L

def boneka(loc, hadap=0, sk=1.0, kulit=SAWO, atas=None, bawah=None, kepala="rambut", warna_topi=None, lengan=None, tangan=((.27, -.05, .76), (.27, -.05, .76)), siku=None,
           celana=None, langkah=0.0, condong=0.0, miring_samping=0.0, dongak=0.0, tengok=0.0, sandal="#5b3a22", lengan_pendek=True, siku_keluar=.05):
    """satu warga. tangan = titik tangan (kiri layar, kanan layar) saat menghadap kamera; x positif = keluar dari badan."""
    e = bpy.data.objects.new("warga", None); bpy.context.collection.objects.link(e); L = []
    # kaki
    dy = (.095 if celana else .078) * langkah
    for s in (-1, 1):
        y = -s * dy; ang = max(0, -s * langkah)        # kaki belakang jinjit
        k = warnai(bola((s * .058, y - .028, .024 + .030 * ang), (.044, .068, .026), None), sandal); k.rotation_euler.x = .5 * ang; L.append(k)
        if celana:
            L.append(warnai(batang((s * .060, y * .75, .085 + .02 * ang), (s * .055, 0, .27), .058, .068, None, 20), celana)); L.append(warnai(batang((s * .058, y - .004, .03 + .03 * ang), (s * .060, y * .75, .10), .034, .038, None, 14), kulit))
    if bawah:
        def g(v): f = max(0, 1 - v.z / .30); return Vector((0, v.y * .62 * abs(langkah) * f, 0))
        L.append(putar_profil([(.118, .032), (.137, .040), (.138, .06), (.136, .14), (.131, .22), (.124, .30), (.10, .33)], bawah, geser=g))
    L.append(putar_profil([(.12, .262), (.137, .268), (.137, .29), (.134, .36), (.128, .41), (.112, .450), (.082, .478), (.055, .490)] if bawah else [(.10, .225), (.134, .232), (.137, .26), (.135, .34), (.129, .41), (.112, .450), (.082, .478), (.055, .490)], atas))
    # kepala
    ke = bpy.data.objects.new("kepala", None); bpy.context.collection.objects.link(ke); ke.parent = e; ke.location = (0, 0, ZK); ke.rotation_euler = (-dongak, 0, tengok)
    K = [warnai(bola((0, 0, 0), (RK, RK * .97, RK * .97), None, 5), kulit)]
    for s in (-1, 1):
        a, b = math.radians(21) * s, math.radians(-3); d = Vector((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b))); m = bola(d * RK * .955, (.0185, .012, .022), bahan("mata", hexl("#1d1410"), .2, kilap=.7)); m.rotation_euler.z = a; K.append(m)
        K.append(warnai(bola((s * RK * .98, .008, -.012), (.022, .024, .032), None), kulit))     # telinga
    K += tutup_kepala(kepala, warna_topi)
    for o in K: o.parent = ke
    # lengan: bahu -> siku -> tangan
    lengan = lengan or atas(1.5, .40)
    if not isinstance(lengan, str): lengan = "#%02x%02x%02x" % tuple(round(255 * (12.92 * v if v <= .0031308 else 1.055 * v ** (1 / 2.4) - .055)) for v in lengan)
    for i, s in enumerate((-1, 1)):
        b = Vector((s * .112, 0, .425)); t = Vector((s * tangan[i][0], tangan[i][1], tangan[i][2])); d = t - b
        sk_ = Vector((s * siku[i][0], siku[i][1], siku[i][2])) if siku and siku[i] else b + d * .48 + Vector((s * siku_keluar, .015, 0)); p = b + (sk_ - b) * .62
        akhir = p if lengan_pendek else sk_ + (t - sk_) * .62
        L.append(warnai(pipa([b, sk_, t], [.043, .038, .034], None, 14, 8), kulit)); L.append(warnai(bola(t, (.044, .044, .048), None), kulit))
        L.append(warnai(pipa([b - d.normalized() * .02, (b + p) / 2, p] if lengan_pendek else [b - d.normalized() * .02, sk_, akhir], [.050, .053, .053], None, 16, 8), lengan)); L.append(warnai(bola(b, .052, None), lengan))
    for o in L: o.parent = e
    e.location = loc; e.rotation_euler = (condong, miring_samping, math.radians(hadap)); e.scale = (sk,) * 3; return e

@benda("warga", arah=10, miring=75)
def b_warga():
    G, AX, AY = .065, 1.56, .98; benda_b.R.seed(6); alas(AX, AY, G, 2.5, .80, seed=4); rp = [rumpun(14, .10, .04) for _ in range(3)]; tanam(rp, AX, AY, 2.5, (-150, -98, -62, -8, 172), G, (.8, 1.2))
    B = [buah(i, 150, 1.5) for i in range(3)]
    # tengah belakang: pemuda jangkung mengangkat durian tinggi-tinggi
    boneka((.03, .20, G), 4, 1.20, KUNYIT, kaus("#f2a516", "#fff1cf", .33, .375), None, "cepak", celana="#33537f", tangan=((.128, -.05, .835), (.128, -.05, .835)), siku=((.205, 0, .62), (.205, 0, .62)), dongak=.06)
    salin(B[1], (.04, .13, G + 1.112), (.25, .35, .4), .158)
    # kiri: bapak bercaping, kaus putih, sarung kotak-kotak
    boneka((-.50, .10, G), 16, 1.04, SAWO, kaus("#f8f1e2"), kotak2("#2f6f9e", "#f1e3c0", "#d94a35"), "caping", tangan=((.34, -.06, .70), (.27, -.20, .72)), siku=((.25, 0, .51), (.23, -.12, .50)), dongak=.42, miring_samping=.10)
    # kanan: bapak blangkon, surjan lurik
    boneka((.57, .08, G), -14, 1.04, LANGSAT, lurik("#b5551f", "#f6dca4", "#5c2610"), parang("#6d3d1e", "#f0d49a"), "blangkon", lengan="#b5551f", lengan_pendek=False, tangan=((.20, -.09, .80), (.30, -.05, .74)), siku=((.21, -.04, .58), None), dongak=.14, miring_samping=-.10)
    # depan kiri: ibu berkebaya
    boneka((-.20, -.23, G), 4, .92, LANGSAT, kebaya("#e0417f", "#fff0d8", "#ffcf3f"), parang("#7a431f", "#f2d7a0"), "sanggul", lengan="#e0417f", lengan_pendek=False, tangan=((.27, -.06, .72), (.25, -.09, .70)), dongak=.10, miring_samping=.05)
    # depan kanan: bocah berkaus merah, melompat
    boneka((.27, -.25, G + .10), -8, .76, KUNYIT, kaus("#e23b26", "#fff0d8", .33, .37), None, "rambut", celana="#f4e6c6", tangan=((.24, -.04, .78), (.25, -.06, .77)), dongak=.14, miring_samping=-.14, langkah=.8)
    salin(B[1], (.56, -.20, G + .092), arahkan((.5, -.5, .5), 1), .108); salin(B[0], (-.55, -.20, G + .092), arahkan((-.6, .2, .6), 2), .108)

@benda("gunungan_diarak", arah=40, miring=74)
def b_diarak():
    b_gunungan(); S = .66; ZP = .488; Y = .85 * S      # ZP = tinggi poros pikulan di bahu
    for o in [o for o in bpy.data.objects if o.name.startswith("batang") and o.data.materials and o.data.materials[0].name.startswith("bambu")]: bpy.data.objects.remove(o)
    e = bpy.data.objects.new("e", None); bpy.context.collection.objects.link(e)
    for o in list(bpy.context.scene.objects):
        if o is not e and o.parent is None: o.parent = e
    e.scale = (S,) * 3; e.location.z = ZP - .26 * S
    bambu = mat_serat("bambu", "#c79a4c", "#e6c47c", (18, 18, 1.5), .42, .1)
    for s in (-1, 1):
        xb, xd = (-1.36, 1.42) if s < 0 else (-.95, 1.56); batang((xb, s * Y, ZP), (xd, s * Y, ZP), .040, .040, bambu, 20)
        for k in range(9): x = xb + .06 + k * (xd - xb - .12) / 8; batang((x - .012, s * Y, ZP), (x + .012, s * Y, ZP), .047, .047, bambu, 20)
    surjan1 = lurik("#b5551f", "#f6dca4", "#5c2610"); surjan2 = lurik("#26629a", "#f2e2b8", "#123454"); jarik = parang("#6d3d1e", "#f0d49a")
    P = dict(
        a=dict(kulit=LANGSAT, atas=surjan1, bawah=jarik, kepala="blangkon", lengan="#b5551f", lengan_pendek=False),
        b=dict(kulit=SAWO, atas=kaus("#f8f1e2"), bawah=kotak2("#c9402c", "#f4e2ba", "#f2b23a"), kepala="caping"),
        c=dict(kulit=KUNYIT, atas=kaus("#f2a516", "#fff1cf", .33, .375), celana="#33537f", kepala="cepak"),
        d=dict(kulit=SAWO, atas=surjan2, bawah=jarik, kepala="blangkon", warna_topi=("#23527f", "#f0dcae"), lengan="#26629a", lengan_pendek=False),
        f=dict(kulit=LANGSAT, atas=kebaya("#e0417f", "#fff0d8", "#ffcf3f"), bawah=parang("#7a431f", "#f2d7a0"), kepala="sanggul", lengan="#e0417f", lengan_pendek=False),
        g=dict(kulit=KUNYIT, atas=kaus("#e23b26", "#fff0d8", .33, .37), celana="#efe0bd", kepala="rambut"))
    # menghadap +x: hadap = 90. Sisi dekat (y<0): pikulan di bahu kiri orang = kanan layar saat menghadap kamera (indeks 1)
    def pemikul(x, s, k, fase, luar="ayun", tengok=0):
        pegang = (.165, -.17, ZP + .020); siku = (.17, -.10, .37)
        bebas = ((.20, -.10 * fase - .02, .245), (.185, .02 * fase, .34)) if luar == "ayun" else ((.20, .01, .84), (.235, .02, .62))
        t = (bebas[0], pegang) if s < 0 else (pegang, bebas[0]); q = (bebas[1], siku) if s < 0 else (siku, bebas[1])
        boneka((x, s * (Y + .150), 0), 90, 1.0, tangan=t, siku=q, langkah=1.25 * fase, condong=.11, dongak=.30 if P[k]["kepala"] == "caping" else .16, tengok=tengok, **P[k])
    # tengok < 0 = menoleh ke kamera untuk sisi dekat
    for x, k, fs, lu, tg in ((1.16, "a", 1, "ayun", -.22), (.47, "c", -1, "sorak", -.30), (-.22, "f", 1, "ayun", -.25), (-.94, "b", -1, "ayun", -.25)): pemikul(x, -1, k, fs, lu, tg)
    for x, k, fs, lu, tg in ((1.32, "d", -1, "ayun", -.30), (.82, "g", 1, "ayun", -.30), (.30, "b", -1, "ayun", -.45), (-.55, "c", -1, "ayun", 0)): pemikul(x, 1, k, fs, lu, tg)

if __name__ == "__main__": jalankan(sys.argv[1:])
