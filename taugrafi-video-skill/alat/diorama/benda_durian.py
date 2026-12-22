from miniatur import *
import miniatur as mn
from benda_festival import pipa
"""Benda F: durian hambar & durian bagus (bingkai sama, bisa saling ditukar), paket sampel, dan satu durian utuh."""

def pagar(objek):
    """titik lepas (tak tergambar) di ujung-ujung duri supaya bingkai potret() tidak memotong ujung yang terlewat contoh titiknya."""
    bpy.context.view_layer.update(); P = [o.matrix_world @ v.co for o in objek for v in o.data.vertices]; me = bpy.data.meshes.new("pagar"); arah_ = list(titik_bola(120))
    me.from_pydata([max(P, key=lambda p: p.dot(d)) for d in arah_], [], []); return obj("pagar", me)

# ------------------------------------------------------------------ warna
def kulit_warna(a, b, c, d, acak=.0):
    """ganti warna kulit dan duri pustaka untuk benda ini saja (bahan disimpan per benda)."""
    mn._m.pop("kulit", None); mn._m.pop("duri", None)
    bahan("kulit", hexl(a), .62, hexl(b), 3.2, .25, 60, kilap=.35, acak_objek=acak); bahan("duri", hexl(c), .55, hexl(d), 4.0, .12, 80, kilap=.4, acak_objek=acak)
def daging_emas(): return bahan("daging_emas", hexl("#e8960a"), .38, hexl("#f9c02c"), 2.2, .08, 12, sss=.35, kilap=.55)
def daging_pucat(): return bahan("daging_pucat", hexl("#b8ae8f"), .8, hexl("#dad3bd"), 3.0, .25, 12, sss=.10, kilap=.2)

# ------------------------------------------------------------------ pongge
def pongge(uk, g, mat, sub=5):
    """satu pongge montok: uk=(x, y, z)."""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); g3 = Vector((g, g * .37, 0))
    for v in bm.verts:
        n = v.co.normalized(); lip = .075 * math.exp(-((n.x * .8 + .15 * math.sin(n.z * 3 + g)) / .15) ** 2) * (1 if n.y < 0 else 0)
        r = 1 + .10 * noise.noise(n * 1.4 + g3) + .022 * noise.noise(n * 5 + g3) - lip
        v.co = n * r; v.co = Vector((v.co.x * uk[0], v.co.y * uk[1], v.co.z * uk[2]))
    return dari_bm("pongge", bm, mat)

def juring(L, W, D, g, mat, lekuk=.16, biji=2, alur_=.19):
    """pongge utuh panjang (sumbu z): melengkung seperti ginjal, bergelombang mengikuti biji, beralur di tengah (sisi -y)."""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=6, radius=1); q = Vector((g, g * .37, 0))
    for v in bm.verts:
        n = v.co.normalized(); t = n.z; r = 1 + .10 * noise.noise(n * 1.3 + q) + .035 * noise.noise(Vector((n.x * 5, n.y * 5, n.z * 1.6)) + q)
        r *= 1 + .085 * math.cos(math.tau * t * biji / 2 + (math.pi if biji % 2 == 0 else 0)) * (1 - t * t)
        alur = n.x - .10 * math.sin(t * 2.6 + g); r -= alur_ * math.exp(-(alur / .11) ** 2) * max(0, -n.y) ** .5 * (1 - t ** 4)
        v.co = Vector((n.x * r * W * (1 - .10 * t) + lekuk * (t * t - .4) * L, n.y * r * D, (abs(t) ** .92) * math.copysign(1, t) * L * (r * .3 + .7)))
    return dari_bm("juring", bm, mat)

# ------------------------------------------------------------------ setengah durian; kulit & bingkai sama untuk kedua ragam
def setengah(isi, putih, rongga_dalam=.46, bibit=3):
    nrm = Vector((0, -1, 0)); bag = durian(620, bibit, tangkai=True, belah=(Vector((0, 0, 0)), nrm)); kulit = bag[0]
    bm = bmesh.new(); bm.from_mesh(kulit.data); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=nrm, clear_outer=True); bm.to_mesh(kulit.data); bm.free()
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1)
    for v in bm.verts: v.co = bentuk_durian(v.co.normalized(), bibit) * .926
    r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, -.012, 0), plane_no=nrm, clear_outer=True)
    bmesh.ops.contextual_create(bm, geom=[e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    dalam = dari_bm("empulur", bm, putih, halus=False); bag.append(dalam)
    for sisi in (-1, 1):
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=32, radius=1)
        for v in bm.verts: v.co = Vector((v.co.x * .285, v.co.y * rongga_dalam, v.co.z * .73 * (1 - .06 * v.co.x * sisi)))
        pot = dari_bm("rongga", bm, putih); pot.location = (sisi * .335, 0, 0); pot.rotation_euler = (0, sisi * -.05, 0); pot.hide_render = True
        md = dalam.modifiers.new("r", "BOOLEAN"); md.object = pot; md.operation = "DIFFERENCE"; md.solver = "EXACT"; bag.append(pot)
    for i in isi:
        if isinstance(i, tuple):
            pos, uk, rot, g, mat, kisut = i
            p = juring(uk[2], uk[0], uk[1], g, mat, kisut, 2, .34) if kisut else pongge(uk, g, mat); p.location = pos; p.rotation_euler = rot
        else: p = i
        bag.append(p)
    e = bpy.data.objects.new("e", None); bpy.context.collection.objects.link(e)
    for o in bag: o.parent = e
    e.rotation_euler = (math.radians(-14), math.radians(24), 0); e.location.z = 1       # sama dengan "durian_belah"
    pagar(bag[:2])

@benda("durian_bagus", arah=0, miring=78)
def b_bagus():
    m = daging_emas(); isi = []
    for s in (-1, 1):
        for k, (z, uz) in enumerate(((.42, .285), (-.01, .315), (-.44, .27))):
            isi.append(((s * .335 + .014 * math.sin(k * 5), .055, z), (.262, .285, uz), (.1 * math.sin(k), s * .12 * (k - 1), 0), 3 + k * 3.1 + s, m, 0))
    setengah(isi, mat_putih())

@benda("durian_hambar", arah=0, miring=78)
def b_hambar():
    kulit_warna("#55502a", "#83744a", "#8b8150", "#635d34")
    m = daging_pucat(); putih = bahan("putih_kusam", hexl("#a08f68"), .9, hexl("#beae84"), 4, .25, 30, sss=.05, kilap=.15); biji = bahan("biji", hexl("#7a4d2a"), .5, hexl("#94623a"), 4, .1, 20, kilap=.4)
    isi = [((-.37, .20, .35), (.150, .15, .27), (0, .16, 0), 2.2, m, -.22), ((-.29, .23, -.25), (.125, .14, .235), (0, -.25, 0), 5.1, m, .28),
           ((.34, .19, -.32), (.150, .15, .275), (0, .16, 0), 8.3, m, .24), ((.36, .27, .33), (.080, .09, .155), (0, -.30, 0), 11.7, m, -.2)]       # kisut, tipis, rongga nyaris kosong
    b = pongge((.082, .10, .125), 4.0, biji); b.location = (.345, .125, -.37); b.rotation_euler = (0, .16, 0)        # biji besar menyembul dari daging tipis
    isi.append(b)
    setengah(isi, putih)

# ------------------------------------------------------------------ durian utuh, tampak samping
@benda("durian_satu", arah=20, miring=86)
def b_satu():
    kulit_warna("#5f6a1a", "#7d7a28", "#98992f", "#6f7c24"); pucuk = bahan("pucuk", hexl("#c4b545"), .5, hexl("#a9a838"), 3, .1, 60, kilap=.4)
    bg = durian(430, bibit=2, tangkai=False); d = bg[1].data; vs = d.vertices; d.materials.append(pucuk)
    for i in range(0, len(vs), 13):       # duri sedikit lebih panjang, ujungnya lebih kuning: tetap terbaca saat kecil
        al = sum((vs[i + k].co for k in range(6)), Vector()) / 6; u = vs[i + 12].co - al
        for k in range(6, 13): vs[i + k].co += u * .30 * (1 if k == 12 else .5)
    for f in d.polygons:
        if len(f.vertices) == 3: f.material_index = 1
    t = mat_tangkai(); bg += [pipa([(0, 0, .88), (.01, 0, 1.08), (.05, 0, 1.24), (.13, 0, 1.40)], [.12, .085, .078, .09], t, 16), pipa([(.125, 0, 1.385), (.15, 0, 1.43)], [.105, .10], t, 16, 3)]
    for o in bg: o.location.z += 1.05
    pagar(bg)

# ------------------------------------------------------------------ paket sampel
def plastik(nama="plastik", susu=.10, warna=(.93, .98, 1)):
    """plastik bening: tembus pandang (alfa ikut bening) + kilap di tepi; tanpa bias supaya isi terbaca jelas."""
    if nama in mn._m: return mn._m[nama]
    m = bpy.data.materials.new(nama); m.use_nodes = True; t = m.node_tree; N = t.nodes; N.clear(); out = N.new("ShaderNodeOutputMaterial")
    tr = N.new("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value = (*warna, 1); di = N.new("ShaderNodeBsdfDiffuse"); di.inputs[0].default_value = (.92, .96, 1, 1)
    gl = N.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = .22; gl.inputs[0].default_value = (1, 1, 1, 1)
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = .16; a = N.new("ShaderNodeMixShader"); b = N.new("ShaderNodeMixShader"); a.inputs[0].default_value = susu
    t.links.new(tr.outputs[0], a.inputs[1]); t.links.new(di.outputs[0], a.inputs[2]); t.links.new(a.outputs[0], b.inputs[1]); t.links.new(gl.outputs[0], b.inputs[2]); t.links.new(lw.outputs["Fresnel"], b.inputs[0]); t.links.new(b.outputs[0], out.inputs[0])
    mn._m[nama] = m; return m
def daging_paket(): return bahan("daging_paket", hexl("#eea91c"), .5, hexl("#fbd35c"), 2.0, .16, 9, sss=.35, kilap=.4)
def persegi(rx, ry, z, rs, n=8):
    """keliling persegi bersudut bulat."""
    P = []
    for cx, cy, a0 in ((rx - rs, ry - rs, 0), (-rx + rs, ry - rs, 90), (-rx + rs, -ry + rs, 180), (rx - rs, -ry + rs, 270)):
        for i in range(n + 1): a = math.radians(a0 + 90 * i / n); P.append(Vector((cx + rs * math.cos(a), cy + rs * math.sin(a), z)))
    return P
def dinding(cincin, mat, alas=False):
    bm = bmesh.new(); V = [[bm.verts.new(p) for p in c] for c in cincin]; n = len(V[0])
    for a, b in zip(V, V[1:]):
        for k in range(n): bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    if alas: bm.faces.new(V[0][::-1])
    return dari_bm("dinding", bm, mat)

@benda("paket", arah=24, miring=62)
def b_paket():
    P = plastik(); tepi = plastik("tepi", .9); m = daging_paket(); rx, ry, H = .98, .64, .58
    dinding([persegi(rx * .86, ry * .84, .02, .20), persegi(rx * .88, ry * .86, .05, .20), persegi(rx, ry, H, .22)], P, alas=True)
    c = persegi(rx + .03, ry + .03, H, .24); pipa(c + c[:1], .034, tepi, 10, 1, halus=False)
    c = persegi(rx * .86, ry * .84, .03, .20); pipa(c + c[:1], .018, tepi, 8, 1, halus=False)
    for x, y, z, ry_, g, lk, bj in ((-.56, .06, .47, .06, 1.3, -.12, 2), (.02, .08, .53, -.05, 4.4, .10, 3), (.58, .06, .45, -.10, 7.9, .14, 2)):       # tiga pongge bersandar di dalam
        p = juring(.57, .335, .36, g, m, lk, bj); p.location = (x, y, z); p.rotation_euler = (-.55, ry_, .12)
    for x, y, rz, g, s, lk in ((-.70, -.92, 1.15, 2.6, 1.0, .16), (-.04, -1.06, 1.95, 6.1, .95, -.14)):       # dua pongge di depan
        p = juring(.46 * s, .27 * s, .26 * s, g, m, lk); p.location = (x, y, .24 * s); p.rotation_euler = (-math.pi / 2 + .55, 0, rz)
    # pita merah dan simpul: tanda bingkisan gratis
    merah = bahan("pita", hexl("#c8321c"), .55, hexl("#dd4a2a"), 3, .1, 30, kilap=.4); f = .62; k = .865 + .135 * f
    a, b = persegi(rx * k + .012, ry * k + .012, H * f - .06, .21), persegi(rx * k + .022, ry * k + .022, H * f + .06, .21); o = dinding([a, b], merah); d = o.modifiers.new("t", "SOLIDIFY"); d.thickness = .014
    px, py, pz = .50, -ry * k - .05, H * f
    for s in (-1, 1):
        bm = bmesh.new(); V = []        # telinga simpul
        for i in range(29):
            t = math.tau * i / 28; r = .30 * math.sin(t / 2) ** 1.0; V.append([bm.verts.new((s * r * math.cos((t - math.pi) * .30) , w * (.35 + .65 * math.sin(t / 2)) - .02, .12 * math.sin(t) * 1.15 + .03 * math.sin(t / 2))) for w in (-.075, .0, .075)])
        for u, v in zip(V, V[1:]):
            for q in range(2): bm.faces.new((u[q], u[q + 1], v[q + 1], v[q]))
        o = dari_bm("telinga", bm, merah); o.location = (px, py - .03, pz + .02); o.rotation_euler = (.35, s * -.25, 0); d = o.modifiers.new("t", "SOLIDIFY"); d.thickness = .016
    kotak(px, py - .05, pz + .02, .11, .10, .12, merah, bevel=.035)

# ------------------------------------------------------------------ piala juara
def emas_logam(nama="emas_logam", warna="#e8a91c", kasar=.24):
    m = bahan(nama, hexl(warna), kasar, kilap=.6); m.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = .72; return m
def putar(profil, mat, sisi=72, nama="putar"):
    """benda putar dari profil [(jari-jari, z), ...]"""
    bm = bmesh.new(); C = [[bm.verts.new((r * math.cos(k * math.tau / sisi), r * math.sin(k * math.tau / sisi), z)) for k in range(sisi)] for r, z in profil]
    for a, b in zip(C, C[1:]):
        for k in range(sisi): bm.faces.new((a[k], a[(k + 1) % sisi], b[(k + 1) % sisi], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return dari_bm(nama, bm, mat)

@benda("piala", arah=18, miring=74)
def b_piala():
    """piala emas dengan durian di atasnya."""
    E = emas_logam(); kayu = bahan("alas_kayu", hexl("#4a2413"), .35, hexl("#6b3a1e"), 5, .12, 30, kilap=.6)
    putar([(0, 0), (.62, 0), (.64, .03), (.64, .26), (.60, .30), (0, .30)], kayu); putar([(.655, .09), (.67, .10), (.67, .20), (.655, .21)], E)
    putar([(0, .30), (.40, .30), (.42, .34), (.36, .40), (.18, .46), (.10, .56), (.085, .70), (.13, .76), (.15, .80), (.12, .84), (.20, .92), (.42, 1.08), (.56, 1.30), (.62, 1.56), (.66, 1.60), (.64, 1.63), (.58, 1.60), (.52, 1.34), (.38, 1.14), (0, 1.02)], E)
    for s_ in (-1, 1):      # dua telinga
        P = [Vector((s_ * x, 0, z)) for x, z in ((.58, 1.50), (.78, 1.55), (.93, 1.44), (.94, 1.26), (.82, 1.10), (.62, 1.03), (.44, 1.09))]; Q = []
        for a, b, c, d in zip([P[0]] + P, P, P[1:], P[2:] + [P[-1]]):
            for k in range(8): u = k / 8; Q.append(.5 * ((2 * b) + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
        for a, b in zip(Q, Q[1:]): batang(a, b + (b - a) * .15, .052, .052, E, 14)
    e = bpy.data.objects.new("e", None); bpy.context.collection.objects.link(e); e.location = (0, 0, 2.02); e.rotation_euler = (math.radians(6), math.radians(-7), .4); e.scale = (.56,) * 3
    for o in durian(420, 2): o.parent = e

if __name__ == "__main__": jalankan(sys.argv[1:])
