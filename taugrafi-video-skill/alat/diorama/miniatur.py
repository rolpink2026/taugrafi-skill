#!/usr/bin/env python3
"""Pabrik benda miniatur 3D (PNG transparan) untuk gaya Peta Diorama. Dibuat dengan Blender (modul Python `bpy`), bebas hak cipta.

Pasang sekali:  python3 -m venv env && env/bin/pip install bpy      (Python 3.13; ±430 MB)
Pakai:          env/bin/python miniatur.py <folder_keluar> [--ukuran 900] [--sampel 96] [durian durian_belah pohon ...]
Tanpa nama benda = semua. Tambah benda baru: tulis fungsi ber-dekorator @benda("nama") yang membangun objek di sekitar (0,0,0),
tinggi ±2 satuan, alas di z=0. Kamera, cahaya, dan pemotongan tepi diurus `potret()`.
"""
import bpy, bmesh, math, os, random, sys, time
from mathutils import Vector, Matrix, noise

BENDA = {}
def benda(nama, **o):
    def d(f): BENDA[nama] = (f, o); return f
    return d

# ------------------------------------------------------------------ bahan
_m = {}
def bahan(nama, warna, kasar=.6, warna2=None, skala=6.0, bump=0.0, bump_skala=30.0, sss=0.0, kilap=0.5, acak_objek=0.0):
    """Principled BSDF; warna2 = campuran bercak noise; bump = tonjolan halus; acak_objek = beda terang antarobjek."""
    if nama in _m: return _m[nama]
    m = bpy.data.materials.new(nama); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = kasar; b.inputs["Specular IOR Level"].default_value = kilap
    if sss: b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Radius"].default_value = (.12, .06, .02); b.inputs["Subsurface Scale"].default_value = .3
    c = t.nodes.new("ShaderNodeTexCoord"); out = None
    if warna2:
        n = t.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = skala; n.inputs["Detail"].default_value = 6
        r = t.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .35; r.color_ramp.elements[1].position = .68
        r.color_ramp.elements[0].color = (*warna, 1); r.color_ramp.elements[1].color = (*warna2, 1)
        t.links.new(c.outputs["Object"], n.inputs["Vector"]); t.links.new(n.outputs["Fac"], r.inputs["Fac"]); out = r.outputs["Color"]
    if acak_objek:
        i = t.nodes.new("ShaderNodeObjectInfo"); h = t.nodes.new("ShaderNodeHueSaturation"); mr = t.nodes.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = 1 - acak_objek; mr.inputs["To Max"].default_value = 1 + acak_objek
        t.links.new(i.outputs["Random"], mr.inputs["Value"]); t.links.new(mr.outputs["Result"], h.inputs["Value"])
        if out: t.links.new(out, h.inputs["Color"])
        else: h.inputs["Color"].default_value = (*warna, 1)
        out = h.outputs["Color"]
    if out: t.links.new(out, b.inputs["Base Color"])
    else: b.inputs["Base Color"].default_value = (*warna, 1)
    if bump:
        n2 = t.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = bump_skala; n2.inputs["Detail"].default_value = 8
        bp = t.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .05
        t.links.new(c.outputs["Object"], n2.inputs["Vector"]); t.links.new(n2.outputs["Fac"], bp.inputs["Height"]); t.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    _m[nama] = m; return m
def hexl(h):   # "#rrggbb" sRGB -> linear
    f = lambda v: v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
    return tuple(f(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5))

# ------------------------------------------------------------------ bentuk dasar
def obj(nama, mesh, mat=None, induk=None):
    o = bpy.data.objects.new(nama, mesh); bpy.context.collection.objects.link(o)
    if mat: mesh.materials.append(mat)
    if induk: o.parent = induk
    return o
def dari_bm(nama, bm, mat=None, halus=True):
    me = bpy.data.meshes.new(nama); bm.normal_update(); bm.to_mesh(me); bm.free()
    if halus:
        for p in me.polygons: p.use_smooth = True
    return obj(nama, me, mat)
def kotak(x, y, z, sx, sy, sz, mat, rot=(0, 0, 0), bevel=.01):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bevel, .45 * min(sx, sy, sz)), segments=2, affect="EDGES")
    o = dari_bm("kotak", bm, mat, halus=False); o.location = (x, y, z); o.rotation_euler = rot; return o
def batang(a, b, r0, r1, mat, sisi=12, nama="batang"):
    a, b = Vector(a), Vector(b); d = b - a; bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=sisi, radius1=r0, radius2=r1, depth=d.length)
    o = dari_bm(nama, bm, mat); o.matrix_world = Matrix.Translation((a + b) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4(); return o
def salin(o, loc, rot=(0, 0, 0), sk=1.0):
    n = o.copy(); bpy.context.collection.objects.link(n); n.location = loc; n.rotation_euler = rot; n.scale = (sk,) * 3 if isinstance(sk, (int, float)) else sk; n.hide_render = False; return n
def gabung(daftar, nama="gabung"):
    bpy.ops.object.select_all(action="DESELECT")
    for o in daftar: o.select_set(True)
    bpy.context.view_layer.objects.active = daftar[0]; bpy.ops.object.join(); o = bpy.context.object; o.name = nama
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); return o

# ------------------------------------------------------------------ durian (dipakai semua benda lain)
def titik_bola(n):
    g = math.pi * (3 - 5 ** .5)
    for i in range(n):
        z = 1 - 2 * (i + .5) / n; r = math.sqrt(1 - z * z); yield Vector((r * math.cos(g * i), r * math.sin(g * i), z))
def bentuk_durian(v, bibit=0):
    """bola -> durian: lonjong, sedikit berjuring lima, sedikit tidak simetris."""
    a = math.atan2(v.y, v.x); r = 1 + .035 * math.cos(5 * a + bibit) * (1 - v.z * v.z) + .05 * noise.noise(v * 1.3 + Vector((bibit, 0, 0)))
    return Vector((v.x * r * .80, v.y * r * .80, v.z * (1.02 if v.z > 0 else .98)))
def mat_kulit(): return bahan("kulit", hexl("#5d6b1c"), .62, hexl("#8f8431"), 3.2, .25, 60, kilap=.35, acak_objek=.12)
def mat_duri(): return bahan("duri", hexl("#8d8c2e"), .55, hexl("#5a681d"), 5.0, .12, 80, kilap=.4, acak_objek=.12)
def mat_tangkai(): return bahan("tangkai", hexl("#6b4d2b"), .8, hexl("#8a6a3f"), 9, .4, 40)
def durian(n_duri=620, bibit=0, tangkai=True, belah=None, nama="durian"):
    """durian utuh berjari-jari ±1 berpusat di (0,0,0), tangkai ke +z. belah=(titik, normal): buang duri di sisi normal."""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1)
    for v in bm.verts: v.co = bentuk_durian(v.co.normalized(), bibit) * .93
    kulit = dari_bm("kulit", bm, mat_kulit()); bagian = [kulit]
    bm = bmesh.new(); rnd = random.Random(bibit + 7)
    for p in titik_bola(n_duri):
        c = bentuk_durian(p, bibit) * .92
        if belah and (c - belah[0]).dot(belah[1]) > -.02: continue
        nrm = Vector((p.x * 1.2, p.y * 1.2, p.z)).normalized(); t1 = nrm.orthogonal().normalized(); t2 = nrm.cross(t1); jr = 1.95 / math.sqrt(n_duri) * rnd.uniform(.92, 1.08); h = .17 * rnd.uniform(.8, 1.15) * (1 - .25 * abs(p.z))
        a0 = rnd.uniform(0, 6.28); al = [bm.verts.new(c + (t1 * math.cos(a0 + k * math.tau / 6) + t2 * math.sin(a0 + k * math.tau / 6)) * jr) for k in range(6)]
        tg = [bm.verts.new(c + nrm * h * .5 + (t1 * math.cos(a0 + k * math.tau / 6) + t2 * math.sin(a0 + k * math.tau / 6)) * jr * .42) for k in range(6)]
        ujung = bm.verts.new(c + nrm * h + (t1 * rnd.uniform(-1, 1) + t2 * rnd.uniform(-1, 1)) * .012)
        for k in range(6): bm.faces.new((al[k], al[(k + 1) % 6], tg[(k + 1) % 6], tg[k])); bm.faces.new((tg[k], tg[(k + 1) % 6], ujung))
    bagian.append(dari_bm("duri", bm, mat_duri(), halus=False))
    if tangkai:
        bagian += [batang((0, 0, .9), (.03, .0, 1.16), .085, .06, mat_tangkai()), batang((.03, 0, 1.15), (.10, .02, 1.40), .06, .075, mat_tangkai())]
    return bagian

@benda("durian_utuh", arah=25)
def b_durian_utuh(): 
    for o in durian(): o.location.z += 1.0

def mat_daging(): return bahan("daging", hexl("#e3a01f"), .42, hexl("#f3c24a"), 2.4, .10, 14, sss=.35, kilap=.55)
def mat_putih(): return bahan("putih", hexl("#d9c99a"), .8, hexl("#ece0bd"), 5, .18, 45, sss=.15, kilap=.25)
def durian_belah(bibit=3, daging=None):
    """setengah durian dibelah memanjang; muka belahan menghadap -y, dua rongga berisi daging."""
    nrm = Vector((0, -1, 0)); bag = durian(620, bibit, tangkai=True, belah=(Vector((0, 0, 0)), nrm)); kulit = bag[0]
    bm = bmesh.new(); bm.from_mesh(kulit.data); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=nrm, clear_outer=True); bm.to_mesh(kulit.data); bm.free()
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1)       # empulur putih
    for v in bm.verts: v.co = bentuk_durian(v.co.normalized(), bibit) * .926
    r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, -.012, 0), plane_no=nrm, clear_outer=True)
    bmesh.ops.contextual_create(bm, geom=[e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    dalam = dari_bm("empulur", bm, mat_putih(), halus=False); bag.append(dalam)
    for sisi in (-1, 1):
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=32, radius=1)
        for v in bm.verts: v.co = Vector((v.co.x * .27, v.co.y * .46, v.co.z * .72 * (1 - .06 * v.co.x * sisi)))
        pot = dari_bm("rongga", bm, mat_putih()); pot.location = (sisi * .335, 0, 0); pot.rotation_euler = (0, sisi * -.05, 0); pot.hide_render = True
        md = dalam.modifiers.new("r", "BOOLEAN"); md.object = pot; md.operation = "DIFFERENCE"; md.solver = "EXACT"; bag.append(pot)
        for k, (z, uk) in enumerate(((.40, .27), (-.01, .30), (-.41, .25))):     # tiga pongge bertumpuk
            bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1); g = Vector((bibit + k * 3.1 + sisi, k, 0))
            for v in bm.verts:
                n = v.co.normalized(); lip = .055 * math.exp(-((n.x * .8 + .15 * math.sin(n.z * 4 + k)) / .16) ** 2) * (1 if n.y < 0 else 0)     # lipatan di tengah
                v.co = n * (1 + .10 * noise.noise(n * 1.5 + g) + .025 * noise.noise(n * 6 + g) - lip); v.co = Vector((v.co.x * .235, v.co.y * .27, v.co.z * uk))
            p = dari_bm("pongge", bm, daging or mat_daging()); p.location = (sisi * .335 + .014 * math.sin(k * 5), .115, z); p.rotation_euler = (.1 * math.sin(k), sisi * .12 * (k - 1), 0); bag.append(p)
    return bag

@benda("durian_belah", arah=0, miring=78)
def b_durian_belah():
    e = bpy.data.objects.new("e", None); bpy.context.collection.objects.link(e)
    for o in durian_belah(): o.parent = e
    e.rotation_euler = (math.radians(-14), math.radians(24), 0); e.location.z = 1

@benda("durian", arah=0, miring=72)
def b_durian():
    """pasangan pembuka: satu utuh, satu belah."""
    for i, (f, loc, rot, sk) in enumerate(((lambda: durian(620, 0), (-.72, .35, 1.02), (.08, -.10, .3), 1.0), (lambda: durian_belah(), (.60, -.95, .80), (math.radians(-12), math.radians(27), 0), .90))):
        e = bpy.data.objects.new("e", None); bpy.context.collection.objects.link(e); e.location = loc; e.rotation_euler = rot; e.scale = (sk,) * 3
        for o in f(): o.parent = e

# ------------------------------------------------------------------ potret
def potret(nama, keluar, ukuran=900, sampel=96, arah=30, miring=62, lensa=70, isi=.94, benang=4):
    """kamera 3/4 dari atas; semua benda memakai cahaya yang sama: matahari kiri atas + langit lembut + pantulan."""
    S = bpy.context.scene; bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in S.objects if o.type == "MESH" and not o.hide_render for c in o.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)]); tengah = (lo + hi) / 2; jari = (hi - lo).length / 2
    cd = bpy.data.cameras.new("kam"); cam = bpy.data.objects.new("kam", cd); S.collection.objects.link(cam); cd.lens = lensa; cd.sensor_width = 36
    a, m = math.radians(arah), math.radians(miring); v = Vector((math.sin(a) * math.sin(m), -math.cos(a) * math.sin(m), math.cos(m)))
    cam.location = tengah + v * jari / math.sin(math.atan(18 / lensa)) * 1.02; cam.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler(); S.camera = cam
    from bpy_extras.object_utils import world_to_camera_view as wcv; S.render.resolution_x = S.render.resolution_y = ukuran; bpy.context.view_layer.update()
    titik = [o.matrix_world @ v.co for o in S.objects if o.type == "MESH" and not o.hide_render for v in list(o.data.vertices)[::max(1, len(o.data.vertices) // 400)]]
    for _ in range(3):       # rapatkan bingkai ke benda: geser pusat, lalu panjangkan lensa
        q = [wcv(S, cam, p) for p in titik]; x0, x1 = min(p.x for p in q), max(p.x for p in q); y0, y1 = min(p.y for p in q), max(p.y for p in q); sp = max(x1 - x0, y1 - y0) / isi
        cd.shift_x = (cd.shift_x + (x0 + x1) / 2 - .5) / sp; cd.shift_y = (cd.shift_y + (y0 + y1) / 2 - .5) / sp; cd.lens /= sp; bpy.context.view_layer.update()
    def lampu(j, e, w, r, uk=1.0):
        l = bpy.data.lights.new(j, j if j in ("SUN", "AREA") else "AREA"); l.energy = e; l.color = w
        o = bpy.data.objects.new(j, l); S.collection.objects.link(o); o.rotation_euler = r
        if l.type == "SUN": l.angle = uk
        return o
    lampu("SUN", 3.5, (1, .95, .86), (math.radians(48), 0, a + math.radians(-42)), math.radians(4))
    lampu("SUN", 1.3, (.75, .86, 1), (math.radians(62), 0, a + math.radians(70)), math.radians(25))
    lampu("SUN", 2.2, (1, .97, .9), (math.radians(75), 0, a + math.radians(165)), math.radians(10))      # cahaya tepi dari belakang
    w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.72, .82, .95, 1); bg.inputs[1].default_value = .62
    S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = sampel; S.cycles.use_denoising = True; S.render.film_transparent = True
    S.render.threads_mode = "FIXED"; S.render.threads = benang; S.view_settings.view_transform = "Standard"; S.view_settings.look = "None"; S.view_settings.exposure = -.15
    S.render.resolution_x = S.render.resolution_y = ukuran; S.render.image_settings.file_format = "PNG"; S.render.image_settings.color_mode = "RGBA"
    S.render.filepath = os.path.join(keluar, f"_{nama}.png"); bpy.ops.render.render(write_still=True)
    from PIL import Image     # potong tepi kosong; simpan titik alas untuk penempatan
    im = Image.open(S.render.filepath).convert("RGBA"); kotak_ = im.getchannel("A").point(lambda x: 255 if x > 8 else 0).getbbox(); im.crop(kotak_).save(os.path.join(keluar, f"{nama}.png")); os.remove(S.render.filepath)
    return kotak_

def buat(nama, keluar, **k):
    _m.clear(); bpy.ops.wm.read_factory_settings(use_empty=True); f, o = BENDA[nama]; t = time.time(); f(); potret(nama, keluar, **{**o, **k}); print(f"{nama}.png  {time.time() - t:.1f} dtk", flush=True)

def jalankan(a):
    a = list(a); k = {}
    for o, n in (("--ukuran", "ukuran"), ("--sampel", "sampel"), ("--benang", "benang")):
        if o in a: i = a.index(o); k[n] = int(a[i + 1]); del a[i:i + 2]
    if not a: sys.exit(__doc__ + "\nBenda: " + ", ".join(BENDA))
    os.makedirs(a[0], exist_ok=True)
    for n in a[1:] or BENDA: buat(n, a[0], **k)

if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import miniatur, benda_alam, benda_bangunan, benda_festival, benda_warga, benda_pasar, benda_durian, benda_maskot, benda_kocak, benda_batik, benda_ibu      # tiap berkas benda_*.py mendaftarkan bendanya ke miniatur.BENDA
    miniatur.jalankan(sys.argv[1:])
