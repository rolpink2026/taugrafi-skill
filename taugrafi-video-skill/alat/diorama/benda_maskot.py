from miniatur import *
import miniatur as mn
from mathutils import geometry
from mathutils.bvhtree import BVHTree
from benda_festival import pipa, lengkung, lembar
from benda_durian import pagar, emas_logam
"""Benda G: maskot durian yang bisa bicara. Empat pose, masing-masing dua gambar: _a = mulut tertutup, _b = mulut terbuka.
Badan, tangan, kaki, dan kamera sepasang gambar dibangun dari kode yang sama; hanya `mulut` yang berbeda, dan selalu di dalam siluet badan,
jadi ukuran PNG sepasang selalu sama dan bisa ditukar-tukar mengikuti suara.
Koordinat muka: (x, z) dilihat dari depan (-y), pusat badan (0, 0, 0), x+ = kanan layar."""

# ------------------------------------------------------------------ bahan
def b_muka():
    """kulit badan: warna per titik dari atribut "col" (hijau zaitun -> kuning muka -> pipi merona)."""
    if "kulit_maskot" in mn._m: return mn._m["kulit_maskot"]
    m = bpy.data.materials.new("kulit_maskot"); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = .6; b.inputs["Specular IOR Level"].default_value = .12; b.inputs["Subsurface Weight"].default_value = .12; b.inputs["Subsurface Radius"].default_value = (.12, .06, .02); b.inputs["Subsurface Scale"].default_value = .2
    a = t.nodes.new("ShaderNodeAttribute"); a.attribute_name = "col"; t.links.new(a.outputs["Color"], b.inputs["Base Color"]); mn._m["kulit_maskot"] = m; return m
def b_duri(): return bahan("duri_m", hexl("#98992f"), .5, hexl("#74802a"), 3.0, .08, 60, kilap=0)
def b_pucuk(): return bahan("pucuk_m", hexl("#d0c24a"), .45, hexl("#b4b23c"), 3, .05, 60, kilap=0)
def b_lid(): return bahan("lid", hexl("#b3ab35"), .5, kilap=.4)
def b_bibir(): return bahan("bibir", hexl("#cf9f30"), .45, kilap=.45)
def b_gelap(): return bahan("gelap", hexl("#3a2013"), .7, kilap=.15)
def b_rongga(): return bahan("rongga_m", hexl("#5e1216"), .6, kilap=.2)
def b_lidah(): return bahan("lidah", hexl("#ef5f5c"), .38, kilap=.5, sss=.2)
def b_gigi(): return bahan("gigi", hexl("#fffaf0"), .3, kilap=.5)
def b_putih(): return bahan("bola_mata", hexl("#ffffff"), .22, kilap=.5)
def b_pupil(): return bahan("pupil", hexl("#0b0807"), .12, kilap=.3)
def b_sarung(): return bahan("sarung", hexl("#f8f5ee"), .6, kilap=.3)
def b_ranting(): return bahan("ranting", hexl("#9a6a38"), .65, hexl("#b98347"), 7, .15, 40, kilap=.3)
def b_merah(): return bahan("kets", hexl("#e02a1e"), .4, kilap=.5)
def b_sol(): return bahan("sol", hexl("#fbf7ee"), .55, kilap=.35)
def cahaya(nama, warna, kuat):
    m = bahan(nama, hexl(warna), .3); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (*hexl(warna), 1); b.inputs["Emission Strength"].default_value = kuat; return m
def b_kilat(): return cahaya("kilat", "#ffffff", .9)

# ------------------------------------------------------------------ bentuk kecil
def elip(c, r, mat, rot=(0, 0, 0), sub=4):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); r = (r,) * 3 if isinstance(r, (int, float)) else r
    for v in bm.verts: v.co = Vector((v.co.x * r[0], v.co.y * r[1], v.co.z * r[2]))
    o = dari_bm("elip", bm, mat); o.location = c; o.rotation_euler = rot; return o
def sosis(titik, r, mat, n=10, sisi=20):
    """tabung melengkung berujung bulat, satu mesh tanpa sambungan; r angka atau daftar (diinterpolasi)."""
    P = lengkung(titik, n); rr = list(r) if isinstance(r, (list, tuple)) else [r, r]; N = len(P); bm = bmesh.new(); C = []; u = None; K = []
    for i, p in enumerate(P): f = i / (N - 1) * (len(rr) - 1); j = min(int(f), len(rr) - 2); K.append((p, rr[j] + (rr[j + 1] - rr[j]) * (f - j), (P[min(i + 1, N - 1)] - P[max(i - 1, 0)]).normalized()))
    a, b = K[0], K[-1]; sd = [math.pi / 2 * k / 6 for k in range(1, 6)]
    K = [(a[0] - a[2] * a[1] * math.sin(q), a[1] * math.cos(q), a[2]) for q in sd[::-1]] + K + [(b[0] + b[2] * b[1] * math.sin(q), b[1] * math.cos(q), b[2]) for q in sd]
    for p, q, d in K: u = (u - d * u.dot(d)).normalized() if u else d.orthogonal().normalized(); w = d.cross(u); C.append([bm.verts.new(p + (u * math.cos(k * math.tau / sisi) + w * math.sin(k * math.tau / sisi)) * q) for k in range(sisi)])
    for x, y in zip(C, C[1:]):
        for k in range(sisi): bm.faces.new((x[k], x[(k + 1) % sisi], y[(k + 1) % sisi], y[k]))
    t = [bm.verts.new(a[0] - a[2] * a[1]), bm.verts.new(b[0] + b[2] * b[1])]
    for k in range(sisi): bm.faces.new((C[0][(k + 1) % sisi], C[0][k], t[0])); bm.faces.new((C[-1][k], C[-1][(k + 1) % sisi], t[1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return [dari_bm("sosis", bm, mat)]
class Lunak:
    """kumpulan gumpalan yang dilebur jadi satu bentuk empuk (sarung tangan, sepatu)."""
    def __init__(s): s.bm = bmesh.new()
    def bola(s, c, r, rot=None):
        r = (r,) * 3 if isinstance(r, (int, float)) else r; M = Matrix.Translation(Vector(c)) @ (rot.to_4x4() if rot else Matrix()) @ Matrix.Diagonal((*r, 1)); bmesh.ops.create_icosphere(s.bm, subdivisions=3, radius=1, matrix=M); return s
    def jari(s, titik, r, n=5):
        P = lengkung(titik, n) if len(titik) > 2 else [Vector(titik[0]).lerp(Vector(titik[1]), i / 6) for i in range(7)]; rr = r if isinstance(r, (list, tuple)) else (r, r)
        for i, p in enumerate(P): f = i / (len(P) - 1) * (len(rr) - 1); j = min(int(f), len(rr) - 2); s.bola(p, rr[j] + (rr[j + 1] - rr[j]) * (f - j))
        return s
    def jadi(s, mat, voksel=.014, halus=5):
        o = dari_bm("lunak", s.bm, mat); m = o.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = voksel; m.use_smooth_shade = True
        m = o.modifiers.new("h", "SMOOTH"); m.factor = .5; m.iterations = halus; return o

# ------------------------------------------------------------------ badan
MX, MZ, MC = .68, .78, .04          # setengah lebar, setengah tinggi, pusat z bidang muka yang halus
def rupa(v):
    """bola satuan -> badan gemuk, sedikit berjuring, perut lebih lebar."""
    a = math.atan2(v.y, v.x); dp = max(0, -v.y) ** 2; r = 1 + .030 * math.cos(5 * a - math.pi / 2) * (1 - v.z * v.z) * (1 - dp); g = 1 - .07 * v.z
    return Vector((v.x * .93 * r * g, v.y * .84 * r * g, v.z * .98))
def jauh_muka(c): return math.hypot(c.x / MX, (c.z - MC) / MZ) if c.y < .1 else 9
def halus_(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
class Badan:
    def __init__(s, tegang=1.0, lubang=None, lowong=(), pendek=()):
        """tegang = panjang duri; lubang = garis tepi mulut [(x, z)] yang dibuang dari kulit;
        lowong = [(x, z, lebar)] tempat alis, durinya sangat pendek; pendek = [(x, z)] jalur pita, durinya dipendekkan."""
        s.bag = []; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=6, radius=1)
        for v in bm.verts: v.co = rupa(v.co.normalized())
        bm.normal_update(); s.bvh = BVHTree.FromBMesh(bm); lay = bm.verts.layers.float_color.new("col"); z, k, p = map(hexl, ("#6a7324", "#ead65c", "#f0874e"))
        for v in bm.verts:
            t = halus_(1.18, .80, jauh_muka(v.co)); w = [a + (b - a) * t for a, b in zip(z, k)]
            if v.co.y < 0: q = .62 * sum(math.exp(-(((v.co.x - i * .50) / .13) ** 2 + ((v.co.z + .10) / .10) ** 2)) for i in (-1, 1)); w = [a + (b - a) * q for a, b in zip(w, p)]
            v[lay] = (*w, 1)
        if lubang:      # sisakan pinggiran tipis di dalam tepi: tertutup bibir, tidak ada celah
            tepi = lambda x, z: min((Vector((x, z)) - geometry.intersect_point_line(Vector((x, z)), Vector(a), Vector(b))[0]).length if 0 <= geometry.intersect_point_line(Vector((x, z)), Vector(a), Vector(b))[1] <= 1 else math.dist((x, z), a) for a, b in zip(lubang, lubang[1:] + lubang[:1]))
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < 0 and di_dalam(v.co.x, v.co.z, lubang) and tepi(v.co.x, v.co.z) > .013], context="VERTS")
        s.bag.append(dari_bm("kulit", bm, b_muka()))
        bm = bmesh.new(); rnd = random.Random(5); N = 400
        for q in titik_bola(N):
            c = rupa(q); e = jauh_muka(c)
            if e < .99: continue
            uk = .50 + .50 * halus_(.99, 1.35, e); rapat = min([math.hypot((c.x - a) / (w + .12), (c.z - b - .03) / .17) for a, b, w in lowong] + [9]) if c.y < 0 else 9
            if rapat < 1: uk *= .13
            if c.y < 0 and any(math.hypot(c.x - a, c.z - b) < .13 for a, b in pendek): uk *= .42
            nr = Vector((q.x / .93, q.y / .84, q.z)).normalized(); t1 = nr.orthogonal().normalized(); t2 = nr.cross(t1)
            jr = 2.08 / math.sqrt(N) * rnd.uniform(.94, 1.06) * (.72 + .28 * uk); h = .215 * rnd.uniform(.86, 1.12) * uk * tegang; a0 = rnd.uniform(0, 6.28); c = c - nr * .015
            R_ = lambda k, r: (t1 * math.cos(a0 + k * math.tau / 6) + t2 * math.sin(a0 + k * math.tau / 6)) * r
            al = [bm.verts.new(c + R_(k, jr)) for k in range(6)]; tg = [bm.verts.new(c + nr * h * .55 + R_(k, jr * .43)) for k in range(6)]; u = bm.verts.new(c + nr * h * 1.05 + R_(1, .012))
            for k in range(6): bm.faces.new((al[k], al[(k + 1) % 6], tg[(k + 1) % 6], tg[k])); bm.faces.new((tg[k], tg[(k + 1) % 6], u)).material_index = 1
        o = dari_bm("duri", bm, b_duri(), halus=False); o.data.materials.append(b_pucuk()); s.bag.append(o)
        t = mat_tangkai(); s.bag += [pipa([(0, 0, .88), (.0, 0, 1.08), (.05, 0, 1.22), (.16, 0, 1.36)], [.12, .085, .078, .09], t, 16), pipa([(.152, 0, 1.35), (.19, 0, 1.385)], [.108, .102], t, 16, 3)]
    def y(s, x, z):
        """kedalaman permukaan muka di (x, z)."""
        h = s.bvh.ray_cast(Vector((x, -5, z)), Vector((0, 1, 0)))[0]; return h.y if h else 0
    def p(s, x, z, maju=0.0): return Vector((x, s.y(x, z) - maju, z))
    def tambah(s, *o):
        for i in o: s.bag += i if isinstance(i, list) else [i]
    def ikat(s, loc, rot):
        e = bpy.data.objects.new("badan", None); bpy.context.collection.objects.link(e); e.location = loc; e.rotation_euler = rot
        for o in s.bag: o.parent = e
        bpy.context.view_layer.update(); return e
def di_dalam(x, z, P):
    d = False; n = len(P); j = n - 1
    for i in range(n):
        if (P[i][1] > z) != (P[j][1] > z) and x < (P[j][0] - P[i][0]) * (z - P[i][1]) / (P[j][1] - P[i][1]) + P[i][0]: d = not d
        j = i
    return d

# ------------------------------------------------------------------ mata, alis
def mata(B, x, z, r, lirik=(0, 0), pupil=.50, lid=None, lid_miring=0.0, gepeng=.62):
    """satu bola mata; lirik = arah pupil (-1..1); lid = 0 (terbuka penuh) .. 1 (terpejam)."""
    c = B.p(x, z, .02); c.y += r * .12; B.tambah(elip(c, (r, r * gepeng, r * 1.06), b_putih(), sub=5)); rp = r * pupil
    d = Vector((lirik[0] * .42, -1, lirik[1] * .42)).normalized(); q = Vector((d.x * r, d.y * r * gepeng, d.z * r * 1.06)); n = Vector((d.x / r, d.y / (r * gepeng), d.z / (r * 1.06))).normalized()
    R_ = n.to_track_quat("Z", "Y").to_matrix(); o = elip((0, 0, 0), (rp, rp, rp * .30), b_pupil(), sub=4); o.matrix_world = Matrix.Translation(c + q * .955) @ R_.to_4x4(); B.tambah(o)
    for dx, dz, rr in ((-.34, .36, .30), (.30, -.34, .14)): B.tambah(elip(c + q * .955 + Vector((dx * rp, 0, dz * rp)) + n * rp * .27, (rp * rr, rp * .10, rp * rr), b_kilat(), sub=3))
    if lid is not None:
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1.0); a = lid_miring; zz = 1 - 2 * lid
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, zz), plane_no=Vector((math.sin(a), -.25, -math.cos(a))).normalized(), clear_outer=True)
        for v in bm.verts: v.co = Vector((v.co.x * r * 1.05, v.co.y * r * gepeng * 1.10, v.co.z * r * 1.11))
        o = dari_bm("lid", bm, b_lid()); m = o.modifiers.new("t", "SOLIDIFY"); m.thickness = r * .10; m.offset = 0; o.location = c; B.tambah(o)
def alis(B, x, z, lebar, naik=.06, miring=0.0, tebal=.062, maju=.09):
    """alis tebal; miring > 0 = ujung kanan layar lebih tinggi."""
    P = [B.p(x + t * lebar, z + naik * (1 - t * t) + miring * t, maju) for t in (-1, -.5, 0, .5, 1)]; B.tambah(sosis(P, [tebal * .72, tebal, tebal * 1.08, tebal, tebal * .72], b_gelap()))
def mata_tawa(B, x, z, w, h, r=.046):
    """mata terpejam melengkung ke atas."""
    P = [B.p(x + t * w, z + h * (1 - abs(t) ** 2.2), .03) for t in (-1, -.72, -.36, 0, .36, .72, 1)]; B.tambah(sosis(P, [r * .8, r, r * 1.15, r, r * .8], b_gelap()))
def hidung(B, x=0, z=-.02, r=.075):
    B.tambah(elip(B.p(x, z, .015), (r * 1.15, r, r), b_bibir(), sub=4))

# ------------------------------------------------------------------ mulut
def tepi_d(w, h, zt, angkat, x0=0.0, putar=0.0, n=40, pangkat=.62):
    """tepi mulut tertawa: sisi atas melengkung (sudut terangkat), sisi bawah dalam. -> (tepi, fungsi sisi atas)"""
    atas = lambda x: zt + angkat * (x / w) ** 2
    P = [(w * math.cos(math.pi * i / n), 0) for i in range(n + 1)]; P = [(x, atas(x)) for x, _ in P] + [(x, atas(x) - h * max(0, 1 - (x / w) ** 2) ** pangkat) for x, _ in P[::-1][1:-1]]
    c, s = math.cos(putar), math.sin(putar); R_ = lambda x, z: (x0 + x * c - (z - zt) * s, zt + x * s + (z - zt) * c); return [R_(*q) for q in P], lambda x: R_(x, atas(x)), R_
def tepi_o(rx, rz, z0, x0=0.0, n=64): return [(x0 + rx * math.cos(i * math.tau / n), z0 + rz * math.sin(i * math.tau / n)) for i in range(n)]
def gelang(P, r, mat, sisi=14):
    """tabung tertutup tanpa sambungan mengikuti titik-titik P."""
    n = len(P); bm = bmesh.new(); C = []; cc = sum(P, Vector()) / n
    for i, p in enumerate(P):
        d = (P[(i + 1) % n] - P[i - 1]).normalized(); w = Vector((0, -1, 0)); w = (w - d * w.dot(d)).normalized(); u = d.cross(w); C.append([bm.verts.new(p + (u * math.cos(k * math.tau / sisi) + w * math.sin(k * math.tau / sisi)) * r) for k in range(sisi)])
    for a, b in zip(C, C[1:] + C[:1]):
        for k in range(sisi): bm.faces.new((a[k], a[(k + 1) % sisi], b[(k + 1) % sisi], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return dari_bm("gelang", bm, mat)
def rongga(B, P, dalam=.34, bibir=.030):
    """bibir + rongga gelap di belakang tepi mulut P."""
    cx = sum(p[0] for p in P) / len(P); cz = sum(p[1] for p in P) / len(P); bm = bmesh.new(); C = []; yc = B.y(cx, cz)
    for sk, d in ((1, 0), (.97, .10), (.88, .24), (.70, dalam)): C.append([bm.verts.new((cx + (x - cx) * sk, (B.y(x, z) if d < .2 else yc) + d, cz + (z - cz) * sk)) for x, z in P])
    n = len(P)
    for a, b in zip(C, C[1:]):
        for k in range(n): bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    bm.faces.new(C[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); B.tambah(dari_bm("rongga", bm, b_rongga()))
    B.tambah(gelang([B.p(x, z, .006) for x, z in P], bibir, b_bibir()))
def deret_gigi(B, f, w, t, masuk=.045, tebal=.07, u=.86, balik=1):
    """satu lempeng gigi menempel di sisi atas mulut; f(x) -> (x, z) tepi atas."""
    bm = bmesh.new(); C = []; N = 28
    for i in range(N + 1):
        s = -1 + 2 * i / N; x, z = f(s * w * u); tt = t * max(.05, 1 - abs(s) ** 5); y = B.y(x, z) + masuk; c = []
        for a, b in ((0, .03), (0, -.45), (.10, -.80), (.40, -1), (.80, -.95), (1, -.7), (1, .03)): c.append(bm.verts.new((x, y + a * tebal, z + b * tt * balik)))
        C.append(c)
    for a, b in zip(C, C[1:]):
        for k in range(6): bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = dari_bm("gigi", bm, b_gigi()); B.tambah(o); return o
def lidah(B, x, z, rx, rz, masuk=.07):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1)
    for v in bm.verts: n = v.co; r = 1 - .16 * math.exp(-(n.x / .16) ** 2) * max(0, n.z + .3); v.co = Vector((n.x * rx, n.y * .16, n.z * rz * r))
    o = dari_bm("lidah", bm, b_lidah()); o.location = (x, B.y(x, z) + masuk + .16, z); o.rotation_euler.x = .30; B.tambah(o)
def garis_mulut(B, P, r=.040, lesung=((0, 1), (1, 1)), maju=.012):
    """mulut tertutup: satu garis tebal, dengan lesung kecil di ujung."""
    Q = [B.p(x, z, maju) for x, z in P]; B.tambah(sosis(Q, [r * .85, r, r * 1.1, r, r * .85], b_gelap()))
    for i, sk in lesung:
        a, b = (P[0], P[1]) if i == 0 else (P[-1], P[-2]); d = Vector((a[0] - b[0], a[1] - b[1])).normalized(); n = Vector((-d.y, d.x)); c = Vector(a)
        B.tambah(sosis([B.p(*(c + n * k * .075 * sk + d * (.02 - .03 * abs(k))), maju) for k in (-1, 0, 1)], [r * .55, r * .8, r * .55], b_gelap()))
def gigi_rapat(B, P, f, w, h, kolom=7):
    """mulut nyengir: seluruh bukaan berisi gigi rapat."""
    cx = sum(p[0] for p in P) / len(P); cz = sum(p[1] for p in P) / len(P); bm = bmesh.new(); K = [[bm.verts.new((cx + (x - cx) * s, B.y(cx + (x - cx) * s, cz + (z - cz) * s) + .035 + .05 * s ** 6, cz + (z - cz) * s)) for x, z in P] for s in (.99, .9, .75, .5, .25)]
    n = len(P); t = bm.verts.new((cx, B.y(cx, cz) + .035, cz))
    for a, b in zip(K, K[1:]):
        for k in range(n): bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    for k in range(n): bm.faces.new((K[-1][k], K[-1][(k + 1) % n], t))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); B.tambah(dari_bm("gigi", bm, b_gigi())); g = bahan("sela", hexl("#c4aa8a"), .7)
    tg = lambda x: (f(x)[0], f(x)[1] - .46 * h * max(0, 1 - (x / w) ** 2) ** .62); B.tambah(pipa([(a, B.y(a, b) + .036, b) for a, b in (tg(-w * .95 + 1.9 * w * i / 24) for i in range(25))], .0105, g, 8, 1, halus=False))
    for i in range(1, kolom):
        x = -w + 2 * w * i / kolom; a = f(x); b = h * max(0, 1 - (x / w) ** 2) ** .62; L = [(a[0] * (1 - .04 * s), a[1] - b * s) for s in (.0, .25, .5, .75, 1)]; B.tambah(pipa([(p, B.y(p, q) + .036, q) for p, q in L], .009, g, 8, 1, halus=False))

# ------------------------------------------------------------------ tangan dan kaki
def tangan(pos, jari, telapak, ragam="buka", jempol=1, sk=1.0):
    """sarung tangan gemuk. pos = pergelangan, jari = arah jari, telapak = arah hadap telapak, jempol = sisi ibu jari (+1/-1)."""
    z = Vector(jari).normalized(); y = -Vector(telapak); y = (y - z * y.dot(z)).normalized(); x = y.cross(z); L = Lunak(); J = jempol; r = .066
    L.bola((0, 0, .17), (.150, .100, .155)); L.bola((0, 0, .06), (.095, .085, .09))
    lipat = lambda u, a=0: L.jari([(J * u, .01, .25), (J * u, -.045, .335), (J * u, -.125, .300), (J * u, -.135, .215)], r)
    if ragam == "buka":
        for u, a, p in ((.095, 17, .20), (0, 0, .225), (-.095, -17, .19)): b = Vector((J * u, 0, .27)); d = Vector((J * math.sin(math.radians(a)), -.10, math.cos(math.radians(a)))); L.jari([b, b + d * p * .5, b + d * p + Vector((0, -.02, 0))], (r, r, r * .95))
        L.jari([(J * .09, 0, .09), (J * .19, -.02, .15), (J * .245, -.035, .235)], (r, r, r * .95))
    if ragam == "tunjuk":
        L.jari([(J * .085, 0, .24), (J * .09, 0, .40), (J * .09, 0, .53)], (r * 1.08, r * 1.05, r)); lipat(-.01); lipat(-.105); L.jari([(J * .11, -.02, .10), (J * .13, -.10, .17), (J * .03, -.155, .20)], (r, r, r * .95))
    if ragam == "jempol":
        for k, u in enumerate((.085, .0, -.085)): lipat(u)
        L.bola((0, -.05, .22), (.14, .10, .11)); L.jari([(J * .08, -.02, .13), (J * .20, -.035, .17), (J * .34, -.02, .165)], (r * 1.1, r * 1.12, r * 1.08))
    if ragam == "kepal":
        for u in (.085, .0, -.085): lipat(u)
        L.jari([(J * .11, -.02, .10), (J * .15, -.09, .17), (J * .09, -.15, .20)], (r, r, r * .95))
    o = L.jadi(b_sarung()); M = Matrix.Translation(Vector(pos)) @ Matrix((x, y, z)).transposed().to_4x4() @ Matrix.Scale(sk, 4); o.matrix_world = M
    n = 24; g = pipa([(.092 * math.cos(i * math.tau / n), .085 * math.sin(i * math.tau / n), 0) for i in range(n + 1)], .040, b_sarung(), 14, 1, halus=False); g.matrix_world = M; return [o, g]
def lengan(bahu, siku, pos, r=.052): return [pipa([bahu, siku, pos], [r * 1.1, r, r], b_ranting(), 16, 14)]
def sepatu(pos, putar=0.0, angkat=0.0, guling=0.0, sk=1.0):
    """sepatu kets merah; pos = titik tapak di bawah mata kaki, ujung ke -y. -> (objek, titik mata kaki)"""
    M = Matrix.Translation(Vector(pos)) @ Matrix.Rotation(putar, 4, "Z") @ Matrix.Rotation(angkat, 4, "X") @ Matrix.Rotation(guling, 4, "Y") @ Matrix.Scale(sk, 4); O = []
    bm = bmesh.new(); n = 40; C = []
    for z, m in ((0, -.018), (.016, 0), (.060, .004), (.080, -.012)):
        c = []
        for i in range(n): a = i * math.tau / n; y = -.13 + .315 * math.sin(a); w = .150 + .022 * -math.sin(a); c.append(bm.verts.new(((w + m) * math.copysign(abs(math.cos(a)) ** .85, math.cos(a)), y + m * math.sin(a), z)))
        C.append(c)
    for a, b in zip(C, C[1:]):
        for k in range(n): bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    bm.faces.new(C[0][::-1]); bm.faces.new(C[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); O.append(dari_bm("sol", bm, b_sol()))
    L = Lunak(); L.bola((0, .02, .17), (.128, .145, .135)); L.bola((0, -.20, .125), (.148, .19, .095)); L.bola((0, -.09, .165), (.125, .15, .115)); L.jari([(0, .02, .2), (0, .03, .30)], (.108, .100)); O.append(L.jadi(b_merah(), halus=8))
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1)       # ujung karet putih
    for v in bm.verts: v.co = Vector((v.co.x * .152, v.co.y * .192 - .20, v.co.z * .098 + .125))
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, -.345, .1), plane_no=Vector((0, 1, -.15)).normalized(), clear_outer=True); o = dari_bm("ujung", bm, b_sol()); m = o.modifiers.new("t", "SOLIDIFY"); m.thickness = .02; m.offset = 0; O.append(o)
    for y, z, w in ((-.085, .285, .075), (-.150, .258, .082), (-.215, .232, .088)): O.append(pipa([(-w, y + .01, z - .035), (0, y, z + .012), (w, y + .01, z - .035)], .016, b_sol(), 10, 6))
    n = 20; O.append(pipa([(.085 * math.cos(i * math.tau / n), .03 + .085 * math.sin(i * math.tau / n), .335) for i in range(n + 1)], .036, b_sol(), 12, 1, halus=False))
    bpy.context.view_layer.update()
    for o in O: o.matrix_world = M @ o.matrix_world
    return O, M @ Vector((0, .03, .33))
def kaki(e, pinggul, lutut, *a, **k):
    """pinggul dalam koordinat badan; lutut dan sepatu koordinat dunia."""
    O, m = sepatu(*a, **k); return O + [pipa([e.matrix_world @ Vector(pinggul), lutut, m], [.066, .060, .058], b_ranting(), 16, 14)]
def tutup(B, e): bpy.context.view_layer.update(); pagar([o for o in bpy.context.scene.objects if o.type == "MESH"])

# ------------------------------------------------------------------ hiasan juara
def kacamata(B):
    """kacamata hitam bundar-kotak, bingkai emas, dua kilat putih."""
    kaca = bahan("kaca", hexl("#0d0f16"), .10, kilap=.6); E = emas_logam("emas_m", "#f2b322", .28); z0 = .285
    for s in (-1, 1):
        T = lambda a, k=1.0: (s * .330 + .275 * k * math.copysign(abs(math.cos(a)) ** .72, math.cos(a)), z0 + (.225 * k * math.copysign(abs(math.sin(a)) ** .72, math.sin(a))) - .03 * k * math.cos(a) * s * (1 if math.sin(a) > 0 else .2))
        yy = lambda x, z, k: B.y(s * .330, z0) - .10 + (abs(x) - .330) * .28 * (abs(x) > .330) - .055 * (1 - k * k)
        n = 48; bm = bmesh.new(); K = [[bm.verts.new((T(i * math.tau / n, k)[0], yy(*T(i * math.tau / n, k), k), T(i * math.tau / n, k)[1])) for i in range(n)] for k in (1, .85, .6, .3)]
        for a, b in zip(K, K[1:]):
            for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
        bm.faces.new(K[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); B.tambah(dari_bm("kaca", bm, kaca))
        Q = [Vector((T(i * math.tau / n)[0], yy(*T(i * math.tau / n), 1), T(i * math.tau / n)[1])) for i in range(n)]; B.tambah(gelang(Q, .032, E))
        for dx, w in ((-.10, .040), (-.015, .018)):      # kilat miring
            P = [(s * .330 + dx + t * .055, z0 + t * .125) for t in (-1, 0, 1)]; B.tambah(sosis([Vector((x, yy(x, z, .45) - .012, z)) for x, z in P], [w * .8, w, w * .8], b_kilat(), 4, 10))
        o = B.p(s * .60, z0 + .06); B.tambah(pipa([Vector((s * .585, yy(.585, 0, 1), z0 + .06)), Vector((s * .80, -.62, z0 + .08)), Vector((s * 1.00, -.20, z0 + .10)), Vector((s * .98, .15, z0 + .08))], .034, E, 12))
    y = B.y(0, z0 + .05) - .10; B.tambah(pipa([(-.07, y + .02, z0 + .06), (0, y - .02, z0 + .10), (.07, y + .02, z0 + .06)], .028, E, 14))
def mahkota(B, c, rot, r=.33, h=.34, n=5):
    E = emas_logam("emas_m", "#f2b322", .28); bm = bmesh.new(); N = 20 * n; a_, b_, t_ = [], [], []
    for i in range(N):
        a = i * math.tau / N; g = abs(((i * n / N) % 1) - .5) * 2; zt = h * (.42 + .58 * g ** 1.15); rr = r * (1 + .16 * zt / h); d = (math.sin(a), -math.cos(a))
        a_.append(bm.verts.new((d[0] * r, d[1] * r, 0))); b_.append(bm.verts.new((d[0] * r * 1.04, d[1] * r * 1.04, h * .3))); t_.append(bm.verts.new((d[0] * rr, d[1] * rr, zt)))
    for p, q in ((a_, b_), (b_, t_)):
        for i in range(N): bm.faces.new((p[i], p[(i + 1) % N], q[(i + 1) % N], q[i]))
    o = dari_bm("mahkota", bm, E); m = o.modifiers.new("t", "SOLIDIFY"); m.thickness = .045; m.offset = 0; O = [o]
    for z, w in ((.02, .036), (h * .27, .022)): O.append(pipa([(r * (1 + .1 * z) * math.cos(i * math.tau / 48), r * (1 + .1 * z) * math.sin(i * math.tau / 48), z) for i in range(49)], w, E, 12, 1, halus=False))
    permata = [bahan("permata1", hexl("#e0263a"), .12, kilap=.8), bahan("permata2", hexl("#1f86e0"), .12, kilap=.8)]
    for i in range(n): a = i * math.tau / n; d = Vector((math.sin(a), -math.cos(a), 0)); O.append(elip(d * r * 1.16 + Vector((0, 0, h + .02)), .056, E, sub=3)); b = a + 0 * math.pi / n; O.append(elip(Vector((math.sin(b), -math.cos(b), 0)) * r * 1.09 + Vector((0, 0, h * .50)), (.046, .046, .056), permata[i % 2], sub=3))
    M = Matrix.Translation(Vector(c)) @ (Matrix.Rotation(rot[1], 4, "Y") @ Matrix.Rotation(rot[0], 4, "X") @ Matrix.Rotation(rot[2], 4, "Z"))
    bpy.context.view_layer.update()
    for o in O: o.matrix_world = M @ o.matrix_world
    B.tambah(O)
def jalur_pita(s): return [tuple(q) for q in lengkung([(s * .90, .16), (s * .80, -.22), (s * .56, -.55), (s * .27, -.72), (0, -.80)], 7)]
def medali(B):
    """pita biru bertepi emas melingkari badan, medali emas polos di perut."""
    E = emas_logam("emas_m", "#f2b322", .28); biru = bahan("pita_biru", hexl("#1f6fd0"), .5, kilap=.4)
    for s in (-1, 1):
        P = [Vector(q) for q in jalur_pita(s)]; G = []
        for i, q in enumerate(P):
            d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); n = Vector((-d.y, d.x)) * s; y = B.y(q.x, q.y) - .15; G.append([Vector((q.x + n.x * w, y + .10 * abs(w), q.y + n.y * w)) for w in (-.070, -.035, 0, .035, .070)])
        B.tambah(lembar(G, biru, .022)); [B.tambah(pipa([g[k] for g in G], .014, E, 8, 1, halus=False)) for k in (0, -1)]
    c = Vector((0, B.y(0, -.80) - .19, -.86)); O = []
    for r, t, d in ((.205, .035, 0), (.150, .02, -.035)):
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=r, radius2=r, depth=t * 2, matrix=Matrix.Rotation(math.pi / 2, 4, "X")); bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.calc_face_angle(0) > 1], offset=.014, segments=2, affect="EDGES"); o = dari_bm("medali", bm, E if d == 0 else emas_logam("emas_t", "#ffd052", .22), halus=False); o.location = c + Vector((0, d, 0)); B.tambah(o)
    P = []       # bintang polos di tengah medali
    bm = bmesh.new(); v = [bm.verts.new((r * math.sin(i * math.pi / 5), 0, r * math.cos(i * math.pi / 5))) for i, r in ((i, .105 if i % 2 == 0 else .048) for i in range(10))]; t = bm.verts.new((0, -.035, 0))
    for i in range(10): bm.faces.new((v[i], v[(i + 1) % 10], t))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = dari_bm("bintang", bm, E, halus=False); o.location = c + Vector((0, -.056, 0)); B.tambah(o)
def tetes(B, c, r, rot):
    """air mata: tetes biru bening mengilap."""
    m = bahan("air", hexl("#4fb8f2"), .08, kilap=.8); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1)
    for v in bm.verts: z = v.co.z; k = (1 - max(0, z) ** 1.3 * .92) if z > 0 else 1; v.co = Vector((v.co.x * k * r, v.co.y * k * r * .8, (z * (1.75 if z > 0 else 1)) * r))
    o = dari_bm("air", bm, m); o.location = c; o.rotation_euler = rot; B.tambah(o, elip(Vector(c) + Vector((-.32 * r, -.76 * r, .02 * r)), (.20 * r, .08 * r, .30 * r), b_kilat(), sub=3))

# ------------------------------------------------------------------ empat pose
def pose_biasa(buka):
    P, f, R_ = tepi_d(.42, .46, -.17, .10, .02, .04); B = Badan(lubang=P if buka else None, lowong=((-.32, .655, .20), (.33, .765, .21)))
    mata(B, -.285, .28, .275, (.30, .02), .50, .18, .06); mata(B, .295, .30, .290, (.18, .04), .50, .08, -.04)
    alis(B, -.32, .655, .20, .06, .035); alis(B, .33, .765, .21, .08, -.01); hidung(B, .01, -.035)
    if buka: rongga(B, P); deret_gigi(B, f, .42, .13); lidah(B, .04, -.57, .27, .18)
    else: garis_mulut(B, [(-.36, -.20), (-.20, -.345), (.02, -.395), (.24, -.335), (.40, -.18)])
    B.tambah(lengan((.84, -.05, .02), (1.18, -.16, .02), (1.36, -.24, .36)), tangan((1.36, -.24, .36), (.62, -.10, .80), (-.55, -.75, .3), "tunjuk", -1, 1.30))
    B.tambah(lengan((-.84, -.05, -.02), (-1.42, -.02, -.18), (-1.06, -.30, -.50)), tangan((-1.10, -.30, -.48), (.80, -.20, -.30), (.1, .9, -.3), "kepal", 1, 1.22))
    e = B.ikat((0, 0, 1.62), (0, math.radians(3), 0)); kaki(e, (-.30, 0, -.80), (-.38, -.05, .60), (-.36, -.02, 0), -.38, sk=1.2); kaki(e, (.30, 0, -.80), (.37, -.05, .60), (.36, -.02, 0), .42, sk=1.2); tutup(B, e)
def pose_kaget(buka):
    P = tepi_o(.225, .275, -.385); B = Badan(tegang=1.28, lubang=P if buka else None, lowong=((-.33, .755, .19), (.34, .79, .19)))
    mata(B, -.315, .27, .315, (.10, .0), .27); mata(B, .325, .29, .335, (.0, .0), .27)
    alis(B, -.33, .755, .19, .09, .07); alis(B, .34, .790, .19, .09, -.07); hidung(B, .01, -.03, .062)
    if buka: rongga(B, P); lidah(B, 0, -.60, .17, .12)
    else: garis_mulut(B, [(-.21 + .42 * i / 12, -.36 + .048 * math.sin(i / 12 * math.tau * 1.5)) for i in range(13)], .036, lesung=())
    for s in (-1, 1): B.tambah(lengan((s * .84, -.05, -.10), (s * 1.32, -.22, -.58), (s * .88, -.60, -.60)), tangan((s * .88, -.62, -.58), (s * -.06, -.10, 1), (s * -.75, .65, 0), "buka", s, 1.22))
    e = B.ikat((0, .10, 1.62), (math.radians(-9), 0, 0)); kaki(e, (-.30, 0, -.80), (-.30, -.12, .60), (-.42, -.10, 0), -.50, sk=1.2); kaki(e, (.30, 0, -.80), (.30, -.12, .60), (.42, -.10, 0), .50, sk=1.2); tutup(B, e)
def pose_juara(buka):
    P, f, R_ = tepi_d(.40, .37, -.13, .10, .03, .10); B = Badan(lubang=P if buka else None, lowong=((-.33, .64, .19), (.33, .76, .20)), pendek=jalur_pita(1) + jalur_pita(-1))
    kacamata(B); alis(B, -.33, .640, .19, .05, .03); alis(B, .33, .760, .20, .08, .01); hidung(B, .01, .0, .068)
    if buka: rongga(B, P); deret_gigi(B, f, .40, .12); lidah(B, .06, -.46, .24, .14)
    else: garis_mulut(B, [(-.24, -.31), (-.10, -.335), (.08, -.32), (.26, -.25), (.38, -.12)], lesung=((1, 1.15),))
    medali(B); mahkota(B, (.10, -.12, 1.02), (math.radians(10), math.radians(13), 0))
    B.tambah(lengan((.84, -.05, -.02), (1.36, -.12, -.70), (1.50, -.52, -.40)), tangan((1.48, -.52, -.38), (-.62, -.62, .10), (-.75, .55, 0), "jempol", -1, 1.35))
    B.tambah(lengan((-.84, -.05, -.02), (-1.42, -.02, -.18), (-1.06, -.30, -.50)), tangan((-1.10, -.30, -.48), (.80, -.20, -.30), (.1, .9, -.3), "kepal", 1, 1.22))
    e = B.ikat((0, 0, 1.62), (math.radians(-6), math.radians(-3), 0)); kaki(e, (-.30, 0, -.80), (-.40, -.05, .60), (-.42, -.02, 0), -.45, sk=1.2); kaki(e, (.30, 0, -.80), (.40, -.05, .60), (.42, -.02, 0), .45, sk=1.2); tutup(B, e)
def pose_ngakak(buka):
    w, h, zt = (.47, .56, -.04) if buka else (.46, .36, -.09); P, f, R_ = tepi_d(w, h, zt, .11, 0, .0); B = Badan(lubang=P, lowong=((-.32, .615, .19), (.32, .615, .19)))
    mata_tawa(B, -.30, .22, .20, .20); mata_tawa(B, .30, .22, .20, .20); alis(B, -.32, .615, .19, .07, .05); alis(B, .32, .615, .19, .07, -.05)
    rongga(B, P)
    if buka: deret_gigi(B, f, w, .13); lidah(B, 0, -.50, .30, .20)
    else: gigi_rapat(B, P, f, w, h)
    tetes(B, B.p(.62, .16, .13), .085, (0, math.radians(-35), 0))
    for s in (-1, 1): B.tambah(lengan((s * .84, -.05, -.10), (s * 1.24, -.34, -.60), (s * .76, -.70, -.82)), tangan((s * .76, -.70, -.80), (s * -.95, -.18, .10), (0, .9, .35), "buka", s, 1.15))
    e = B.ikat((0, .08, 1.62), (math.radians(-10), math.radians(9), 0)); kaki(e, (.24, 0, -.82), (.26, -.05, .60), (.16, -.02, 0), .30, sk=1.2); kaki(e, (-.32, -.10, -.78), (-.62, -.42, .80), (-.86, -.42, .42), -.75, -.55, .15, sk=1.2); tutup(B, e)
for n_, f_, o_ in (("biasa", pose_biasa, dict(arah=-10, miring=84)), ("kaget", pose_kaget, dict(arah=10, miring=84)), ("juara", pose_juara, dict(arah=10, miring=84)), ("ngakak", pose_ngakak, dict(arah=-10, miring=84))):
    for x_, b_ in (("a", False), ("b", True)): benda(f"maskot_{n_}_{x_}", **o_)(lambda f=f_, b=b_: f(b))

if __name__ == "__main__": jalankan(sys.argv[1:])
