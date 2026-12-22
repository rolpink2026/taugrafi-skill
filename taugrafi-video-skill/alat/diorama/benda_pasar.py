from miniatur import *
import benda_bangunan as B, benda_festival as C
from benda_bangunan import Rajut, mw, camp, kali, anyaman, bambu, alas, rumpun, tanam, bidang_genteng, bubungan, kayu, kayu_tua, tali
"""Benda E: "bunga" (tenggok bambu penuh bunga pasar) dan "rumah_kecil" (rumah kampung sederhana berhalaman kosong)."""

def ze(x, a=0.0, b=1.0): return max(a, min(b, x))
def halus01(x): x = ze(x); return x * x * (3 - 2 * x)
def sembunyi(o): o.hide_render = True; return o
def kisi(J, P, W, nu, nv):
    """petak titik P(u,v) berwarna W(u,v); u -1..1, v 0..1."""
    p = [[P(-1 + 2 * i / nu, j / nv) for i in range(nu + 1)] for j in range(nv + 1)]; w = [[W(-1 + 2 * i / nu, j / nv) for i in range(nu + 1)] for j in range(nv + 1)]
    for j in range(nv):
        for i in range(nu): ix = ((j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)); J.muka([p[a][b] for a, b in ix], [w[a][b] for a, b in ix])
def mat_kelopak(nama="kelopak", sss=.12): 
    m = mw(nama, .55, .05, 5, kilap=.25); b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Radius"].default_value = (.10, .05, .04); b.inputs["Subsurface Scale"].default_value = .2; return m

# ------------------------------------------------------------------ bunga (jari-jari ±1, pusat di 0, muka ke +z)
def mawar(tua, warna, muda, bibit=0):
    """mawar mekar: lima lapis kelopak, tepi luar menggulung; pangkal gelap supaya pusarannya terbaca kecil."""
    r = random.Random(bibit); J = Rajut(); t, w, m = hexl(tua), hexl(warna), hexl(muda)
    #        n  jari bawah/atas  z bawah/atas  lebar°  gulung
    for l, (n, rb, ra, zb, za, lb, gl) in enumerate(((2, .05, .13, .10, .92, 118, .00), (3, .08, .30, .06, .98, 84, .04), (3, .12, .50, .0, .92, 78, .10), (5, .16, .76, -.06, .74, 54, .15), (5, .20, 1.02, -.12, .42, 52, .20))):
        for k in range(n):
            a0 = math.tau * (k + .5 * (l % 2)) / n + .5 * l + r.uniform(-.08, .08); g = r.uniform(.94, 1.06); kr = r.uniform(-.03, .03)
            def P(u, v):
                f = .62 + .38 * math.sin(min(1, v * 1.5) * math.pi / 2); a = a0 + u * math.radians(lb) * f * (1 - .10 * max(0, v - .7)); s = v - .30 * abs(u) ** 2.6 * v
                rr = (rb + (ra - rb) * s ** .72) * g + .045 * u * (1 if l < 4 else .3); z = zb + (za - zb) * math.sin(min(1, s) * math.pi / 2) ** .9 + kr
                q = max(0, s - .72) / .28; rr += gl * q; z -= gl * .75 * q * q; return Vector((rr * math.cos(a), rr * math.sin(a), z))
            def W(u, v): return camp(camp(t, w, halus01((v - .25) / .5)), m, halus01((v - .62) / .36))
            kisi(J, P, W, 12, 9)
    return sembunyi(J.jadi("mawar", mat_kelopak(), halus=True, lebur=True))
def kenikir(bibit=0):
    """marigold: pompon rapat kelopak keriting, sela jingga tua dan ujung kuning jingga."""
    r = random.Random(bibit); J = Rajut(); t, w, m = hexl("#e5650a"), hexl("#ff9a10"), hexl("#ffca30")
    for l in range(8):
        th = math.radians(5 + l * 14); n = max(3, round(math.tau * math.sin(th) / .34)); tl = .30
        for k in range(n):
            a = math.tau * (k + .5 * (l % 2)) / n + r.uniform(-.12, .12); n0 = Vector((math.sin(th) * math.cos(a), math.sin(th) * math.sin(a), math.cos(th))); s = Vector((-math.sin(a), math.cos(a), 0)); nt = s.cross(n0); g = r.uniform(.9, 1.1); f1 = r.uniform(0, 6)
            def P(u, v): q = n0 * (.60 + .36 * v * g - .06 * u * u * v) + s * u * (.13 + .10 * v) * g - nt * (.16 * v * v - .05 * v * math.sin(u * 4.5 + f1)); q.z *= .86; return q
            def W(u, v): return camp(camp(t, w, halus01((v - .15) / .45)), m, halus01((v - .62) / .38))
            kisi(J, P, W, 6, 4)
    S = 20
    for i in range(10):
        for k in range(S): q = [(.62 * math.sin(x) * math.cos(y), .62 * math.sin(x) * math.sin(y), .55 * math.cos(x)) for x, y in ((math.pi * i / 10 + 1e-3, math.tau * k / S), (math.pi * (i + 1) / 10 - 1e-3, math.tau * k / S), (math.pi * (i + 1) / 10 - 1e-3, math.tau * (k + 1) / S), (math.pi * i / 10 + 1e-3, math.tau * (k + 1) / S))]; J.muka(q, t)
    return sembunyi(J.jadi("kenikir", mat_kelopak(), halus=True, lebur=True))
def melati(bibit=0):
    """melati mekar: enam kelopak putih membulat, lapis dalam kecil, tengah kuning."""
    r = random.Random(bibit); J = Rajut(); h, p = hexl("#b9bd7c"), hexl("#dcd8cb")
    for l, (n, pj, lb, e0, z) in enumerate(((6, 1.0, .285, 6, 0), (5, .50, .19, 38, .05))):
        for k in range(n):
            a = math.tau * (k + .5 * l) / n + r.uniform(-.06, .06); d = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-d.y, d.x, 0)); e = math.radians(e0 + r.uniform(-4, 6))
            def P(u, v): b = lb * (math.sqrt(max(0, 1 - ((v - .62) / .385) ** 2)) if v > .62 else .22 + .78 * halus01(v / .62)); x = .05 + pj * v; return d * x * math.cos(e) + s * u * (b + .004) + Vector((0, 0, z + x * math.sin(e) + .16 * math.sin(v * 2.6) - .10 * v * v + .30 * u * u * b))
            kisi(J, P, lambda u, v: camp(h, p, halus01(v / .42)), 6, 8)
    for k in range(8): a = k * math.tau / 8; J.muka([Vector((0, 0, .30)), Vector((.13 * math.cos(a), .13 * math.sin(a), .20)), Vector((.13 * math.cos(a + math.tau / 8), .13 * math.sin(a + math.tau / 8), .20))], hexl("#e9b52e"))
    return sembunyi(J.jadi("melati", mat_kelopak("kelopak_p", .08), halus=True, lebur=True))
def kuncup():
    J = Rajut(); S = 14; pr = ((.0, -.55, "#6fa03a"), (.13, -.52, "#6fa03a"), (.19, -.30, "#8db75a"), (.26, -.12, "#e6e6c4"), (.34, .15, "#dcd8cb"), (.30, .42, "#dfdbd0"), (.16, .66, "#dfdbd0"), (.0, .76, "#dfdbd0"))
    c = [[Vector((a * math.cos(math.tau * k / S), a * math.sin(math.tau * k / S), z)) for k in range(S)] for a, z, _ in pr]
    for i in range(len(pr) - 1):
        for k in range(S):
            q = [c[i][k], c[i][(k + 1) % S], c[i + 1][(k + 1) % S], c[i + 1][k]]; q = q[1:] if i == 0 else q[:3] if i == len(pr) - 2 else q; J.muka(q, hexl(pr[i][2]))
    return sembunyi(J.jadi("kuncup", mat_kelopak("kelopak_p", .08), halus=True, lebur=True))
def daun(panjang=1.0, lebar=.46, lengkung=.35, tua="#2f7f22", muda="#66ad35", tulang="#a5d068", nu=8, nv=12, lipat=.30, nama="daun"):
    """daun runcing dari 0 ke +x, muka atas +z; terlipat di tulang tengah."""
    J = Rajut(); t, m, tl = hexl(tua), hexl(muda), hexl(tulang)
    def P(u, v): b = lebar * .5 * math.sin(math.pi * v ** .72) ** .85 + .012; return Vector((panjang * v, u * b, abs(u) * b * lipat - lengkung * panjang * v * v + .015 * math.sin(v * 26) * abs(u)))
    kisi(J, P, lambda u, v: tl if abs(u) < .05 else camp(t, m, ze(.30 + .45 * v + .22 * math.sin(v * 26))), nu, nv)
    return sembunyi(J.jadi(nama, mw("daun_e", .75, .10, 5, kilap=.08), halus=True, lebur=True))
def hadap(n, putar=0): return C.arahkan(n, putar)
def bidik(p, d, atas, sk):
    """matriks: sumbu x lokal = d, sumbu z lokal mendekati atas."""
    d = Vector(d).normalized(); z = Vector(atas); z = (z - d * z.dot(d)).normalized(); y = z.cross(d); m = Matrix((d, y, z)).transposed().to_4x4(); return Matrix.Translation(p) @ m @ Matrix.Scale(sk, 4)
def salin_m(o, m): n = o.copy(); bpy.context.collection.objects.link(n); n.hide_render = False; n.matrix_world = m; return n

# ================================================================== BUNGA
@benda("bunga", arah=18, miring=68)
def b_bunga():
    r = random.Random(3); T, RB = .84, .88
    C.keranjang(RB, RB, T, .72, 28, 7)
    merah = [mawar("#5e0612", "#c8142a", "#ee4a4c", b) for b in (1, 2)]; pink = [mawar("#a02455", "#ee6f9c", "#ffb6cc", b) for b in (3, 4)]; jingga = [kenikir(b) for b in (5, 6)]; putih = [melati(b) for b in (7, 8)]; kc = kuncup()
    dn = [daun(), daun(1, .52, .15), daun(1, .42, .6)]; pisang = daun(1.0, .66, .95, "#4a8a2a", "#74b03a", "#b4d572", 8, 18, .05, "pisang")
    zc = T + .06; ex = Vector((.80, .80, .74))
    C.bola((0, 0, zc), (.72, .72, .58), bahan("isi", hexl("#234d1b"), .9, hexl("#3d6e28"), 6), 4)
    def di(th, a): t = math.radians(th); return Vector((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t)))
    def letak(s, tambah=0.0): n = Vector((s.x / ex.x, s.y / ex.y, s.z / ex.z)).normalized(); return Vector((s.x * ex.x, s.y * ex.y, zc + s.z * ex.z)) + n * tambah, n
    # bunga besar disusun tangan: (sudut dari puncak, azimut, jenis); azimut -90 = depan, -72 = arah kamera
    JENIS = dict(m=(merah, .30, .03), p=(pink, .30, .03), j=(jingga, .27, .05)); W = lambda g: math.radians(g - 72)
    def gugus(th, a, n, sk):      # segerombol melati menghadap keluar
        p, nr = letak(di(th, a), .17); t1 = nr.orthogonal().normalized(); t2 = nr.cross(t1); a0 = r.uniform(0, 6); jr = sk * (1.15 if n > 3 else .95 if n > 1 else 0)
        for i in range(n): d = t1 * math.cos(a0 + i * math.tau / n) + t2 * math.sin(a0 + i * math.tau / n); salin(r.choice(putih), p + d * jr - nr * (.10 if n > 3 else .02), hadap(nr + d * (.45 if n > 1 else .1), r.uniform(0, 6)), sk)
        if n > 3: salin(putih[0], p + nr * .03, hadap(nr, 1), sk)
    for th, daftar in ((8, "p"), (42, "mjpmjp"), (77, "wpmjpmjwpmj")):
        for k, q in enumerate(daftar):
            a = W(360 * k / len(daftar) + (0 if th < 50 else 12)) + r.uniform(-.05, .05)
            if q == "w": gugus(th, a, 5, .19); continue
            p, n = letak(di(th + r.uniform(-3, 3), a), 0); g, sk, dl = JENIS[q]
            n = (n + Vector((r.uniform(-.12, .12), r.uniform(-.12, .12), .10 + .22 * (th > 70)))).normalized(); salin(r.choice(g), p + n * dl, hadap(n, r.uniform(0, 6)), sk * r.uniform(.95, 1.07))
    for th, g, n, sk in ((22, 32, 3, .165), (22, -34, 1, .18), (26, 150, 3, .165), (28, -95, 3, .165), (59, 29, 1, .19), (58, -36, 1, .20), (62, 90, 3, .165), (62, -90, 3, .165), (62, 150, 3, .165)): gugus(th, W(g), n, sk)
    # daun mawar menyembul, daun pisang alas terlipat keluar bibir keranjang
    for k in (72, 100, 135, 180, 225, 260, 288):
        a = W(k); d = Vector((math.cos(a), math.sin(a), .62)); salin_m(pisang, bidik(Vector((math.cos(a) * .62, math.sin(a) * .62, T - .02)), d, (0, 0, 1), .60 * r.uniform(.92, 1.08)))
    for k, (th, g, belok, uk) in enumerate(((66, 27, -.1, .34), (66, -36, 0, .34), (64, 92, .2, .5), (64, -92, -.2, .5), (40, 155, 0, .5), (40, 205, 0, .5))):
        a = W(g); s = di(th, a); p, n = letak(s, -.14); salin_m(dn[k % 3], bidik(p, s + Vector((-math.sin(a), math.cos(a), 0)) * belok, n + Vector((0, 0, .9)), uk))
    for k, (g, belok, uk) in enumerate(((-37, -.35, .40), (30, .35, .40), (-72, -.2, .42), (62, .3, .42))):      # daun terkulai di bibir keranjang
        a = W(g); rd = Vector((math.cos(a), math.sin(a), 0)); sm = Vector((-rd.y, rd.x, 0)); salin_m(dn[0], bidik(rd * .80 + Vector((0, 0, T + .07)), rd + sm * belok + Vector((0, 0, -.35)), rd * .5 + Vector((0, 0, 1)), uk))
    # roncean melati menjuntai di muka keranjang
    def juntai(g0, g1, turun, n):
        P = []
        for i in range(n * 6 + 1):
            t = i / (n * 6); a = W(g0 + (g1 - g0) * t); z = T + .03 - turun * (1 - (2 * t - 1) ** 2); f = RB * (.72 + .28 * ze(z / T) ** .8) + .085; P.append(Vector((f * math.cos(a), f * math.sin(a), z)))
        l = [0]
        for a, b in zip(P, P[1:]): l.append(l[-1] + (b - a).length)
        m = max(2, round(l[-1] / .118))
        for k in range(m + 1):
            c = l[-1] * k / m; i = min(len(P) - 2, max(0, next((q for q, v in enumerate(l) if v >= c), 1) - 1)); salin(kc, P[i].lerp(P[i + 1], (c - l[i]) / (l[i + 1] - l[i])), hadap(P[i + 1] - P[i], r.uniform(0, 6)), .122)
    juntai(-62, 4, .34, 10); juntai(4, 66, .30, 10)
    for q, g in ((merah[0], 4),): a = W(g); salin(q, (1.0 * math.cos(a), 1.0 * math.sin(a), T - .04), hadap((math.cos(a), math.sin(a), .35), 1), .17)

# ================================================================== RUMAH KECIL
def berskala(k, f):
    """bangun f() lalu besarkan hasilnya k kali: genteng jadi lebih besar dan terbaca kecil."""
    lama = set(bpy.data.objects); f()
    for o in bpy.data.objects:
        if o not in lama: o.scale = (k,) * 3
@benda("rumah_kecil", arah=27, miring=74)
def b_rumah_kecil():
    B.R.seed(6); G = .11; F = G + .11; SX, SY = 3.35, 2.55
    alas(SX, SY, G, 4.5, .86, seed=4)
    cx, hx, y0, y1 = -.50, .86, .14, 1.00; T = 1.34; r0, r1 = cx - hx, cx + hx
    dinding = bahan("biru", hexl("#8ccbd8"), .85, hexl("#a6dbe4"), 2.2, .10, 30, kilap=.2); kaki = bahan("kaki", hexl("#3f8ea3"), .8, hexl("#4a9cb0"), 5, .1); putih = bahan("putih_k", hexl("#f7efdc"), .6)
    pintu = bahan("pintu", hexl("#b8682a"), .55, hexl("#d08340"), 6, .2, 40); gelap = bahan("gelap", hexl("#3a2a20"), .5); batu = bahan("batu", hexl("#b3a68f"), .85, hexl("#cdbf a6".replace(" ", "")), 8, .25, 40); lantai = bahan("lantai", hexl("#cf8f63"), .6, hexl("#dca478"), 5)
    yt = -.62
    kotak(cx, (yt + y1) / 2 - .03, G + .05, 2 * hx + .16, y1 - yt + .16, .12, batu, bevel=.018); kotak(cx, (yt + y0) / 2, F + .004, 2 * hx + .06, y0 - yt + .06, .02, lantai)
    kotak(cx, yt - .16, G + .03, .52, .18, .06, batu, bevel=.015)
    kotak(cx, (y0 + y1) / 2, (F + T) / 2, 2 * hx, y1 - y0, T - F, dinding, bevel=.012); kotak(cx, (y0 + y1) / 2, F + .08, 2 * hx + .03, y1 - y0 + .03, .16, kaki, bevel=.01)
    jati = bahan("jati_k", hexl("#a9652c"), .55, hexl("#c9853f"), 6, .2, 40); muda = bahan("panel", hexl("#e3a052"), .55, hexl("#efb56c"), 6)
    # pintu kupu tarung + jendela berdaun dua: sedikit, besar
    dx = cx; kotak(dx, y0 - .015, F + .46, .60, .06, .94, putih)
    for s in (-1, 1):
        kotak(dx + s * .123, y0 - .045, F + .44, .232, .05, .88, jati, bevel=.012)
        for z, h in ((.22, .28), (.63, .38)): kotak(dx + s * .123, y0 - .073, F + z, .145, .02, h, muda, bevel=.012)
    def jendela(p, putar):
        e = bpy.data.objects.new("e", None); bpy.context.collection.objects.link(e); e.location = p; e.rotation_euler.z = putar
        for o in [kotak(0, 0, 0, .41, .05, .48, putih), kotak(0, -.03, -.255, .46, .10, .04, putih)] + [kotak(s * .085, -.03, 0, .155, .04, .38, jati, bevel=.01) for s in (-1, 1)] + [kotak(s * .085, -.054, z, .095, .02, .145, muda, bevel=.008) for s in (-1, 1) for z in (-.088, .088)]: o.parent = e
    for s in (-1, 1): jendela((dx + s * .575, y0 - .012, F + .60), 0)
    jendela((r1 + .012, .57, F + .60), math.pi / 2)
    # tiang teras kayu di atas umpak + balok
    zb = 1.21; ty = yt + .06
    for x in (r0 + .05, r1 - .05): kotak(x, ty, F + .055, .16, .16, .11, batu, bevel=.02); kotak(x, ty, (F + zb) / 2, .09, .09, zb - F, muda, bevel=.012)
    kotak(cx, ty, zb + .02, 2 * hx + .1, .10, .11, jati)
    # atap limasan satu susun, genteng besar
    ov = .27; ze_ = 1.24; E = [(r0 - ov, yt - .20, ze_), (r1 + ov, yt - .20, ze_), (r1 + ov, y1 + .24, ze_), (r0 - ov, y1 + .24, ze_)]; ym = (E[0][1] + E[2][1]) / 2; Wt = [(cx - .42, ym, 2.07), (cx + .42, ym, 2.07)]; k = 1.5
    def atap():
        e = [Vector(p) / k for p in E]; w = [Vector(p) / k for p in Wt]; n = Vector((0, 0, .02))
        bidang_genteng(e[0], e[1], w[1], w[0]); bidang_genteng(e[1], e[2], w[1], w[1]); bidang_genteng(e[2], e[3], w[0], w[1]); bidang_genteng(e[3], e[0], w[0], w[0])
        for i, q in ((0, 0), (1, 1), (2, 1), (3, 0)): bubungan(e[i] + n * 1.9, w[q] + n * 2.2, .052)
        bubungan(w[0] + Vector((-.05, 0, .035)), w[1] + Vector((.05, 0, .035)), .058)
        for s, q in ((-1, 0), (1, 1)): batang(w[q] + Vector((s * .02, 0, .06)), w[q] + Vector((s * .12, 0, .19)), .05, .016, bahan("ujung", hexl("#a5472b"), .7), 14)
    berskala(k, atap)
    # lincak bambu di teras kiri, padasan gerabah di samping teras
    lx, ly = r0 + .36, y0 - .24
    for i in range(5): bambu((lx - .30, ly - .11 + i * .055, F + .24), (lx + .30, ly - .11 + i * .055, F + .24), .028, .30)
    for sx in (-1, 1):
        for sy in (-1, 1): bambu((lx + sx * .24, ly + sy * .10, F), (lx + sx * .24, ly + sy * .10, F + .23), .028, .16)
    gb = bahan("gerabah", hexl("#b35a30"), .7, hexl("#cc7646"), 5, .15); S = 28; J = Rajut(); pr = ((.10, 0), (.17, .07), (.20, .17), (.18, .27), (.11, .34), (.105, .37), (.135, .40), (.12, .41), (.09, .37), (.0, .35)); q = lambda i, k: Vector((r1 + .27 + pr[i][0] * math.cos(math.tau * k / S), yt + .42 + pr[i][0] * math.sin(math.tau * k / S), G + pr[i][1]))
    for i in range(len(pr) - 1):
        for k in range(S): J.muka([q(i, k), q(i, k + 1), q(i + 1, k + 1), q(i + 1, k)][:3 if i == len(pr) - 2 else 4], (0, 0, 0))
    J.jadi("padasan", gb, halus=True, lebur=True)
    rm = [rumpun(16, .15) for _ in range(4)]
    tanam(rm, SX, SY, 4.5, (-172, -150, -128, -108, -75, -52, -38, -22, -4, 14, 30, 48), G)

if __name__ == "__main__": jalankan(sys.argv[1:])
