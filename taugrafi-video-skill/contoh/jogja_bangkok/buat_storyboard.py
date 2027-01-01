"""Jogja ke Bangkok tanpa pesawat (1-1-2027): gaya Bumi 3D + kendaraan 3D yang berjalan di ujung rute + argo ongkos. Jalankan: python3 buat_sb.py"""
import json, wave, os, math, bisect
VO = json.load(open('scenes_vo.json')); JEDA = .5; NO = {k: i for i, (k, _) in enumerate(VO)}; EKOR = 3.3
def dur(i, k): w = wave.open(f'vo/{i}_{k}.wav'); return w.getnframes() / w.getframerate()
KATA = json.load(open('kata.json')) if os.path.exists('kata.json') else {}
bersih = lambda w: w.lower().strip('.,?!')
def tk(a, kata, bawaan, n=0):      # detik kata di dalam adegan (terukur), atau perkiraan
    c = [t for w, t in KATA.get(str(NO[a]), []) if bersih(w) == kata.lower()]; return round(c[n], 2) if len(c) > n else bawaan
L = [dur(i, k) + JEDA for i, (k, _) in enumerate(VO)]; T0 = [.5]; [T0.append(T0[-1] + x) for x in L]
l = lambda k: L[NO[k]]; tt = lambda k, x=0: T0[NO[k]] + x; ujung = lambda k, x=0: T0[NO[k]] + l(k) + x; foto = lambda n: f'foto/{n}.jpg'
S = [dict(vo=vo, wav=f'vo/{i}_{k}.wav', kartu=None, radar=False, pil=[], popup=[], info=[], judul=None) for i, (k, vo) in enumerate(VO)]; s = lambda k: S[NO[k]]
J = json.load(open('data/jalur.json'))

# ================ pin
PN = dict(jogja=('JOGJA', (110.3753, -7.7902), 'merah'), jakarta=('JAKARTA', (106.8444, -6.1745), 'oranye'), priok=('TANJUNG PRIOK', (106.8813, -6.1100), 'biru'), batam=('BATAM', (104.0530, 1.1318), 'hijau'), singapura=('SINGAPURA', (103.8205, 1.2645), 'merah'), johor=('JOHOR BAHRU', (103.7648, 1.4625), 'biru'),
          kl=('KUALA LUMPUR', (101.6866, 3.1340), 'emas'), padang=('PADANG BESAR', (100.3221, 6.6644), 'ungu'), bangkok=('BANGKOK', (100.5410, 13.8030), 'pink'))
NM = {k: v[0] for k, v in PN.items()}; TI = {k: v[1] for k, v in PN.items()}; PINA = {n: dict(lonlat=list(p), warna=w, gumpal=.02) for n, p, w in PN.values()}
G = lambda k, t, **o: dict(penanda=NM[k], pemicu=round(t, 2), **o)
peta = lambda p, *g: dict(lon=p[0], lat=p[1], zoom=15, gumpalan=list(g))

# ================ kamera: lintasan van Wijk & Nuij (makin jauh makin tinggi, laju di layar tetap), kendaraan dan garis rute memakai fungsi letak yang sama
RHO, LAYAR, RAMP = 1.45, .73, .30; KAM = []; ARAH = {'v': 0}; RUTE = []; KEND = []; LAJU = []; OP = .068; MP = 58
lem = lambda a, b, u: a + (b - a) * max(0, min(1, u)); hl = lambda u: (lambda x: x * x * (3 - 2 * x))(max(0, min(1, u))); rumpang = lambda a, b: a + ((b - a + 180) % 360 - 180)
km = lambda a, b: math.hypot((b[0] - a[0]) * 111.2 * math.cos(math.radians((a[1] + b[1]) / 2)), (b[1] - a[1]) * 110.6)
def kunci(t, p, d, m, a, ease='lin', off=0., **k): KAM.append(dict(t=round(t, 3), lon=round(p[0], 6), lat=round(p[1], 6), jarak_km=round(d, 4), miring=round(m, 2), arah=round(a, 2), off=round(off, 3), ease=ease, **k)); ARAH['v'] = a
def lintasan(Jr, d0, d1):
    w0, w1, r2 = d0 * LAYAR, d1 * LAYAR, RHO * RHO; Jr = max(Jr, 1e-3)
    b0 = (w1 * w1 - w0 * w0 + r2 * r2 * Jr * Jr) / (2 * w0 * r2 * Jr); b1 = (w1 * w1 - w0 * w0 - r2 * r2 * Jr * Jr) / (2 * w1 * r2 * Jr); r0, r1 = math.asinh(-b0), math.asinh(-b1); S_ = (r1 - r0) / RHO
    return S_, lambda x: w0 / r2 * (math.cosh(r0) * math.tanh(RHO * x + r0) - math.sinh(r0)), lambda x: w0 * math.cosh(r0) / math.cosh(RHO * x + r0) / LAYAR
def jalur(P):
    q = [0]; [q.append(q[-1] + km(a, b)) for a, b in zip(P, P[1:])]
    def f(u):
        t = max(0, min(1, u)) * q[-1]; i = max(1, min(len(q) - 1, bisect.bisect_left(q, t))); k = (t - q[i - 1]) / ((q[i] - q[i - 1]) or 1); return (P[i - 1][0] + (P[i][0] - P[i - 1][0]) * k, P[i - 1][1] + (P[i][1] - P[i - 1][1]) * k)
    return f, q[-1]
def rata(u, r=RAMP):
    u = max(0, min(1, u)); v = 1 / (1 - r); I = lambda x: x / 2 - r / (2 * math.pi) * math.sin(math.pi * x / r)
    return v * I(u) if u < r else (1 - v * I(1 - u) if u > 1 - r else v * (r / 2 + u - r))
def garis(titik, t, d, warna='#ffd84a', lebar=8, **q):
    a = max(i for i in range(len(VO)) if T0[i] <= t + 1e-6); RUTE.append(dict(dict(titik=[[round(x, 6), round(y, 6)] for x, y in titik], warna=warna, terang=3.2, lebar=lebar, naik=.5, kepala_naik=.5, langkah=1e6, tembus=True, lengkung=True, adegan=a, pemicu=round(t - T0[a], 3), durasi=round(d, 3)), **q))
def melaju(nama, t0, t1, d0, d1, a1, jenis=None, m0=MP, m1=MP, mt=40, off0=OP, off1=OP, puncak=None, jenis_o={}, warna='#ffd84a', hilang=None, halus_=.05, ubah_arah=.8, naik_max=None):
    """kamera, garis, dan kendaraan berangkat t0 dan tiba t1. d0/d1 jarak kamera (km), a1 arah akhir, mt miring di ketinggian"""
    P = J[nama]; f, Jr = jalur(P); S_, uu, dd = lintasan(Jr, d0, d1); pos = lambda w: max(0, min(1, uu(S_ * rata(w)) / Jr)); a0 = ARAH['v']; a1 = rumpang(a0, a1); pk = max(dd(S_ * i / 60) for i in range(61)); batas = naik_max or 1e9
    dw = lambda w: (lambda d: d if d < batas * .6 else batas * (1 - .4 * math.exp(-(d / batas - .6) / .4)))(dd(S_ * rata(w))); pk = min(pk, batas)
    naik = lambda w: max(0, min(1, (math.log(dw(w)) - lem(math.log(d0), math.log(d1), w)) / max(.3, math.log(pk) - (math.log(d0) + math.log(d1)) / 2))); n = max(10, round((t1 - t0) / .08)); LAJU.append((nama, round(Jr), 'puncak', round(pk, 1), 'dtk', round(t1 - t0, 2), 'laju', round(S_ / (1 - RAMP) / (t1 - t0), 2)))
    for i in range(n + 1):
        w = i / n; u = pos(w); h = halus_ * hl(min(u, 1 - u) / max(1e-6, halus_ * 1.5)); c = [f(u + h * j / 6) for j in range(-6, 7)]
        kunci(t0 + (t1 - t0) * w, (sum(p[0] for p in c) / 13, sum(p[1] for p in c) / 13), dw(w), lem(m0, m1, rata(w)) - (MP - mt) * hl(naik(w)) * min(1, max(0, math.log(max(pk, 2.01) / 2) / math.log(25))), lem(a0, a1, hl(w / ubah_arah)), off=lem(off0, off1, rata(w)))
    M = 700; garis([f(pos(math.acos(1 - 2 * i / M) / math.pi)) for i in range(M + 1)], t0, t1 - t0, warna, hilang=hilang if hilang is not None else round(t1 - t0 + 1.2, 2), bunyi=False)
    if jenis: N = max(60, round((t1 - t0) * 40)); KEND.append(dict(dict(jenis=jenis, t0=round(t0, 3), t1=round(t1, 3), titik=[[round(v, 6) for v in f(pos(i / N))] for i in range(N + 1)]), **jenis_o))
    return lambda u: t0 + (t1 - t0) * next(i / 400 for i in range(401) if pos(i / 400) >= u - 1e-6)      # detik saat pecahan jarak u dilewati
def terbang(p, q, t0, t1, d0, d1, a1, m0=MP, m1=MP, off0=OP, off1=OP):      # kamera saja
    Jr = km(p, q); S_, uu, dd = lintasan(max(Jr, .01), d0, d1); a0 = ARAH['v']; a1 = rumpang(a0, a1); n = max(10, round((t1 - t0) / .08)); LAJU.append(('kamera', round(Jr), 'puncak', round(max(d0, d1), 1), 'dtk', round(t1 - t0, 2), 'laju', round(S_ / (1 - RAMP) / (t1 - t0), 2)))
    for i in range(n + 1): w = i / n; u = max(0, min(1, uu(S_ * rata(w)) / max(Jr, .01))); kunci(t0 + (t1 - t0) * w, (lem(p[0], q[0], u), lem(p[1], q[1], u)), dd(S_ * rata(w)), lem(m0, m1, rata(w)), lem(a0, a1, hl(w)), off=lem(off0, off1, rata(w)))
def putar(t1, p, da, d, m=MP, off=OP, ease='inOutSine'): kunci(t1, p, d, m, ARAH['v'] + da, ease, off)

# ================ isi layar
def stiker(teks, t, d, fs=50, **k): return dict(jenis='stiker', teks=teks, pemicu=round(t, 2), durasi=round(d, 2), fs='|'.join(str(round(float(f) * 1.75)) for f in str(fs).split('|')), **k)
GK = [dict(zoom=[1.04, 1.20], geser=[.06, 0], kuat=1.3), dict(zoom=[1.22, 1.05], geser=[-.06, 0], kuat=1.3), dict(zoom=[1.05, 1.20], geser=[-.06, .03], kuat=1.3)]; NK = [0]
KREDIT = json.load(open('kredit.json')) if os.path.exists('kredit.json') else {}
def kf(n, t, judul, w=900, h=450, x=540, y=560, rot=-.02, **k): NK[0] += 1; return dict(gerak3d=GK[NK[0] % 3], gambar=foto(n), masuk='impak', pemicu=round(t, 2), judul=judul, kredit='FOTO: ' + KREDIT.get(n, '?'), x=x, y=y, w=w, h=h, rot=rot, **k)
def kv(n, t, judul, w=900, h=560, x=540, y=590, rot=-.015, **k): v = dict(json.load(open(f'foto/vid_{n}.json')), tahan=True); return dict(video=v, masuk='impak', pemicu=round(t, 2), judul=judul, kredit='VIDEO: @muhammadezrap2', x=x, y=y, w=w, h=h, rot=rot, zoom=1, fokus=[.5, .5], lama_=(v['n'] - 1) / v['fps'], **k)      # potongan reel rujukan
def deret(t, sampai, *isi):      # beberapa potongan bergantian di tempat yang sama; isi: (nama, judul) atau (nama, judul, mulai)
    R = []
    for i, q in enumerate(isi): t0 = q[2] if len(q) > 2 else t if i == 0 else R[-1]['pemicu'] + R[-1]['lama_'] - .15; R.append(kv(q[0], t0, q[1], rot=(-.015, .012)[i % 2]))
    for i, q in enumerate(R): b = R[i + 1]['pemicu'] + .15 if i + 1 < len(R) else sampai; sisa = q.pop('lama_') - (b - q['pemicu']); print(f"  klip {q['video']['lembar'][9:-4]:8s} tampil {b - q['pemicu']:.2f} dtk" + (f'  KURANG {-sisa:.2f}' if sisa < 0 else ''))
    return susun(t, sampai, *R)
def susun(t, sampai, *isi): return dict(jenis='susun', pemicu=round(t, 2), durasi=round(sampai - t, 2), isi=list(isi))
def kartu(t, sampai, nomor, warna, nama, lokasi, baris, cap=None, y=1240, **k): return dict(pemicu=round(t, 2), durasi=round(sampai - t, 2), y=y, cap_y=-34, cepat=1.9, masuk='samping', nomor=nomor, warna=warna, nama=nama, lokasi=lokasi, baris=[dict(ikon=i, teks=b) for i, b in baris], **({'cap': cap} if cap else {}), **k)
gambar = lambda n, t, sampai, x, y, lebar, rot=0, **k: dict(jenis='poster', pemicu=round(t, 2), durasi=round(sampai - t, 2), kecil=99, sinar=False, y=960, baris=[], gambar_isi=[dict(gambar=f'foto/{n}.png', x=x - 540, y=y - 960, lebar=lebar, rot=rot, tunda=.02, **k)])

# ================ 0 pembuka: kereta raksasa di Lempuyangan, lalu naik ke angkasa, garisnya sampai Bangkok
SEMUA = (104.9, .6); DS = 4300; MS = 34; OS = -.005; T = l('hook'); b1, b2 = tk('hook', 'jogja', 2.8), tk('hook', 'bangkok', 3.6); m1 = tk('hook', 'dua', .8); JG = J['bengawan']
naik0, naik1 = 1.15, tt('hook', b2 + .15)
f_, J_ = jalur(JG); H0_, H1_ = f_(.30 / J_), f_(.55 / J_); kunci(0, H0_, .80, 62, 322, off=.085); kunci(naik0, H1_, .68, 60, 338, 'inOutSine', off=.085); terbang(H1_, SEMUA, naik0, naik1, .68, DS, 354, 60, MS, .085, OS)
KEND.append(dict(jenis='kereta', warna='ka', gerbong=5, t0=0, t1=round(naik0 + .7, 2), muncul=-1, hilang=round(naik0 + .55, 2), titik=[[round(v, 6) for v in f_((.34 + .50 * i / 60) / J_)] for i in range(61)], ekor=[[2 * JG[0][0] - f_(x / J_)[0], 2 * JG[0][1] - f_(x / J_)[1]] for x in (1.2, .8, .4)], ukuran=.20, bunyi='klakson', bunyi_t=.12))
URUT = ['bengawan', 'krl', 'kelud', 'transbatam', 'feri', 'mrt', 'busw', 'tebrau', 'jbkl', 'klpb', 'thai']; UTUH = [p for k in URUT for p in J[k]]; fu, Ju = jalur(UTUH)
def utuh(t, d, hilang, **k): M = 900; garis([fu(i / M) for i in range(M + 1)], t, d, hilang=hilang, **k)
tg = tt('hook', b1 - .55); utuh(tg, naik1 - tg + .25, 99 if 0 else round(tt('janji', l('janji') - .2) - tg, 2), lebar=10)
lewat = lambda k, t, d: t + d * math.acos(1 - 2 * min(range(401), key=lambda i: km(fu(i / 400), TI[k])) / 400) / math.pi
s('hook').update(peta=peta(TI['jogja'], *[G(k, (lewat(k, tg, naik1 - tg + .25) - T0[0]), label=k != 'priok') for k in ('jogja', 'jakarta', 'singapura', 'kl', 'bangkok')]),
    popup=[stiker('JOGJA KE|BANGKOK', -.6, naik0 + .05 - .5 + .6, x=540, y=420, fs='84|118', warna='krem|kuning', rot=-.03), stiker('NAIK KERETA!', -.5, naik0 + .05 - .5 + .5, x=540, y=700, fs=62, warna='merah', rot=.02),
           stiker('CUMA|2 JUTAAN!', max(naik0 + .1, m1 - .1), T - max(naik0 + .1, m1 - .1) - .12, x=540, y=395, fs='60|112', warna='krem|merah', rot=-.03)])
# ================ 1 janji: tanpa pesawat, empat negara
k = 'janji'; T = l(k); c1, c2 = tk(k, 'lautnya', 2.2), tk(k, 'empat', 4.0); TURUN = tt(k, c2 + .05)
kunci(TURUN, (104.9, .4), DS * .92, MS + 4, ARAH['v'] + 13, 'inOutSine', off=OS)
s(k).update(peta=peta(SEMUA, *[G(q, .02) for q in ('jogja', 'jakarta', 'singapura', 'kl', 'bangkok')]), popup=[stiker('TANPA PESAWAT!', .25, c1 - .3, x=540, y=330, fs=78, warna='merah', rot=-.03), stiker('LAUTNYA|NAIK KAPAL', c1, c2 - c1 - .25, x=540, y=355, fs='52|82', warna='krem|biru', rot=.02),
    stiker('4 NEGARA', c2 - .05, T - c2 + .05 - .1, x=540, y=255, fs=84, warna='kuning', rot=-.03), gambar('bendera', c2 + .12, T - .1, 540, 448, 800)])
# ================ 2 Lempuyangan -> Pasar Senen
k = 'jogja'; T = l(k); e1, e2, e3 = tk(k, 'naik', 1.9), tk(k, 'tujuh', 3.4), tk(k, 'paginya', 4.9); tiba = 1.5; lepas = max(e2 - .15, 3.0)
terbang((104.9, .4), JG[0], TURUN, tt(k, tiba), DS * .92, .95, 345, MS + 4, MP, OS, OP); putar(tt(k, lepas), JG[0], 16, .95)
A0 = tt(k, lepas); A1 = tt('priok', .55); melaju('bengawan', A0, A1, .95, 3.2, 388, 'kereta', jenis_o=dict(warna='ka', gerbong=5, ukuran=[[A0, .12], [A0 + 1, .085]], muncul=round(tt(k, tiba - .5), 2), bunyi='klakson', bunyi_t=round(A0 - .25, 2)), naik_max=330)
s(k).update(peta=peta(TI['jogja'], G('jogja', .05), G('jakarta', lepas + .6)), popup=[stiker('MULAI DARI|LEMPUYANGAN', .15, e1 - .35, x=540, y=440, fs='46|74', warna='krem|kuning', rot=-.03), deret(e1 - .1, min(lepas + 1.15, e1 + 2.6), ('ka', 'KA BENGAWAN, LEMPUYANGAN')),
    stiker('PAGINYA SUDAH|DI JAKARTA', e3 - .05, T - e3 - .05, x=540, y=440, fs='46|78', warna='krem|kuning', rot=-.03)], info=[kartu(e1 + .15, e3 + .1, 1, 'oranye', 'KA Bengawan', 'Lempuyangan ke Pasar Senen', [('uang', 'Rp74.000'), ('jam', 'Berangkat malam')])])
# ================ 3 Senen -> Tanjung Priok
k = 'priok'; T = l(k); e1 = tk(k, 'cuma', 2.4); B0 = A1 + .25; B1 = tt(k, 2.95); melaju('krl', B0, B1, 3.2, 2.3, 372, 'kereta', jenis_o=dict(warna='krl', gerbong=5, ukuran=.085))
s(k).update(peta=peta(TI['priok'], G('jakarta', .02, label=False)), popup=[deret(.5, T - .25, ('krl', 'KRL KE TANJUNG PRIOK'))], info=[kartu(.75, T - .2, 2, 'merah', 'KRL Commuter Line', 'Pasar Senen ke Tanjung Priok', [('uang', 'Rp3.000'), ('pin', '±10 km')])])
# ================ 4 KM Kelud -> Batam
k = 'kelud'; T = l(k); e1, e2, e3 = tk(k, 'kelas', 2.1), tk(k, 'kapalnya', 4.4), tk(k, 'cek', 6.0); C0 = tt(k, .15); C1 = tt(k, T - .1)
terbang(J['krl'][-1], J['kelud'][0], B1, C0, 2.3, 2.3, 380); w4 = melaju('kelud', C0, C1, 2.3, 4.6, 392, 'kapal', jenis_o=dict(ukuran=[[C0, .17], [C0 + 2.6, .215]], muncul=round(B1 - .3, 2), bunyi='terompet', bunyi_t=round(C0 - .1, 2)), naik_max=520, mt=42)
s(k).update(peta=peta(TI['batam'], G('batam', T - 1.1)), popup=[deret(.3, e2 - .25, ('kelud1', 'KAPAL PELNI DI PRIOK'), ('kelud2', 'KM KELUD')), stiker('NGGAK|TIAP HARI!', e2, T - e2 - .1, x=540, y=440, fs='58|88', warna='krem|merah', rot=-.03), stiker('CEK JADWAL PELNI', e3 - .1, T - e3, x=540, y=655, fs=46, warna='kuning', rot=.02)],
    info=[kartu(e1 - .15, T - .15, 3, 'biru', 'KM Kelud (Pelni)', 'Tanjung Priok ke Batam, ±30 jam', [('uang', '±Rp407.000'), ('cek', 'Kelas ekonomi')])])
# ================ 5 Batu Ampar -> Batam Center
k = 'batam'; T = l(k); e1, e2 = tk(k, 'naik', 1.2), tk(k, 'lima', 3.4); D0 = tt(k, .75); D1 = tt(k, T - .75)
terbang(J['kelud'][-1], J['transbatam'][0], C1, D0, 4.6, 2.6, 400); melaju('transbatam', D0, D1, 2.6, 1.7, 372, 'bus', jenis_o=dict(ukuran=.15, muncul=round(D0 - .5, 2), bunyi='telolet', bunyi_t=round(D0 - .1, 2)), naik_max=6.5)
s(k).update(peta=peta(TI['batam'], G('batam', .02)), popup=[stiker('BATU AMPAR|BATAM', .1, e1 - .1, x=540, y=440, fs='74|46', warna='kuning|krem', rot=-.03), deret(e1 + .15, min(T - .3, e1 + 3.5), ('bus', 'BUS TRANS BATAM'))], info=[kartu(e1 + .35, T - .25, 4, 'hijau', 'Bus Trans Batam', 'Batu Ampar ke Batam Center', [('uang', 'Rp5.000'), ('jam', '±9 km')])])
# ================ 6 feri ke Singapura
k = 'feri'; T = l(k); e1, e2 = tk(k, 'tiket', 2.1), tk(k, 'belum', 4.7); E0 = tt(k, .35); E1 = tt(k, T - .55)
terbang(J['transbatam'][-1], J['feri'][0], D1, E0, 1.7, 1.9, 362); w6 = melaju('feri', E0, E1, 1.9, 1.9, 380, 'feri', jenis_o=dict(ukuran=.19, muncul=round(E0 - .55, 2), bunyi='terompet', bunyi_t=round(E0 - .05, 2)), naik_max=26, mt=50, halus_=.03)
s(k).update(peta=peta(TI['singapura'], G('singapura', T - 1.5)), popup=[stiker('NYEBRANG KE|SINGAPURA!', .2, e1 - .4, x=540, y=440, fs='50|84', warna='krem|merah', rot=-.03), deret(e1 - .1, T - .35, ('feri1', 'FERI BATAM KE SINGAPURA'), ('feri2', 'TIBA DI HARBOURFRONT'))],
    info=[kartu(e1 + .1, T - .3, 5, 'emas', 'Feri Batam ke Singapura', 'Batam Center ke HarbourFront', [('uang', '±Rp380.000'), ('uang', '+ pajak Rp165.000')])])
# ================ 7 MRT, bus, Shuttle Tebrau
k = 'singapura'; T = l(k); e1, e2, e3, e4 = tk(k, 'naik', 1.2), tk(k, 'sambung', 4.6), tk(k, 'terus', 6.2), tk(k, 'lima', 8.2); F0 = tt(k, .45); F1 = tt(k, e2 - .05); H0 = F1 + .1; H1 = tt(k, e3 - .05); I0 = tt(k, e3 + .35); I1 = tt(k, T - .75)
terbang(J['feri'][-1], J['mrt'][0], E1, F0, 1.9, 1.5, 384); melaju('mrt', F0, F1, 1.5, 2.2, 388, 'kereta', jenis_o=dict(warna='mrt', gerbong=5, ukuran=.082, muncul=round(F0 - .4, 2), hilang=round(F1 - .05, 2)), naik_max=22, mt=52, halus_=.03)
melaju('busw', H0, H1, 2.2, 1.7, 378, 'bus', jenis_o=dict(ukuran=.14, warna=dict(badan='#2fae5e', garis='#f4f6f8'), muncul=round(H0, 2), hilang=round(H1 - .1, 2)), naik_max=3); terbang(J['busw'][-1], J['tebrau'][0], H1, I0, 1.7, 1.45, 372); melaju('tebrau', I0, I1, 1.45, 1.45, 384, 'kereta', jenis_o=dict(warna='tebrau', gerbong=3, ukuran=.095, muncul=round(I0 - .05, 2), bunyi='klakson', bunyi_t=round(I0 - .1, 2)), naik_max=2.2)
s(k).update(peta=peta(TI['johor'], G('singapura', .02, label=False), G('johor', T - 1.3)), popup=[deret(.5, e2 - .2, ('mrt1', 'MRT SINGAPURA'), ('mrt2', 'TURUN DI WOODLANDS')), deret(e2, T - .35, ('berth', 'BUS KE POS PERBATASAN'), ('tebrau1', 'KTM SHUTTLE TEBRAU', e3 + .05), ('jb', 'TIBA DI JB SENTRAL'))],
    info=[kartu(e1 - .1, e2 - .15, 6, 'merah', 'MRT Singapura', 'HarbourFront ke Woodlands', [('uang', '±Rp36.000'), ('jam', '±45 menit')]), kartu(e2 + .25, e3 - .1, 7, 'hijau', 'Bus ke pos perbatasan', 'Woodlands Train Checkpoint', [('uang', '±Rp20.000'), ('cek', 'Cap paspor di sini')]), kartu(e3 + .15, T - .3, 8, 'biru', 'KTM Shuttle Tebrau', 'Woodlands ke JB Sentral, Johor', [('uang', '±Rp70.000'), ('jam', '5 menit')])])
# ================ 8 Malaysia: kabar baru, ganti kereta di KL
k = 'malaysia'; T = l(k); g1, g2, g3, g4, g5 = tk(k, 'mulai', 1.0), tk(k, 'nggak', 3.4), tk(k, 'kamu', 6.3), tk(k, 'totalnya', 8.4), tk(k, 'ambil', 11.2); TGH = (102.3, 4.4)
K0 = tt(k, g3 - 1.5); K1 = tt(k, g4 + .2); M0 = tt(k, g5 + .3); M1 = tt('padang', .9)
terbang(J['tebrau'][-1], TGH, I1 + .1, tt(k, g1 + .7), 1.45, 1230, 352, MP, 44, OP, .06); terbang(TGH, J['jbkl'][0], K0 - 1.35, K0, 1230, 60, 350, 44, 50, .06, OP)
melaju('jbkl', K0, K1, 60, 2.0, 378, 'kereta', jenis_o=dict(warna='ets', gerbong=5, ukuran=.085, muncul=round(K0 - .7, 2), bunyi='klakson', bunyi_t=round(K0 - .2, 2)), m0=50, naik_max=190, hilang=round(M0 - K0 + 1.0, 2)); putar(M0, J['klpb'][0], 20, 1.75)
melaju('klpb', M0, M1, 1.75, 1.1, 384, 'kereta', jenis_o=dict(warna='ets', gerbong=5, ukuran=.085, muncul=round(K1 + .2, 2)), naik_max=300)
LGS = [J['jbkl'][i] for i in range(0, len(J['jbkl']), 40)] + [J['klpb'][i] for i in range(0, len(J['klpb']), 40)]; fl, _ = jalur(LGS); garis([fl(i / 300) for i in range(301)], tt(k, g1 + .55), 1.2, '#ff5a5a', 9, hilang=round(g3 - 2.0 - g1, 2), kepala=True)
s(k).update(peta=peta(TI['kl'], G('johor', .02), G('padang', g1 + 1.3), G('kl', g3 - .2)), popup=[stiker('JADWAL BARU!', .1, g1 - .38, x=540, y=430, fs=84, warna='merah', rot=-.03), stiker('MULAI|1 JANUARI 2027', g1 - .05, g2 - g1 - .2, x=540, y=440, fs='46|76', warna='krem|kuning', rot=-.03),
    stiker('KERETA LANGSUNG', g2 - .05, g3 - g2 - .25, x=540, y=385, fs=56, warna='krem', rot=-.03), stiker('DIHAPUS!', g2 + .75, g3 - g2 - 1.05, x=540, y=535, fs=104, warna='merah', rot=-.04, masuk='jleb', jatuh=.22), stiker('GANTI KERETA DI|KUALA LUMPUR', g3 - .1, g4 - g3 - .15, x=540, y=440, fs='46|78', warna='krem|kuning', rot=-.03), deret(g4, g5 - .15, ('ets1', 'KERETA ETS MALAYSIA')),
    gambar('jadwal', g5 - .05, T - .1, 540, 600, 930)], info=[kartu(g4 + .15, T - .2, 9, 'emas', 'ETS Malaysia, 2 tiket', 'Johor ke KL, lalu KL ke Padang Besar', [('uang', '±Rp900.000'), ('cek', 'Ganti di KL Sentral')])])
# ================ 9 Padang Besar: dua cap
k = 'padang'; T = l(k); h1, h2, h3 = tk(k, 'keluar', 3.0), tk(k, 'masuk', 4.0), tk(k, 'di', 4.8, 0); N0 = tt('bangkok', .35)
putar(N0, J['thai'][0], 34, 1.0)
s(k).update(peta=peta(TI['padang'], G('padang', .02)), popup=[deret(.75, h1 - .15, ('gerbang', 'STASIUN PADANG BESAR')), gambar('cap_keluar', h1 - .1, T - .15, 330, 1150, 430, -.12), gambar('cap_masuk', h2 - .1, T - .15, 750, 1170, 430, .10)])
# ================ 10 kereta malam ke Bangkok
k = 'bangkok'; T = l(k); i1, i2, i3 = tk(k, 'kursi', 2.0), tk(k, 'enam', 4.4), tk(k, 'sampai', 6.0); P1 = tt(k, i3 + .05)
melaju('thai', N0, P1, 1.0, .95, 392, 'kereta', jenis_o=dict(warna='thai', gerbong=6, ukuran=[[N0, .105], [N0 + 1, .085]], muncul=round(N0 - 1.2, 2), hilang=round(ujung(k, 1.0), 2), bunyi='klakson', bunyi_t=round(N0 - .2, 2)), naik_max=560, hilang=round(P1 - N0 + .5, 2))
s(k).update(peta=peta(TI['bangkok'], G('padang', .02, label=False), G('bangkok', i3 - .15)), popup=[deret(.45, i2 - .2, ('thai', 'KERETA MENUJU BANGKOK')), stiker('16 JAM|KEMUDIAN...', i2 - .05, i3 - i2 - .1, x=540, y=440, fs='92|52', warna='kuning|krem', rot=-.03), stiker('SAMPAI', i3 - .05, T - i3 + .1, x=540, y=375, fs=66, warna='krem', rot=-.03), stiker('BANGKOK!', i3 + .15, T - i3 - .1, x=540, y=535, fs=118, warna='merah', rot=-.04, masuk='jleb', jatuh=.22)],
    info=[kartu(i1 - .15, i3 - .1, 10, 'ungu', 'Kereta malam ke Bangkok', 'Padang Besar ke Krung Thep Aphiwat', [('uang', 'Kursi ±Rp200.000'), ('uang', 'Kasur ±Rp460.000')])])
# ================ 11 rincian
k = 'rekap'; T = l(k); j1, j2 = tk(k, 'ini', 4.0), tk(k, 'sekali', 2.3); R0 = ujung('bangkok', .15); putar(R0, J['thai'][-1], 14, .98); terbang(J['thai'][-1], SEMUA, R0, tt(k, j1 - .1), .98, DS, 356, MP, MS, OP, OS)
utuh(tt(k, .9), 1.5, 99, lebar=9); s(k).update(peta=peta(SEMUA, *[G(q, 1.0 + .12 * n) for n, q in enumerate(('jogja', 'jakarta', 'singapura', 'kl', 'bangkok'))]), popup=[stiker('TOTALNYA|±Rp2,3 JUTA', .15, j1 - .4, x=540, y=420, fs='56|100', warna='krem|merah', rot=-.03), stiker('SEKALI JALAN, BELUM MAKAN', j2, j1 - j2 - .2, x=540, y=640, fs=38, warna='kuning', rot=.02),
    gambar('rincian', j1 - .1, T - .05, 540, 850, 1000)]); kunci(ujung(k, 0), SEMUA, DS * .97, MS, ARAH['v'] + 5, 'inOutSine', off=OS)
# ================ 12 penutup
k = 'penutup'; T = l(k); z1 = tk(k, 'tag', 2.4); AKH = sum(L) + .5 + EKOR; kunci(AKH, (104.9, .8), DS * .92, MS + 2, ARAH['v'] + 12, 'inOutSine', off=OS)
s(k).update(peta=peta(SEMUA, *[G(q, .02) for q in ('jogja', 'jakarta', 'singapura', 'kl', 'bangkok')]), popup=[stiker('MAU NGAJAK|SIAPA?', .1, T + EKOR - .5, x=540, y=300, fs='56|92', warna='krem|kuning', rot=-.03)])

# ================ argo ongkos: bertambah tiap naik kendaraan
AR = [('jogja', tk('jogja', 'tujuh', 3.4), 74000, 'KA Bengawan'), ('priok', tk('priok', 'tiga', 2.9), 3000, 'KRL ke Tanjung Priok'), ('kelud', tk('kelud', 'empat', 3.0), 407000, 'Kapal KM Kelud'), ('batam', tk('batam', 'lima', 3.4), 5000, 'Trans Batam'), ('feri', tk('feri', 'tiga', 2.8), 380000, 'Feri ke Singapura'), ('feri', tk('feri', 'belum', 4.7), 165000, 'Pajak dan biaya feri'),
      ('singapura', tk('singapura', 'tiga', 2.9), 36000, 'MRT Singapura'), ('singapura', tk('singapura', 'sambung', 4.6) + .3, 20000, 'Bus ke perbatasan'), ('singapura', tk('singapura', 'terus', 6.2) + .4, 70000, 'Shuttle Tebrau'), ('malaysia', tk('malaysia', 'sembilan', 9.0), 900000, 'ETS Malaysia, 2 tiket'), ('bangkok', tk('bangkok', 'dua', 2.9), 200000, 'Kereta ke Bangkok')]
a0 = tt('jogja', .9); s('jogja')['popup'].append(dict(jenis='argo', pemicu=.9, durasi=round(ujung('bangkok', -.1) - a0, 2), y=236, w=800, fs=56, judul='TOTAL ONGKOS', awal='per Januari 2027', isi=[dict(pemicu=round(tt(k, t) - T0[NO['jogja']], 2), tambah=v, teks=n) for k, t, v, n in AR])); print('total argo', sum(v for _, _, v, _ in AR))

KAM.sort(key=lambda q: q['t'])
for q in KAM:
    a = max(i for i in range(len(VO)) if T0[i] <= q['t'] + 1e-6 or i == 0); t_ = q.pop('t'); S[a].setdefault('kamera3d', []).append(dict(pemicu=round(t_ - T0[a], 3), **q))
for a in S:
    for q in a['popup'] + a['info']:
        for k in [k for k, v in q.items() if v is None]: q.pop(k)
TT = json.load(open('titik.json')); G3 = dict(acuan='bumi_3d', huruf='komik', logo_akun=True, cta_durasi=3.2, hud=False, video_hemat=True, awan_bumi=.42)
SB = dict(judul_video='Jogja ke Bangkok tanpa pesawat', kredit='Citra: Esri · Peta: © OpenStreetMap, Overture · Harga dan jadwal dicek 1 Januari 2027', label_wilayah='', kata_kunci=['dua', 'jutaan', 'kereta', 'Jogja', 'Bangkok', 'pesawat', 'kapal', 'empat', 'negara', 'Lempuyangan', 'Bengawan', 'tujuh', 'puluh', 'Senen', 'KRL', 'Priok', 'tiga', 'ribu', 'Kelud', 'Batam', 'ratus', 'ribuan', 'jadwalnya', 'Trans', 'lima', 'Singapura', 'pajak', 'pelabuhan', 'HarbourFront', 'MRT', 'Woodlands', 'Shuttle', 'Tebrau', 'Johor', 'baru', 'Januari', '2027', 'langsung', 'Kuala', 'Lumpur', 'sembilan', 'setengah', 'enam', 'Padang', 'Besar', 'dicap', 'Malaysia', 'Thailand', 'malam', 'screenshot'],
  jeda_antar_adegan=JEDA, ekor=EKOR, peta=dict(bumi=dict(zoom_umum=16, zoom_min=4, tinggi_awan_km=3.2), kamera=dict(lon=TT['pusat'][0], lat=TT['pusat'][1], zoom=6), penanda=PINA, rute=RUTE, model=[], kendaraan=KEND), **{'3d': G3}, adegan=S)
json.dump(SB, open('storyboard.json', 'w'), ensure_ascii=False, indent=1); print('adegan', len(S), 'durasi', round(AKH, 1), 'kata terukur' if KATA else 'perkiraan', 'kunci', sum(len(a.get('kamera3d', [])) for a in S)); [print('  ', *x) for x in LAJU]
