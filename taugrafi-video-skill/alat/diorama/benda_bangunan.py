from miniatur import *
# Dua bangunan miniatur: "rumah" (rumah limasan Jawa, halaman penuh durian) dan "warung" (lapak durian bambu pinggir jalan).
R = random.Random(11)

# ------------------------------------------------------------------ alat bantu: bahan berwarna per-muka + mesh per-muka
def mw(nama, kasar=.75, bercak=.16, skala=9.0, bump=.0, bump_skala=45, kilap=.3, regang=(1, 1, 1)):
    """bahan yang warnanya diambil dari atribut "col" tiap muka, dikali bercak noise halus."""
    if nama in bpy.data.materials: return bpy.data.materials[nama]
    m = bpy.data.materials.new(nama); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; L = t.links.new
    b.inputs["Roughness"].default_value = kasar; b.inputs["Specular IOR Level"].default_value = kilap
    at = t.nodes.new("ShaderNodeAttribute"); at.attribute_name = "col"
    c = t.nodes.new("ShaderNodeTexCoord"); mp = t.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = regang
    n = t.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = skala; n.inputs["Detail"].default_value = 6
    mr = t.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = .3; mr.inputs["From Max"].default_value = .7; mr.inputs["To Min"].default_value = 1 - bercak; mr.inputs["To Max"].default_value = 1 + bercak
    h = t.nodes.new("ShaderNodeHueSaturation")
    L(c.outputs["Object"], mp.inputs["Vector"]); L(mp.outputs["Vector"], n.inputs["Vector"]); L(n.outputs["Fac"], mr.inputs["Value"]); L(mr.outputs["Result"], h.inputs["Value"]); L(at.outputs["Color"], h.inputs["Color"]); L(h.outputs["Color"], b.inputs["Base Color"])
    if bump:
        n2 = t.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = bump_skala; n2.inputs["Detail"].default_value = 6
        bp = t.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .02
        L(mp.outputs["Vector"], n2.inputs["Vector"]); L(n2.outputs["Fac"], bp.inputs["Height"]); L(bp.outputs["Normal"], b.inputs["Normal"])
    return m
class Rajut:
    """pengumpul muka berwarna -> satu mesh."""
    def __init__(s): s.v = []; s.f = []; s.c = []
    def muka(s, pts, w): i = len(s.v); s.v += [tuple(p) for p in pts]; s.f.append(tuple(range(i, i + len(pts)))); s.c.append(w)
    def jadi(s, nama, mat, halus=False, lebur=False, potong=()):
        bm = bmesh.new(); lay = bm.loops.layers.float_color.new("col"); vs = [bm.verts.new(p) for p in s.v]
        for f, w in zip(s.f, s.c):
            g = bm.faces.new([vs[i] for i in f])
            for q, l in enumerate(g.loops): l[lay] = (*(w[q] if isinstance(w, list) else w), 1)
        if lebur: bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
        for co, no in potong: bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, clear_outer=True)
        return dari_bm(nama, bm, mat, halus=halus)
def camp(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))
def kali(a, k): return tuple(x * k for x in a)

# ------------------------------------------------------------------ bahan umum
def kayu(): return bahan("kayu", hexl("#8a5527"), .6, hexl("#b0763c"), 7, .3, 40)
def kayu_tua(): return bahan("kayu_tua", hexl("#5e371b"), .55, hexl("#80502a"), 7, .3, 40)
def tali(): return bahan("tali", hexl("#e0c890"), .9)
def anyam_mat(): return mw("anyam", .8, .12, 5, .2, 70)

def bambu(a, b, r=.035, ruas=.26, muda=0.0, sisi=14):
    """batang bambu: ruas dengan buku menonjol dan garis gelap."""
    a, b = Vector(a), Vector(b); d = b - a; q = d.to_track_quat("Z", "Y").to_matrix(); Lp = d.length; J = Rajut()
    kuning = camp(hexl("#d9b25c"), hexl("#a9b04a"), muda); terang = camp(hexl("#ecca7c"), hexl("#c3c465"), muda); gelap = hexl("#7a5524")
    prof = []; z = -R.uniform(0, ruas * .5)
    while z < Lp + ruas:
        for dz, k, w in ((0, 1.16, gelap), (.012, 1.2, terang), (.024, 1.02, terang), (.05, .96, kuning), (ruas * .5, .95, terang), (ruas - .016, 1.0, kuning), (ruas - .004, 1.12, gelap)): prof.append((z + dz, k * r, w))
        z += ruas * R.uniform(.92, 1.06)
    prof = [p for p in prof if 0 < p[0] < Lp]; prof = [(0, prof[0][1], prof[0][2])] + prof + [(Lp, prof[-1][1], prof[-1][2])]
    cin = [[a + q @ Vector((rr * math.cos(math.tau * k / sisi), rr * math.sin(math.tau * k / sisi), zz)) for k in range(sisi)] for zz, rr, _ in prof]
    for i in range(len(prof) - 1):
        for k in range(sisi): J.muka((cin[i][k], cin[i][(k + 1) % sisi], cin[i + 1][(k + 1) % sisi], cin[i + 1][k]), prof[i][2])
    J.muka(cin[0][::-1], gelap); J.muka(cin[-1], hexl("#c79f55"))
    return J.jadi("bambu", mw("bambu", .42, .10, 6, 0, kilap=.5), halus=True, lebur=True)

def anyaman(o, ux, uy, nx, ny, w1, w2, tebal=.012, twill=2):
    """bidang anyaman (gedek/tikar): o = pojok, ux/uy = vektor sisi, nx×ny bilah."""
    o, ux, uy = Vector(o), Vector(ux), Vector(uy); n = ux.cross(uy).normalized(); J = Rajut(); dx = ux / nx; dy = uy / ny
    for i in range(nx):
        for j in range(ny):
            at = ((i + j) // twill) % 2; w = kali(w1 if at else w2, R.uniform(.88, 1.1)); p = o + dx * i + dy * j; h = n * (tebal if at else tebal * .55); g = .04
            q = [p + dx * g + dy * g, p + dx * (1 - g) + dy * g, p + dx * (1 - g) + dy * (1 - g), p + dx * g + dy * (1 - g)]
            c = p + dx * .5 + dy * .5; a0, a1 = (dx, dy) if at else (dy, dx)
            m0 = [q[0] + n * tebal * .2, q[1] + n * tebal * .2, q[2] + n * tebal * .2, q[3] + n * tebal * .2]
            if at: J.muka((m0[0], (q[0] + q[1]) / 2 + h, (q[3] + q[2]) / 2 + h, m0[3]), w); J.muka(((q[0] + q[1]) / 2 + h, m0[1], m0[2], (q[3] + q[2]) / 2 + h), w)
            else: J.muka((m0[0], m0[1], (q[1] + q[2]) / 2 + h, (q[0] + q[3]) / 2 + h), w); J.muka(((q[0] + q[3]) / 2 + h, (q[1] + q[2]) / 2 + h, m0[2], m0[3]), w)
    gel = kali(w2, .45); J.muka((o, o + ux, o + ux + uy, o + uy), gel); J.muka([p - n * tebal for p in (o + uy, o + ux + uy, o + ux, o)], gel)
    return J.jadi("anyaman", anyam_mat())

# ------------------------------------------------------------------ alas tanah berumput
def alas(sx, sy, tebal=.12, pangkat=4.5, rumput=.80, seed=0, tanah=("#b98a55", "#d3a76d"), jalur=None):
    """lempeng tanah tipis bersudut bulat, atasnya di z=tebal; pinggir berumput. jalur(x,y)->0..1 = paksa tanah."""
    N, M = 260, 44; J = Rajut(); t1, t2 = map(hexl, tanah); g1, g2 = hexl("#66852f"), hexl("#96a74c"); s1, s2 = hexl("#7a4f2c"), hexl("#9a683c")
    def tepi(a):
        c, s = math.cos(a), math.sin(a); r = (abs(c) ** pangkat + abs(s) ** pangkat) ** (-1 / pangkat); r *= 1 + .012 * noise.noise(Vector((c * 3, s * 3, seed)))
        return Vector((c * r * sx / 2, s * r * sy / 2, 0))
    luar = [tepi(math.tau * k / N) for k in range(N)]
    def cc(k, i):
        f = 1 - (i / M) ** 1.25; p = luar[k % N] * f; h = .010 * noise.noise(Vector((p.x * 4, p.y * 4, seed + 5)))
        if i == 0: h = -.012
        return Vector((p.x, p.y, tebal + h))
    atas = [[cc(k, i) for k in range(N)] for i in range(M + 1)]
    def warna(p):
            e = max(abs(p.x) / (sx / 2), abs(p.y) / (sy / 2)); n = noise.noise(Vector((p.x * 3.2, p.y * 3.2, seed))) * .16 + noise.noise(Vector((p.x * 11, p.y * 11, seed))) * .08
            hijau = max(0, min(1, (e + n - rumput) / .05)); hijau *= 1 - (jalur(p.x, p.y) if jalur else 0)
            w = camp(camp(t1, t2, max(0, min(1, .5 + noise.noise(Vector((p.x * 6, p.y * 6, 3))) * 1.1))), camp(g1, g2, max(0, min(1, .5 + noise.noise(Vector((p.x * 9, p.y * 9, 8)))))), hijau)
            return w
    ww = [[warna(p) for p in b] for b in atas]
    for i in range(M):
        for k in range(N):
            ix = [(i, k), (i, (k + 1) % N), (i + 1, (k + 1) % N), (i + 1, k)][:4 if i < M - 1 else 3]; J.muka([atas[a][b] for a, b in ix], [ww[a][b] for a, b in ix])
    lap = [(1.006, tebal - .035), (1.0, tebal * .45), (.985, tebal * .12), (.965, 0)]; prev = atas[0]
    for j, (sk, z) in enumerate(lap):
        cur = [Vector((p.x * sk, p.y * sk, z)) for p in luar]
        for k in range(N): J.muka((prev[(k + 1) % N], prev[k], cur[k], cur[(k + 1) % N]), kali(camp(g1, s2, .45) if j == 0 else camp(s1, s2, R.random()), R.uniform(.92, 1.08)))
        prev = cur
    J.muka(prev[::-1], s1)
    return J.jadi("alas", mw("tanah", .95, .10, 14, .5, 60, kilap=.1), halus=True, lebur=True)
def rumpun(n=16, t=.12, seb=.05):
    J = Rajut()
    for _ in range(n):
        a = R.uniform(0, math.tau); x, y = R.uniform(-seb, seb), R.uniform(-seb, seb); h = t * R.uniform(.6, 1.1); l = R.uniform(.2, .6) * h; w = .009; d = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-d.y, d.x, 0)) * w; p = Vector((x, y, 0))
        k = kali(camp(hexl("#6d8a30"), hexl("#b0b957"), R.random()), 1.0); a1 = p + d * l * .35 + Vector((0, 0, h * .6)); u = p + d * l + Vector((0, 0, h))
        J.muka((p - s, p + s, a1 + s * .8, a1 - s * .8), k); J.muka((a1 - s * .8, a1 + s * .8, u), k)
    o = J.jadi("rumpun", mw("daun_rumput", .7, .05, kilap=.2)); o.hide_render = True; return o
def tanam(rump, sx, sy, pangkat, sudut, z, sk=(.8, 1.4)):
    """rumpun rumput di tepi alas; sudut dalam derajat (0 = kanan, -90 = depan)."""
    for d in sudut:
        a = math.radians(d + R.uniform(-3, 3)); c, s = math.cos(a), math.sin(a); r = (abs(c) ** pangkat + abs(s) ** pangkat) ** (-1 / pangkat) * R.uniform(.88, .94); x, y = c * r * sx / 2, s * r * sy / 2
        salin(R.choice(rump), (x, y, z - .01), (0, 0, R.uniform(0, 6.28)), R.uniform(*sk))

# ------------------------------------------------------------------ durian kecil (salinan)
def bibit_durian(n=170):
    """tiga buah induk (tersembunyi); kulit sedikit lebih kuning agar menonjol dari latar hijau."""
    bahan("kulit", hexl("#6f7420"), .62, hexl("#a3933a"), 3.2, .2, 60, kilap=.35, acak_objek=.16)
    bahan("duri", hexl("#b9ab3c"), .55, hexl("#83892c"), 4.0, .1, 80, kilap=.4, acak_objek=.16)
    ind = []
    for b in range(3):
        bg = durian(n, b * 3 + 1)
        for v in bg[1].data.vertices:      # duri dipertajam supaya siluet tetap terbaca di ukuran kecil
            r0 = bentuk_durian(v.co.normalized(), b * 3 + 1).length * .92; l = v.co.length
            if l > r0 + .01: v.co *= (r0 + (l - r0) * 1.5) / l
        o = gabung(bg, f"induk{b}"); o.hide_render = True; ind.append(o)
    return ind
def rebah(ind, p, sk, a=None, miring=None):
    """durian rebah/miring acak di titik p (pusat)."""
    return salin(R.choice(ind), p, (math.radians(R.uniform(55, 100) if miring is None else miring), R.uniform(-.3, .3), R.uniform(0, 6.28) if a is None else a), sk * R.uniform(.94, 1.06))
def tumpuk(ind, cx, cy, z, baris, sk, putar=0.0):
    """tumpukan bersusun: baris = [(nx, ny), ...] tiap lapis."""
    j = 1.72 * sk; c, s = math.cos(putar), math.sin(putar)
    for l, (nx, ny) in enumerate(baris):
        for i in range(nx):
            for k in range(ny):
                x = (i - (nx - 1) / 2) * j + R.uniform(-.1, .1) * sk; y = (k - (ny - 1) / 2) * j + R.uniform(-.1, .1) * sk
                rebah(ind, (cx + x * c - y * s, cy + x * s + y * c, z + sk * (.86 + l * 1.28)), sk)
def gantung(ind, x, y, zt, sk, turun=.10):
    """durian digantung tali dari titik (x,y,zt)."""
    zc = zt - turun - 1.38 * sk; batang((x, y, zt + .02), (x, y, zc + 1.2 * sk), .009, .009, tali(), 6); o = salin(R.choice(ind), (x, y, zc), (R.uniform(-.06, .06), R.uniform(-.06, .06), R.uniform(0, 6.28)), sk); return o
def belahan(loc, rot, sk, bibit=3):
    e = bpy.data.objects.new("e", None); bpy.context.collection.objects.link(e); e.location = loc; e.rotation_euler = [math.radians(v) for v in rot]; e.scale = (sk,) * 3
    for o in durian_belah(bibit): o.parent = e

# ------------------------------------------------------------------ atap genteng
def genteng_mat(): return mw("genteng", .7, .14, 7, .25, 60, kilap=.3)
def bidang_genteng(A, B, C, D, tw=.115, tl=.135):
    """satu bidang atap: A,B = tepi bawah kiri/kanan (dilihat dari luar), C,D = tepi atas kanan/kiri (C==D bila segitiga)."""
    A, B, C, D = map(Vector, (A, B, C, D)); u = (B - A).normalized(); n = u.cross(((C + D) / 2 - (A + B) / 2)).normalized(); w = n.cross(u); Lw = (D - A).dot(w); J = Rajut(); L = (B - A).length
    nr = max(1, round(Lw / tl)); tl = Lw / nr; nk = max(1, round(L / tw)); tw = L / nk; w1, w2, w3 = hexl("#b4532f"), hexl("#97402a"), hexl("#c9704a")
    kiri = (D - A); kanan = (C - B)
    prof = [(k / 8, .019 * (1 - math.cos(math.tau * k / 8))) for k in range(9)]
    for r in range(-0, nr):
        ua = max(0, (kiri.dot(u)) * r / nr); ub = L + min(0, kanan.dot(u)) * r / nr
        for k in range(int(ua / tw) - 1, int(ub / tw) + 2):
            c = camp(w1, w2, R.random()) if R.random() < .8 else camp(w1, w3, R.uniform(.3, .9)); g = R.uniform(-.004, .004); y0 = r * tl - .012 + g; y1 = (r + 1) * tl + .02
            P = lambda q, y, dz: A + u * ((k + q[0]) * tw) + w * y + n * (q[1] * 1.15 + dz)
            for a, b in zip(prof, prof[1:]):
                J.muka((P(a, y0, .030), P(b, y0, .030), P(b, y1, .002), P(a, y1, .002)), c); J.muka((P(a, y0 - .001, .004), P(b, y0 - .001, .004), P(b, y0 - .001, .030), P(a, y0 - .001, .030)), kali(c, .72))
    potong = []
    nk1 = n.cross(kiri).normalized(); potong.append((A, nk1 if nk1.dot(u) < 0 else -nk1)); nk2 = n.cross(kanan).normalized(); potong.append((B, nk2 if nk2.dot(u) > 0 else -nk2))
    J.jadi("genteng", genteng_mat(), halus=True, lebur=True, potong=potong)
    bw = Rajut(); t = n * -.035; q = [A, B, C, D] if (C - D).length > 1e-4 else [A, B, C]; bw.muka(q, hexl("#8a3a20")); bw.muka([p + t for p in q[::-1]], hexl("#8d5e33"))
    for a, b in zip(q, q[1:] + q[:1]): bw.muka((a + t, b + t, b, a), hexl("#8d5e33"))
    bw.jadi("reng", genteng_mat())
def bubungan(a, b, r=.05, pj=.15):
    """genteng wuwung: deret tabung sedikit mengerucut yang saling tindih dari a (bawah) ke b (atas)."""
    a, b = Vector(a), Vector(b); d = b - a; n = max(1, round(d.length / pj)); q = d.to_track_quat("Z", "Y").to_matrix(); J = Rajut(); S = 12
    for i in range(n):
        p0 = a + d * (i / n) - d.normalized() * .012; p1 = a + d * ((i + 1) / n) + d.normalized() * .01; c = kali(camp(hexl("#a5472b"), hexl("#c06443"), R.random()), 1)
        l0 = [p0 + q @ Vector((r * 1.12 * math.cos(math.tau * k / S), r * 1.12 * math.sin(math.tau * k / S), 0)) for k in range(S)]; l1 = [p1 + q @ Vector((r * .88 * math.cos(math.tau * k / S), r * .88 * math.sin(math.tau * k / S), 0)) for k in range(S)]
        for k in range(S): J.muka((l0[k], l0[(k + 1) % S], l1[(k + 1) % S], l1[k]), c)
        J.muka(l0[::-1], kali(c, .8)); J.muka(l1, c)
    J.jadi("wuwung", genteng_mat(), halus=False)

def lampu_gantung(x, y, zt, turun, r=.15):
    """lampu bohlam bertudung seng, menyala hangat."""
    batang((x, y, zt), (x, y, zt - turun), .008, .008, bahan("kabel", hexl("#2b2622"), .6), 6); z = zt - turun; J = Rajut(); S = 28; seng = hexl("#f4efe2")
    prof = [(.022, .06), (.030, .035), (.045, .02), (r * .8, -.045), (r, -.085), (r * .985, -.088), (r * .78, -.050), (.03, .012)]
    c = [[(x + a * math.cos(math.tau * k / S), y + a * math.sin(math.tau * k / S), z + b) for k in range(S)] for a, b in prof]
    for i in range(len(prof) - 1):
        for k in range(S): J.muka((c[i][k], c[i + 1][k], c[i + 1][(k + 1) % S], c[i][(k + 1) % S]), seng)
    J.jadi("tudung", mw("seng", .3, .02, kilap=.6), halus=True, lebur=True)
    m = bpy.data.materials.new("pijar"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.1, .07, .02, 1); b.inputs["Emission Color"].default_value = (1, .74, .27, 1); t = m.node_tree; lp = t.nodes.new("ShaderNodeLightPath"); mr = t.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 13; mr.inputs["To Max"].default_value = 1.12; t.links.new(lp.outputs["Is Camera Ray"], mr.inputs["Value"]); t.links.new(mr.outputs["Result"], b.inputs["Emission Strength"])      # terlihat kuning, tetapi menerangi sekitarnya
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=1)
    for v in bm.verts: k = max(0, v.co.z); v.co = Vector((v.co.x * .066 * (1 - .45 * k), v.co.y * .066 * (1 - .45 * k), v.co.z * (.10 if v.co.z > 0 else .064)))
    o = dari_bm("bohlam", bm, m); o.location = (x, y, z - .125)
def bakul(x, y, z, r, t):
    """bakul anyaman bambu bundar."""
    J = Rajut(); S, M = 36, 7; w1, w2 = hexl("#e6c586"), hexl("#b98748")
    P = lambda k, i, h: Vector((x + math.cos(math.tau * k / S) * (r * (.80 + .20 * i / M) + h), y + math.sin(math.tau * k / S) * (r * (.80 + .20 * i / M) + h), z + t * i / M))
    for i in range(M):
        for k in range(S): h = .010 if (i + k // 2) % 2 else 0; J.muka((P(k, i, h), P(k + 1, i, h), P(k + 1, i + 1, h), P(k, i + 1, h)), kali(w1 if h else w2, R.uniform(.9, 1.08)))
    J.muka([P(k, 0, 0) for k in range(S)], w2); J.muka([P(k, M * .7, -.01) for k in range(S)], hexl("#7d5a2e"))
    for i, h in ((M, .014), (0, .008)):
        for k in range(S):
            for q in range(6): a = lambda q_: h + .016 * math.cos(math.tau * q_ / 6); b = lambda q_: Vector((0, 0, .016 * math.sin(math.tau * q_ / 6))); J.muka((P(k, i, a(q)) + b(q), P(k + 1, i, a(q)) + b(q), P(k + 1, i, a(q + 1)) + b(q + 1), P(k, i, a(q + 1)) + b(q + 1)), w1)
    J.jadi("bakul", anyam_mat())

# ================================================================== RUMAH
@benda("rumah", arah=27, miring=74)
def b_rumah():
    R.seed(4); G = .12; ind = bibit_durian(135)
    alas(3.0, 3.0, G, 5, .84, seed=2)
    F = G + .10                                                  # lantai teras
    lantai = bahan("lantai", hexl("#c9a27a"), .6, hexl("#dcb98f"), 5, .1, 50); batu = bahan("batu", hexl("#a59a88"), .85, hexl("#c4baa6"), 9, .3, 40)
    kotak(0, .50, G + .045, 2.46, 1.76, .11, batu, bevel=.015); kotak(0, .50, F - .004, 2.40, 1.70, .03, lantai, bevel=.01)
    kotak(0, -.46, G + .025, .62, .20, .05, batu, bevel=.012)       # anak tangga
    # badan rumah
    krem = bahan("krem", hexl("#f0dcae"), .85, hexl("#f8ebc8"), 2.2, .12, 30, kilap=.2); T = 1.32
    X, Y0, Y1 = .98, .22, 1.18
    kotak(0, (Y0 + Y1) / 2, (F + T) / 2, 2 * X, Y1 - Y0, T - F, krem, bevel=.012); kotak(0, (Y0 + Y1) / 2, F + .06, 2 * X + .03, Y1 - Y0 + .03, .12, bahan("kaki", hexl("#9c5b3a"), .8, hexl("#b06e48"), 6, .2), bevel=.01)
    for x in (-X, X):
        for y in (Y0, Y1): kotak(x, y, (F + T) / 2, .075, .075, T - F, kayu_tua())
    kt, ky = kayu_tua(), bahan("jati", hexl("#a8703a"), .55, hexl("#c98f50"), 7, .25, 40)
    # pintu dua daun
    kotak(0, Y0 - .012, F + .47, .60, .05, .94, kt)
    for s in (-1, 1):
        kotak(s * .125, Y0 - .032, F + .44, .235, .04, .84, ky)
        for z, h in ((.22, .30), (.62, .36)): kotak(s * .125, Y0 - .056, F + z, .15, .02, h, bahan("panel", hexl("#d9a05c"), .55, hexl("#e8b976"), 7, .2), bevel=.012)
    # jendela berdaun krepyak
    for sx in (-1, 1):
        x = sx * .63; kotak(x, Y0 - .010, F + .60, .38, .045, .50, kt); kotak(x, Y0 - .036, F + .60, .03, .03, .46, kt)
        for s in (-1, 1):
            for k in range(7): kotak(x + s * .086, Y0 - .036, F + .405 + k * .065, .14, .012, .060, ky, rot=(math.radians(-28), 0, 0), bevel=.004)
    for y in (.45, .95):       # jendela samping kanan
        kotak(X + .008, y, F + .58, .045, .30, .52, kt); 
        for k in range(7): kotak(X + .032, y, F + .37 + k * .07, .012, .23, .062, ky, rot=(0, math.radians(28), 0), bevel=.004)
    # tiang teras + umpak + balok
    yt = -.27; zb = 1.20
    for x in (-1.10, -.56, .56, 1.10):
        kotak(x, yt, F + .05, .15, .15, .10, batu, bevel=.02); kotak(x, yt, (F + .1 + zb) / 2, .085, .085, zb - F - .1, ky, bevel=.012)
    kotak(0, yt, zb + .03, 2.50, .09, .10, kt); 
    for x in (-1.10, 1.10): kotak(x, .5, zb + .03, .09, 1.6, .10, kt)
    # atap limasan dua tingkat
    e = dict(x=1.46, y0=-.54, y1=1.56, z=1.24); p = dict(x=1.02, y0=.10, y1=1.24, z=1.50); w = dict(x=.54, y=.67, z=2.06)
    E = [(-e["x"], e["y0"], e["z"]), (e["x"], e["y0"], e["z"]), (e["x"], e["y1"], e["z"]), (-e["x"], e["y1"], e["z"])]; Q = [(-p["x"], p["y0"], p["z"]), (p["x"], p["y0"], p["z"]), (p["x"], p["y1"], p["z"]), (-p["x"], p["y1"], p["z"])]; W = [(-w["x"], w["y"], w["z"]), (w["x"], w["y"], w["z"])]
    for i in range(4): bidang_genteng(E[i], E[(i + 1) % 4], Q[(i + 1) % 4], Q[i]); bubungan(Vector(E[i]) + Vector((0, 0, .02)), Vector(Q[i]) + Vector((0, 0, .02)), .045)
    Q2 = [Vector((q[0] * 1.04, .66 + (q[1] - .66) * 1.06, q[2] + .035)) for q in Q]
    bidang_genteng(Q2[0], Q2[1], W[1], W[0]); bidang_genteng(Q2[1], Q2[2], W[1], W[1]); bidang_genteng(Q2[2], Q2[3], W[0], W[1]); bidang_genteng(Q2[3], Q2[0], W[0], W[0])
    for i, k in ((0, 0), (1, 1), (2, 1), (3, 0)): bubungan(Q2[i] + Vector((0, 0, .02)), Vector(W[k]) + Vector((0, 0, .03)), .05)
    bubungan(Vector(W[0]) + Vector((-.05, 0, .04)), Vector(W[1]) + Vector((.05, 0, .04)), .062)
    for s in (-1, 1): batang((s * .56, .66, 2.10), (s * .66, .66, 2.24), .055, .018, bahan("ujung", hexl("#a5472b"), .7), 12)
    # galah bambu dan durian gantung di tepi teras
    yb = yt - .078; bambu((-1.32, yb, .99), (1.32, yb, .99), .034, .30)
    for x in (-1.10, -.56, .56, 1.10):       # ikatan tali pada tiang
        for k in (-1, 0, 1): batang((x + k * .020 - .008, yb, .99), (x + k * .020 + .008, yb, .99), .043, .043, tali(), 14)
        for k in (-1, 1): kotak(x, yt, .99 + k * .052, .096, .096, .020, tali(), bevel=.006)
    for x in (-1.02, -.74, .72, .97, 1.22): gantung(ind, x, yb, .98, .145, R.uniform(.03, .07))
    # halaman: tikar + tumpukan
    anyaman((.06, -1.36, G + .012), (1.27, 0, 0), (0, .80, 0), 24, 16, hexl("#ecd193"), hexl("#d3a963"))
    tumpuk(ind, .74, -.94, G + .02, [(4, 2), (3, 1)], .170, .06)
    tumpuk(ind, -.83, -.88, G, [(3, 3), (2, 2), (1, 1)], .170, .1)
    belahan((.30, -1.30, G + .17), (-30, 20, 12), .19); belahan((-.16, -1.12, G + .17), (-30, -14, 4), .19, 5)
    rm = [rumpun() for _ in range(4)]
    tanam(rm, 3.0, 3.0, 5, (-172, -150, -138, -118, -101, -36, -20, 0, 20, 38), G)

# ------------------------------------------------------------------ atap rumbia
def jerami_mat(): return mw("jerami", .8, .08, 6, kilap=.2)
def bidang_rumbia(A, B, C, D, lapis=7, per=130):
    """satu bidang atap daun kering: pelat dasar + helai bertumpuk per lapis. A,B tepi bawah; C,D bubungan."""
    A, B, C, D = map(Vector, (A, B, C, D)); u = (B - A).normalized(); n = u.cross(D - A).normalized(); w = n.cross(u); Lw = (D - A).dot(w); J = Rajut(); L = (B - A).length
    terang, madu, tua = hexl("#ead092"), hexl("#cda258"), hexl("#97703a")
    d = Rajut(); t = n * -.05; q = [A + w * .03, B + w * .03, C, D]; d.muka(q, tua); d.muka([p + t for p in q[::-1]], hexl("#a87c40"))
    for a, b in zip(q, q[1:] + q[:1]): d.muka((a + t, b + t, b, a), hexl("#b98a44"))
    d.jadi("dasar", jerami_mat()); tl = Lw / lapis
    for r in range(lapis):
        for k in range(per):
            for m in range(5):
                x = L * (k + R.random()) / per; y1 = min(Lw, (r + 1.25) * tl); y0 = r * tl - R.uniform(.0, .075) - (.02 if r == 0 else 0); mr = R.uniform(-.03, .03); lb = R.uniform(.006, .013); dz = .012 + m * .009 + R.uniform(0, .010)
                c = camp(terang, madu, R.random()) if R.random() < .85 else tua; c = kali(c, R.uniform(.9, 1.08))
                P = lambda dx, y, z: A + u * max(-.02, min(L + .02, x + dx)) + w * y + n * z
                ym = (y0 + y1) / 2 - .02
                J.muka((P(mr - lb * .6, y0, .030 + dz), P(mr + lb * .6, y0, .030 + dz), P(mr * .5 + lb, ym, .034 + dz * .8), P(mr * .5 - lb, ym, .034 + dz * .8)), kali(c, .92)); J.muka((P(mr * .5 - lb, ym, .034 + dz * .8), P(mr * .5 + lb, ym, .034 + dz * .8), P(lb, y1, .006), P(-lb, y1, .006)), c)
    J.jadi("jerami", jerami_mat())
def bangku(x, y, z, pj, a):
    """bangku papan kayu sederhana."""
    e = bpy.data.objects.new("e", None); bpy.context.collection.objects.link(e); e.location = (x, y, z); e.rotation_euler.z = math.radians(a); o = []
    for k in (-1, 1): o.append(kotak(0, k * .070, .30, pj, .125, .035, bahan("papan", hexl("#b87a40"), .6, hexl("#d6a062"), 6, .3), bevel=.008))
    for s in (-1, 1):
        for k in (-1, 1): o.append(batang((s * (pj / 2 - .07), k * .105, 0), (s * (pj / 2 - .10), k * .075, .29), .024, .028, kayu(), 8))
        o.append(kotak(s * (pj / 2 - .085), 0, .12, .03, .20, .035, kayu(), bevel=.005))
    for i in o: i.parent = e

# ================================================================== WARUNG
@benda("warung", arah=27, miring=73)
def b_warung():
    R.seed(9); G = .12; ind = bibit_durian(135)
    alas(2.75, 2.5, G, 3.2, .80, seed=7)
    X, y0, y1 = 1.04, -.46, .66; zd, zb = 1.72, 1.66
    for x in (-X, X): bambu((x, y0, G), (x, y0, zd + .04), .046, .30); bambu((x, y1, G), (x, y1, zb + .06), .042, .30)
    bambu((-X - .20, y0 - .07, zd - .02), (X + .20, y0 - .07, zd - .02), .040, .30); bambu((-X - .2, y1, zb), (X + .2, y1, zb), .035, .3)
    # atap pelana rumbia
    xa = 1.34; yr, zr = .14, 2.24; ef, eb = (-.74, 1.70), (1.06, 1.66)
    for x in (-X, X):
        bambu((x, ef[0] + .06, ef[1] - .02), (x, yr, zr - .08), .028, .28); bambu((x, eb[0] - .06, eb[1] - .02), (x, yr, zr - .08), .028, .28); bambu((x, y0, zd), (x, y1, zd), .028, .28); bambu((x, yr, zd), (x, yr, zr - .05), .026, .28)
    for t in (.12, .45, .78):      # reng bambu di bawah rumbia, ujungnya menyembul
        for q in (ef, eb): bambu((-xa - .05, q[0] + (yr - q[0]) * t, q[1] + (zr - q[1]) * t - .070), (xa + .05, q[0] + (yr - q[0]) * t, q[1] + (zr - q[1]) * t - .070), .022, .28)
    bidang_rumbia((-xa, *ef), (xa, *ef), (xa, yr, zr), (-xa, yr, zr), 6); bidang_rumbia((xa, *eb), (-xa, *eb), (-xa, yr, zr), (xa, yr, zr), 5, 70)
    bidang_rumbia((-xa - .02, yr - .15, zr - .068), (xa + .02, yr - .15, zr - .068), (xa + .02, yr, zr + .035), (-xa - .02, yr, zr + .035), 1, 140); bidang_rumbia((xa + .02, yr + .15, zr - .068), (-xa - .02, yr + .15, zr - .068), (-xa - .02, yr, zr + .035), (xa + .02, yr, zr + .035), 1, 100)
    bambu((-xa - .06, yr, zr + .085), (xa + .06, yr, zr + .085), .034, .30)
    # dinding belakang anyaman setengah tinggi
    anyaman((-X, y1 - .02, G + .06), (2 * X, 0, 0), (0, 0, .98), 50, 24, hexl("#f6cd86"), hexl("#e6b468")); bambu((-X, y1 - .05, G + 1.05), (X, y1 - .05, G + 1.05), .026, .28)
    # meja miring
    yd, yk, zdp, zbk = -.72, .06, .50, .78
    anyaman((-.92, yd + .035, G + .05), (1.84, 0, 0), (0, 0, zdp - G - .08), 34, 8, hexl("#e2c080"), hexl("#bf8f4e"))
    for x in (-.94, .94): bambu((x, yd + .02, G), (x, yd + .02, zdp + .03), .036, .22); bambu((x, yk, G), (x, yk, zbk), .034, .22)
    bambu((-1.04, yd, zdp + .035), (1.04, yd, zdp + .035), .036, .28)
    for k in range(9):
        t = (k + .5) / 9; y = yd + (yk - yd) * t; bambu((-1.0, y, zdp + (zbk - zdp) * t - .02), (1.0, y, zdp + (zbk - zdp) * t - .02), .030, .3, sisi=8)
    sk = .150; ar = Vector((0, yk - yd, zbk - zdp)).normalized(); nn = Vector((0, -ar.z, ar.y))
    for b in range(3):
        for i in range(7):
            x = (i - 3) * .272 + (0.03 if b % 2 else -.0) + R.uniform(-.01, .01); p = Vector((x, yd + .16, zdp + .055)) + ar * (b * .262) + nn * (sk * .84); (belahan(p + nn * .03, (-42, 6, 6), .165, 5) if (b, i) == (0, 2) else rebah(ind, p, sk, R.uniform(2.4, 3.9) if b == 0 and i in (1, 3) else None))
    # gantungan depan + lampu
    for x in (-.91, -.63, -.35, .40, .68, .96): gantung(ind, x, y0 - .07, zd - .05, .140, R.uniform(.05, .10))
    lampu_gantung(.025, y0 - .08, zd - .04, .15)
    bangku(.56, -1.02, G, .84, 4); belahan((.77, -1.02, G + .475), (-14, 12, 16), .17); rebah(ind, (.37, -1.0, G + .31 + .14), .16)
    bakul(-.60, -.96, G, .27, .20)
    for x, y, z in ((-.74, -1.03, .25), (-.47, -1.04, .25), (-.60, -.80, .26), (-.60, -.95, .46)): rebah(ind, (x, y, G + z), .150)
    rm = [rumpun() for _ in range(4)]
    tanam(rm, 2.75, 2.5, 3.2, (-170, -150, -128, -112, -97, -60, -42, -20, 0, 22, 40), G)

if __name__ == "__main__": jalankan(sys.argv[1:])
