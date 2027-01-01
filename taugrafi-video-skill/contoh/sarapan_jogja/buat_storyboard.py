"""Tes gaya 16 Jelajah Hajatan: 5 titik sarapan pagi di Yogyakarta. Alat bantu kamera dari contoh/festival_doro.  python3 buat_sb.py"""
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

TENGAH = (110.402, -7.785)
R_ = lambda a, b: json.load(open(f'data/rute_{a}_{b}.json'))['routes'][0]['geometry']['coordinates']
S = [dict(vo=vo, wav=f'vo/{i}_{k}.wav', kartu=None, radar=False) for i, (k, vo) in enumerate(VO)]; L = [dur(i, k) + JEDA for i, (k, _) in enumerate(VO)]
T0 = [JEDA]; [T0.append(T0[-1] + x) for x in L[:-1]]; s = lambda k: S[NO[k]]; l = lambda k: L[NO[k]]; foto = lambda n: 'foto/' + n
KAM = []; DP, MP, OP = 2.2, 60, .128; ARAH = {'v': 0}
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
def kf(n, t, judul, kr, w=960, h=620, x=540, y=800, rot=-.02, **k): return dict(gerak3d=dict(zoom=[1.0, 1.07], geser=[0, 0], kuat=1.0) if n == 'a_lindu' else gkartu(), gambar=foto(n + '.jpg'), masuk='impak', pemicu=round(t, 2), judul=judul, kredit='FOTO: ' + kr, x=x, y=y, w=w, h=h, rot=rot, **k)      # foto asli dari kampungnya
def susun(t, sampai, *isi): return dict(jenis='susun', pemicu=round(t, 2), durasi=round(sampai - t, 2), isi=list(isi))
def layar(n, t, sampai, pin, kr, **k): return dict(jenis='layar', gambar=foto(n + '.jpg'), pemicu=round(t, 2), durasi=round(sampai - t, 2), penanda=pin, kredit=kr, **k)

def kartu(t, sampai, nomor, warna, nama, lokasi, baris, cepat=1.8, y=1150): return dict(info(t, sampai, cepat=cepat, nomor=nomor, warna=warna, nama=nama, lokasi=lokasi, baris=[dict(ikon=i, teks=b) for i, b in baris]), y=y)
def garis_(k, titik, t, d, warna='#fff06a', lebar=10, **q):
    a = max(i for i in range(len(L)) if T0[i] <= t + 1e-6); RUTE.append(dict(titik=titik, warna=warna, terang=4.0, lebar=lebar, naik=.06, kepala_naik=.06, adegan=a, pemicu=round(t - T0[a], 3), durasi=round(d, 3), **q))
DN = lambda km, mulai, sampai: dict(mulai=round(mulai, 2), sampai=round(sampai, 2), r_km=round(.129 * km, 3), bidang_km=round(.0227 * km, 3))      # denyut persis Wonogiri
from scipy.interpolate import PchipInterpolator as PC_
def kumulatif(G):
    q = [0]; [q.append(q[-1] + math.hypot((b[0] - a[0]) * 110.3, (b[1] - a[1]) * 110.6)) for a, b in zip(G, G[1:])]; return q
def pada(G, Q, km):
    import bisect; km = max(0, min(Q[-1], km)); i = max(1, min(len(Q) - 1, bisect.bisect_left(Q, km))); k = (km - Q[i - 1]) / ((Q[i] - Q[i - 1]) or 1); return [G[i - 1][0] + (G[i][0] - G[i - 1][0]) * k, G[i - 1][1] + (G[i][1] - G[i - 1][1]) * k]
def susur(G, kunci_km, bidikan, halus_km=9, depan=0, n=900):
    """garis dan kamera berjalan bersama, terkunci ke suara. kunci_km: [(detik, km)], bidikan: [(detik, jarak, miring, arah, off)]"""
    Q = kumulatif(G); t0, t1 = kunci_km[0][0], kunci_km[-1][0]; K = lambda t: Q[-1] * ios(max(0, min(1, (t - t0) / (t1 - t0))))      # sama dengan mesin: inOutSine menurut jarak
    garis_('x', [[round(v, 6) for v in pada(G, Q, Q[-1] * i / n)] for i in range(n + 1)], t0, t1 - t0)
    W = [q[0] for q in bidikan]; F = [PC_(W, [(math.log(q[k]) if k == 1 else q[k]) for q in bidikan]) for k in (1, 2, 3, 4)]; m = max(8, round((W[-1] - W[0]) / .12))
    for i in range(m + 1):
        t = W[0] + (W[-1] - W[0]) * i / m; km = float(K(max(t0, min(t1, t)))); r = min(halus_km, km, Q[-1] - km); P = [pada(G, Q, km + r * (j / 6)) for j in range(-6, 7)]
        kunci(t, [sum(p[0] for p in P) / 13, sum(p[1] for p in P) / 13], math.exp(float(F[0](t))), float(F[1](t)), float(F[2](t)), off=float(F[3](t)))
    return lambda km: next(t0 + (t1 - t0) * i / 2000 for i in range(2001) if float(K(t0 + (t1 - t0) * i / 2000)) >= km - .05)
def ke(p, q, t0, t1, d0, d1, m0, m1, a1, off0, off1):
    a0 = ARAH['v']; n = max(8, round((t1 - t0) / .1))
    for i in range(n + 1): w = i / n; h = hl(w); j = hl(w / .6) if d1 < d0 / 3 else hl((w - .4) / .6) if d1 > d0 * 3 else h; kunci(t0 + (t1 - t0) * w, [lem(p[0], q[0], j), lem(p[1], q[1], j)], math.exp(lem(math.log(d0), math.log(d1), h)), lem(m0, m1, h), lem(a0, a1, h), off=lem(off0, off1, h))

TITIK = {'satinem': ('LUPIS', [110.36335, -7.78306], 'merah'), 'lindu': ('GUDEG', [110.36420, -7.79168], 'oranye'), 'ngasem': ('PASAR', [110.36025, -7.80796], 'hijau'), 'sgpc': ('PECEL', [110.38492, -7.76670], 'biru'), 'katro': ('SOTO', [110.44696, -7.76094], 'ungu')}
U = list(TITIK); PIN = lambda k: TITIK[k][0]; XY = lambda k: TITIK[k][1]; DK = .23; EKOR = 3.5
PUSAT = (110.392, -7.782)
# ================ 1. pembuka: poster, "05.30" jleb, lima pin jatuh beruntun menghadap Merapi
w1, w2 = tk('ikhtisar', 'pojokan', 1.4), tk('ikhtisar', 'sudah', 2.4); T = l('ikhtisar')
s('ikhtisar').update(judul=None, radar=False, wilayah_pemicu=1.1, label_wilayah_pemicu=99, pil=[], peta=peta(TENGAH, 11, *[G(PIN(k), 1.3 + .22 * i) for i, k in enumerate(U)]),
  popup=[dict(jenis='poster', pemicu=-1.25, durasi=2.45, kecil=1.7, y=960, y_kecil=700, skala_kecil=.3, lencana='BUKA DARI SUBUH', baris=[dict(teks='5 TITIK', warna='krem', fs=250), dict(teks='SARAPAN', warna='oranye', fs=215), dict(teks='DI JOGJA', warna='merah', fs=205)], gambar_isi=[]),
    stiker('05.30', 1.2, T - 1.3, x=540, y=330, fs=130, warna='merah', rot=-.05, masuk='jleb', jatuh=.22), stiker('SUDAH ADA|YANG ANTRE!', w2 - .05, T - w2 - .1, x=540, y=1350, fs='40|62', warna='krem|kuning', rot=-.03)])
kunci(0, TENGAH, 900, 8, -26); kunci(1.55, (110.398, -7.778), 34, 58, 8, 'outCubic', off=.04); kunci(ujung('ikhtisar', -.02), PUSAT, 19, 56, 66, 'inOutSine', off=-.02)
# ================ hook: layar terbelah, lalu lima pin lengkap
h1, h2, h3 = tk('hook', 'bukan,', 1.0), tk('hook', 'sarapan!', 2.0), tk('hook', 'nih,', 2.8); T = l('hook')
s('hook').update(judul=None, pil=[], peta=peta(TENGAH, 11, *[G(PIN(k), .1) for k in U]),
  popup=[dict(jenis='belah', gambar='foto/pecel_stiker.png', pemicu=0.0, masuk='lingkaran', iris=round(h3 - .08, 2), sudut=-14, tengah=.55, zoom=1.0,
      poster=dict(sinar_warna=['#ffcf4a', '#f2651f', '#8f1410', 'rgba(120,14,8,0.42)'], y=960, teks_y=-560, baris=[dict(teks='ANTRE BENSIN?', warna='krem', fs=128, tunda=.1), dict(teks='BUKAN...', warna='oranye', fs=100, tunda=round(h1, 2)), dict(teks='SARAPAN!', warna='merah', fs=190, tunda=round(h2 - .1, 2))], gambar_isi=[dict(gambar='foto/pecel_stiker.png', x=0, y=190, lebar=700, rot=0.0, tunda=.05)])),
    stiker('INI 5 TITIKNYA', h3 + .15, T - h3 - .3, x=540, y=1372, fs=62, warna='krem|kuning', rot=-.03)])
kunci(tt('hook', h3 - .1), PUSAT, 19, 56, 68, 'lin', off=-.02); kunci(ujung('hook', -.75), PUSAT, 17, 55, 86, 'inOutSine', off=-.02)
# ================ 2. lima tempat: terbang ikut garis rute, pin berdenyut (persis Wonogiri), baru foto dan kartu
ISI = {
 'satinem': ('a_satinem', 'LUPIS SIRAM GULA MERAH', 'MALIKPB / WIKIMEDIA COMMONS', 'Lupis Mbah Satinem', 'Jl. Bumijo, barat Tugu', [('jam', '05.30 sampai habis'), ('uang', '±Rp10.000 (2026)')], ('SENIN|LIBUR!', 'senin', 'krem|merah')),
 'lindu': ('a_lindu', 'MBAH LINDU SEMASA HIDUP', 'SINDONEWS, 2016', 'Gudeg Mbah Lindu', 'Jl. Sosrowijayan, dekat Malioboro', [('jam', 'Buka pagi, ±05.30'), ('uang', '±Rp20.000 (2026)')], ('DITERUSKAN|ANAK BUNGSUNYA', 'diteruskan', 'krem|kuning')),
 'ngasem': ('a_ngasem', 'GERBANG PASAR NGASEM', 'ADJI G RINEPTA / DETIKJOGJA', 'Pasar Ngasem', 'Jl. Polowijan, dekat Taman Sari', [('jam', '05.00–14.00'), ('uang', '3 tusuk Rp10.000 (2026)')], ('SATE KOYOR!', 'cobain', 'kuning')),
 'sgpc': ('a_sgpc', 'WARUNGNYA DI JALAN AGRO', 'AGUNG P / MOJOK.CO', 'SGPC Bu Wiryo', 'Jl. Agro, dekat UGM', [('jam', '06.30–20.00'), ('cek', 'Sego pecel')], ('SEJAK|1959', 'sejak', 'krem|kuning')),
 'katro': ('a_katro', 'SEPORSI SAOTO MBAH KATRO', 'BRIGITTA ADELIA / MOJOK.CO', 'Saoto Bathok Mbah Katro', 'Dekat Candi Sambisari, Kalasan', [('jam', '06.00–16.00'), ('uang', 'Rp7.000–9.000 (2026)')], ('MANGKOKNYA|BATOK KELAPA', 'mangkok', 'krem|kuning'))}
SUDUT = {'satinem': 128, 'lindu': 130, 'ngasem': 100, 'sgpc': 112, 'katro': 12}; LAMA = {'lindu': 1.7, 'ngasem': 1.8, 'sgpc': 2.6, 'katro': 2.7}
for n, k in enumerate(U):
    f, jd, kr, nama, lokasi, baris, (cap, kw, wc) = ISI[k]; T = l(k); akhir = ujung(k, -.8)
    if n == 0: tiba = tt(k, .75); ke(PUSAT, XY(k), ujung('hook', -.75), tiba, 17, DK, 55, MP, SUDUT[k] - 11, -.02, OP)
    else:
        a = U[n - 1]; R = R_(a, k); R = [XY(a)] + R[1:-1] + [XY(k)]; P = panjang(R); t0 = ujung(a, -.8); tiba = t0 + LAMA[k]; A0 = ARAH['v']; A1 = rumpang(A0, SUDUT[k] - 11); puncak = max(.9, P * .5)
        susur(R, [(t0, 0), (tiba, P)], [(t0, DK, MP, A0, OP), (t0 + (tiba - t0) * .5, puncak, 47, (A0 + A1) / 2, .02), (tiba, DK, MP, A1, OP)], halus_km=min(1.2, P * .2), n=400)
    putar(akhir, XY(k), 22, d=DK * 1.12, m=MP); q = tiba - tt(k); g = q + 1.95; w = max(g + .25, tk(k, kw, 4.0))
    s(k).update(judul=None, pil=[], peta=peta(XY(k), 15, G(PIN(k), q - .3, denyut=DN(DK, q - .33, T - .75))),
      popup=[stiker(nama.upper().replace(' MBAH', '|MBAH').replace(' BU ', '|BU ').replace('PASAR ', 'PASAR|'), max(.1, q - .55), g - max(.1, q - .55) - .22, x=540, y=430, fs='50|70', warna='krem|kuning', rot=-.03),
        susun(g, T - .85, kf(f, g, jd, kr, w=900, h=460, y=395, warna=TITIK[k][2])), stiker(cap, w, T - w - (.3 if k == 'satinem' else .95), x=540, y=708, fs=('25|37' if k in ('lindu', 'katro') else '32|47') if '|' in cap else 50, warna=wc, rot=.02)],
      info=[kartu(g + .15, T - .85, n + 1, TITIK[k][2], nama, lokasi, baris, y=1262)])
# ================ 3. penutup: naik, lima pin sekaligus, kamu tim mana
w1, w2, w3, w4 = tk('penutup', 'manis,', .7), tk('penutup', 'gudeg,', 1.5), tk('penutup', 'kuah?', 2.6), tk('penutup', 'simpan', 3.1); T = l('penutup')
ke(XY('katro'), PUSAT, ujung('katro', -.8), tt('penutup', 1.0), DK, 24, MP, 58, rumpang(ARAH['v'], 66), OP, .0); kunci(ujung('penutup', EKOR), PUSAT, 21, 58, ARAH['v'] + 14, 'inOutSine', off=.0)
s('penutup').update(judul='KAMU TIM MANA?', judul_pemicu=.1, judul_y=300, pil=[], peta=peta(TENGAH, 11, *[G(PIN(k), .1 + .05 * i, label=False) for i, k in enumerate(U)]),
  popup=[dict(jenis='kipas', pemicu=.15, durasi=round(T - .2, 2), y=930, catatan='FOTO: MALIKPB/COMMONS · SINDONEWS · MOJOK.CO', isi=[dict(gambar='foto/a_satinem.jpg', judul='TIM MANIS', sub='lupis Mbah Satinem', warna='merah', fokus=[.6, .5], pemicu=round(w1 - .25, 2), cap='LEGIT!'), dict(gambar='foto/k_gudeg.jpg', judul='TIM GUDEG', sub='Mbah Lindu', warna='oranye', fokus=[.5, .5], pemicu=round(w2 - .25, 2), cap='GURIH!'), dict(gambar='foto/a_katro.jpg', judul='TIM KUAH', sub='saoto Mbah Katro', warna='ungu', fokus=[.4, .5], pemicu=round(w3 - .25, 2), cap='SEGER!')])]
   + [dict(jenis='gelembung', gambar=f'foto/{ISI[k][0]}.jpg', penanda=PIN(k), pemicu=round(T + .2 + .1 * i, 2), durasi=round(EKOR - .3 - .1 * i, 2), dx=dx, dy=dy, r=84, warna=TITIK[k][2], nama=PIN(k)) for i, (k, dx, dy) in enumerate((('satinem', -60, -300), ('lindu', 20, 330), ('ngasem', 60, -330), ('sgpc', -60, -330), ('katro', 60, -300)))]
   + [dict(jenis='poster', pemicu=round(T + EKOR - .3, 2), durasi=.35, kecil=99, sinar=False, y=960, baris=[], gambar_isi=[])])      # poster kosong: kotak koordinat dan kompas tidak tampil, sama seperti video Doro
for q in KAM:
    a = max(i for i in range(len(L)) if T0[i] <= q['t'] + 1e-6 or i == 0); t_ = q.pop('t'); S[a].setdefault('kamera3d', []).append(dict(pemicu=round(t_ - T0[a], 3), **q))
assert all(a.get('kamera3d') for a in S), [i for i, a in enumerate(S) if not a.get('kamera3d')]
for a in S:
    for q in list(a.get('popup') or []) + list(a.get('info') or []):
        if len(KATA) < len(VO): q['durasi'] = max(.5, q.get('durasi', 1))
        assert q.get('durasi', 1) > .3, (VO[S.index(a)][0], q.get('teks') or q.get('jenis'), q.get('durasi'))
        for k in [k for k, v in q.items() if v is None]: q.pop(k)
def nyala(a, t0, t1, kuat=1): return dict(adegan=NO[a], pemicu=round(t0, 2), durasi=round(t1 - t0, 2), kuat=kuat)
AREA = dict(berkas='data/area.geojson', jangkau=12, isi=[dict(nama='Kota Yogyakarta', warna='emas', asal=[110.37, -7.80], nyala=[nyala('ikhtisar', 1.2, l('ikhtisar') + l('hook') + .6, .5), nyala('lindu', .2, 2.0, .3), nyala('penutup', .3, l('penutup') + EKOR, .5)])])
SB = dict(judul_video='5 Titik Sarapan Jogja', kredit='Citra: Esri · Peta: © OpenStreetMap · Info: Telkomsel, Mojok, detikJogja, GNFI · Foto: di kartu · Pecel: AI', label_wilayah='KOTA YOGYAKARTA',
  kata_kunci=['setengah', 'enam', 'antre', 'bensin', 'sarapan', 'lima', 'Lupis', 'Mbah', 'Satinem', 'Bumijo', 'sepuluh', 'ribuan', 'Senin', 'Gudeg', 'Lindu', 'Sosrowijayan', 'Malioboro', 'dua', 'puluh', 'Pasar', 'Ngasem', 'koyornya', 'SGPC', 'Wiryo', 'UGM', 'pecel', 'sembilan', 'tujuh', 'Saoto', 'Bathok', 'Katro', 'Sambisari', 'batok', 'manis', 'gudeg', 'kuah', 'Simpan'],
  jeda_antar_adegan=JEDA, ekor=EKOR, peta=dict(mosaic=['mosaic_esri_z8.jpg', 'mosaic_esri_z11.jpg'], rinci=['rinci/luas.jpg', 'rinci/kota.jpg', 'rinci/lindu.jpg', 'rinci/ngasem.jpg', 'rinci/sgpc.jpg', 'rinci/katro.jpg'], jalan_putih=True, jalan_luas=dict(dekat=11, jauh=7, jarak=400), area=AREA, wilayah='data/kab.json', kamera=dict(lon=TENGAH[0], lat=TENGAH[1], zoom=11),
    penanda={n: dict(lonlat=p, warna=w, gumpal=.008) for n, p, w in TITIK.values()}, rute=RUTE, model=[]),
  **{'3d': dict(acuan='jelajah_hajatan', cta_durasi=round(EKOR - .1, 2), bangunan_pusat=XY('ngasem'), mendarat_t=1.8, kota_dekat=[dict(nama=k, lon=XY(k)[0], lat=XY(k)[1]) for k in U])}, adegan=S)
json.dump(SB, open('storyboard.json', 'w'), ensure_ascii=False, indent=1); print('adegan', len(S), 'durasi %.1f' % (T0[-1] + l('penutup') + EKOR))
