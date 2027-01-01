"""Tarif parkir baru Kota Jogja, 1-1-2027: 106 jalan menyala di peta, kamera menjelaskan dari 600 m. Gaya 16 + kota 3D. Alat bantu kamera dari contoh/festival_doro.  python3 buat_sb.py"""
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
def kf(n, t, judul, kr, w=960, h=620, x=540, y=800, rot=-.02, **k): return dict(gerak3d=dict(zoom=[1.0, 1.07], geser=[0, 0], kuat=1.0) if n in ('a_mandala', 'a_tugu', 'a_kotabaru') else gkartu(), gambar=foto(n + '.jpg'), masuk='impak', pemicu=round(t, 2), judul=judul, kredit='FOTO: ' + kr, x=x, y=y, w=w, h=h, rot=rot, **k)      # foto asli dari kampungnya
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

# ================ data: 106 jalan (data/jalan.json dari susun_jalan.py) dan kawasannya
from bidik import layar as di_layar
JL = json.load(open('data/jalan.json')); CARI = {q['nama']: q for v in JL.values() for q in v}
TITIK = {'tugu': ('TUGU', [110.36707, -7.78286], 'merah'), 'kotabaru': ('KOTABARU', [110.3735, -7.7892], 'oranye'), 'titiknol': ('TITIK NOL', [110.36485, -7.80135], 'hijau'), 'mandala': ('MANDALA KRIDA', [110.3837, -7.7970], 'biru'), 'beteng': ('POJOK BETENG', [110.36895, -7.81435], 'ungu')}
WARNA = {'tugu': '#ff4b5c', 'kotabaru': '#ff9a2b', 'titiknol': '#35e07c', 'mandala': '#3f9bff', 'beteng': '#b06bff', 'tiga': '#ff6fd0'}; BANYAK = {'tugu': 18, 'kotabaru': 10, 'titiknol': 29, 'mandala': 12, 'beteng': 4, 'tiga': 33}
U = list(TITIK); PIN = lambda k: TITIK[k][0]; XY = lambda k: TITIK[k][1]; DK = .6; EKOR = 3.5; PUSAT = (110.375, -7.802)
def nyalakan(k, t, sebar, lama=.9, lebar=7, terang=3.0, warna=None, dari=None, hilang=None, halo=True):      # semua jalan satu kawasan digambar beruntun, yang dekat duluan
    c = dari or PUSAT; I = sorted(((min(math.hypot((p[0] - c[0]) * 110.3, (p[1] - c[1]) * 110.6) for p in g), g) for q in JL[k] for g in q['garis']), key=lambda x: x[0])
    for i, (r, g) in enumerate(I): garis_('x', g if math.dist(g[0], c) < math.dist(g[-1], c) else g[::-1], t + sebar * i / max(1, len(I) - 1), lama, warna=warna or WARNA[k], lebar=lebar, kepala=False, langkah=9, **({'hilang': hilang} if hilang else {}), **({} if halo else {'halo': False})); RUTE[-1]['terang'] = terang
def kam_di(t):      # kamera pada detik t, sama dengan web/kamera.js
    i = max([j for j, q in enumerate(KAM) if q['t'] <= t] or [0]); a = KAM[i]; b = KAM[min(i + 1, len(KAM) - 1)]; u = max(0, min(1, (t - a['t']) / ((b['t'] - a['t']) or 1))); u = ios(u) if b['ease'] == 'inOutSine' else 1 - (1 - u) ** 3 if b['ease'] == 'outCubic' else u
    return (lem(a['lon'], b['lon'], u), lem(a['lat'], b['lat'], u), math.exp(lem(math.log(a['jarak_km']), math.log(b['jarak_km']), u)), lem(a['miring'], b['miring'], u), lem(a['arah'], b['arah'], u), lem(a['off'], b['off'], u))
def titik2(g, m=10):
    for a, b in zip(g, g[1:]):
        n = max(1, round(math.hypot((b[0] - a[0]) * 110300, (b[1] - a[1]) * 110574) / m))
        for i in range(n): yield [a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n]
HINDAR = [(486, 985, 594, 1235)]      # pin; labelnya ditambah per kawasan di papan_jalan()
def papan_susun(daftar, akhir, pin=True, atas=642, bawah=1180, fs=34, T=(42, 70, 110, 150, 190), lama=99, longgar=False):
    """daftar: [(nama di JL, teks, detik muncul)] -> papan di titik jalan yang tidak tertutup foto, kartu, pin, tiang, atau papan lain selama kameranya bergerak"""
    isi, pakai = [], []; tabrak = lambda a, b, m=8: a[0] - m < b[2] and b[0] - m < a[2] and a[1] - m < b[3] and b[1] - m < a[3]
    kisi = [daftar[0][2] + x for x in (.06, .25, .45)] if not pin else [x for x in (min(d[2] for d in daftar) + .15 + .3 * i for i in range(40)) if x < akhir] + [akhir]
    for nama, teks, t in daftar:
        ak = min(akhir, t + lama) if pin else t + .8; hidup = [n for n, x in enumerate(kisi) if t <= x <= ak + .01]; cams = {n: KAMDI.setdefault(round(kisi[n], 3), None) or KAMDI.__setitem__(round(kisi[n], 3), kam_di(kisi[n])) or KAMDI[round(kisi[n], 3)] for n in hidup}; w = len(teks) * fs * .70 + fs * 2.9; h = fs * 1.72; baik = None
        for g in CARI[nama]['garis']:
            for p in titik2(g):
                S = {n: di_layar(p, c) for n, c in cams.items()}
                if any(s is None or not 45 < s[0] < 1035 or not atas + 60 < s[1] < bawah for s in S.values()): continue
                dx = max(0, 30 + w / 2 - min(s[0] for s in S.values())) - max(0, max(s[0] for s in S.values()) + w / 2 - 1050)
                if abs(dx) > w * .46: continue
                for tg in T:
                    R = {n: (s[0] + dx - w / 2, s[1] - tg - h, s[0] + dx + w / 2, s[1] - tg) for n, s in S.items()}; TI = {n: (s[0] - 6, s[1] - tg, s[0] + 6, s[1]) for n, s in S.items()}
                    if any(r[1] < atas for r in R.values()) or (pin and any(tabrak(r, q, 4) for q in HINDAR for r in [*R.values(), *([] if longgar and nama == daftar[-1][0] else TI.values())])): continue
                    if any(tabrak(R[n], R2[n]) or tabrak(TI[n], R2[n], 2) or tabrak(R[n], T2[n], 2) for R2, T2 in pakai for n in R if n in R2): continue
                    m = S[hidup[len(hidup) // 2]]; r = R[hidup[len(hidup) // 2]]; jauh = min([math.hypot(r[0] - R2[n][0], (r[1] - R2[n][1]) * 1.4) for R2, _ in pakai for n in R if n in R2] or [300])
                    nilai = -abs(m[0] - 540) * .25 - abs(m[1] - 940) * .5 - abs(dx) * .6 - tg * .3 + min(300, jauh) * .7
                    if baik is None or nilai > baik[0]: baik = (nilai, p, tg, dx, R, m, TI)
        if baik is None: continue
        pakai.append((baik[4], baik[6])); isi.append(dict(teks=teks, lon=round(baik[1][0], 6), lat=round(baik[1][1], 6), t_=t, ak_=ak, nilai_=baik[0], x_=baik[5][0], tinggi=baik[2], dx=round(baik[3])))
    return isi
KAMDI = {}
def papan_jalan(daftar, akhir, **k):      # coba semua urutan penempatan, ambil yang papannya paling lengkap dan paling lega
    import itertools; H = [papan_susun(list(u), akhir, **k) for u in itertools.permutations(daftar)]; H += [papan_susun(list(u), akhir, longgar=True, **k) for u in itertools.permutations(daftar)] if k.get('pin', True) and max(map(len, H)) < len(daftar) else []; b = max(H, key=lambda h: (len(h), sum(q['nilai_'] for q in h)))
    if k.get('pin', True):
        for q in b: print('  papan', q['teks'], 'layar', round(q['x_']), 'tinggi', q['tinggi'], 'dx', q['dx'])
        for nm, tx, _ in daftar:
            if tx not in [q['teks'] for q in b]: print('  PAPAN TIDAK MUAT:', tx)
    return sorted(b, key=lambda q: q['t_'])
def jadi_papan(k, isi, sampai):
    return [dict(jenis='papan', pemicu=round(q['t_'] - tt(k), 2), durasi=round(q['ak_'] - q['t_'], 2), fs=34, isi=[dict({a: b for a, b in q.items() if a[-1] != '_'}, pemicu=round(q['t_'] - tt(k), 2))]) for q in isi]

# ================ 1. pembuka: poster, lima pin jatuh, "Rp2.000?" dihantam "Rp5.000"
d1, d2 = tk('ikhtisar', 'dua', 1.3), tk('ikhtisar', 'lima', 4.2); T = l('ikhtisar')
s('ikhtisar').update(judul=None, radar=False, wilayah_pemicu=1.1, label_wilayah_pemicu=99, pil=[], peta=peta(TENGAH, 11, *[G(PIN(k), 1.3 + .22 * i) for i, k in enumerate(U)]),
  popup=[dict(jenis='poster', pemicu=-1.25, durasi=2.3, kecil=1.6, y=960, y_kecil=700, skala_kecil=.3, lencana='MULAI 1 JANUARI 2027', baris=[dict(teks='TARIF PARKIR', warna='krem', fs=185), dict(teks='JOGJA', warna='oranye', fs=270), dict(teks='NAIK!', warna='merah', fs=290)], gambar_isi=[]),
    stiker('PARKIR MOBIL|Rp2.000?', max(1.12, d1 - .25), T - max(1.12, d1 - .25) - .1, x=540, y=360, fs='46|84', warna='krem|kuning', rot=-.03, geser=dict(t=round(d2 - max(1.12, d1 - .25), 2), dx=0, dy=-120, skala=.62)),
    stiker('Rp5.000!', d2 - .22, T - d2 + .1, x=540, y=430, fs=112, warna='merah', rot=-.05, masuk='jleb', jatuh=.22)])
kunci(0, TENGAH, 900, 8, -26); kunci(1.55, (110.390, -7.790), 30, 58, 8, 'outCubic', off=.04); kunci(ujung('ikhtisar', -.02), PUSAT, 15, 56, 22, 'inOutSine', off=.04)
# ================ hook: motor juga naik
h1, h2, h3 = tk('hook', 'seribu', 1.4), tk('hook', 'dua', 2.3), tk('hook', 'sekali', 3.1); T = l('hook')
s('hook').update(judul=None, pil=[], peta=peta(TENGAH, 11, *[G(PIN(k), .1) for k in U]),
  popup=[dict(jenis='belah', gambar='foto/motor_stiker.png', pemicu=0.0, masuk='lingkaran', iris=round(h3 - .1, 2), sudut=-14, tengah=.55, zoom=1.0,
      poster=dict(sinar_warna=['#ffd65a', '#f5a11f', '#b4500c', 'rgba(150,62,6,0.40)'], y=960, teks_y=-545, lencana='MULAI 2027', baris=[dict(teks='MOTOR JUGA NAIK', warna='krem', fs=122, tunda=.08), dict(teks='Rp1.000', warna='oranye', fs=130, tunda=round(h1, 2)), dict(teks='Rp2.000!', warna='merah', fs=235, tunda=round(h2 - .08, 2))], gambar_isi=[dict(gambar='foto/motor_stiker.png', x=0, y=178, lebar=800, rot=-.02, tunda=.05, ketuk=[round(h2, 2)])])),
    stiker('SEKALI BAYAR|BUKAN PER JAM', h3 + .6, T - h3 - .75, x=540, y=340, fs='78|50', warna='kuning|krem', rot=-.03)])
kunci(tt('hook', h3 - .1), PUSAT, 15, 56, 22, 'lin', off=.04); kunci(ujung('hook', -.3), PUSAT, 12.5, 54, 32, 'inOutSine', off=.05)
# ================ 2. semua 106 jalan menyala, kamera mengitari kota
p1 = tk('peta', 'seratus', .7); T = l('peta')
AKH = sum(L) + EKOR      # jaringan jalan: tebal saat dilihat dari atas, tipis saat kamera dekat supaya kendaraannya kelihatan
for i, k in enumerate(U + ['tiga']):
    nyalakan(k, tt('peta', p1 - .25), 1.5, lama=.8, lebar=6, terang=2.5, hilang=round(T - p1 + .9, 2)); nyalakan(k, tt('tugu', -.6), .2, lama=.3, lebar=3, terang=2.2, halo=False)
    nyalakan(k, tt('tiga', -.2), .5, lama=.5, lebar=6, terang=2.5, hilang=round(l('tiga') - .1, 2)); nyalakan(k, tt('penutup', -.2), .5, lama=.5, lebar=6, terang=2.5)
s('peta').update(judul=None, pil=[], peta=peta(TENGAH, 11, *[G(PIN(k), .05, label=False) for k in U]), popup=[stiker('106|JALAN!', p1 - .22, T - p1 - .55, x=540, y=360, fs='150|86', warna='merah|kuning', rot=-.04)])
kunci(tt('peta', 1.1), PUSAT, 10.6, 52, 24, 'inOutSine', off=.09); kunci(tt('peta', T - 1.15), PUSAT, 9.5, 52, 2, 'inOutSine', off=.09)
# ================ 3. lima kawasan: terbang lewat jalannya, turun ke 600 m, papan nama muncul saat disebut
ISI = {
 'tugu': ('a_tugu', 'TUGU JOGJA', 'SERLY PUTRI JUMBADI / DETIKJOGJA', 'Kawasan Tugu', [('Pangeran Diponegoro', 'DIPONEGORO', 'diponegoro'), ('Kranggan', 'KRANGGAN', 'kranggan'), ('Poncowinatan', 'PONCOWINATAN', 'poncowinatan')]),
 'kotabaru': ('a_kotabaru', 'MASJID SYUHADA, KOTABARU', 'RAHMATDENAS / WIKIMEDIA COMMONS', 'Kawasan Kotabaru', [('Abu Bakar Ali', 'ABU BAKAR ALI', 'abu'), ('Yos Sudarso', 'YOS SUDARSO', 'yos'), ('FM Noto', 'FM NOTO', 'noto')]),
 'titiknol': ('a_titiknol', 'JALAN MATARAM', 'DWI AGUS / DETIKJOGJA', 'Kawasan Titik Nol', [('Bhayangkara', 'BHAYANGKARA', 'bhayangkara'), ('KH Ahmad Dahlan', 'AHMAD DAHLAN', 'ahmad')]),
 'mandala': ('a_mandala', 'STADION MANDALA KRIDA', 'SERLY PUTRI JUMBADI / DETIKJOGJA', 'Kawasan Mandala Krida', [('Kenari', 'KENARI', 'kenari'), ('Cendana', 'CENDANA', 'cendana')]),
 'beteng': ('a_beteng', 'POJOK BETENG KERATON', 'KEBUDAYAAN.JOGJAKOTA.GO.ID / KOMPAS.COM', 'Kawasan Pojok Beteng', [('Kolonel Sugiyono', 'SUGIYONO', 'kolonel'), ('Parangtritis', 'PARANGTRITIS', 'parangtritis'), ('Brigjen Katamso', 'KATAMSO', 'brigjen')])}
SUDUT = {'tugu': 300, 'kotabaru': 338, 'titiknol': 292, 'mandala': 130, 'beteng': 222}; ORBIT = {'beteng': 72}; LM = {'beteng': 1.8}; COBA_ = json.loads(os.environ.get('COBA', '{}')); SUDUT.update(COBA_.get('s', {})); ORBIT.update(COBA_.get('o', {})); LM.update(COBA_.get('l', {})); LAMA = {'kotabaru': 2.1, 'titiknol': 3.5, 'mandala': 3.8, 'beteng': 4.1}
LEWAT = {'kotabaru': [('Jendral Sudirman', 'JEND. SUDIRMAN', .42)], 'titiknol': [('Mataram', 'MATARAM', .60)], 'mandala': [('Sultan Agung', 'SULTAN AGUNG', .36), ('Kusumanegara', 'KUSUMANEGARA', .80)], 'beteng': [('Tamansiswa', 'TAMANSISWA', .70)]}
for n, k in enumerate(U):
    f, jd, kr, nama, daftar = ISI[k]; T = l(k); akhir = ujung(k, -.8); print(k); LW = []
    if n == 0: t0 = tt('peta', l('peta') - 1.15); tiba = tt(k, .8); ke(PUSAT, XY(k), t0, tiba, 9.5, DK, 52, MP, rumpang(ARAH['v'], SUDUT[k] - 11), .09, OP)
    else:
        a = U[n - 1]; R = json.load(open(f'data/rute_{a}_{k}.json'))['routes'][0]['geometry']['coordinates']; R = [XY(a)] + R[1:-1] + [XY(k)]; P = panjang(R); t0 = ujung(a, -.8); tiba = t0 + LAMA[k]; A0 = ARAH['v']; A1 = rumpang(A0, SUDUT[k] - 11); puncak = max(1.25, P * .5)
        susur(R, [(t0, 0), (tiba, P)], [(t0, DK * 1.1, MP, A0, OP), (t0 + (tiba - t0) * .5, puncak, 50, (A0 + A1) / 2, .03), (tiba, DK, MP, A1, OP)], halus_km=min(1.0, P * .22), n=400); RUTE[-1].update(lebar=9, hilang=round(LAMA[k] + .5, 2))
    putar(akhir, XY(k), ORBIT.get(k, 22), d=DK * 1.1, m=MP); q = tiba - tt(k); g = max(q + 1.1, tk(k, daftar[0][2], 2.6) - .75)
    nyalakan(k, max(t0 + .2, tiba - 1.3), .9, lama=.7, lebar=11, terang=4.6, dari=XY(k), hilang=2.0); nyalakan(k, tiba + .1, .3, lama=.5, lebar=4, terang=3.0, dari=XY(k), hilang=round(akhir - tiba + .9, 2), halo=False)      # menyapu terang, lalu tinggal garis tipis supaya mobil dan motornya kelihatan
    KAMDI.clear()
    for nm, tx, u in LEWAT.get(k, []):      # jalan yang dilewati: cari detik terdekat saat papannya muat di layar
        calon = []
        for du in sorted((x / 40 for x in range(-14, 11)), key=abs):
            c_ = papan_jalan([(nm, tx, t0 + LAMA[k] * (u + du))], 0, pin=False, atas=560, bawah=1390)
            if c_ and 150 < c_[0]['x_'] < 930: calon.append((c_[0]['nilai_'] - abs(du) * 400, c_))
        if calon: LW += max(calon, key=lambda z: z[0])[1]; print('  lewat', tx, 'detik %.1f' % LW[-1]['t_'], 'x', round(LW[-1]['x_']))
        else: print('  papan lewat tidak muat:', nm)
    w_ = len(PIN(k)) * 19.5 + 52; HINDAR[1:] = [(540 - w_ / 2, 925, 540 + w_ / 2, 988)]
    PP = papan_jalan([(nm, tx, tt(k, tk(k, kw, 3)) - .12) for nm, tx, kw in daftar], akhir + .05, lama=LM.get(k, 99))
    for nm, _, kw in daftar:      # jalan yang sedang disebut menyala lagi sebentar
        for gr in CARI[nm]['garis'][:4]: garis_('x', gr, tt(k, tk(k, kw, 3)) - .15, .45, warna='#fff3b0', lebar=9, kepala=False, langkah=9, hilang=.9, tembus=True); RUTE[-1]['terang'] = 2.6
    s(k).update(judul=None, pil=[], peta=peta(XY(k), 15, G(PIN(k), q - .3, denyut=DN(DK, q - .33, T - .75))),
      popup=[stiker('KAWASAN|' + PIN(k), max(.1, q - .55), g - max(.1, q - .55) - .22, x=540, y=430, fs='46|74', warna='krem|kuning', rot=-.03)] + jadi_papan(k, PP, akhir + .05) + [
        susun(g, T - .85, kf(f, g, jd, kr, w=900, h=460, y=395, warna=TITIK[k][2]))] + ([stiker('PALING BANYAK!', tk(k, 'paling', 1.9) - .1, g - tk(k, 'paling', 1.9) - .1, x=540, y=650, fs=52, warna='merah', rot=.03)] if k == 'titiknol' else []),
      info=[dict(kartu(g + .15, T - .85, n + 1, TITIK[k][2], nama, f'{BANYAK[k]} jalan, mulai 1 Januari 2027', [("parkir", "Motor Rp2.000"), ("parkir", "Mobil Rp5.000")], y=1262), cap=f'{BANYAK[k]} JALAN')])
    if LW:      # papan di jalan yang dilewati: mulainya bisa sebelum adegan ini, jadi ditaruh di adegan tempat detiknya jatuh
        for q_ in LW:
            b = max(i for i in range(len(L)) if T0[i] <= q_['t_'] + 1e-6); S[b].setdefault('popup', []).append(dict(jenis='papan', pemicu=round(q_['t_'] - T0[b], 2), durasi=.85, fs=34, isi=[dict({x: y for x, y in q_.items() if x[-1] != '_'}, pemicu=round(q_['t_'] - T0[b], 2))]))
# ================ 4. 33 jalan lagi, lalu daftar lengkap
k = 'tiga'; T = l(k); b1, b2 = tk(k, 'tiga', 1.4), tk(k, 'ini', 3.1)
ke(XY('beteng'), PUSAT, ujung('beteng', -.8), tt(k, 1.2), DK * 1.1, 9.5, MP, 50, rumpang(ARAH['v'], 262), OP, .02); kunci(ujung(k, -.5), PUSAT, 8.6, 50, ARAH['v'] + 20, 'inOutSine', off=.02)
nyalakan(k, tt(k, b1 - .5), 1.1, lama=.7, lebar=10, terang=4.6, dari=XY('beteng'), hilang=4.0)
s(k).update(judul=None, pil=[], peta=peta(PUSAT, 11, *[G(PIN(x), .05) for x in U]), popup=[stiker('+33 JALAN|DI KAWASAN TIGA', b1 - .1, b2 - b1 - .1, x=540, y=360, fs='104|50', warna='merah|krem', rot=-.04),
  dict(jenis='poster', pemicu=round(b2 - .1, 2), durasi=round(T - b2 - .1, 2), kecil=99, sinar=False, y=748, baris=[], gambar_isi=[dict(gambar='foto/daftar.png', x=0, y=0, lebar=1040, rot=0, tunda=.02)])])
# ================ 5. Malioboro beda, dan hak minta karcis
k = 'tips'; T = l(k); MAL = [110.36518, -7.7975]; c1, c2, c3 = tk(k, 'dan', 3.9), tk(k, 'kata', 5.8), tk(k, 'berhak', 6.9)
ke(PUSAT, MAL, ujung('tiga', -.5), tt(k, 1.25), 8.6, DK, 50, MP, rumpang(ARAH['v'], 352), .02, OP); kunci(ujung(k, -.8), MAL, DK * 1.12, MP, ARAH['v'] + 26, 'inOutSine', OP)
s(k).update(judul=None, pil=[], peta=peta(MAL, 15, G('MALIOBORO', .95, denyut=DN(DK, .9, c1))), popup=[stiker('MALIOBORO|BEDA LAGI!', .55, .95, x=540, y=430, fs='74|50', warna='kuning|krem', rot=-.03),
    susun(1.75, c1 - .1, kf('a_malioboro', 1.75, 'JALAN MALIOBORO', 'SERLY PUTRI JUMBADI / DETIKJOGJA', w=900, h=460, y=395, warna='emas')),
    stiker('NGGAK DIKASIH|KARCIS?', c1 + .1, T - c1 - .3, x=540, y=292, fs='56|92', warna='krem|kuning', rot=-.03), stiker('NGGAK BAYAR!', c3 + .32, T - c3 - .5, x=540, y=628, fs=72, warna='merah', rot=-.04, masuk='jleb', jatuh=.22), stiker('KAMU BERHAK', c2 + .2, T - c2 - .4, x=540, y=500, fs=50, warna='krem', rot=-.03, geser=dict(t=round(c3 + .32 + .22 - c2 - .2, 2), dx=0, dy=-10, skala=.96))],
  info=[kartu(1.9, c1 - .1, 'P', 'emas', 'Malioboro dan sekitarnya', '2026: lewat 2 jam, tambah tiap jam', [('uang', 'Motor Rp2.000 + Rp1.500'), ('uang', 'Mobil Rp5.000 + Rp2.500')], y=1262), kartu(c2 - .2, T - .15, '✓', 'hijau', 'Minta karcis resmi Pemkot Jogja', 'Kabid Perparkiran Dishub di detikJogja, 5-12-2023', [('cek', 'Cek rompi jukirnya'), ('cek', 'Cocokkan rambunya')], y=1262)])
# ================ 6. penutup
k = 'penutup'; w1, w2, w3, w4 = tk(k, 'wajar,', .9), tk(k, 'kemahalan,', 1.5), tk(k, 'jalan', 2.5), tk(k, 'tulis', 3.1); T = l(k)
ke(MAL, PUSAT, ujung('tips', -.8), tt(k, 1.0), DK * 1.12, 11, MP, 54, rumpang(ARAH['v'], 30), OP, .0); kunci(ujung(k, EKOR), PUSAT, 9.5, 54, ARAH['v'] + 16, 'inOutSine', off=.0)
s(k).update(judul='KAMU TIM MANA?', judul_pemicu=.1, judul_y=300, pil=[], peta=peta(TENGAH, 11, *[G(PIN(x), .1 + .05 * i, label=False) for i, x in enumerate(U)]),
  popup=[dict(jenis='kipas', pemicu=.15, durasi=round(T - .2, 2), y=930, catatan='FOTO: SERLY PUTRI JUMBADI · M BAGUS IBRAHIM / DETIKCOM', isi=[dict(gambar='foto/k_wajar.jpg', judul='TIM WAJAR', sub='demi parkir yang tertib', warna='biru', fokus=[.5, .5], pemicu=round(w1 - .25, 2), cap='OKE!'), dict(gambar='foto/k_mahal.jpg', judul='TIM KEMAHALAN', sub='dompet langsung tipis', warna='merah', fokus=[.5, .5], pemicu=round(w2 - .25, 2), cap='WADUH!'), dict(gambar='foto/k_jalan.jpg', judul='TIM JALAN KAKI', sub='gratis, sehat pula', warna='hijau', fokus=[.5, .5], pemicu=round(w3 - .25, 2), cap='GAS!')])]
   + [dict(jenis='gelembung', gambar=f'foto/{ISI[x][0]}.jpg', penanda=PIN(x), pemicu=round(T + .2 + .1 * i, 2), durasi=round(EKOR - .3 - .1 * i, 2), dx=dx, dy=dy, r=84, warna=TITIK[x][2], nama=PIN(x), y_maks=1320 if dy > 0 else None) for i, (x, dx, dy) in enumerate((('tugu', -60, -300), ('kotabaru', 90, -320), ('titiknol', -110, 620), ('mandala', 60, -300), ('beteng', 80, 560)))]
   + [dict(jenis='poster', pemicu=round(T + EKOR - .3, 2), durasi=.35, kecil=99, sinar=False, y=960, baris=[], gambar_isi=[])])      # poster kosong: kotak koordinat dan kompas tidak tampil
for q in KAM:
    a = max(i for i in range(len(L)) if T0[i] <= q['t'] + 1e-6 or i == 0); t_ = q.pop('t'); S[a].setdefault('kamera3d', []).append(dict(pemicu=round(t_ - T0[a], 3), **q))
assert all(a.get('kamera3d') for a in S), [VO[i][0] for i, a in enumerate(S) if not a.get('kamera3d')]
for a in S:
    for q in list(a.get('popup') or []) + list(a.get('info') or []):
        if len(KATA) < len(VO): q['durasi'] = max(.5, q.get('durasi', 1))
        assert q.get('durasi', 1) > .3, (VO[S.index(a)][0], q.get('teks') or q.get('jenis'), q.get('durasi'))
        for k in [k for k, v in q.items() if v is None]: q.pop(k)
# kendaraan parkir di tepi jalan yang masuk daftar; jalan dua jalur: hanya sisi luarnya
PARKIR = []
def dekat_sejajar(p, lain): return any(math.hypot((p[0] - x) * 110300, (p[1] - y) * 110574) < 9 for g in lain for x, y in titik2(g, 8))
for v in JL.values():
    for q in v:
        for i, g in enumerate(q['garis']):
            m = len(g) // 2; a, b = g[max(0, m - 1)], g[m]; dx, dy = (b[0] - a[0]) * 110300, (b[1] - a[1]) * 110574; n = math.hypot(dx, dy) or 1; lain = [h for j, h in enumerate(q['garis']) if j != i]; c = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]
            for sisi in (1, -1):      # kiri arah garis = (-dy, dx)
                if not (lain and dekat_sejajar([c[0] + sisi * -dy / n * 12 / 110300, c[1] + sisi * dx / n * 12 / 110574], lain)): PARKIR.append([sisi * 5.0, g])
def nyala(a, t0, t1, kuat=1): return dict(adegan=NO[a], pemicu=round(t0, 2), durasi=round(t1 - t0, 2), kuat=kuat)
AREA = dict(berkas='data/area.geojson', jangkau=12, isi=[dict(nama='Kota Yogyakarta', warna='emas', asal=[110.37, -7.80], nyala=[nyala('ikhtisar', 1.2, l('ikhtisar') + l('hook') + .4, .5), nyala('tugu', .2, 2.2, .22), nyala('penutup', .6, l('penutup') + EKOR, .35)])])
SB = dict(judul_video='Tarif Parkir Baru Jogja 2027', kredit='Citra: Esri · Peta: © OpenStreetMap · Info: detikJogja, Dishub Kota Jogja, Harian Jogja · Motor: AI', label_wilayah='KOTA YOGYAKARTA',
  kata_kunci=['mobil', 'dua', 'ribu', 'Januari', 'lima', 'Motor', 'seribu', 'seratus', 'enam', 'Tugu', 'delapan', 'belas', 'Diponegoro', 'Kranggan', 'Poncowinatan', 'Kotabaru', 'sepuluh', 'Abu', 'Bakar', 'Ali', 'Yos', 'Sudarso', 'FM', 'Noto', 'Titik', 'Nol', 'sembilan', 'Mataram', 'Bhayangkara', 'Ahmad', 'Dahlan', 'Mandala', 'Krida', 'Kusumanegara', 'Kenari', 'Cendana', 'Pojok', 'Beteng', 'Tamansiswa', 'Sugiyono', 'Parangtritis', 'Katamso', 'tiga', 'screenshot', 'Malioboro', 'karcis', 'berhak', 'bayar', 'wajar', 'kemahalan'],
  jeda_antar_adegan=JEDA, ekor=EKOR, peta=dict(mosaic=['mosaic_esri_z8.jpg', 'mosaic_esri_z11.jpg'], rinci=['rinci/luas.jpg', 'rinci/jogja.jpg'], jalan_putih=True, jalan_luas=dict(dekat=11, jauh=7, jarak=400), area=AREA, wilayah='data/kab.json', kamera=dict(lon=TENGAH[0], lat=TENGAH[1], zoom=11),
    penanda={**{n: dict(lonlat=p, warna=w, gumpal=.008) for n, p, w in TITIK.values()}, 'MALIOBORO': dict(lonlat=MAL, warna='emas', gumpal=.008)}, rute=RUTE, model=[]),
  **{'3d': dict(acuan='jelajah_hajatan', cta_durasi=round(EKOR - .1, 2), bangunan_pusat=XY('titiknol'), mendarat_t=1.8, kota_dekat=json.load(open('kota_titik.json')), kota_opsi=dict(besar=2.4, parkir=PARKIR, parkir_km=.8))}, adegan=S)
json.dump(SB, open('storyboard.json', 'w'), ensure_ascii=False, separators=(',', ':')); print('adegan', len(S), 'durasi %.1f' % (T0[-1] + l('penutup') + EKOR), 'garis', len(RUTE), 'sisi parkir', len(PARKIR))
