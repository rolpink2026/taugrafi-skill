from miniatur import *
import numpy as np

# ------------------------------------------------------------------ bantu
def bahan_atribut(nama, kasar=.85, bump=.3, bump_skala=40, kilap=.25):
    """bahan yang warnanya dari atribut titik 'warna'."""
    m = bahan(nama, (1, 1, 1), kasar, bump=bump, bump_skala=bump_skala, kilap=kilap); t = m.node_tree
    a = t.nodes.new("ShaderNodeAttribute"); a.attribute_name = "warna"; t.links.new(a.outputs["Color"], t.nodes["Principled BSDF"].inputs["Base Color"]); return m
def jala(nama, V, F, C, mat, halus=True):
    me = bpy.data.meshes.new(nama); me.from_pydata([tuple(v) for v in V], [], F); me.update()
    at = me.color_attributes.new("warna", "FLOAT_COLOR", "POINT"); at.data.foreach_set("color", np.c_[np.array(C), np.ones(len(C))].astype(np.float32).ravel())
    me.polygons.foreach_set("use_smooth", [halus] * len(me.polygons)); return obj(nama, me, mat)
def fbm(x, y, z=0., okt=5, g=.5):
    s = 0; a = 1; f = 1
    for _ in range(okt): s += a * noise.noise(Vector((x * f, y * f, z * f + 7.3 * _))); a *= g; f *= 2.03
    return s
def lerp(a, b, t): t = min(1, max(0, t)); return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
def halus(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def buah_durian(bibit=0, n=150, tinggi_duri=.9):
    bahan("kulit", hexl("#77801f"), .6, hexl("#94882a"), 3.2, .2, 60, kilap=.35, acak_objek=.10)      # lebih kuning: matang, beda dari daun
    bahan("duri", hexl("#d6c044"), .5, hexl("#a9ab38"), 4.0, .1, 80, kilap=.45, acak_objek=.10)
    bag = durian(n, bibit)
    for v in bag[1].data.vertices:       # duri dipertinggi supaya bergerigi jelas saat buah kecil
        c = bentuk_durian(v.co.normalized(), bibit) * .92; k = v.co.length - c.length
        if k > .03: v.co += v.co.normalized() * k * tinggi_duri
    o = gabung(bag, "buah"); o.hide_render = True; return o

# ------------------------------------------------------------------ pohon durian
def mat_daun():
    """atas hijau mengilap, bawah cokelat keemasan (ciri daun durian)."""
    m = bahan("daun", hexl("#93b23a"), .38, hexl("#5f8c2a"), 5, kilap=.55, acak_objek=.28); t = m.node_tree; b = t.nodes["Principled BSDF"]
    asal = b.inputs["Base Color"].links[0].from_socket; g = t.nodes.new("ShaderNodeNewGeometry"); x = t.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"
    x.inputs[7].default_value = (*hexl("#b7a54c"), 1); t.links.new(g.outputs["Backfacing"], x.inputs[0]); t.links.new(asal, x.inputs[6]); t.links.new(x.outputs[2], b.inputs["Base Color"])
    b.inputs["Subsurface Weight"].default_value = 0; return m
def rumpun(bibit, n=26):
    """seikat daun menghadap +z."""
    rnd = random.Random(bibit); bm = bmesh.new()
    for i in range(n):
        th = rnd.uniform(0, math.tau); el = math.radians(rnd.uniform(-12, 78)); L = rnd.uniform(.13, .19); W = L * rnd.uniform(.17, .21)
        d = Vector((math.cos(th) * math.cos(el), math.sin(th) * math.cos(el), math.sin(el))); s = d.cross(Vector((0, 0, 1))); s = s.normalized() if s.length > .01 else Vector((1, 0, 0))
        s = (s + Vector((0, 0, rnd.uniform(-.35, .35)))).normalized(); up = s.cross(d).normalized(); up = up if up.z > 0 else -up; s = d.cross(up)
        o = Vector((rnd.uniform(-.04, .04), rnd.uniform(-.04, .04), rnd.uniform(-.03, .03))) + d * .02; brs = []
        for t, w in ((0, .12), (.22, .8), (.5, 1.), (.78, .68), (1, .04)):
            c = o + d * (L * t) - Vector((0, 0, 1)) * (L * .38 * t * t); brs.append([bm.verts.new(c - s * W * w + up * W * w * .35), bm.verts.new(c), bm.verts.new(c + s * W * w + up * W * w * .35)])
        for a, b in zip(brs, brs[1:]):
            for k in (0, 1): 
                f = bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
                f.normal_update()
                if f.normal.dot(up) < 0: f.normal_flip()
    me = bpy.data.meshes.new("rumpun"); bm.to_mesh(me); bm.free(); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    o = obj("rumpun", me, mat_daun()); o.hide_render = True; return o
def lengkung(titik, r0, r1, mat, sisi=12, langkah=14):
    """batang melengkung lewat titik-titik (Catmull-Rom) sebagai satu jala mulus."""
    P = [Vector(p) for p in titik]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; jalur = []
    for i in range(1, len(P) - 2):
        for k in range(langkah):
            t = k / langkah; a, b, c, d = P[i - 1:i + 3]; jalur.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    jalur.append(P[-2]); V = []; F = []; n = len(jalur); u = Vector((1, .13, 0))
    for i, p in enumerate(jalur):
        d = (jalur[min(i + 1, n - 1)] - jalur[max(i - 1, 0)]).normalized(); u = (u - d * u.dot(d)).normalized(); w = d.cross(u); r = r0 + (r1 - r0) * i / (n - 1)
        V += [p + (u * math.cos(k * math.tau / sisi) + w * math.sin(k * math.tau / sisi)) * r for k in range(sisi)]
    F = [(i * sisi + k, i * sisi + (k + 1) % sisi, (i + 1) * sisi + (k + 1) % sisi, (i + 1) * sisi + k) for i in range(n - 1) for k in range(sisi)] + [tuple(range(sisi))[::-1], tuple(range((n - 1) * sisi, n * sisi))]
    me = bpy.data.meshes.new("lengkung"); me.from_pydata([tuple(v) for v in V], [], F); me.update(); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); return obj("lengkung", me, mat)
def alas_rumput(R=.80, bibit=1):
    """cakram tanah + rumput."""
    rnd = random.Random(bibit); V = []; F = []; C = []; ns = 96; nr = 22
    hj, hm, tn, td = hexl("#7fa83a"), hexl("#a6bf4e"), hexl("#8a5f38"), hexl("#5f3f26")
    def tepi(a): return R * (1 + .05 * noise.noise(Vector((math.cos(a) * 1.7, math.sin(a) * 1.7, bibit))))
    def tinggi(x, y): return .10 + .05 * math.exp(-(x * x + y * y) / .10) + .018 * fbm(x * 4, y * 4)
    V.append((0, 0, tinggi(0, 0))); C.append(tn)
    for i in range(1, nr + 1):
        for k in range(ns):
            a = k * math.tau / ns; r = tepi(a) * i / nr; x, y = r * math.cos(a), r * math.sin(a); V.append((x, y, tinggi(x, y) - .05 * max(0, i / nr - .85) / .15))
            q = halus(.22, .40, r + .10 * fbm(x * 5, y * 5, 3)); C.append(lerp(tn, lerp(hj, hm, .5 + .9 * fbm(x * 6, y * 6, 9)), q))
    for j, (f, z) in enumerate(((1.0, .02), (.97, -.07), (.84, -.17), (.55, -.24))):
        for k in range(ns):
            a = k * math.tau / ns; r = tepi(a) * f * (1 + .03 * noise.noise(Vector((k * .5, j * 3., 0)))); V.append((r * math.cos(a), r * math.sin(a), z)); C.append(lerp(tn, td, j / 2))
    F += [(0, 1 + k, 1 + (k + 1) % ns) for k in range(ns)]
    for i in range(nr + 3): F += [(1 + i * ns + k, 1 + (i + 1) * ns + k, 1 + (i + 1) * ns + (k + 1) % ns, 1 + i * ns + (k + 1) % ns) for k in range(ns)]
    jala("alas", V, F, C, bahan_atribut("alas", .9, .5, 35))
    bm = bmesh.new()       # helai rumput
    for _ in range(11):
        a = rnd.uniform(0, 6.28); d = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-d.y, d.x, 0)) * .009; b = d * rnd.uniform(0, .025); h = rnd.uniform(.06, .11); c = b + d * .02 + Vector((0, 0, h * .6)); u = b + d * .055 + Vector((0, 0, h))
        v = [bm.verts.new(p) for p in (b - s, b + s, c + s * .8, c - s * .8, u)]; bm.faces.new(v[:4]); bm.faces.new((v[3], v[2], v[4]))
    rp = dari_bm("rumput", bm, bahan("rumput", hexl("#8fb53f"), .6, acak_objek=.25)); rp.hide_render = True
    for _ in range(420):
        a = rnd.uniform(0, 6.28); r = R * math.sqrt(rnd.uniform(.20, .95)); x, y = r * math.cos(a), r * math.sin(a); salin(rp, (x, y, tinggi(x, y) - .012 - .04 * max(0, r / R - .85) / .15), (0, 0, rnd.uniform(0, 6.28)), rnd.uniform(.7, 1.25))
    return tinggi

@benda("pohon", arah=20, miring=76)
def b_pohon():
    rnd = random.Random(4); kayu = bahan("kayu", hexl("#a08568"), .85, hexl("#bba688"), 7, .5, 28); alas_rumput(.74)
    lengkung([(0, 0, .05), (.015, 0, .6), (-.01, .01, 1.3), (.0, 0, 2.05), (.02, 0, 2.5)], .13, .03, kayu, 20)
    for k in range(6):       # akar banir
        a = k * math.tau / 6 + .3; lengkung([(.05 * math.cos(a), .05 * math.sin(a), .42), (.115 * math.cos(a), .115 * math.sin(a), .22), (.25 * math.cos(a), .25 * math.sin(a), .09)], .05, .02, kayu, 10, 8)
    # tajuk berlapis: (sudut dari arah kamera, jarak, z, jari-jari mendatar, tegak); sela di depan memperlihatkan batang, dahan, dan buah
    kam = math.radians(-90 + 20)
    tajuk = [(0, .0, 2.78, .36, .27)]
    tajuk += [(a, j, z, .37, .21) for a, j, z in ((4, .42, 2.36), (76, .52, 2.30), (-70, .52, 2.34), (146, .5, 2.34), (-142, .5, 2.30))]
    tajuk += [(a, j, z, .37, .19) for a, j, z in ((54, .84, 1.74), (-50, .84, 1.70), (100, .92, 1.80), (-98, .92, 1.78), (155, .7, 1.80), (-155, .7, 1.80))]
    rp = [rumpun(s) for s in (1, 2, 3, 4)]; gelap = bahan("dalam", hexl("#4a6a22"), .9); ico = bmesh.new(); bmesh.ops.create_icosphere(ico, subdivisions=3, radius=1); isi = dari_bm("isi", ico, gelap); isi.hide_render = True
    for a, j, z, r, h in tajuk:
        z -= .2
        a = kam + math.radians(a); x, y = j * math.cos(a), j * math.sin(a); salin(isi, (x, y, z), (0, 0, 0), (r * .78, r * .78, h * .66))
        if j > 0: lengkung([(0, 0, z - .42), (x * .40, y * .40, z - .30), (x * .95, y * .95, z - .06)], .062 if j > .6 else .045, .022, kayu, 10, 10)
        n = 66
        for i, p in enumerate(titik_bola(n)):
            if p.z < -.45 and rnd.random() < .7: continue
            q = Vector((p.x * r, p.y * r, p.z * h)) * rnd.uniform(.84, 1.08); nr = Vector((p.x / r, p.y / r, p.z / h + .8)).normalized()
            e = (nr.to_track_quat("Z", "Y") @ Matrix.Rotation(rnd.uniform(0, 6.28), 3, "Z").to_quaternion()).to_euler(); salin(rnd.choice(rp), Vector((x, y, z)) + q, e, rnd.uniform(.85, 1.15))
    # buah menggantung: (sudut dari kamera, jarak, z pusat, skala)
    bh = [buah_durian(s, 110) for s in (0, 5)]
    for da, j, z, s in ((-66, .88, 1.29, .205), (-36, .84, 1.22, .215), (38, .86, 1.27, .215), (68, .90, 1.31, .205), (-15, .60, 1.80, .19), (17, .64, 1.74, .195), (-14, .46, 1.32, .185), (-104, .95, 1.37, .19), (106, .95, 1.39, .19), (-62, .86, 2.02, .175), (64, .88, 2.00, .175), (170, .5, 1.3, .19)):
        z -= .2; a = kam + math.radians(da); x, y = j * math.cos(a), j * math.sin(a); salin(rnd.choice(bh), (x, y, z), (rnd.uniform(-.12, .12), rnd.uniform(-.12, .12), rnd.uniform(0, 6.28)), s)
        batang((x, y, z + s * 1.2), (x * .97, y * .97, z + s + .24), .014, .016, mat_tangkai(), 8)

# ------------------------------------------------------------------ gunung Merapi di atas sepotong bumi
SISI = 1.30; TEBAL = .62; PUNCAK = 1.66; RK = .27      # setengah lebar balok, tebal tanah, tinggi puncak, jari-jari kawah
def medan(x, y):
    """tinggi permukaan: kerucut curam cekung, alur lahar menjari, kawah terbuka ke arah kamera."""
    r = math.hypot(x, y); a = math.atan2(y, x); ux, uy = math.cos(a), math.sin(a)
    dasar = PUNCAK * 1.12 * (.82 * math.exp(-max(0, r - .20) / .42) + .18 * math.exp(-(r / .80) ** 2))
    kuat = halus(.24, .50, r) * (1 - halus(.80, 1.25, r))      # punggungan & jurang
    al = abs(noise.noise(Vector((ux * 2.3, uy * 2.3, r * .5 + 3)))) * 1.0 + .5 * abs(noise.noise(Vector((ux * 5.2, uy * 5.2, r * .9 + 8))))
    h = dasar + kuat * (al - .26) * .56 + .035 * fbm(x * 3.2, y * 3.2, 1) * halus(.2, .6, r) + .012 * fbm(x * 11, y * 11, 4)
    bibir = PUNCAK - .10 + .05 * noise.noise(Vector((ux * 1.6, uy * 1.6, 5)))       # bibir kawah
    da = (a - math.radians(-90 + 35 - 14) + math.pi) % math.tau - math.pi; bibir -= .20 * math.exp(-(da / .55) ** 2)      # celah bibir menghadap depan
    if r < RK * 1.35: h = min(h, bibir + .015 * fbm(x * 14, y * 14, 2)) if r > RK * .92 else h
    if r < RK:
        t = r / RK; kaw = PUNCAK - .40 + .10 * math.exp(-(r / .10) ** 2) + .02 * fbm(x * 16, y * 16, 6); h = lerp((kaw,) * 3, (min(h, bibir),) * 3, halus(.45, 1.0, t))[0]
    q = sawah(x, y)
    if q > 0: k, f = undak(x, y); h = lerp((h,) * 3, ((k + halus(.58, 1.0, f)) * UNDAK - .02,) * 3, halus(0, .10, q))[0]
    for i, (hx, hy, _) in enumerate(KAMPUNG):      # tanah rumah diratakan
        d = math.hypot(x - hx, y - hy)
        if d < .20 and len(RATA) > i: h = lerp((RATA[i],) * 3, (h,) * 3, halus(.10, .20, d))[0]
    return h + .02
UNDAK = .062; RATA = []
def undak(x, y):
    """nomor undakan sawah + pecahannya, dari kerucut mulus (tanpa jurang) agar pematang melengkung rapi."""
    r = math.hypot(x, y); k = (PUNCAK * 1.12 * (.82 * math.exp(-max(0, r - .20) / .42) + .18 * math.exp(-(r / .80) ** 2)) + .05 * noise.noise(Vector((x * 2.6, y * 2.6, 3))) + .035) / UNDAK; return math.floor(k), k - math.floor(k)
def sawah(x, y):
    """>0 di petak sawah berundak (kaki gunung depan)."""
    return .40 - math.hypot((x - .66) * .95, (y + .92) * 1.05) - 2 * max(0, .80 - math.hypot(x, y)) + .17 * noise.noise(Vector((x * 3.1, y * 3.1, 44)))
KAMPUNG = [(-.52, -.94, .25), (-.24, -1.00, .1), (-.40, -1.15, .2), (-.78, -1.08, 1.65), (-.36, -.74, 1.7), (-.92, -.84, .2)]
def warna_medan(x, y, h):
    r = math.hypot(x, y); n1 = fbm(x * 5, y * 5, 11); n2 = fbm(x * 14, y * 14, 2)
    hutan = lerp(hexl("#5d8a30"), hexl("#8fac45"), .5 + 1.1 * n1); padang = lerp(hexl("#9bb04a"), hexl("#bdb862"), .5 + n2)
    batu = lerp(hexl("#8d8277"), hexl("#b3a695"), .5 + 1.2 * n2); gelap = hexl("#6d645d")
    c = lerp(hutan, padang, halus(.42, .75, h + .22 * n1) * .8); c = lerp(c, batu, halus(.72, 1.0, h + .26 * n1 + .10 * n2))
    q = sawah(x, y)
    if q > 0:
        k, f = undak(x, y); petak = noise.noise(Vector((math.atan2(y, x) * 5 + k * 2.3, k * 5.1, 0))) > .0
        w = (hexl("#c4d455"), hexl("#e0cf5c"), hexl("#a2c648"))[(k + (1 if petak else 0)) % 3]; c = lerp(c, lerp(w, hexl("#55752a"), halus(.56, .76, f) * .9), halus(.02, .06, q))
    if r < RK * .97: c = lerp(gelap, batu, halus(PUNCAK - .40, PUNCAK - .12, h) * .7)
    return c
def balok_tanah(tepi_atas):
    """empat sisi potongan berlapis: humus, tanah cokelat, lempung oranye, pasir, batuan."""
    lap = [(.0, "#6fa03a"), (.055, "#4a3220"), (.15, "#7a4f2e"), (.30, "#b0743c"), (.42, "#d3a468"), (.52, "#9d7552"), (.70, "#8a7462"), (1.01, "#75634f")]
    mat = bahan_atribut("tanah", .92, .5, 30); nk, nb = 170, 44; V = []; F = []; C = []; pj = 4 * nk
    for j in range(nb + 1):
        t = j / nb
        for i in range(pj):
            s, k = divmod(i, nk); u = -1 + 2 * k / nk; x, y = ((u, -1), (1, u), (-u, 1), (-1, -u))[s]; x *= SISI; y *= SISI; za = tepi_atas(x, y); z = za + (-TEBAL - za) * t
            d = (za - z) / TEBAL + .05 * fbm(x * 1.6, y * 1.6, 3) + .012 * fbm(x * 9, y * 9, z * 9); i0 = 0
            while i0 < len(lap) - 2 and d >= lap[i0 + 1][0]: i0 += 1
            w = hexl(lap[i0][1]); w = lerp(w, hexl(lap[min(i0 + 1, len(lap) - 1)][1]), halus(.8, 1.0, (d - lap[i0][0]) / (lap[i0 + 1][0] - lap[i0][0]))); g = 1 + .35 * fbm(x * 7, y * 7, z * 16)
            tonjol = (.022 * fbm(x * 6, y * 6, z * 6) + .010 * noise.noise(Vector((x * 22, y * 22, z * 22))) + (.018, .0, .006, .0, .012, -.012, .008, .0)[i0]) * min(1, j / 2)
            nx, ny = ((0, -1), (1, 0), (0, 1), (-1, 0))[s]; pojok = halus(0, .04, min(k, nk - k) / nk); V.append((x + nx * tonjol * pojok, y + ny * tonjol * pojok, z)); C.append(tuple(max(0, q * g) for q in w))
    for j in range(nb):
        for i in range(pj): F.append((j * pj + i, (j + 1) * pj + i, (j + 1) * pj + (i + 1) % pj, j * pj + (i + 1) % pj))
    F.append(tuple(nb * pj + i for i in range(pj))[::-1]); jala("tanah", V, F, C, mat)
def asap(x0, y0, z0):
    """kepulan asap putih lembut: gabungan bola -> satu kulit mulus."""
    rnd = random.Random(12); bm = bmesh.new(); bola = []
    for i in range(13):
        t = i / 12; p = Vector((x0 + .62 * t ** 1.5, y0 + .30 * t ** 1.4, z0 + .92 * t ** .85)); r = .075 + .20 * t ** .8 - .10 * max(0, t - .75) / .25; bola.append((p, r))
        for _ in range(3 if i > 1 else 1): d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-.7, .9))).normalized(); bola.append((p + d * r * .75, r * rnd.uniform(.45, .7)))
    for p, r in bola: bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r, matrix=Matrix.Translation(p))
    m = bahan("asap", (.55, .55, .55), 1.0, kilap=0, sss=.35); t = m.node_tree; b = t.nodes["Principled BSDF"]; b.inputs["Subsurface Radius"].default_value = (1, 1, 1); b.inputs["Subsurface Scale"].default_value = .12
    b.inputs["Emission Color"].default_value = (.9, .95, 1, 1); b.inputs["Emission Strength"].default_value = .05
    o = dari_bm("asap", bm, m); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    md = o.modifiers.new("v", "REMESH"); md.mode = "VOXEL"; md.voxel_size = .016; md.use_smooth_shade = True; md = o.modifiers.new("s", "SMOOTH"); md.factor = .5; md.iterations = 8; bpy.ops.object.convert(target="MESH")
    for v in o.data.vertices: g = noise.noise(v.co * 7) * .030 + noise.noise(v.co * 13) * .010; v.co += v.normal * g
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); return o

@benda("gunung", arah=35, miring=60)
def b_gunung():
    rnd = random.Random(9); RATA.clear(); RATA.extend([medan(x, y) - .02 for x, y, _ in KAMPUNG]); N = 400; g = [-SISI + 2 * SISI * i / N for i in range(N + 1)]; H = np.array([[medan(x, y) for x in g] for y in g]); 
    B = H.copy()      # cekungan digelapkan, punggungan diterangkan
    for _ in range(28): P = np.pad(B, 1, mode="edge"); B = (P[:-2, 1:-1] + P[2:, 1:-1] + P[1:-1, :-2] + P[1:-1, 2:]) / 4
    T = 1 + np.clip((H - B) * 34, -.42, .30) * np.array([[1 - halus(-.05, .0, sawah(x, y)) for x in g] for y in g])
    V = [(x, y, H[j, i]) for j, y in enumerate(g) for i, x in enumerate(g)]; C = [tuple(q * T[j, i] for q in warna_medan(x, y, H[j, i])) for j, y in enumerate(g) for i, x in enumerate(g)]
    F = [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(N) for i in range(N)]
    jala("medan", V, F, C, bahan_atribut("medan", .9, .45, 45)); balok_tanah(medan)
    # pohon kecil: tajuk bulat bergerombol
    tj = []
    for s in range(3):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1)
        for v in bm.verts: n = v.co.normalized(); v.co = n * (1 + .28 * noise.noise(n * 2.2 + Vector((s * 5, 0, 0))) + .16 * noise.noise(n * 5 + Vector((s, 3, 0)))); v.co.z = v.co.z * .95 + .8
        o = dari_bm("tajuk", bm, bahan(f"tajuk{s}", hexl(("#4d7d2c", "#6d9836", "#3f7029")[s]), .8, hexl(("#6f9d3c", "#93b34a", "#578a34")[s]), 1.5, .6, 6, acak_objek=.2)); o.hide_render = True; tj.append(o)
    n = 0
    for _ in range(6000):
        x, y = rnd.uniform(-1, 1) * SISI * .95, rnd.uniform(-1, 1) * SISI * .95; h = medan(x, y)
        if h > .78 or sawah(x, y) > -.03 or any(math.hypot(x - q[0], y - q[1]) < .15 for q in KAMPUNG) or fbm(x * 2.2, y * 2.2, 21) + rnd.uniform(-.15, .15) < -.02 + .25 * halus(.35, .72, h): continue
        s = rnd.uniform(.032, .055); salin(rnd.choice(tj), (x, y, h - s * .3), (0, 0, rnd.uniform(0, 6.28)), (s, s, s * rnd.uniform(1, 1.35))); n += 1
        if n >= 620: break
    asap(-.02, .05, PUNCAK - .24)
    # kampung kecil beratap limasan genting
    dd = bahan("dinding", hexl("#efe0bf"), .8); gt = bahan("genting", hexl("#c4552c"), .7, hexl("#a8431f"), 30, acak_objek=.12)
    for x, y, a in KAMPUNG:
        pj, lb = .086, .058; z = medan(x, y); zt = z + .078
        kotak(x, y, (z + zt) / 2 - .01, pj * 1.7, lb * 1.7, zt - z + .02, dd, (0, 0, a), .003)
        V = [(-pj * 1.2, -lb * 1.35, 0), (pj * 1.2, -lb * 1.35, 0), (pj * 1.2, lb * 1.35, 0), (-pj * 1.2, lb * 1.35, 0), (-pj * .55, 0, .072), (pj * .55, 0, .072)]
        me = bpy.data.meshes.new("atap"); me.from_pydata(V, [], [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4), (3, 2, 1, 0)]); me.update(); o = obj("atap", me, gt); o.location = (x, y, zt - .008); o.rotation_euler = (0, 0, a)
    # batu tertanam di sisi potongan
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1)
    for v in bm.verts: v.co *= 1 + .35 * noise.noise(v.co * 1.3)
    bt = dari_bm("batu", bm, bahan("batu", hexl("#a39482"), .85, hexl("#857767"), 2, .4, 5, acak_objek=.2)); bt.hide_render = True
    for _ in range(46):
        u = rnd.uniform(-.95, .95) * SISI; z = -TEBAL * rnd.uniform(.32, .93); s = rnd.uniform(.02, .052); salin(bt, *(((u, -SISI, z), (0, rnd.uniform(0, 6), 0)) if rnd.random() < .55 else ((SISI, u, z), (rnd.uniform(0, 6), 0, 0))), (s * rnd.uniform(.9, 1.4), s, s * .8))

if __name__ == "__main__": jalankan(sys.argv[1:])
