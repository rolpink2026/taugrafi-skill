from miniatur import *
import miniatur as mn
"""Benda C: gunungan durian di atas jodang, dan motor bebek dengan dua keranjang bambu penuh durian."""

# ------------------------------------------------------------------ alat bantu
def mat_serat(nama, c1, c2, sk=(14, 14, 1.2), kasar=.6, bump=.25, kilap=.35, posisi=(.3, .7)):
    """kayu/bambu: noise yang ditarik memanjang mengikuti sumbu objek."""
    if nama in mn._m: return mn._m[nama]
    m = bpy.data.materials.new(nama); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = kasar; b.inputs["Specular IOR Level"].default_value = kilap
    c = t.nodes.new("ShaderNodeTexCoord"); mp = t.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = sk
    n = t.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1; n.inputs["Detail"].default_value = 5
    r = t.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = posisi
    r.color_ramp.elements[0].color = (*hexl(c1), 1); r.color_ramp.elements[1].color = (*hexl(c2), 1)
    bp = t.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .02
    t.links.new(c.outputs["Object"], mp.inputs["Vector"]); t.links.new(mp.outputs["Vector"], n.inputs["Vector"]); t.links.new(n.outputs["Fac"], r.inputs["Fac"])
    t.links.new(r.outputs["Color"], b.inputs["Base Color"]); t.links.new(n.outputs["Fac"], bp.inputs["Height"]); t.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    mn._m[nama] = m; return m
def mat_logam(nama, c, kasar=.25, logam=1.0):
    m = bahan(nama, hexl(c), kasar); m.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = logam; return m
def mat_cat(nama, c):          # cat bodi mengilap
    m = bahan(nama, hexl(c), .32, kilap=.5); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Coat Weight"].default_value = .6; b.inputs["Coat Roughness"].default_value = .12; return m

WARNA_BUAH = (("#77802a", "#aaa03e", "#b2b044", "#7b872c"), ("#8a8630", "#bda442", "#c9b84a", "#938f32"), ("#957f30", "#c49d40", "#d3b14a", "#a08c34"))
def buah(ragam=0, n=170, tinggi=1.45, tangkai=True):
    """durian kecil jadi satu mesh untuk disalin: duri lebih sedikit dan lebih panjang supaya terbaca kecil."""
    a, b, c, d = WARNA_BUAH[ragam % 3]
    mn._m.pop("kulit", None); mn._m.pop("duri", None)
    bahan("kulit", hexl(a), .6, hexl(b), 3.2, .25, 60, kilap=.35, acak_objek=.10); bahan("duri", hexl(c), .52, hexl(d), 3.0, .10, 80, kilap=.4, acak_objek=.10)
    bg = durian(n, bibit=ragam * 5 + 1, tangkai=tangkai); vs = bg[1].data.vertices
    for i in range(0, len(vs), 13):
        al = sum((vs[i + k].co for k in range(6)), Vector()) / 6; u = vs[i + 12].co - al
        for k in range(6, 13): vs[i + k].co += u * (tinggi - 1) * (1 if k == 12 else .5)
    o = gabung(bg, f"buah{ragam}"); o.hide_render = True; return o
def arahkan(d, putar=0):
    return (Vector(d).normalized().to_track_quat("Z", "Y") @ Matrix.Rotation(putar, 3, "Z").to_quaternion()).to_euler()

def lengkung(titik, n=8):       # catmull-rom
    p = [Vector(q) for q in titik]; p = [p[0] * 2 - p[1]] + p + [p[-1] * 2 - p[-2]]; out = []
    for i in range(1, len(p) - 2):
        for k in range(n):
            t = k / n; a, b, c, d = p[i - 1:i + 3]
            out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [p[-2]]
def pipa(titik, r, mat, sisi=12, n=8, halus=True):
    """tabung melengkung; r angka atau daftar (diinterpolasi)."""
    P = lengkung(titik, n) if halus else [Vector(q) for q in titik]; bm = bmesh.new(); cincin = []; N = len(P); u = None
    for i, p in enumerate(P):
        d = (P[min(i + 1, N - 1)] - P[max(i - 1, 0)]).normalized(); u = (u - d * u.dot(d)).normalized() if u else d.orthogonal().normalized(); w = d.cross(u)
        if isinstance(r, (int, float)): rr = r
        else: f = i / (N - 1) * (len(r) - 1); j = min(int(f), len(r) - 2); rr = r[j] + (r[j + 1] - r[j]) * (f - j)
        cincin.append([bm.verts.new(p + (u * math.cos(k * math.tau / sisi) + w * math.sin(k * math.tau / sisi)) * rr) for k in range(sisi)])
    for a, b in zip(cincin, cincin[1:]):
        for k in range(sisi): bm.faces.new((a[k], a[(k + 1) % sisi], b[(k + 1) % sisi], b[k]))
    bm.faces.new(cincin[0][::-1]); bm.faces.new(cincin[-1]); return dari_bm("pipa", bm, mat)
def loft(irisan, mat, sisi=20, sub=1):
    """irisan: (x, z, miring°, setengah_tinggi, setengah_lebar[, eksponen]) pada bidang xz -> badan membulat."""
    bm = bmesh.new(); C = []
    for s in irisan:
        x, z, a, h, w = s[:5]; e = 2 / (s[5] if len(s) > 5 else 2.6); a = math.radians(a); nx, nz = -math.sin(a), math.cos(a); c = []
        for k in range(sisi):
            t = k * math.tau / sisi; cs, sn = math.cos(t), math.sin(t); py = w * math.copysign(abs(cs) ** e, cs); ph = h * math.copysign(abs(sn) ** e, sn)
            c.append(bm.verts.new((x + nx * ph, py, z + nz * ph)))
        C.append(c)
    for a, b in zip(C, C[1:]):
        for k in range(sisi): bm.faces.new((a[k], a[(k + 1) % sisi], b[(k + 1) % sisi], b[k]))
    bm.faces.new(C[0][::-1]); bm.faces.new(C[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    o = dari_bm("loft", bm, mat); m = o.modifiers.new("s", "SUBSURF"); m.levels = m.render_levels = sub; return o
def lembar(baris, mat, tebal=.02, sub=1):
    """permukaan dari kisi titik, diberi tebal."""
    bm = bmesh.new(); V = [[bm.verts.new(p) for p in b] for b in baris]
    for a, b in zip(V, V[1:]):
        for k in range(len(a) - 1): bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
    o = dari_bm("lembar", bm, mat); m = o.modifiers.new("t", "SOLIDIFY"); m.thickness = tebal; m.offset = 0
    if sub: m = o.modifiers.new("s", "SUBSURF"); m.levels = m.render_levels = sub
    return o
def torus(R, r, mat, n=64, k=16, gepeng=1.0):
    bm = bmesh.new(); V = [[bm.verts.new(((R + r * math.cos(b * math.tau / k)) * math.cos(a * math.tau / n), r * gepeng * math.sin(b * math.tau / k), (R + r * math.cos(b * math.tau / k)) * math.sin(a * math.tau / n))) for b in range(k)] for a in range(n)]
    for a in range(n):
        for b in range(k): bm.faces.new((V[a][b], V[(a + 1) % n][b], V[(a + 1) % n][(b + 1) % k], V[a][(b + 1) % k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return dari_bm("torus", bm, mat)      # poros = sumbu y
def bola(p, s, mat, sub=3):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); s = (s,) * 3 if isinstance(s, (int, float)) else s
    for v in bm.verts: v.co = Vector((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2]))
    o = dari_bm("bola", bm, mat); o.location = p; return o

# ------------------------------------------------------------------ gunungan
def mat_janur(): return bahan("janur", hexl("#e6cf4e"), .5, hexl("#f2e288"), 3, .1, 40, sss=.15, kilap=.4)
def janur(p, az, panjang, e0, e1, lebar=.05, puntir=0.0, n=26, pangkat=1.35):
    """pita daun kelapa muda: mulai dari sudut elevasi e0, melengkung ke e1 (derajat), ujung runcing."""
    d = Vector((math.cos(az), math.sin(az), 0)); s0 = Vector((-math.sin(az), math.cos(az), 0)); q = Vector(p); bm = bmesh.new(); V = []
    for i in range(n + 1):
        t = i / n; e = math.radians(e0 + (e1 - e0) * t ** pangkat); arah_ = d * math.cos(e) + Vector((0, 0, math.sin(e))); nr = arah_.cross(s0)
        pt = puntir * t; s = s0 * math.cos(pt) + nr * math.sin(pt); nn = arah_.cross(s); w = lebar * min(1, .45 + 2.5 * t) * (1 - t ** 3) + .002
        V.append([bm.verts.new(q + s * w * .5 * k + nn * abs(k) * w * .16) for k in (-1, 0, 1)]); q = q + arah_ * panjang / n
    for a, b in zip(V, V[1:]):
        for k in range(2): bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
    o = dari_bm("janur", bm, mat_janur()); m = o.modifiers.new("t", "SOLIDIFY"); m.thickness = .006; return o
def marigold():
    """bunga kenikir: gumpalan kelopak jingga."""
    bm = bmesh.new(); rnd = random.Random(4)
    for p in titik_bola(70):
        n = p; t1 = n.orthogonal().normalized(); t2 = n.cross(t1); a = rnd.uniform(0, 6.28); u = t1 * math.cos(a) + t2 * math.sin(a); w = n.cross(u); c = n * .72
        q = [bm.verts.new(c - u * .22), bm.verts.new(c + w * .24 + n * .16), bm.verts.new(c + u * .24 + n * .34), bm.verts.new(c - w * .24 + n * .16)]; bm.faces.new(q)
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=.78)
    o = dari_bm("kenikir", bm, bahan("kenikir", hexl("#ee8a12"), .7, hexl("#f9b32c"), 2.5, acak_objek=.08), halus=False); o.hide_render = True; return o

@benda("gunungan", arah=28, miring=68)
def b_gunungan():
    rnd = random.Random(11); kayu = mat_serat("kayu", "#7a4a26", "#b27a45", (3, 16, 16)); kayu_t = mat_serat("kayu_t", "#7a4a26", "#a87040", (16, 16, 2)); bambu = mat_serat("bambu", "#c79a4c", "#e6c47c", (18, 18, 1.5), .42, .1)
    zt = .46; px, py = .90, .78                                # tinggi alas, setengah ukuran jodang
    kotak(0, 0, zt - .03, 2 * px, 2 * py, .06, kayu, bevel=.015)
    for s in (-1, 1):
        kotak(0, s * (py - .03), zt - .12, 2 * px - .04, .06, .14, kayu); kotak(s * (px - .03), 0, zt - .12, .06, 2 * py - .04, .14, kayu)
        for u in (-1, 1): batang((s * (px - .08), u * (py - .08), 0), (s * (px - .08), u * (py - .08), zt - .05), .045, .06, kayu_t)
        batang((-1.38, s * (py + .07), zt - .20), (1.38, s * (py + .07), zt - .20), .055, .055, bambu, 20)
        for x in (-1.26, -1.02, 1.04, 1.28): batang((x - .012, s * (py + .07), zt - .20), (x + .012, s * (py + .07), zt - .20), .062, .062, bambu, 20)
    # rumbai janur menggantung di tepi jodang
    for ax, L, q in (("x", px, -py), ("x", px, py), ("y", py, -px), ("y", py, px)):
        n = int(2 * L / .085)
        for i in range(n + 1):
            t = -L + 2 * L * i / n; luar = 1 if q > 0 else -1; p = (t, q + luar * .012, zt + .0) if ax == "x" else (q + luar * .012, t, zt + .0)
            az = (math.pi / 2 if luar > 0 else -math.pi / 2) if ax == "x" else (0 if luar > 0 else math.pi)
            janur(p, az, .25 + .05 * (i % 2) + rnd.uniform(-.015, .015), -52, -96, .085, n=8)
    # inti gelap di dalam tumpukan supaya sela tidak bolong
    H = 1.80; R0 = .79
    batang((0, 0, zt), (0, 0, zt + H - .05), R0 - .10, .03, bahan("inti", hexl("#66622a"), .9), 40)
    B = [buah(i) for i in range(3)]; jml = 0; k = 0; z = zt + .13
    while z < zt + H - .12:
        f = (z - zt) / H; R = R0 * (1 - f) ** .93 + .02; sk = .194 - .026 * f; n = max(3, round(math.tau * R / (sk * 1.60)))
        for i in range(n):
            a = math.tau * (i + .5 * (k % 2)) / n + .13 * k + rnd.uniform(-.09, .09); o = Vector((math.cos(a), math.sin(a), 0)); tg = Vector((-o.y, o.x, 0))
            d = o * rnd.uniform(.35, .9) + Vector((0, 0, rnd.uniform(.3, 1))) + tg * rnd.uniform(-.9, .9)
            salin(B[rnd.choice((0, 1, 1, 1, 2, 1))], o * (R + rnd.uniform(-.02, .03)) + Vector((0, 0, z + rnd.uniform(-.03, .03))), arahkan(d, rnd.uniform(0, 6.28)), sk * rnd.uniform(.95, 1.07)); jml += 1
        z += sk * 1.33; k += 1
    zp = zt + H; salin(B[1], (0, 0, zp + .04), (.05, .08, 1.0), .25); jml += 1; print("durian:", jml)
    # janur memancar di puncak dan keempat sudut
    for i in range(18):
        a = math.radians(-52 + 20 * i) + rnd.uniform(-.05, .05); e = (i + 2) % 3      # sisi depan hanya pita rendah: durian puncak terlihat
        L, e0, e1, w = ((1.16, 72, -165, .15), (.66, 8, -115, .13), (.98, 42, -150, .14))[e]
        janur((.12 * math.cos(a), .12 * math.sin(a), zp - .12), a, L * rnd.uniform(.94, 1.06), e0, e1, w, rnd.uniform(-.3, .3), 40, 1.9)
    for sx in (-1, 1):
        for sy in (-1, 1):
            a0 = math.atan2(sy * py, sx * px)
            for j in range(3): janur((sx * (px - .06), sy * (py - .06), zt), a0 + (j - 1) * .62, .80 - .10 * abs(j - 1), 70 - 14 * abs(j - 1), -290, .115, (j - 1) * .2, 36, 1.8)
    m = marigold()
    for i in range(34):        # untaian kenikir di kaki tumpukan
        a = math.tau * i / 34; c, s = math.cos(a), math.sin(a); e = .5
        salin(m, ((px - .07) * math.copysign(abs(c) ** e, c), (py - .06) * math.copysign(abs(s) ** e, s), zt + .06), (rnd.uniform(0, 6), rnd.uniform(0, 6), 0), .072)
    for i in range(11):        # kalung kenikir di bawah durian puncak
        a = math.tau * i / 11; salin(m, (.20 * math.cos(a), .20 * math.sin(a), zp - .13), (rnd.uniform(0, 6), rnd.uniform(0, 6), 0), .066)

# ------------------------------------------------------------------ keranjang bambu
def keranjang(rx=.45, ry=.33, t=.55, sempit=.74, tiang=26, baris=8):
    """keranjang lonjong anyaman sungguhan: bilah mendatar lewat depan-belakang tiang. Alas di z=0; hasil daftar objek."""
    A = mat_serat("anyam_a", "#c08c42", "#dfb465", (9, 9, 30), .55, .2); B = mat_serat("anyam_b", "#a97534", "#cf9f52", (9, 9, 30), .55, .2); T = mat_serat("tiang_b", "#a87436", "#cc9b50", (24, 24, 3), .55, .2); out = []
    def titik(a, f, tambah=0):       # f 0..1 tinggi -> bibir melebar
        g = sempit + (1 - sempit) * f ** .8; c, s = math.cos(a), math.sin(a); e = 2 / 2.7
        return Vector(((rx * g + tambah) * math.copysign(abs(c) ** e, c), (ry * g + tambah) * math.copysign(abs(s) ** e, s), t * f))
    def pita(f0, f1, ofs, tebal, mat, n):
        bm = bmesh.new(); V = []
        for i in range(n):
            a = math.tau * i / n; o = ofs(a); V.append([bm.verts.new(titik(a, f, o + d)) for f, d in ((f0, 0), (f0, tebal), ((f0 + f1) / 2, tebal * 1.35), (f1, tebal), (f1, 0))])
        for i in range(n):
            p, q = V[i], V[(i + 1) % n]
            for k in range(5): bm.faces.new((p[k], q[k], q[(k + 1) % 5], p[(k + 1) % 5]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return dari_bm("pita", bm, mat)
    for r in range(baris):
        out.append(pita((r + .05) / baris, (r + .95) / baris, lambda a, r=r: .016 * math.sin(tiang * a / 2 + (r % 2) * math.pi), .012, A if r % 2 else B, tiang * 6))
    for i in range(tiang):
        a = math.tau * (i + .5) / tiang
        out.append(pipa([titik(a, f, .006) for f in (0, .25, .5, .75, 1)], .015, T, 6, 2))
    for f, r in ((1.0, .030), (.0, .024)): out.append(pipa([titik(math.tau * i / 40, f, .008) for i in range(41)], r, A, 10, 2))
    for i in range(30):              # lilitan rotan di bibir
        a = math.tau * i / 30; p = titik(a, 1.0, .008); q = titik(a + .02, 1.0, .008); out.append(batang(p, p + (q - p).normalized() * .028, .036, .036, B, 10))
    bm = bmesh.new(); C = [[bm.verts.new(titik(math.tau * i / 48, f, -.03)) for i in range(48)] for f in (.02, .84)]      # dinding dalam gelap
    for i in range(48): bm.faces.new((C[0][i], C[0][(i + 1) % 48], C[1][(i + 1) % 48], C[1][i]))
    bm.faces.new(C[0]); bm.faces.new(C[1]); out.append(dari_bm("dalam", bm, bahan("dalam", hexl("#4a3a1c"), .9), halus=False)); return out

# ------------------------------------------------------------------ motor
def roda(x, R=.42):
    ban = bahan("ban", hexl("#3b3733"), .75, hexl("#4d4842"), 8, .3, 60); velg = mat_logam("velg", "#d9d6cf", .25); L = []
    o = torus(R - .062, .062, ban, 72, 16, 1.0); L.append(o)
    for s in (-1, 1): L.append(torus(R - .118, .017, velg, 64, 10)); L[-1].location.y = s * .028
    v = torus(R - .125, .012, velg, 64, 10, 2.6); L.append(v)
    L.append(batang((0, -.085, 0), (0, .085, 0), .075, .075, mat_logam("aluminium", "#b9b6ae", .38), 28))
    for s in (-1, 1): L.append(batang((0, s * .085, 0), (0, s * .125, 0), .03, .025, velg, 14))
    for i in range(20):
        a = math.tau * i / 20; s = 1 if i % 2 else -1; b = a + .28 * (1 if i % 4 < 2 else -1)
        L.append(batang((.07 * math.cos(b), s * .06, .07 * math.sin(b)), ((R - .12) * math.cos(a), s * .01, (R - .12) * math.sin(a)), .0075, .0075, velg, 6))
    for o in L: o.location.x += x; o.location.z += R
    return L
def spatbor(x, z, R, a0, a1, lebar, mat, n=22):
    B = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n); w = lebar * (1 if .06 < i / n < .94 else .8)
        B.append([(x + (R - .055 * abs(k) ** 2.2) * math.cos(a), w * k, z + (R - .055 * abs(k) ** 2.2) * math.sin(a)) for k in (-1, -.8, -.4, 0, .4, .8, 1)])
    return lembar(B, mat, .016)

@benda("motor_keranjang", arah=55, miring=68)
def b_motor():
    merah = mat_cat("merah", "#c93a1c"); krem = mat_cat("krem", "#ecdcb6"); hitam = bahan("jok", hexl("#2f2826"), .5, bump=.15, bump_skala=120); krom = mat_logam("krom", "#dedbd4", .18); alu = mat_logam("alu", "#a9a69e", .42); gelap = bahan("gelap", hexl("#35312e"), .6)
    F, Bk, R = .90, -.98, .42; roda(F, R); roda(Bk, R)
    spatbor(F, R, R + .055, 18, 168, .095, merah); spatbor(Bk, R, R + .06, 40, 178, .10, merah)
    # garpu depan dan sayap (legshield)
    for s in (-1, 1):
        batang((F, s * .105, R), (.62, s * .105, .92), .026, .03, krom, 14); batang((.70, s * .105, .76), (.50, s * .09, 1.16), .045, .05, merah, 16)
        batang((Bk, s * .115, R), (-.10, s * .10, .46), .03, .035, alu, 12); batang((Bk + .02, s * .15, R + .02), (-.70, s * .14, .84), .032, .032, krom, 14)
    B = []
    for z, x, w in ((1.17, .47, .10), (1.08, .455, .17), (.95, .43, .245), (.78, .39, .275), (.60, .34, .27), (.45, .27, .25), (.36, .17, .23)):
        B.append([(x - .13 * abs(k) ** 1.8, w * k, z) for k in (-1, -.75, -.45, 0, .45, .75, 1)])
    lembar(B, krem, .022)
    # rangka tengah, bodi belakang, jok
    loft([(.44, 1.10, -60, .06, .07), (.34, .92, -58, .075, .08), (.18, .74, -35, .085, .09), (-.02, .70, 0, .10, .105), (-.20, .74, 10, .12, .13)], merah)
    loft([(.02, .72, 8, .05, .08), (-.06, .76, 8, .13, .135), (-.35, .82, 8, .135, .15), (-.75, .88, 10, .10, .13), (-1.05, .94, 14, .065, .09), (-1.17, .97, 14, .035, .06)], merah)
    bola((-1.17, 0, .965), (.05, .07, .045), mat_cat("lampu_b", "#e5481a"))
    loft([(.03, .90, 20, .02, .06), (-.02, .925, 12, .05, .13), (-.25, .95, 2, .055, .155), (-.55, .985, 6, .06, .155), (-.90, 1.03, 5, .055, .14), (-1.02, 1.04, 5, .02, .08)], hitam)
    # mesin
    kotak(-.02, 0, .46, .40, .24, .22, alu, bevel=.06); batang((-.06, -.17, .46), (-.06, .17, .46), .115, .115, alu, 32); batang((-.06, -.185, .46), (-.06, -.17, .46), .07, .085, krom, 28)
    for i in range(6): batang((.17 + i * .03, 0, .48), (.185 + i * .03, 0, .48), .105, .105, alu, 24)
    batang((.12, 0, .48), (.335, 0, .48), .08, .07, alu, 20)
    batang((.10, -.30, .345), (.10, .30, .345), .02, .02, krom, 10)
    for s in (-1, 1): batang((.10, s * .20, .345), (.10, s * .33, .345), .032, .032, gelap, 14)
    for s in (-1, 1): batang((-.20, s * .09, .36), (-.34, s * .19, .02), .022, .022, gelap, 10); batang((-.31, s * .19, .02), (-.41, s * .19, .02), .024, .024, gelap, 10)     # standar tengah
    batang((-.29, -.15, .13), (-.29, .15, .13), .016, .016, gelap, 8)
    # knalpot sisi kanan
    pipa([(.30, -.06, .42), (.30, -.13, .32), (.18, -.19, .26), (-.10, -.20, .26), (-.42, -.21, .28)], .027, krom, 14)
    pipa([(-.36, -.21, .275), (-.46, -.215, .28), (-.80, -.23, .305), (-1.22, -.24, .335), (-1.30, -.24, .34)], [.03, .062, .066, .062, .04], krom, 20)
    batang((-1.29, -.24, .34), (-1.33, -.24, .343), .028, .028, gelap, 14)
    # setang, lampu, spion
    loft([(.36, 1.24, 5, .04, .07), (.42, 1.26, 5, .085, .12), (.54, 1.27, 2, .095, .125), (.63, 1.265, 0, .085, .105)], merah)
    batang((.62, 0, 1.265), (.665, 0, 1.262), .098, .092, krom, 32); bola((.665, 0, 1.262), (.03, .082, .082), bahan("kaca", hexl("#fff2c4"), .12, kilap=.8))
    for s in (-1, 1):
        pipa([(.46, s * .08, 1.29), (.42, s * .22, 1.35), (.36, s * .32, 1.36), (.30, s * .45, 1.35)], .02, krom, 12); batang((.345, s * .345, 1.36), (.285, s * .485, 1.35), .032, .032, gelap, 14)
        bola((.62, s * .17, 1.12), (.045, .035, .035), bahan("sein", hexl("#f08a1a"), .25))
        pipa([(.40, s * .24, 1.35), (.40, s * .28, 1.46), (.37, s * .34, 1.55)], .011, krom, 8)
        c = bola((.365, s * .37, 1.585), (.022, .085, .06), krom); k = bola((.35, s * .37, 1.585), (.014, .073, .05), gelap)
    # dua keranjang + durian
    X, Y, Z = -.42, .52, .66; bh = [buah(i) for i in range(3)]; rnd = random.Random(5)
    for s in (-1, 1):
        for o in keranjang(): o.location += Vector((X, s * Y, Z))
        for lap, (zz, titik) in enumerate((( .53, [(-.29, -.13), (-.29, .13), (0, -.17), (0, .15), (.26, -.10), (.26, .12)]), (.73, [(-.17, -.06), (.02, .08), (.15, -.03)]))):
            for (x, y) in titik:
                d = Vector((rnd.uniform(-.9, .9), rnd.uniform(-.9, .9), rnd.uniform(.25, 1)))
                salin(bh[rnd.choice((0, 1, 1, 2))], (X + x, s * Y + y, Z + zz + rnd.uniform(-.02, .03)), arahkan(d, rnd.uniform(0, 6)), .205 * rnd.uniform(.95, 1.08))
    for x in (X - .24, X + .24):     # palang kayu penyangga antarkeranjang
        kotak(x, 0, Z + .50, .07, 2 * (Y - .20), .035, mat_serat("kayu", "#7a4a26", "#b27a45", (16, 3, 16)))
    # arah maju +x; putar 31° supaya kamera arah=55 melihat 3/4 depan sisi kanan
    e = bpy.data.objects.new("e", None); bpy.context.collection.objects.link(e)
    for o in list(bpy.context.scene.objects):
        if o is not e and o.parent is None: o.parent = e
    e.rotation_euler.z = math.radians(31)

if __name__ == "__main__": jalankan(sys.argv[1:])
