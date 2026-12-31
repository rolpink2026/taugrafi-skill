"""Festival Durian Doro 5 Januari 2027, untuk warga Jawa Barat: apa, kapan, di mana, lewat mana, cara dapatnya, aman. Mesin dan angka: gaya 11 Jelajah Menyala (Wonogiri). python3 buat_sb.py"""
import json, wave, os, math
VO = json.load(open('scenes_vo.json')); JEDA = 0.5; NO = {k: i for i, (k, _) in enumerate(VO)}
def dur(i, k): w = wave.open(f'vo/{i}_{k}.wav'); return w.getnframes() / w.getframerate()
KATA = json.load(open('kata.json')) if os.path.exists('kata.json') else {}
def tk(a, kata, bawaan, n=0):       # detik kata di dalam adegan (terukur), atau perkiraan
    c = [t for w, t in KATA.get(str(NO[a]), []) if w.lower().strip('.,?!') == kata.lower().strip('.,?!')]
    return round(c[n], 2) if len(c) > n else bawaan
garis = lambda f: json.load(open(f))['routes'][0]['geometry']['coordinates']
def jarang(L, n):                   # titik berjarak rata, supaya kepala garis dan kamera berjalan bersama
    s = [0]; [s.append(s[-1] + math.dist(L[i], L[i + 1])) for i in range(len(L) - 1)]; R, j = [], 0
    for q in range(n + 1):
        t = s[-1] * q / n
        while j < len(L) - 2 and s[j + 1] < t: j += 1
        k = (t - s[j]) / ((s[j + 1] - s[j]) or 1); R.append([round(L[j][0] + (L[j + 1][0] - L[j][0]) * k, 6), round(L[j][1] + (L[j + 1][1] - L[j][1]) * k, 6)])
    return R
def di(L, u):                       # titik pada pecahan jarak u
    s = [0]; [s.append(s[-1] + math.dist(L[i], L[i + 1])) for i in range(len(L) - 1)]; t = u * s[-1]
    i = max(0, next((k for k, x in enumerate(s) if x >= t), len(L) - 1)); return [round(L[i][0], 5), round(L[i][1], 5)]
ios = lambda k: -(math.cos(math.pi * k) - 1) / 2

DORO = [109.6902, -7.0267]; KELUAR = [109.6004, -6.9428]; TENGAH = (108.42, -6.86); LEBAR = 980
ASAL = dict(bekasi=[106.9896, -6.2383], bandung=[107.6191, -6.9025], cirebon=[108.5523, -6.7320])
R_ = lambda n: json.load(open(f'data/rute_{n}.json'))['routes'][0]['geometry']['coordinates']
S = [dict(vo=vo, wav=f'vo/{i}_{k}.wav', kartu=None, radar=False) for i, (k, vo) in enumerate(VO)]; L = [dur(i, k) + JEDA for i, (k, _) in enumerate(VO)]
T0 = [JEDA]; [T0.append(T0[-1] + x) for x in L[:-1]]; s = lambda k: S[NO[k]]; l = lambda k: L[NO[k]]; foto = lambda n: 'foto/' + n
KAM = []; DP, MP, OP = 9, 48, -.03; ARAH = {'v': 0}
def kunci(t, p, d, m, a, ease='lin', off=0., **k): KAM.append(dict(t=round(t, 3), lon=round(p[0], 6), lat=round(p[1], 6), jarak_km=round(d, 3), miring=round(m, 2), arah=round(a, 2), off=round(off, 3), ease=ease, **k)); ARAH['v'] = a
def rumpang(a, b): return a + ((b - a + 180) % 360 - 180)   # arah b lewat putaran terpendek dari a
def bidik(p, q): return math.degrees(math.atan2((q[0] - p[0]) * math.cos(math.radians(p[1])), q[1] - p[1]))
def batasi(a, b, m): b = rumpang(a, b); return a + max(-m, min(m, b - a))
def halus(G, w):                                        # jalur kamera: jalan yang dihaluskan supaya kamera tidak ikut tikungan kecil
    n = len(G); R = []
    for i in range(n):
        r = min(w, i, n - 1 - i); c = G[i - r:i + r + 1]; R.append([sum(p[0] for p in c) / len(c), sum(p[1] for p in c) / len(c)])
    return R
def panjang(G): return sum(math.hypot((b[0] - a[0]) * 110.3, (b[1] - a[1]) * 110.6) for a, b in zip(G, G[1:]))
lem = lambda a, b, u: a + (b - a) * max(0, min(1, u)); hl = lambda u: (lambda x: x * x * (3 - 2 * x))(max(0, min(1, u)))
def terbang(G, t0, t1, d0, d1, puncak, a1=None, m0=MP, m1=MP, off0=OP, off1=OP, putar=45, turun=.7, dulu=1, naik=0):
    """susuri G dari t0 ke t1 (detik video): naik sedikit di tengah, arah mengikuti perjalanan, tiba tepat di d1"""
    H = halus(G, len(G) // 9); a0 = ARAH['v']; tgh = batasi(a0, bidik(G[0], G[-1]), putar); a1 = tgh if a1 is None else rumpang(tgh, a1); n = max(8, round((t1 - t0) / .12))
    for i in range(n + 1):
        w = i / n; u = ios(max(0, min(1, (w - naik) / (dulu - naik)))); d = math.exp(lem(math.log(d0), math.log(d1), hl(w)) + math.log(puncak / math.sqrt(d0 * d1)) * math.sin(math.pi * w) ** 1.5) if puncak else math.exp(lem(math.log(d0), math.log(d1), hl((w - turun) / (1 - turun))))
        kunci(t0 + (t1 - t0) * w, di(H, u), d, lem(m0, m1, hl(w)) , lem(a0, tgh, hl(w / .85)) + lem(0, a1 - tgh, hl((w - .3) / .7)), off=lem(off0, off1, hl(w)))
def putar(t1, p, da, d=DP, m=MP, off=OP, ease='inOutSine'):   # zoom terkunci, kamera hanya berputar pelan mengitari pin
    kunci(t1, p, d, m, ARAH['v'] + da, ease, off)
def layar(n, t, d, pin=None, kr=None, **k): return dict(jenis='layar', gambar=foto(n), pemicu=round(t, 2), durasi=round(d, 2), penanda=pin, kredit=kr, **k)
def info(t, sampai, **k): return dict(pemicu=round(t, 2), durasi=round(sampai - t, 2), y=940, cap_y=-34, **k)
def stiker(teks, t, d, fs=50, **k): return dict(jenis='stiker', teks=teks, pemicu=round(t, 2), durasi=round(d, 2), fs='|'.join(str(round(float(f) * 1.75)) for f in str(fs).split('|')), **k)
pil = lambda teks, warna, t: dict(teks=teks, warna=warna, pemicu=t)
G = lambda pin, t, **k: dict(penanda=pin, pemicu=round(t, 2), **k)
peta = lambda p, z=15, *g: dict(lon=p[0], lat=p[1], zoom=z, gumpalan=list(g))

tt = lambda k, x=0: T0[NO[k]] + x; ujung = lambda k, x=0: T0[NO[k]] + l(k) + x; RUTE = []
GK = [dict(zoom=[1.04, 1.26], geser=[.07, 0], kuat=1.5), dict(zoom=[1.28, 1.05], geser=[-.08, 0], kuat=1.5), dict(zoom=[1.05, 1.24], geser=[-.07, .03], kuat=1.5), dict(zoom=[1.26, 1.05], geser=[.08, 0], kuat=1.5)]; NK = [0]
def gkartu(): NK[0] += 1; return GK[(NK[0] - 1) % 4]      # gerak foto di kartu, bergantian: masuk, keluar, geser kiri, geser kanan
def benda(n, t, sampai, x=540, y=770, lebar=600, rot=-.03, ketuk=()):      # benda 3D di atas peta (poster tanpa latar)
    return dict(jenis='poster', pemicu=round(t, 2), durasi=round(sampai - t, 2), kecil=99, sinar=False, y=960, baris=[], gambar_isi=[dict(gambar=foto(n + '_stiker.png'), x=x - 540, y=y - 960, lebar=lebar, rot=rot, tunda=.02, **({'ketuk': [round(v, 2) for v in ketuk]} if ketuk else {}))])
def kf(n, t, judul, kr, w=960, h=620, x=540, y=800, rot=-.02, **k): return dict(gerak3d=gkartu(), gambar=foto(n + '.jpg'), masuk='impak', pemicu=round(t, 2), judul=judul, kredit='FOTO: ' + kr, x=x, y=y, w=w, h=h, rot=rot, **k)      # foto asli dari kampungnya
def susun(t, sampai, *isi): return dict(jenis='susun', pemicu=round(t, 2), durasi=round(sampai - t, 2), isi=list(isi))
def layar(n, t, sampai, pin, kr, **k): return dict(jenis='layar', gambar=foto(n + '.jpg'), pemicu=round(t, 2), durasi=round(sampai - t, 2), penanda=pin, kredit=kr, **k)

def kartu(t, sampai, nomor, warna, nama, lokasi, baris, cepat=1.8, y=1150): return dict(info(t, sampai, cepat=cepat, nomor=nomor, warna=warna, nama=nama, lokasi=lokasi, baris=[dict(ikon=i, teks=b) for i, b in baris]), y=y)
def garis_(k, titik, t, d, warna='#fff06a', lebar=10, **q):
    a = max(i for i in range(len(L)) if T0[i] <= t + 1e-6); RUTE.append(dict(titik=titik, warna=warna, terang=4.0, lebar=lebar, naik=.06, kepala_naik=.06, adegan=a, pemicu=round(t - T0[a], 3), durasi=round(d, 3), **q))
DN = lambda km, mulai, sampai: dict(mulai=round(mulai, 2), sampai=round(sampai, 2), r_km=round(.129 * km, 3), bidang_km=round(.0227 * km, 3))      # denyut persis Wonogiri
HIJAU = ['#5fae7c', '#3f8f63', '#23694a', '#124a35']
R0 = R_('bandung2'); IX = min(range(len(R0)), key=lambda k: math.dist(R0[k], KELUAR)); BD = R0[:IX + 1]; EK = R_('ekor'); PANJ = panjang(BD); PEK = panjang(EK)
from scipy.interpolate import PchipInterpolator as PC_
def kumulatif(G):
    q = [0]; [q.append(q[-1] + math.hypot((b[0] - a[0]) * 110.3, (b[1] - a[1]) * 110.6)) for a, b in zip(G, G[1:])]; return q
def pada(G, Q, km):
    import bisect; km = max(0, min(Q[-1], km)); i = max(1, min(len(Q) - 1, bisect.bisect_left(Q, km))); k = (km - Q[i - 1]) / ((Q[i] - Q[i - 1]) or 1); return [G[i - 1][0] + (G[i][0] - G[i - 1][0]) * k, G[i - 1][1] + (G[i][1] - G[i - 1][1]) * k]
QB = kumulatif(BD); km_ke = lambda p: QB[min(range(len(BD)), key=lambda k: math.dist(BD[k], p))]
def susur(G, kunci_km, bidikan, halus_km=9, depan=0, n=900):
    """garis dan kamera berjalan bersama, terkunci ke suara. kunci_km: [(detik, km)], bidikan: [(detik, jarak, miring, arah, off)]"""
    Q = kumulatif(G); t0, t1 = kunci_km[0][0], kunci_km[-1][0]; K = lambda t: Q[-1] * ios(max(0, min(1, (t - t0) / (t1 - t0))))      # sama dengan mesin: inOutSine menurut jarak
    garis_('x', [[round(v, 6) for v in pada(G, Q, Q[-1] * i / n)] for i in range(n + 1)], t0, t1 - t0)
    W = [q[0] for q in bidikan]; F = [PC_(W, [(math.log(q[k]) if k == 1 else q[k]) for q in bidikan]) for k in (1, 2, 3, 4)]; m = max(8, round((W[-1] - W[0]) / .12))
    for i in range(m + 1):
        t = W[0] + (W[-1] - W[0]) * i / m; km = float(K(max(t0, min(t1, t)))); r = min(halus_km, km, Q[-1] - km); P = [pada(G, Q, km + r * (j / 6)) for j in range(-6, 7)]
        kunci(t, [sum(p[0] for p in P) / 13, sum(p[1] for p in P) / 13], math.exp(float(F[0](t))), float(F[1](t)), float(F[2](t)), off=float(F[3](t)))
    return lambda km: next(t0 + (t1 - t0) * i / 2000 for i in range(2001) if float(K(t0 + (t1 - t0) * i / 2000)) >= km - .05)
FB = 'Komentar di Facebook Radar Pekalongan'
def kom(teks, t, sampai, tgl, sorot=(), y=1180, warna='biru', rot=-.012, w=960, fs=44, **k): return dict(jenis='ulasan', komentar=True, nama='Warga', waktu=tgl, sumber=FB, teks=teks, pemicu=round(t, 2), durasi=round(sampai - t, 2), y=y, w=w, fs=fs, rot=rot, warna=warna, ekor=False, isi=[dict(teks=a, pemicu=round(b, 2)) for a, b in sorot], **k)
WIB = {'BANDUNG': (ASAL['bandung'], 'oranye'), 'SUMEDANG': ([107.9201, -6.8603], 'ungu'), 'CIREBON': ([108.5541, -6.7752], 'biru'), 'BREBES': ([109.0402, -6.8988], 'tosca'), 'TEGAL': ([109.1293, -6.9350], 'merah'), 'PEMALANG': ([109.3910, -6.9338], 'emas'), 'BEKASI': (ASAL['bekasi'], 'emas')}
# ================ 1. poster logo, lalu peta menyala dengan pin dan foto asli
w1, w2, w3, w4, w5 = tk('ikhtisar', 'lima', 1.7), tk('ikhtisar', 'gratis,', 2.8), tk('ikhtisar', 'festival', 4.8), tk('ikhtisar', 'doro,', 5.8), tk('ikhtisar', 'selasa,', 6.3); T = l('ikhtisar')
s('ikhtisar').update(judul=None, radar=False, wilayah_pemicu=1.25, label_wilayah_pemicu=99, pil=[], peta=peta(TENGAH, 9, G('BEKASI', 1.05), G('BANDUNG', 1.25), G('CIREBON', 1.45), G('DORO', 1.75, label=False, denyut=DN(36, w3 + 1.0, w5 + .9))),
  popup=[dict(jenis='poster', pemicu=-1.25, durasi=round(1.7 + .75, 2), kecil=1.7, y=1255, y_kecil=1000, skala_kecil=.3, lencana='BUAT WARGI JABAR', baris=[dict(teks='5.000', warna='krem', fs=250), dict(teks='DURIAN', warna='oranye', fs=215), dict(teks='GRATIS!', warna='merah', fs=250)], gambar_isi=[]),
    benda('logo', -1.2, T - .05, y=370, lebar=880), dict(jenis='gelembung', gambar='foto/h_durian.jpg', penanda='DORO', pemicu=2.1, durasi=round(w3 - .6 - 2.1, 2), dx=-30, dy=-265, r=92, warna='merah', nama='DORO'),
    stiker('5.000 DURIAN', w1, w2 - w1 - .1, x=540, y=1350, fs=70, warna='kuning', rot=-.03), stiker('GRATIS!', w2, w3 - w2 - .05, x=540, y=1335, fs=100, warna='merah', rot=.03),
    stiker('SELASA|5 JANUARI', w5 - .05, T - w5 - .05, x=540, y=1345, fs='42|72', warna='krem|kuning', rot=-.03, geser=dict(t=.97, dx=-272, dy=4, skala=.66)),
    stiker('2027', w5 + .70, T - w5 - .80, x=706, y=1350, fs=98.3, warna='merah', rot=-.05, masuk='jleb', jatuh=.22)])      # tahun jatuh menghantam tepat di belakang JANUARI, mendarat pas kata "Januari"
# ================ 2. hook: komentar asli, lalu layar terbelah
b1, b2, b3, b4 = tk('hook', 'di', .9), tk('hook', 'jam', 1.6), tk('hook', 'baginya', 2.3), tk('hook', 'sini,', 3.5); T = l('hook'); MEND = round(tt('hook', b4) + 1.5, 2)
s('hook').update(judul=None, pil=[], peta=peta(DORO, 15),
  popup=[dict(jenis='belah', gambar='foto/pikap_stiker.png', pemicu=0.0, masuk='lingkaran', iris=round(b4 - .08, 2), sudut=-14, tengah=.55, zoom=1.0,
      poster=dict(sinar_warna=['#ffcf4a', '#f2651f', '#8f1410', 'rgba(120,14,8,0.42)'], y=960, teks_y=-735, baris=[dict(teks='PADA NANYA', warna='krem', fs=150, tunda=.1)], gambar_isi=[dict(gambar='foto/pikap_stiker.png', x=0, y=620, lebar=700, rot=0.0, tunda=.05)])),
    kom('iki tempate nengdi...', b1 - .15, b4 - .1, '25 Desember 2026', y=505, warna='merah', rot=-.03, fs=54, w=860, x=500), kom('Mulai ne jam piro ki', b2 - .15, b4 - .1, '23 Desember 2026', y=765, warna='biru', rot=.02, fs=54, w=860, x=585),
    kom('5000 durian gratis.. Proses pembagiane gmn.. ANTRI 1-1.. Apa di taruh di tengah2.. Trs tunggu aba2.. Serbu..', b3 - .15, b4 - .1, '23 Desember 2026', y=1165, warna='hijau', rot=-.015, fs=46, w=960)])
# ================ 3. di mana
w1, w2, w3, w4 = tk('lokasi', 'doro,', 1.6), tk('lokasi', 'pekalongan,', 2.6), tk('lokasi', 'tengah.', 3.4), tk('lokasi', 'tepatnya', 3.9); T = l('lokasi'); TL = MEND - tt('lokasi')
s('lokasi').update(judul='DORO, PEKALONGAN', judul_pemicu=round(w1 - .1, 2), pil=[pil('HALAMAN KANTOR KECAMATAN DORO', 'hijau', round(w4 + .3, 2))], peta=peta(DORO, 15, G('DORO', max(.05, TL - .3), label=False, denyut=DN(2.6, max(.05, TL - .33), T - .9))),
  popup=[kom('Lokasine tenpundi ngeh🙌', .1, w1 + .55, '23 Desember 2026', y=1330, warna='ungu', fs=54, w=860), stiker('JAWA TENGAH', w3 - .5, w4 - w3 + .55, x=540, y=1330, fs=66, warna='krem', rot=-.03)])
# ================ 4. rute: kamera terbang mengikuti ujung garis
r0, r1, r2, r3, r4, r5, r6 = tk('rute', 'bandung', 1.3), tk('rute', 'cisumdawu,', 2.3), tk('rute', 'trans', 3.6), tk('rute', 'cirebon,', 4.7), tk('rute', 'pemalang,', 6.6), tk('rute', 'exit', 7.9), tk('rute', 'bojong.', 9.4); T = l('rute')
TR0 = tt('rute', r0 - .15); KMC, KMP = km_ke(WIB['CIREBON'][0]), km_ke(WIB['PEMALANG'][0]); TX = tt('rute', r5 + .45)
def rute_utama():
    A0 = ARAH['v']; B0 = rumpang(A0, 52); a, b = ujung('lokasi', -.85), TR0; n = round((b - a) / .08)
    for i in range(n + 1): w = i / n; h = hl(w); j = hl((w - .28) / .44); kunci(a + (b - a) * w, [lem(DORO[0], BD[0][0], j), lem(DORO[1], BD[0][1], j)], math.exp(lem(math.log(2.5), math.log(46), h) + math.log(520 / math.sqrt(2.5 * 46)) * math.sin(math.pi * w) ** 1.3), lem(49, 50, h) - 22 * math.sin(math.pi * w), lem(A0, B0, h), off=lem(OP, -.02, h))
    return susur(BD, [(TR0, 0), (TX, PANJ)], [(TR0, 46, 50, B0, -.02), (TR0 + 1.1, 74, 57, B0 + 8, .0), (tt('rute', r3), 90, 58, B0 + 18, .0), (tt('rute', r4), 82, 58, B0 + 34, .0), (TX, 15, 55, B0 + 30, OP)])
# ================ kamera sampai rute (dipakai menentukan kapan pin menancap)
def ke(p, q, t0, t1, d0, d1, m0, m1, a1, off0, off1):
    a0 = ARAH['v']; n = max(8, round((t1 - t0) / .1))
    for i in range(n + 1): w = i / n; h = hl(w); j = hl(w / .6) if d1 < d0 / 3 else hl((w - .4) / .6) if d1 > d0 * 3 else h; kunci(t0 + (t1 - t0) * w, [lem(p[0], q[0], j), lem(p[1], q[1], j)], math.exp(lem(math.log(d0), math.log(d1), h)), lem(m0, m1, h), lem(a0, a1, h), off=lem(off0, off1, h))
Z1, Z2, Z3 = tt('ikhtisar', w3 - .55), tt('ikhtisar', w3 + 1.35), tt('ikhtisar', w5 + .75)
kunci(0, TENGAH, 1500, 10, -24); kunci(tt('ikhtisar', 1.5), TENGAH, LEBAR, 40, -8, 'inOutCubic'); kunci(Z1, TENGAH, LEBAR - 90, 46, 6, 'inOutSine')
ke(TENGAH, DORO, Z1, Z2, LEBAR - 90, 40, 46, 69, 165, 0, .11); kunci(Z3, DORO, 33, 70, 192, 'inOutSine', off=.11); ke(DORO, TENGAH, Z3, tt('hook', .45), 33, LEBAR - 60, 70, 34, 356, .11, 0)
IR = tt('hook', b4 - .08); kunci(tt('hook', .47), DORO, 60, 36, -58, 'lin', fov=58); kunci(IR, DORO, 46, 38, -48, fov=58); kunci(MEND - .3, DORO, 3.6, 49, -7, 'inCubic', fov=60); kunci(MEND, DORO, 2.6, 50, 0, 'outCubic')
putar(tt('lokasi', max(.3, TL + .1)), DORO, 5, d=2.6, m=50, ease='outCubic'); putar(ujung('lokasi', -.87), DORO, 24, d=2.5, m=49); LEWAT = rute_utama()
pin_r = [(n, round(LEWAT(km_ke(WIB[n][0])) - tt('rute') - .12, 2)) for n in ('CIREBON', 'BREBES', 'TEGAL', 'PEMALANG')]; print('pin lewat', pin_r, 'suara', r3, r4, 'exit', round(TX - tt('rute'), 2))
s('rute').update(judul='LEWAT MANA?', judul_pemicu=.15, pil=[dict(pil('TOL CISUMDAWU', 'oranye', round(r1 - .1, 2)), sampai=round(r2 - .15, 2)), dict(pil('TOL TRANS JAWA', 'biru', round(r2 - .1, 2)), sampai=round(r5 - .1, 2)), pil('KELUAR DI EXIT TOL PEKALONGAN', 'hijau', round(r5, 2))], peta=peta((108.4, -6.8), 11, G('BANDUNG', max(.1, r0 - .35)), *[G(n, t) for n, t in pin_r], G('EXIT PEKALONGAN', TX - tt('rute') - .3, denyut=DN(14, TX - tt('rute') - .33, T + .1))),
  popup=[stiker('YANG DI BOJONG!', r6 - .35, T - r6 + .3, x=540, y=1160, fs=66, warna='kuning', rot=-.03)])
# ================ 5. lanjut ke Doro
w3, w5, w4 = tk('keluar', 'kedungwuni,', 1.0), tk('keluar', 'tujuh', 2.0), tk('keluar', 'doro!', 3.7); T = l('keluar'); TB_ = tt('keluar', .1); TD = tt('keluar', max(w4 - .1, 3.2)); A1 = ARAH['v']; putar(TB_, KELUAR, 5, d=13.5, m=56); A1 = ARAH['v']; QE = kumulatif(EK)
KD = min(range(len(EK)), key=lambda k: math.dist(EK[k], [109.6480, -6.9690])); LW2 = susur(EK, [(TB_, 0), (TD, PEK)], [(TB_, 13.5, 56, A1, OP), (tt('keluar', w3 + .35), 11.5, 60, A1 + 22, 0), (TD, 3.0, 57, A1 + 50, OP)], halus_km=1.6, n=500)
s('keluar').update(judul='LANJUT KE DORO', judul_pemicu=.1, pil=[dict(pil('LEWAT KEDUNGWUNI · ±17 KM', 'oranye', round(w3, 2)), sampai=round(TD - tt('keluar') + .05, 2))], peta=peta(KELUAR, 13, G('KEDUNGWUNI', LW2(QE[KD]) - tt('keluar') - .12), G('DORO', TD - tt('keluar') - .3, denyut=DN(2.7, TD - tt('keluar') - .33, T + .5))),
  popup=[stiker('SAMPAI!', TD - tt('keluar') + .1, T - (TD - tt('keluar')) + .2, x=540, y=1160, fs=104, warna='kuning', rot=-.04)])
# ================ 6. berapa lama
w1, w1b, w1c, w2, w3 = tk('waktu', 'bandung', .3), tk('waktu', 'cirebon', 2.2), tk('waktu', 'bekasi', 3.8), tk('waktu', 'dini', 7.0), tk('waktu', 'nginep', 8.0); T = l('waktu')
s('waktu').update(judul='BERAPA LAMA?', judul_pemicu=.2, pil=[], peta=peta(DORO, 15, G('DORO', .1, label=False)),
  popup=[stiker('BERANGKAT|DINI HARI!', w2 - .05, T - w2 - .45, x=540, y=615, fs='40|70', warna='krem|merah', rot=.03)],
  info=[kartu(w1 + .1, T - .4, 1, 'oranye', 'Dari Bandung', '±280 km lewat tol Cisumdawu dan Trans Jawa', [('jam', '±4 jam, belum macet')], y=760), kartu(w1b - .1, T - .35, 2, 'biru', 'Dari Cirebon', '±150 km lewat tol Trans Jawa', [('jam', '±2,5 jam, belum macet')], y=1000), kartu(w1c - .1, T - .3, 3, 'merah', 'Dari Bekasi', '±340 km lewat tol Trans Jawa', [('jam', '±4,5 jam, belum macet')], y=1240)])
# ================ 7. jam berapa, acaranya apa
w1, w2, w3, w4 = tk('acara', 'sembilan', 2.0), tk('acara', 'empat', 3.0), tk('acara', 'sebelas', 5.4), tk('acara', 'kontes', 8.0); T = l('acara')
s('acara').update(judul=None, pil=[], peta=peta(DORO, 15, G('DORO', .1, label=False)),
  popup=[kom('Mulai jam berapa', .1, w1 - .15, '23 Desember 2026', y=960, warna='biru', fs=58, w=820), stiker('JAM 9 PAGI', w1 - .1, w2 - w1 + .05, x=540, y=960, fs=100, warna='kuning', rot=-.03),
    benda('gunungan', w2 + .05, w4 - .2, y=800, lebar=800), stiker('14 DESA', w2 + .1, w3 - w2 - .2, x=540, y=300, fs=92, warna='krem', rot=-.03), stiker('11 GUNUNGAN|DURIAN!', w3 - .05, w4 - w3 - .1, x=540, y=300, fs='58|92', warna='krem|kuning', rot=.02),
    layar('h_panitia', w4 - .25, T - .35, 'DORO', 'FOTO: METRO PEKALONGAN · DORO, 2024', fokus=[.5, .5], kuat=1.2), stiker('KONTES|DURIAN LOKAL', w4 + .05, T - w4 - .45, x=540, y=1330, fs='54|76', warna='krem|kuning', rot=-.03)])
# ================ 8. cara bagi
w1, w2, w3, w4 = tk('cara', 'dipecah', 1.9), tk('cara', 'pesan', 4.3), tk('cara', 'satu', 5.5), tk('cara', 'nggak', 7.0, 1); T = l('cara')
s('cara').update(judul=None, pil=[], peta=peta(DORO, 15, G('DORO', .1, label=False)),
  popup=[kom('Di bagikan apa di suruh berebut di tumpukan duren yg menggunung', .1, w1 - .1, '23 Desember 2026', y=960, warna='oranye', fs=48, w=920), susun(w1 - .05, w2 - .05, kf('a_rapat', w1 - .05, 'RAPAT PANITIA, DESEMBER 2026', 'HUMAS KAB. PEKALONGAN', warna='hijau')), stiker('DIPECAH|BEBERAPA TITIK', w1 + .3, w2 - w1 - .45, x=540, y=1260, fs='54|72', warna='krem|kuning', rot=-.03),
    layar('h_durian', w2 - .1, T - .35, 'DORO', 'FOTO: METRO PEKALONGAN · DORO, 2024', fokus=[.5, .5], kuat=1.2), stiker('SATU ATAU DUA|SAJA CUKUP!', w3 - .05, w4 - w3 - .05, x=540, y=1330, fs='60|80', warna='krem|kuning', rot=-.03), stiker('NGGAK USAH|REBUTAN!', w4, T - w4 - .4, x=540, y=1330, fs='54|84', warna='krem|merah', rot=.03)])
# ================ 9. cerita warga
w1, w2, w3, w4 = tk('cerita', 'tiket,', 3.6), tk('cerita', 'kehabisan,', 6.0), tk('cerita', 'kajen', 8.0), tk('cerita', 'hampir', 11.0); T = l('cerita'); k1, k2, k3 = tk('cerita', 'ada', 2.6), tk('cerita', 'ada', 5.2, 1), tk('cerita', 'yang', 7.4, 3)
s('cerita').update(judul='CERITA YANG PERNAH IKUT', judul_pemicu=.2, judul_y=258, pil=[], peta=peta(DORO, 15, G('DORO', .1, label=False)),
  popup=[kom('Tahun yg lalu saya ikut di doro bayar tiket 10rb, giliran pembagian pada rebutan', k1 - .15, k2 - .15, '24 Desember 2026', [('bayar tiket 10rb', w1 - .3), ('pada rebutan', w1 + .5)], y=900, warna='biru', fs=54),
    kom('ternyata durian habis tinggal bambu" penyangga dan hanya bisa gigit jari😎😎', k2 - .05, k3 - .15, '24 Desember 2026', [('durian habis', w2 - .2), ('tinggal bambu" penyangga', w2 + .4)], y=900, warna='hijau', fs=54, rot=.012),
    susun(k3 - .05, T - .35, kf('a_kajen', k3 - .05, 'FESTIVAL DI KAJEN, 14 JANUARI 2024', 'ROBBY BERNARDI/DETIKJATENG', w=980, h=600, y=690, warna='merah')), kom('Saya kira bakalan tertib. Ternyata hampir mau mati.', w3 + .5, T - .35, '23 Desember 2026', [('Ternyata hampir mau mati.', w4 - .35)], y=1240, warna='merah', fs=54)])
# ================ 10. jadi gimana
w1, w2, w3, w4 = tk('aman', 'anak,', 1.0), tk('aman', 'copet,', 1.9), tk('aman', 'mundur', 4.0), tk('aman', 'mending', 6.0); T = l('aman')
s('aman').update(judul='BIAR SEMUA SELAMAT', judul_pemicu=.2, judul_y=258, pil=[], peta=peta(DORO, 15, G('DORO', .1, label=False)),
  popup=[dict(jenis='cek', judul='PEGANG INI DULU', pemicu=.25, durasi=round(w4 - .55, 2), y=820, isi=[dict(teks='Gandeng anak terus', pemicu=round(w1 - .1, 2)), dict(teks='Awas copet', pemicu=round(w2 - .1, 2)), dict(teks='Desak-desakan? Mundur!', pemicu=round(w3 - .1, 2))]),
    kom('kalah duwit buat beli duren daripada anak istri ikut desak² an', w4 - .15, T - .35, '23 Desember 2026', [('kalah duwit buat beli duren', w4 + .1), ('daripada anak istri ikut desak² an', w4 + 1.7)], y=900, warna='emas', fs=58)])
# ================ 11. jujur
w1, w2, w4 = tk('jujur', 'bensinnya', 2.7), tk('jujur', 'pesta', 5.0), tk('jujur', 'pedagang', 6.9); T = l('jujur')
s('jujur').update(judul=None, pil=[], peta=peta(DORO, 15, G('DORO', .1, label=False)),
  popup=[stiker('JUJUR AJA...', .1, w1 - .35, x=540, y=300, fs=72, warna='krem', rot=-.03), stiker('BENSINNYA|LEBIH MAHAL!', w1 - .1, w2 - w1 - .1, x=540, y=300, fs='54|76', warna='krem|merah', rot=.03), benda('pikap', .3, w2 - .1, y=800, lebar=760),
    benda('gunungan', w2 - .05, w4 - .1, y=800, lebar=800), stiker('PESTA RAKYAT!', w2 - .05, w4 - w2 - .1, x=540, y=300, fs=72, warna='kuning', rot=-.03),
    susun(w4 - .05, T - .4, kf('a_kebun', w4 - .05, 'DURIAN LOKAL PEKALONGAN', 'ROBBY BERNARDI/DETIKJATENG', warna='emas')), stiker('BISA BORONG|DARI PEDAGANG LOKAL', w4 + .3, T - w4 - .75, x=540, y=1260, fs='56|56', warna='krem|kuning', rot=-.03)])
# ================ 12. ajak kirim, lalu tim mana
w1, w3, w4, w5 = tk('penutup', 'saudara', .6), tk('penutup', 'gas', 3.1), tk('penutup', 'beli', 4.0), tk('penutup', 'juru', 5.6); T = l('penutup'); EKOR = 3.5; kq = tk('penutup', 'kamu', 2.67)
s('penutup').update(judul='KAMU TIM MANA?', judul_pemicu=round(kq, 2), judul_y=300, pil=[], peta=peta(TENGAH, 9, G('BEKASI', .1, label=False), G('BANDUNG', .15, label=False), G('CIREBON', .2, label=False), G('DORO', .1, label=False)),
  popup=[benda('logo', .1, kq - .15, y=430, lebar=860), stiker('KIRIM KE SAUDARA|DAN TEMANMU!', .25, kq - .5, x=540, y=1310, fs='56|72', warna='krem|kuning', rot=-.03),
    dict(jenis='kipas', pemicu=round(kq - .05, 2), durasi=round(T - kq + .15, 2), y=930, catatan='FOTO: METRO PEKALONGAN · DETIKJATENG · ILUSTRASI AI', isi=[dict(gambar='foto/h_durian.jpg', judul='TIM GAS!', sub='5 Januari, jam 9 pagi', warna='hijau', fokus=[.5, .5], pemicu=round(w3 - .25, 2), cap='BERANGKAT!'), dict(gambar='foto/a_kebun.jpg', judul='TIM BELI AJA', sub='nggak pakai rebutan', warna='oranye', fokus=[.5, .5], pemicu=round(w4 - .25, 2), cap='SANTAI!'), dict(gambar='foto/pikap_kartu.jpg', judul='TIM JUKIR', sub='ada yang beneran nglamar, hehe', warna='biru', fokus=[.5, .5], pemicu=round(w5 - .25, 2), cap='CUAN!')])]
   + [dict(jenis='gelembung', gambar=f'foto/{n}.jpg', penanda='DORO', pemicu=round(T + .2 + .1 * i, 2), durasi=round(EKOR - .3 - .1 * i, 2), dx=dx, dy=dy, r=86, warna=w, nama=nm) for i, (n, dx, dy, w, nm) in enumerate((('h_durian', 60, -330, 'merah', 'DURIAN DORO'), ('h_panitia', -190, -300, 'oranye', 'WARGA DORO'), ('a_kebun', 20, 400, 'hijau', 'KEBUNNYA'), ('a_rapat', -240, 440, 'biru', 'PANITIANYA'), ('gunungan_kartu', -440, -330, 'emas', 'GUNUNGAN')))])
# ================ batas Jawa Barat di pembuka dan penutup
from shapely.geometry import shape as _sh
_p = _sh(json.load(open('data/area.geojson'))['features'][0]['geometry']); _p = _p if _p.geom_type == 'Polygon' else max(_p.geoms, key=lambda q: q.area); JB = jarang([[round(x, 5), round(y, 5)] for x, y, *_ in _p.simplify(.004).exterior.coords], 900)
garis_('jb', JB, tt('ikhtisar', 1.0), 1.2, warna='#5fe8ff', lebar=6, kepala=False, hilang=round(l('ikhtisar') - .5, 2)); garis_('jb', JB, tt('penutup', .7), 1.0, warna='#5fe8ff', lebar=6, kepala=False)
# ================ kamera sesudah tiba
putar(ujung('keluar', -.05), DORO, 14, d=3.0, m=58)
for i, (k, x, mr) in enumerate((('waktu', 7.5, 68), ('acara', 4.2, 63), ('cara', 8.5, 69), ('cerita', 4.6, 64), ('aman', 9.0, 69))): putar(ujung(k, -.05), DORO, 13, d=x, m=mr, off=.05)
putar(ujung('jujur', -.6), DORO, 13, d=5.0, m=65, off=.05); AK = ARAH['v']; AKHIR = (109.0, -6.95); ke(DORO, AKHIR, ujung('jujur', -.6), tt('penutup', 1.3), 5.0, 760, 65, 40, rumpang(AK, 338), .05, 0); kunci(ujung('penutup', EKOR), AKHIR, 690, 46, ARAH['v'] + 6, 'inOutSine')
for q in KAM:
    a = max(i for i in range(len(L)) if T0[i] <= q['t'] + 1e-6 or i == 0); t_ = q.pop('t'); S[a].setdefault('kamera3d', []).append(dict(pemicu=round(t_ - T0[a], 3), **q))
assert all(a.get('kamera3d') for a in S), [i for i, a in enumerate(S) if not a.get('kamera3d')]
for a in S:
    for q in list(a.get('popup') or []) + list(a.get('info') or []):
        if len(KATA) < len(VO): q['durasi'] = max(.5, q.get('durasi', 1))
        assert q.get('durasi', 1) > .3, (VO[S.index(a)][0], q.get('teks') or q.get('jenis'), q.get('durasi'))
        for k in [k for k, v in q.items() if v is None]: q.pop(k)
def nyala(a, t0, t1, kuat=1): return dict(adegan=NO[a], pemicu=round(t0, 2), durasi=round(t1 - t0, 2), kuat=kuat)
AREA = dict(berkas='data/area.geojson', jangkau=30, isi=[dict(nama='Pekalongan', warna='emas', asal=DORO, nyala=[nyala('ikhtisar', 1.6, l('ikhtisar') + .4, .5), nyala('hook', b4 - .1, l('hook') + l('lokasi') + .6, .6), nyala('rute', TX - tt('rute') - 1.2, l('rute') + l('keluar') + 1.2, .55), nyala('penutup', .9, l('penutup') + EKOR)])])
PN_ = lambda p, w, **k: dict(lonlat=p, warna=w, gumpal=.008, **k)
SB = dict(judul_video='Festival Durian Doro 2027', kredit='Citra: Esri · Peta: © OpenStreetMap, BPS/OCHA · Info: Pemkab & Radar Pekalongan, KFM · Foto: tertulis', label_wilayah='KAB. PEKALONGAN',
  kata_kunci=['Wargi', 'Jabar', 'lima', 'ribu', 'durian', 'gratis', 'Festival', 'Doro', 'Selasa', 'Januari', 'Pekalongan', 'halaman', 'sembilan', 'pagi', 'Empat', 'belas', 'desa', 'gunungan', 'sebelas', 'tol', 'Bekasi', 'Bandung', 'Cirebon', 'exit', 'Bojong', 'Kedungwuni', 'empat', 'jam', 'dini', 'nginep', 'dipecah', 'satu', 'dua', 'rebutan', 'Kajen', 'ricuh', 'jebol', 'anak', 'HP', 'durinya', 'bensinnya', 'pesta', 'Pedagang', 'Kirim', 'saudara', 'teman', 'kota'],
  jeda_antar_adegan=JEDA, ekor=EKOR, peta=dict(mosaic=['mosaic_esri_z8.jpg', 'mosaic_esri_z10.jpg'], rinci=['rinci/cisumdawu.jpg', 'rinci/pantura.jpg', 'rinci/selatan.jpg', 'rinci/koridor.jpg', 'rinci/doro.jpg'], jalan_putih=True, jalan_luas=dict(dekat=11, jauh=7, jarak=400), area=AREA, wilayah='data/kab.json', kamera=dict(lon=TENGAH[0], lat=TENGAH[1], zoom=9),
    penanda={'DORO': PN_(DORO, 'merah'), **{n: PN_(p, w) for n, (p, w) in WIB.items()}, 'EXIT PEKALONGAN': PN_(KELUAR, 'hijau'), 'KEDUNGWUNI': PN_([109.6480, -6.9690], 'ungu')}, rute=RUTE, model=[]),
  **{'3d': dict(acuan='jelajah_menyala', cta_durasi=round(EKOR - .1, 2), bangunan_pusat=DORO, mendarat_t=MEND, logo_akun=True, kabut_rapat=.00016, pin_sembunyi_dekat=0, pin_maks=120, osm_zoom=11, jenis_isi='kalender', relief=4.2, nyata=True, grid_dekat=1400, dem_zoom_dekat=10, peningkatan=['kabut_rapat', 'pin_sembunyi_dekat', 'osm_zoom', 'pin_maks', 'nyata', 'relief', 'grid_dekat', 'dem_zoom_dekat'])}, adegan=S)
json.dump(SB, open('storyboard.json', 'w'), ensure_ascii=False, indent=1); print('adegan', len(S), 'durasi %.1f' % (T0[-1] + l('penutup') + EKOR), 'mendarat', MEND)
