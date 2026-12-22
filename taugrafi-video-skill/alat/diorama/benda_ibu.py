from miniatur import *
import miniatur as mn
from benda_festival import pipa, lengkung, lembar, torus
from benda_durian import emas_logam
from benda_maskot import (Badan, Lunak, rupa, elip, sosis, gelang, mata, alis, mata_tawa, tepi_d, tepi_o, rongga, deret_gigi, gigi_rapat, lidah, tangan, lengan, tetes, tutup,
                          b_gelap, b_kilat, b_sarung, b_ranting, b_sol, halus_)
"""Benda I: maskot durian versi ibu-ibu pasar. Enam pose, masing-masing dua gambar: _a = mulut tertutup, _b = mulut terbuka lebar.
Badan, mata, tangan, dan kakinya memakai kode benda_maskot.py supaya jelas bersaudara; yang baru di sini: rambut dan konde, bulu mata, bibir merah,
anting, gelang, celemek, selendang, sandal jepit, kacamata baca, kacamata hitam, kipas, kertas catatan.
Pakaian mengikuti kulit badan lewat K(teta, vz, off): teta 0 = depan, + = kanan layar (radian); vz = tinggi pada bola satuan (-1..1)."""

# ------------------------------------------------------------------ bahan
def siapkan():
    """bahan maskot yang warnanya diganti khusus ibu (bahan disimpan per nama, jadi harus didaftarkan lebih dulu)."""
    bahan("lid", hexl("#d583c4"), .45, kilap=.4); bahan("bibir", hexl("#d3152c"), .28, kilap=.6); bahan("gelap", hexl("#3a2013"), .6, kilap=.2)
def b_rambut(): return bahan("rambut", hexl("#2b150c"), .46, hexl("#3f2214"), 3, .10, 26, kilap=.4)
def b_emas(): return emas_logam("emas_m", "#f2b322", .28)
def b_toska(): return bahan("toska", hexl("#17a99a"), .55, kilap=.35)
def b_renda(): return bahan("renda", hexl("#fffaf2"), .7, kilap=.25)
def b_hidung(): return bahan("hidung", hexl("#cf9f30"), .45, kilap=.45)
def b_gambar(nama, im, kasar=.72):
    """bahan bergambar dari gambar PIL (lewat uv)."""
    if nama in mn._m: return mn._m[nama]
    import tempfile
    f = os.path.join(tempfile.mkdtemp(), nama + ".png"); im.save(f); m = bpy.data.materials.new(nama); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = kasar; b.inputs["Specular IOR Level"].default_value = .25; g = t.nodes.new("ShaderNodeTexImage"); g.image = bpy.data.images.load(f); g.image.pack(); os.remove(f)
    t.links.new(g.outputs["Color"], b.inputs["Base Color"]); mn._m[nama] = m; return m
def b_polkadot():
    from PIL import Image, ImageDraw
    n = 512; im = Image.new("RGB", (n, n), "#f2558f"); d = ImageDraw.Draw(im); r = 74
    for x, y in ((0, 0), (n, 0), (0, n), (n, n), (n / 2, n / 2)): d.ellipse((x - r, y - r, x + r, y + r), fill="#fff4ec")
    return b_gambar("polkadot", im.resize((256, 256)))
def b_batik():
    """motif buatan sendiri: ketupat bertumpuk di tengah, lajur lurik di dua tepi. u = lebar, v = panjang (berulang)."""
    from PIL import Image, ImageDraw
    W, H = 600, 600; im = Image.new("RGB", (W, H), "#3b2a8c"); d = ImageDraw.Draw(im)
    for x0, x1, c in ((0, 30, "#ffc93a"), (30, 48, "#3b2a8c"), (48, 70, "#ff7a2f"), (70, 84, "#3b2a8c"), (84, 96, "#fff0cf")):
        d.rectangle((x0, 0, x1, H), fill=c); d.rectangle((W - x1, 0, W - x0, H), fill=c)
    kt = lambda x, y, a, b, c: d.polygon([(x - a, y), (x, y - b), (x + a, y), (x, y + b)], fill=c)
    for y in (0, H / 2, H):
        for x, y2 in ((W / 2, y), (W / 2 - 180, y + H / 4), (W / 2 + 180, y + H / 4)):
            s = 1 if x == W / 2 else .42; kt(x, y2, 150 * s, 128 * s, "#fff0cf"); kt(x, y2, 118 * s, 100 * s, "#e8357c" if s == 1 else "#ffc93a")
            if s == 1: kt(x, y2, 74, 63, "#ffc93a"); kt(x, y2, 34, 29, "#3b2a8c")
    return b_gambar("batik", im.resize((300, 300)))
def b_kertas():
    from PIL import Image, ImageDraw
    W, H = 420, 560; im = Image.new("RGB", (W, H), "#fffdf3"); d = ImageDraw.Draw(im)
    for i, p in enumerate((.62, .80, .50, .74, .66, .42)): y = 92 + i * 74; d.rounded_rectangle((48, y - 11, 48 + p * (W - 96), y + 11), 11, fill="#e8357c" if i == 0 else "#5d7fa6")
    return b_gambar("kertas", im, .8)
def b_kipas():
    from PIL import Image, ImageDraw
    W, H = 64, 256; im = Image.new("RGB", (W, H), "#17a99a"); d = ImageDraw.Draw(im)      # v 0 = pangkal, 1 = tepi luar
    for a, b, c in ((.86, 1, "#e8357c"), (.80, .86, "#fff0cf"), (.40, .48, "#ffc93a"), (0, .12, "#e8357c"), (.12, .17, "#fff0cf")): d.rectangle((0, H * (1 - b), W, H * (1 - a)), fill=c)
    return b_gambar("kipas", im)

# ------------------------------------------------------------------ bantu bentuk
def K(t, vz, off=0.0):
    """titik di kulit badan (arah teta, tinggi vz), maju sejauh off menurut arah tegak lurus kulit."""
    h = math.sqrt(max(0, 1 - vz * vz)); return Kv(Vector((h * math.sin(t), -h * math.cos(t), vz)), off)
def Kv(v, off=0.0): v = v.normalized(); return rupa(v) + Vector((v.x / .93, v.y / .84, v.z / .98)).normalized() * off
def kisi(V, UV, mat, tebal=.022, tutup_=False):
    """permukaan dari kisi titik + uv, diberi tebal."""
    bm = bmesh.new(); uv = bm.loops.layers.uv.new("uv"); T = [[bm.verts.new(p) for p in b] for b in V]
    for j in range(len(T) - 1):
        for i in range(len(T[0]) - 1):
            q = ((j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)); f = bm.faces.new([T[a][b] for a, b in q])
            for l, (a, b) in zip(f.loops, q): l[uv].uv = UV[a][b]
    o = dari_bm("kisi", bm, mat)
    if tebal: m = o.modifiers.new("t", "SOLIDIFY"); m.thickness = tebal; m.offset = 0
    return o
def pangkas_duri(B, f):
    """f(titik pangkal, arah) -> faktor panjang duri (0 = hilang). Tiap duri = 13 titik berurutan (6 pangkal, 6 tengah, 1 ujung)."""
    o = next(o for o in B.bag if o.name.startswith("duri")); v = o.data.vertices
    for i in range(0, len(v), 13):
        c = sum((v[k].co for k in range(i, i + 6)), Vector()) / 6; s = f(c, Vector((c.x / .93, c.y / .84, c.z / .98)).normalized())
        if s < 1:
            for k in range(i, i + 13): v[k].co = c + (v[k].co - c) * s
def rona(B, kuat=.80):
    """pipi lebih merona merah muda."""
    me = next(o for o in B.bag if o.name.startswith("kulit")).data; a = me.color_attributes["col"].data; p = hexl("#f4587c")
    for v in me.vertices:
        if v.co.y > 0: continue
        q = kuat * sum(math.exp(-(((v.co.x - i * .505) / .125) ** 2 + ((v.co.z + .085) / .095) ** 2)) for i in (-1, 1))
        if q > .01: c = a[v.index].color; a[v.index].color = (*[x + (y - x) * q for x, y in zip(c, p)], 1)

# ------------------------------------------------------------------ rambut, muka
def bunga(c, arah_, r, mat):
    """bunga lima kelopak dengan putik kuning; arah_ = arah hadap."""
    d = Vector(arah_).normalized(); u = d.cross(Vector((0, 0, 1))).normalized(); w = u.cross(d); O = []
    for k in range(5):
        a = k * math.tau / 5 + .3; q = u * math.cos(a) + w * math.sin(a); o = elip((0, 0, 0), (r * .50, r * .40, r * .20), mat, sub=3); o.matrix_world = Matrix.Translation(Vector(c) + q * r * .56 + d * r * .06) @ Matrix((q, d.cross(q), d + q * -.25)).transposed().to_4x4(); O.append(o)
    O.append(elip(Vector(c) + d * r * .20, r * .27, bahan("putik", hexl("#ffc928"), .5), sub=3)); return O
def rambut(B, c=(-.05, -.02, 1.225), r=(.330, .300, .300)):
    """rambut belah tengah di puncak kepala, konde melingkar, tusuk konde emas, satu bunga merah."""
    m = b_rambut(); N = 160; M = 14; tepi = lambda t: .925 - .135 * (1 - math.exp(-(t / .46) ** 2)) - .05 * (1 - math.cos(t)) / 2; bm = bmesh.new(); C = []
    for j in range(M + 1):
        s = j / M; b = []
        for i in range(N): t = (i / N - .5) * math.tau; z = tepi(t); z += (.999 - z) * s; al = .013 * math.cos(t * 22) * min(1, s * 5) * (1 - s) - .030 * math.exp(-(t / .05) ** 2) * (1 - s); b.append(bm.verts.new(K(t, z, -.012 + .066 * min(1, s * 4) ** .5 + al)))
        C.append(b)
    for a, b in zip(C, C[1:]):
        for i in range(N): bm.faces.new((a[i], a[(i + 1) % N], b[(i + 1) % N], b[i]))
    bm.faces.new(C[-1]); B.tambah(dari_bm("rambut", bm, m))
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=6, radius=1); ax = Vector((.12, -.93, .34)).normalized(); u = ax.orthogonal().normalized(); w = ax.cross(u)
    for v in bm.verts:       # alur berpilin dari tengah muka konde
        n = v.co.normalized(); ph = math.acos(max(-1, min(1, n.dot(ax)))); a = math.atan2(n.dot(w), n.dot(u)); g = abs(math.sin(a * .5 * 2 + ph * 4.2)) ** .55; v.co = Vector((n.x * r[0], n.y * r[1], n.z * r[2])) * (.945 + .055 * g + .008 * math.cos(ph * 26 + a * 2))
    o = dari_bm("konde", bm, m); o.location = c; B.tambah(o); c = Vector(c)
    for i in range(26):        # untaian melati di pangkal konde
        a = i * math.tau / 26; B.tambah(elip(c + Vector((.272 * math.sin(a), -.255 * math.cos(a), -.205 - .030 * math.cos(a))), (.034, .034, .040), bahan("melati", hexl("#fffdf4"), .5, kilap=.3), sub=3))
    B.tambah(pipa([c + Vector((-.52, -.02, .20)), c + Vector((-.20, .02, .08))], .022, b_emas(), 12), elip(c + Vector((-.53, -.02, .205)), .055, b_emas(), sub=3))       # tusuk konde
    B.tambah(bunga(c + Vector((.250, -.235, -.110)), (.45, -.88, .12), .185, bahan("mawar", hexl("#e3182b"), .45, kilap=.4)))
    pangkas_duri(B, lambda p, v: 0 if v.z > tepi(math.atan2(v.x, -v.y)) - .035 else 1)
def lentik(B, x, z, r, lid, lid_miring=0.0, gepeng=.62, pj=.46):
    """garis kelopak dan tiga bulu mata lentik di sisi luar; x, z, r, lid sama dengan yang dipakai mata()."""
    c = B.p(x, z, .02); c.y += r * .12; a = lid_miring; n = Vector((math.sin(a), -.25, -math.cos(a))).normalized(); d = n.z * (1 - 2 * lid); q = math.sqrt(1 - d * d); e1 = Vector((math.cos(a), 0, math.sin(a))); e2 = n.cross(e1); e2 *= -1 if e2.y > 0 else 1; s = 1 if x > 0 else -1
    T = lambda f, k=1.02: c + Vector([p * g * k for p, g in zip(n * d + (e1 * math.cos(f) + e2 * math.sin(f)) * q, (r * 1.05, r * gepeng * 1.10, r * 1.11))])
    f0 = lambda g: math.radians(g if s > 0 else 180 - g); B.tambah(sosis([T(f0(g)) for g in (172, 140, 105, 70, 35, 8)], [.010, .017, .019, .021, .024, .022], b_gelap(), 6, 12))
    for g, k in ((4, 1.0), (30, 1.08), (56, .92)):
        p = T(f0(g)); v = Vector((p.x - c.x, 0, max(.25 * r, p.z - c.z))).normalized(); v = (v + Vector((s * .35, -.35, .10))).normalized(); L = r * pj * k
        B.tambah(sosis([p, p + v * L * .55, p + v * L * .92 + Vector((0, 0, L * .30))], [.027, .021, .008], b_gelap(), 6, 12))
def hidung(B, x=0.0, z=-.03, r=.070): B.tambah(elip(B.p(x, z, .015), (r * 1.15, r, r), b_hidung(), sub=4))
def bibir_tutup(B, P, tebal=.062, lesung=(1, 1)):
    """bibir merah terkatup: bibir atas berlekuk, bibir bawah lebih penuh, garis gelap di antaranya."""
    Q = lengkung([(x, z, 0) for x, z in P], 6); n = len(Q); idx = [round(i * (n - 1) / 16) for i in range(17)]; A, W, G, ra, rw = [], [], [], [], []
    for i in idx:
        t = 2 * i / (n - 1) - 1; d = (Q[min(i + 1, n - 1)] - Q[max(i - 1, 0)]).normalized(); u = Vector((-d.y, d.x)); p = Vector((Q[i].x, Q[i].y)); k = max(0, 1 - t * t)
        a = tebal * (.24 + .70 * k ** .7) * (1 - .20 * math.exp(-(t / .13) ** 2)); b = tebal * (.24 + .98 * k ** .8)
        A.append(B.p(*(p + u * a * .72), .010)); W.append(B.p(*(p - u * b * .72), .014)); G.append(B.p(*p, .018 + .62 * tebal * k ** .5)); ra.append(a); rw.append(b)
    m = mn._m["bibir"]; B.tambah(sosis(A, ra, m, 3, 18), sosis(W, rw, m, 3, 18), sosis(G, [.010, .015, .017, .015, .010], b_gelap(), 3, 10))
    for (i, j), s in zip(((0, 1), (-1, -2)), lesung):       # lesung pipi kecil di ujung bibir
        if s: a, b = Vector(P[i]), Vector(P[j]); d = (a - b).normalized(); u = Vector((-d.y, d.x)); B.tambah(sosis([B.p(*(a + u * k * .062 + d * (.022 - .026 * abs(k))), .012) for k in (-1, 0, 1)], [.014, .022, .014], b_gelap()))
def mulut_buka(B, P, tebal=.044):
    """rongga + bibir merah yang lebih penuh di tengah."""
    rongga(B, P, bibir=.026); n = len(P); cx = sum(p[0] for p in P) / n; w = max(abs(p[0] - cx) for p in P); m = mn._m["bibir"]; bm = bmesh.new(); C = []; Q = [B.p(x, z, .010) for x, z in P]
    for i, p in enumerate(Q):
        r = tebal * (.62 + .42 * max(0, 1 - (abs(P[i][0] - cx) / w) ** 2)); d = (Q[(i + 1) % n] - Q[i - 1]).normalized(); y = Vector((0, -1, 0)); y = (y - d * y.dot(d)).normalized(); u = d.cross(y); C.append([bm.verts.new(p + (u * math.cos(k * math.tau / 16) + y * math.sin(k * math.tau / 16)) * r) for k in range(16)])
    for a, b in zip(C, C[1:] + C[:1]):
        for k in range(16): bm.faces.new((a[k], a[(k + 1) % 16], b[(k + 1) % 16], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); B.tambah(dari_bm("bibir", bm, m))
def anting(B, z=-.03, ayun=0.0):
    """anting emas bulat besar di kedua sisi muka."""
    for s in (-1, 1):
        p = B.p(s * .735, z + .10, .17); o = torus(.105, .029, b_emas(), 40, 14); o.location = p + Vector((ayun * .10, -.02, -.125)); o.rotation_euler = (0, 0, s * .35); B.tambah(o, elip(p, .046, b_emas(), sub=3))

# ------------------------------------------------------------------ pakaian
PZ = lambda t: -.665 + .20 * (1 - math.cos(t)) / 2 + .06 * math.sin(t) ** 2        # tinggi ikat pinggang celemek
TA = 50        # setengah lebar celemek (derajat)
def celemek(B):
    """celemek pinggang polkadot bertepi renda dengan satu kantong; jatuh lurus dari ikat pinggang, tidak menyentuh mulut."""
    TM, ZH = math.radians(TA), -1.10; nu, nv = 72, 14; pk = b_polkadot(); rd = b_renda()
    hem = lambda q: ZH + .20 * abs(q) ** 5
    def T(q, s, maju=0.0):
        t = q * TM; a = K(t, PZ(t), .085); o = Vector((math.sin(t), -math.cos(t), 0)); z = a.z + (hem(q) - a.z) * s; return Vector((a.x, a.y, z)) + o * (.10 * s + .020 * math.sin(q * 17) * s ** 1.5 + maju)
    ss = [i / nv for i in range(nv + 1)]; qq = [-1 + 2 * i / nu for i in range(nu + 1)]; uv = lambda q, s: (q * TM * .80 / .30, (T(q, s).z) / .30)
    B.tambah(kisi([[T(q, s) for q in qq] for s in ss], [[uv(q, s) for q in qq] for s in ss], pk, .024))
    J = [(-1, s) for s in ss[1:]] + [(q, 1) for q in qq[1:-1]] + [(1, s) for s in ss[::-1][:-1]]; J = [T(*j) for j in J]; pj = [0]      # renda: pita berlekuk di sepanjang tepi
    for a, b in zip(J, J[1:]): pj.append(pj[-1] + (b - a).length)
    n = 260; V = [[], [], []]; k = 0; A = []; tg = Vector((0, -.70, -.62))
    for i in range(n + 1):
        d = pj[-1] * i / n
        while k < len(pj) - 2 and pj[k + 1] < d: k += 1
        p = J[k].lerp(J[k + 1], (d - pj[k]) / (pj[k + 1] - pj[k])); h = (J[k + 1] - J[k]).normalized(); u = p - tg; u = (u - h * u.dot(h)).normalized(); o = Vector((p.x, p.y, 0)).normalized(); u = (u - o * u.dot(o) * .8).normalized(); A.append((p, u, o, d / pj[-1] * 30 * math.pi))
    for i, (p, u, o, g) in enumerate(A):       # arah luar diratakan supaya renda tidak sobek di sudut
        u = sum((A[j][1] for j in range(max(0, i - 9), min(n, i + 9) + 1)), Vector()).normalized()
        for r, w in enumerate((-.022, .042, .062 + .040 * abs(math.sin(g)))): V[r].append(p + u * w + o * (.016 + .007 * math.cos(g * 2) * r / 2))
    B.tambah(kisi(V, [[(0, 0)] * (n + 1)] * 3, rd, .018))
    q0, q1, s0, s1 = -.05, .52, .30, .82; f = lambda i, j: (q0 + (q1 - q0) * i, s0 + (s1 - s0) * j); nn = 16      # kantong
    def G(i, j): q, s = f(i, j); r = max(0, j - .55) / .45; q = (q0 + q1) / 2 + (q - (q0 + q1) / 2) * (1 - .28 * r ** 3); return T(q, s, .034 + .030 * math.sin(math.pi * i) * (1 - j * .6))
    B.tambah(kisi([[G(i / nn, j / nn) for i in range(nn + 1)] for j in range(nn + 1)], [[(0, 0)] * (nn + 1)] * (nn + 1), b_toska(), .030)); B.tambah(sosis([G(i / 8, 0) + Vector((0, -.004, 0)) for i in range(9)], .026, rd, 4, 12))
    n = 96; ik = [[K((i / n - .5) * math.tau, PZ((i / n - .5) * math.tau) + w, .095 - .5 * abs(w) ) for i in range(n + 1)] for w in (-.062, -.03, 0, .03, .062)]; B.tambah(kisi(ik, [[(0, 0)] * (n + 1)] * 5, b_toska(), .034))      # ikat pinggang
    def f(p, v):
        t = math.atan2(v.x, -v.y); h = v.z - PZ(t); depan = abs(t) < math.radians(TA + 5); return 0 if depan and h < .08 else .30 if abs(h) < .11 else 1
    pangkas_duri(B, f)
def selendang(B):
    """selendang batik di bahu kiri layar: dari punggung, lewat bahu, ujung berumbai jatuh di samping muka."""
    P = [Vector(p).normalized() for p in ((-.72, .66, -.25), (-.80, .52, .20), (-.80, .22, .56), (-.80, -.14, .60), (-.82, -.45, .36), (-.83, -.56, .02), (-.80, -.62, -.27))]; L = [p.normalized() for p in lengkung(P, 8)]; n = len(L); V, UV = [], []; m = 18; d = 0
    for i, p in enumerate(L):
        t = (L[min(i + 1, n - 1)] - L[max(i - 1, 0)]).normalized(); w = t.cross(p).normalized(); f = i / (n - 1); lb = .165 + .045 * f ** 2 - .02 * math.sin(math.pi * f); d += (p - L[i - 1]).length if i else 0
        V.append([Kv(p + w * lb * k, .130 + .020 * math.sin(k * 7.5 + f * 2) + .02 * (1 - k * k)) for k in (-1 + 2 * j / m for j in range(m + 1))]); UV.append([(j / m, d / .42) for j in range(m + 1)])
    B.tambah(kisi(V, UV, b_batik(), .026)); a, b = V[-1], V[-2]; ku = [bahan("rumbai1", hexl("#ffc93a"), .7), bahan("rumbai2", hexl("#ff7a2f"), .7)]
    for j in range(0, m + 1, 2): v = (a[j] - b[j]).normalized(); B.tambah(sosis([a[j] - v * .01, a[j] + v * .06 + Vector((0, 0, -.02)), a[j] + v * .10 + Vector((0, .01, -.055))], [.016, .021, .024], ku[j // 2 % 2], 4, 10))
    pangkas_duri(B, lambda p, v: .30 if min((v - q).length for q in L) < .185 else 1)
def sandal(pos, putar=0.0, angkat=0.0, guling=0.0, sk=1.0, sisi=1):
    """kaki berkaus kaki putih dengan sandal jepit; sisi = arah jempol kaki (+1/-1). -> (objek, titik mata kaki)"""
    M = Matrix.Translation(Vector(pos)) @ Matrix.Rotation(putar, 4, "Z") @ Matrix.Rotation(angkat, 4, "X") @ Matrix.Rotation(guling, 4, "Y") @ Matrix.Scale(sk, 4); O = []; n = 48; J = sisi
    for z0, z1, mt in ((0, .034, b_sol()), (.030, .082, b_toska())):
        bm = bmesh.new(); C = []
        for z, m in ((z0, -.012), (z0 + .010, 0), (z1 - .010, 0), (z1, -.012)):
            c = []
            for i in range(n): a = i * math.tau / n; y = -.125 + .325 * math.sin(a); w = .142 + .026 * -math.sin(a) - .012 * math.sin(2 * a + 1.6); c.append(bm.verts.new(((w + m) * math.copysign(abs(math.cos(a)) ** .85, math.cos(a)), y + m * math.sin(a), z)))
            C.append(c)
        for a, b in zip(C, C[1:]):
            for k in range(n): bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
        bm.faces.new(C[0][::-1]); bm.faces.new(C[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); O.append(dari_bm("sol", bm, mt))
    L = Lunak(); L.bola((0, .045, .160), (.098, .110, .100)); L.bola((0, -.10, .150), (.105, .16, .085)); L.bola((0, -.20, .130), (.122, .10, .062)); L.jari([(0, .03, .17), (0, .035, .29)], (.090, .074))
    L.jari([(J * .072, -.22, .130), (J * .078, -.335, .130)], (.056, .054)); L.jari([(J * -.035, -.22, .125), (J * -.040, -.325, .122)], (.052, .046)); L.jari([(J * -.085, -.21, .120), (J * -.092, -.285, .118)], (.046, .040)); O.append(L.jadi(b_sarung(), .012, 3))
    tl = bahan("tali", hexl("#f2407f"), .4, kilap=.5)
    for s in (-1, 1): O.append(sosis([(J * .020, -.300, .115), (J * .020, -.262, .196), (J * .02 + s * .058, -.185, .222), (s * .118, -.075, .190), (s * .134, .015, .085)], [.021, .026, .029, .030, .030], tl, 8, 12)[0])
    n = 20; O.append(pipa([(.070 * math.cos(i * math.tau / n), .035 + .070 * math.sin(i * math.tau / n), .325) for i in range(n + 1)], .030, b_sarung(), 12, 1, halus=False)); bpy.context.view_layer.update()
    for o in O: o.matrix_world = M @ o.matrix_world
    return O, M @ Vector((0, .035, .32))
def kaki(e, pinggul, lutut, *a, **k):
    O, m = sandal(*a, **k); return O + [pipa([e.matrix_world @ Vector(pinggul), lutut, m], [.066, .058, .054], b_ranting(), 16, 14)]
def tegak(e, dx=.0):
    """dua kaki berdiri biasa."""
    for s in (-1, 1): kaki(e, (s * .30, 0, -.80), (s * .37 + dx, -.05, .62), (s * .38, -.02, 0), s * .42, sk=1.22, sisi=-s)
def lengan_ibu(B, bahu, siku, pos):
    """lengan ranting + dua gelang emas di pergelangan."""
    B.tambah(lengan(bahu, siku, pos)); P = lengkung([bahu, siku, pos], 14); d = (P[-1] - P[-4]).normalized()
    for k in (.105, .165): o = torus(.078, .020, b_emas(), 32, 10); o.matrix_world = Matrix.Translation(P[-1] - d * k) @ d.to_track_quat("Y", "Z").to_matrix().to_4x4(); B.tambah(o)
PINGGANG = ((-.84, -.05, -.02), (-1.42, -.02, -.18), (-1.08, -.32, -.50))
def di_pinggang(B): lengan_ibu(B, *PINGGANG); B.tambah(tangan((-1.12, -.32, -.48), (.80, -.20, -.30), (.1, .9, -.3), "kepal", 1, 1.22))
def dandan(B, bunga_=True):
    rona(B); rambut(B); celemek(B); selendang(B); anting(B)

# ------------------------------------------------------------------ alat bawaan
def bingkai(B, z0, cx, rx, rz, maju, r, mat, kaca=None, kucing=0.0, e=.72, cekung=.28):
    """kacamata: dua bingkai superelips; kucing = sudut luar atas terangkat; kaca = bahan lensa."""
    yd = B.y(cx, z0) - maju; yy = lambda x, k=1: yd + max(0, abs(x) - cx) * cekung - .05 * (1 - k * k); n = 56
    for s in (-1, 1):
        def T(i, k=1.0):
            a = i * math.tau / n; c, d = math.cos(a), math.sin(a); x = rx * math.copysign(abs(c) ** e, c); z = rz * math.copysign(abs(d) ** e, d); z += kucing * max(0, x / rx) ** 2 * (max(0, z / rz) ** .6 + .25); return Vector((s * (cx + x * k), yy(cx + x * k, k), z0 + z * k))
        if kaca:
            bm = bmesh.new(); C = [[bm.verts.new(T(i, k)) for i in range(n)] for k in (1, .85, .6, .3)]
            for a, b in zip(C, C[1:]):
                for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
            bm.faces.new(C[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); B.tambah(dari_bm("kaca", bm, kaca))
        B.tambah(gelang([T(i) for i in range(n)], r, mat)); u = T(round(n * .07)); B.tambah(pipa([u, Vector((s * .80, -.64, u.z + .02)), Vector((s * .96, -.20, u.z + .05)), Vector((s * .93, .15, u.z + .03))], r * .95, mat, 12))
    x = cx - rx; B.tambah(pipa([(-x - .01, yy(x) + .01, z0 + rz * .25), (0, yy(0) - .02, z0 + rz * .25 + x * .45), (x + .01, yy(x) + .01, z0 + rz * .25)], r * .95, mat, 14)); return yy
def kacamata_hitam(B):
    z0, cx = .285, .335; yy = bingkai(B, z0, cx, .290, .235, .10, .036, bahan("bingkai", hexl("#e8357c"), .25, kilap=.6), bahan("kaca", hexl("#0d0f16"), .10, kilap=.6), kucing=.075)
    for s in (-1, 1):
        for dx, w in ((-.10, .042), (-.012, .019)):      # kilat miring
            B.tambah(sosis([Vector((x, yy(x, .45) - .014, z)) for x, z in ((s * cx + dx + t * .055, z0 + t * .125) for t in (-1, 0, 1))], [w * .8, w, w * .8], b_kilat(), 4, 10))
def kacamata_baca(B, z0=.045):
    """kacamata baca lonjong kecil, melorot sampai ujung hidung."""
    m = bahan("lensa", hexl("#eaf6ff"), .05, kilap=.6); m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .08
    bingkai(B, z0, .235, .178, .112, .20, .021, bahan("bingkai_baca", hexl("#8d1640"), .3, kilap=.6), m, e=.88, cekung=.22)
def pasang(O, c, x, z):
    """letakkan benda bidang xz: x = arah lebar, z = arah atas."""
    z = Vector(z).normalized(); x = Vector(x); x = (x - z * x.dot(z)).normalized(); M = Matrix.Translation(Vector(c)) @ Matrix((x, z.cross(x), z)).transposed().to_4x4(); bpy.context.view_layer.update()
    for o in O: o.matrix_world = M @ o.matrix_world
    return O
def kipas(R=.76, a=132, n=13):
    """kipas lipat terbuka; pangkal di (0, 0, 0), membuka ke +z, muka ke -y."""
    A = lambda t: math.radians((t - .5) * a); V, UV = [], []; kayu = bahan("kayu_kipas", hexl("#8a4a24"), .5, kilap=.4)
    for v in range(11):
        f = v / 10; r = R * (.30 + .70 * f); V.append([Vector((r * math.sin(A(i / (2 * n))), .030 * (.4 + .6 * f) * (1 if i % 2 else -1), r * math.cos(A(i / (2 * n))))) for i in range(2 * n + 1)]); UV.append([(i / (2 * n), .002 + .996 * f) for i in range(2 * n + 1)])
    o = kisi(V, UV, b_kipas(), .012); [setattr(p, "use_smooth", False) for p in o.data.polygons]; O = [o]
    for i in range(0, 2 * n + 1, 2): t = A(i / (2 * n)); tp = i in (0, 2 * n); O.append(pipa([(0, -.02, 0), (.5 * R * math.sin(t), -.024, .5 * R * math.cos(t)), ((R if tp else .34 * R) * math.sin(t), -.030, (R if tp else .34 * R) * math.cos(t))], .017 if tp else .011, kayu, 8, 3))
    return O + [elip((0, -.045, 0), (.036, .022, .036), b_emas(), sub=3)]
def kertas(W=.46, H=.60):
    """secarik kertas agak melengkung; pusat di (0, 0, 0), baris-baris di kedua muka."""
    n = 14; P = lambda u, v: Vector((u * W, .10 * W * (2 * u) ** 2 - .05 * H * math.sin(math.pi * v) * 1.2, (v - .5) * H)); return [kisi([[P(i / n - .5, j / n) for i in range(n + 1)] for j in range(n + 1)], [[(i / n, j / n) for i in range(n + 1)] for j in range(n + 1)], b_kertas(), .010)]

# ------------------------------------------------------------------ enam pose
Z0 = 1.68
def mata_ibu(B, *D, lirik=(0, 0), pupil=.50, bulu=.46):
    for x, z, r, l, a in D: mata(B, x, z, r, lirik, pupil, l, a); lentik(B, x, z, r, l, a, pj=bulu)
def pose_biasa(buka):
    siapkan(); P, f, R_ = tepi_d(.38, .37, -.17, .10, .01, .03); B = Badan(lubang=P if buka else None, lowong=((-.32, .60, .10), (.33, .66, .11))); dandan(B)
    mata_ibu(B, (-.285, .27, .270, .13, .06), (.295, .285, .285, .08, -.06), lirik=(.26, .02))
    alis(B, -.32, .635, .17, .085, .02, .037); alis(B, .33, .700, .18, .095, -.01, .037); hidung(B, .01, -.035)
    if buka: mulut_buka(B, P); deret_gigi(B, f, .38, .115); lidah(B, .03, -.50, .23, .13)
    else: bibir_tutup(B, [(-.33, -.195), (-.19, -.318), (.01, -.365), (.21, -.310), (.35, -.18)], .052)
    lengan_ibu(B, (.84, -.05, .02), (1.24, -.16, -.02), (1.38, -.26, .40)); B.tambah(tangan((1.38, -.26, .40), (.34, -.08, .94), (-.12, -1, .05), "buka", -1, 1.32)); di_pinggang(B)
    e = B.ikat((0, 0, Z0), (0, math.radians(3), 0)); tegak(e); tutup(B, e)
def pose_kaget(buka):
    siapkan(); P = tepi_o(.205, .240, -.345); B = Badan(tegang=1.22, lubang=P if buka else None, lowong=((-.33, .64, .10), (.34, .67, .10))); dandan(B)
    mata_ibu(B, (-.305, .200, .290, .03, .0), (.315, .215, .310, .03, .0), lirik=(.06, 0), pupil=.29, bulu=.27)
    alis(B, -.285, .635, .145, .070, .035, .035); alis(B, .285, .665, .145, .070, -.030, .035); hidung(B, .01, -.075, .056)
    if buka: mulut_buka(B, P); lidah(B, 0, -.535, .15, .10)
    else: bibir_tutup(B, [(-.20 + .40 * i / 8, -.350 + .020 * math.cos(i / 8 * math.tau * 1.5)) for i in range(9)], .050, (0, 0))
    for s in (-1, 1): lengan_ibu(B, (s * .84, -.05, -.10), (s * 1.34, -.24, -.60), (s * .90, -.66, -.56)); B.tambah(tangan((s * .90, -.68, -.54), (s * -.06, -.10, 1), (s * -.75, .65, 0), "buka", s, 1.22))
    e = B.ikat((0, .10, Z0), (math.radians(-7), 0, 0)); tegak(e); tutup(B, e)
def pose_ngomel(buka):
    siapkan(); P, f, R_ = tepi_d(.34, .39, -.18, .02, .0, .0); B = Badan(lubang=P if buka else None, lowong=((-.32, .56, .10), (.32, .56, .10))); dandan(B)
    mata_ibu(B, (-.285, .25, .275, .25, -.17), (.290, .25, .275, .25, .17), lirik=(.12, .0), pupil=.54)
    alis(B, -.32, .600, .17, .055, -.070, .038); alis(B, .32, .600, .17, .055, .070, .038); hidung(B, 0, -.04)
    if buka: mulut_buka(B, P); deret_gigi(B, f, .33, .105); lidah(B, 0, -.50, .21, .12)
    else: bibir_tutup(B, [(-.21, -.405), (-.11, -.345), (0, -.325), (.11, -.345), (.21, -.405)], .062)
    lengan_ibu(B, (.84, -.05, .0), (1.30, -.20, -.10), (1.26, -.42, .26)); B.tambah(tangan((1.26, -.42, .26), (-.06, -.08, 1), (-.80, -.60, 0), "tunjuk", -1, 1.34)); di_pinggang(B)
    e = B.ikat((0, 0, Z0), (math.radians(4), math.radians(-3), 0)); tegak(e); tutup(B, e)
def pose_ngakak(buka):
    siapkan(); w, h, zt = (.42, .46, -.06) if buka else (.40, .30, -.10); P, f, R_ = tepi_d(w, h, zt, .11, 0, .0); B = Badan(lubang=P, lowong=((-.32, .56, .10), (.32, .56, .10))); dandan(B)
    for s in (-1, 1):
        mata_tawa(B, s * .30, .20, .20, .20, .040); alis(B, s * .32, .600, .17, .085, s * -.04, .037)
        for (x, z), (u, v), L in (((.505, .215), (.94, .10), .13), ((.480, .300), (.88, .48), .135), ((.420, .368), (.62, .78), .115)): p = B.p(s * x, z, .05); d = Vector((s * u, -.10, v)); B.tambah(sosis([p, p + d * L * .6, p + d * L + Vector((0, 0, L * .30))], [.026, .020, .008], b_gelap(), 6, 12))
    hidung(B, 0, .085, .060); mulut_buka(B, P, .040)
    if buka: deret_gigi(B, f, w, .12); lidah(B, 0, -.445, .27, .17)
    else: gigi_rapat(B, P, f, w, h)
    tetes(B, B.p(.70, .42, .16), .080, (0, math.radians(-35), 0))
    lengan_ibu(B, (-.84, -.05, -.10), (-1.36, -.34, -.52), (-.96, -.70, -.62)); B.tambah(tangan((-.96, -.72, -.60), (.28, -.10, .95), (.35, .90, .05), "buka", 1, 1.18))
    lengan_ibu(B, (.84, -.05, -.10), (1.34, -.40, -.62), (.86, -.92, -.82)); B.tambah(tangan((.86, -.94, -.82), (-.95, -.12, .08), (0, .95, .20), "buka", 1, 1.18))
    e = B.ikat((0, .08, Z0), (math.radians(-9), math.radians(8), 0)); kaki(e, (.24, 0, -.82), (.26, -.05, .62), (.16, -.02, 0), .30, sk=1.22, sisi=-1); kaki(e, (-.32, -.10, -.78), (-.62, -.42, .80), (-.80, -.40, .34), -.70, -.45, .12, sk=1.22, sisi=1); tutup(B, e)
def pose_kacamata(buka):
    siapkan(); P, f, R_ = tepi_d(.32, .33, -.225, .06, -.01, .0); B = Badan(lubang=P if buka else None, lowong=((-.32, .62, .10), (.33, .66, .11))); dandan(B)
    mata_ibu(B, (-.285, .28, .265, .36, .05), (.295, .285, .270, .36, -.05), lirik=(.85, -1.25), pupil=.48)
    alis(B, -.32, .655, .17, .085, .03, .037); alis(B, .33, .700, .18, .095, .0, .037); hidung(B, 0, -.055, .082); kacamata_baca(B)
    if buka: mulut_buka(B, P, .040); deret_gigi(B, f, .32, .095); lidah(B, 0, -.505, .20, .11)
    else: bibir_tutup(B, [(-.22, -.300), (-.11, -.345), (.0, -.358), (.12, -.340), (.24, -.285)], .052, (0, 0))
    lengan_ibu(B, (.84, -.05, -.05), (1.42, -.24, -.55), (1.22, -.80, -.62)); B.tambah(tangan((1.22, -.82, -.60), (-.18, -.10, 1), (-.75, .60, 0), "kepal", -1, 1.24)); B.tambah(pasang(kertas(), (1.02, -.90, .02), (.86, .42, 0), (-.10, -.22, 1))); di_pinggang(B)
    e = B.ikat((0, 0, Z0), (math.radians(4), math.radians(4), 0)); tegak(e); tutup(B, e)
def pose_juara(buka):
    siapkan(); P, f, R_ = tepi_d(.37, .35, -.15, .10, .03, .07); B = Badan(lubang=P if buka else None, lowong=((-.33, .62, .10), (.33, .70, .11))); dandan(B)
    kacamata_hitam(B); alis(B, -.33, .670, .17, .075, .02, .037); alis(B, .33, .745, .18, .090, .0, .037); hidung(B, .01, -.015, .066)
    if buka: mulut_buka(B, P); deret_gigi(B, f, .37, .11); lidah(B, .05, -.46, .22, .13)
    else: bibir_tutup(B, [(-.27, -.265), (-.14, -.325), (.03, -.335), (.21, -.270), (.35, -.14)], .052, (0, 1))
    lengan_ibu(B, (.84, -.05, -.02), (1.36, -.12, -.70), (1.50, -.52, -.40)); B.tambah(tangan((1.48, -.52, -.38), (-.62, -.62, .10), (-.75, .55, 0), "jempol", -1, 1.35))
    lengan_ibu(B, (-.84, -.05, -.02), (-1.36, -.16, -.22), (-1.34, -.40, .16)); B.tambah(tangan((-1.34, -.40, .16), (.02, -.10, 1), (.70, .70, 0), "kepal", 1, 1.24)); B.tambah(pasang(kipas(), (-1.34, -.60, .38), (1, -.10, .33), (-.33, .02, 1)))
    e = B.ikat((0, 0, Z0), (math.radians(-6), math.radians(-3), 0)); tegak(e); tutup(B, e)
for n_, f_, o_ in (("biasa", pose_biasa, -10), ("kaget", pose_kaget, 10), ("ngomel", pose_ngomel, -10), ("ngakak", pose_ngakak, -10), ("kacamata", pose_kacamata, -10), ("juara", pose_juara, 10)):
    for x_, b_ in (("a", False), ("b", True)): benda(f"ibu_{n_}_{x_}", arah=o_, miring=84)(lambda f=f_, b=b_: f(b))

if __name__ == "__main__": jalankan(sys.argv[1:])
