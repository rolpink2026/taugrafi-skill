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

# ================ versi 2 (1-1-2027): video asli besar, peta tenang, tanpa kendaraan 3D. Kamera mengikuti titik cahaya seperti Doro, pindah tempat hanya saat tertutup video.
from scipy.interpolate import PchipInterpolator as PC
AKUN = 'VIDEO: @muhammadezrap2'
def vid(n, t, **k):
    if 'lama' in k: return dict(gambar=foto(n), pemicu=round(t, 3), lama_=k.pop('lama'), **k)      # foto diam, mendekat pelan
    v = json.load(open(f'foto/vid_{n}.json')); return dict(video=v, pemicu=round(t, 3), lama_=v['n'] / v['fps'], **k)
def liputan(t, sampai, isi, panel=None, adegan=None, **k):      # isi: [(nama, {opsi}), ...] berurutan sejak t
    if adegan and k.get('langsung'): t = bk(tt(adegan, t)) - tt(adegan)
    R = []; x = t
    for q in isi: n, o = (q, {}) if isinstance(q, str) else q; R.append(vid(n, x, **o)); x += R[-1]['lama_']
    sisa = x - sampai; print(f"  liputan {'+'.join((q['video']['lembar'][9:-4] if 'video' in q else q['gambar'][5:-4]) for q in R):32s} {sampai - t:.2f} dtk, {'lebih' if sisa >= 0 else 'KURANG'} {abs(sisa):.2f}"); [q.pop('lama_') for q in R]
    return dict(jenis='liputan', pemicu=round(t, 3), durasi=round(sampai - t, 3), isi=R, kredit=AKUN, **({'panel': panel} if panel else {}), **k)
def panel(nomor, warna, nama, rute, harga, t, dari, tambah): return dict(nomor=nomor, warna=warna, nama=nama, rute=rute, harga=harga, harga_pemicu=round(t, 2), total=[dari, dari + tambah])
def lompat(t): KAM.append(dict(KAM[-1], t=round(t, 3)))
bk = lambda t: (math.floor(t * 30) + .5) / 30      # tengah antarbingkai: potongan gambar dan pindah kamera jatuh di bingkai yang sama
def pindah(t, p, d, m, a, off=.27, sampai=None, da=5):      # kamera pindah tepat saat gambarnya dipotong; petanya (buram di belakang panel) berputar pelan
    lompat(bk(t) - .002); KAM.append(dict(t=round(bk(t) - .001, 3), lon=p[0], lat=p[1], jarak_km=d, miring=m, arah=a, off=off, ease='lin')); ARAH['v'] = a
    if sampai: kunci(sampai, p, d, m, a + da, 'inOutSine', off)
def ikuti(P, waktu_km, bidikan, lebar=8, hilang=99, warna='#ffd84a', depan=.0, halus_km=8):
    """titik cahaya berjalan menurut waktu_km [(detik, km)], kamera mengikutinya dengan jarak dari bidikan [(detik, jarak, miring, arah, off)]"""
    f, J_ = jalur(P); K = PC([a for a, _ in waktu_km], [min(J_, b) for _, b in waktu_km]); t0, t1 = waktu_km[0][0], waktu_km[-1][0]; M = 900
    garis([f(float(K(t0 + (t1 - t0) * math.acos(1 - 2 * i / M) / math.pi)) / J_) for i in range(M + 1)], t0, t1 - t0, warna, lebar=lebar, hilang=hilang, bunyi=False)
    W = [b[0] for b in bidikan]; F = [PC(W, [math.log(b[k]) if k == 1 else b[k] for b in bidikan]) for k in (1, 2, 3, 4)]; n = max(8, round((W[-1] - W[0]) / .1))
    for i in range(n + 1):
        t = W[0] + (W[-1] - W[0]) * i / n; s_ = float(K(max(t0, min(t1, t)))); c = [f(max(0, min(J_, s_ + halus_km * j)) / J_) for j in range(-6, 7)]
        kunci(t, (sum(p[0] for p in c) / 13, sum(p[1] for p in c) / 13), math.exp(float(F[0](t))), float(F[1](t)), float(F[2](t)), off=float(F[3](t)))
    return lambda km_: t0 + (t1 - t0) * next(i / 2000 for i in range(2001) if float(K(t0 + (t1 - t0) * i / 2000)) >= km_ - .5)
URUT = ['bengawan', 'krl', 'kelud', 'transbatam', 'feri', 'mrt', 'busw', 'tebrau', 'jbkl', 'klpb', 'thai']; UTUH = [p for k in URUT for p in J[k]]; fu, Ju = jalur(UTUH); cap = lambda k: min(((km(fu(i / 1500), TI[k]), i / 1500 * Ju) for i in range(1501)))[1]
KM_ = {k: cap(k) for k in ('jakarta', 'singapura', 'kl', 'bangkok')}; print('km di kota', {k: round(v) for k, v in KM_.items()}, 'total', round(Ju))
# ================ 0-1 pembuka: empat potongan cepat, lalu bumi; garisnya berjalan mengikuti ucapan sampai Bangkok
T = l('hook'); b1 = tk('hook', 'dari', 2.8); G0 = tt('hook', b1 + .05); k = 'janji'; c1, c2 = tk(k, 'lautnya', 1.9), tk(k, 'empat', 4.6); G1 = ujung(k, -.25)
H = liputan(-.5, b1 + .1, [('ka', {}), ('kelud2', {}), ('ets', {}), ('thai', {})], langsung=True); tb = [-.5, .75, 1.5, 2.15]
for q, t in zip(H['isi'], tb): q['pemicu'] = t
H['isi'][0]['bunyi'] = 'klakson'; H['isi'][0]['bunyi_jeda'] = .55
kunci(0, TI['jogja'], 1500, 44, -14, off=.03); lompat(G0 - .3)
lw = ikuti(UTUH, [(G0, 0), (tt(k, 1.0), 330), (tt(k, c1), KM_['jakarta'] + 40), (tt(k, c1 + 1.75), KM_['singapura']), (tt(k, c1 + 2.25), KM_['kl']), (tt(k, c1 + 2.7), KM_['kl'] + 560), (G1, Ju)], [(G0 - .29, 1500, 44, -14, .03), (tt(k, c1), 1750, 44, -10, .03), (tt(k, c2), 2500, 42, -6, .05), (ujung(k, .2), 3700, 38, -2, .02)], lebar=10, hilang=round(ujung(k, .4) - G0, 2), halus_km=22)
s('hook').update(peta=peta(TI['jogja'], G('jogja', b1 + .1)), popup=[H, stiker('JOGJA KE|BANGKOK', -.6, b1 + .55, x=540, y=430, fs='84|120', warna='krem|kuning', rot=-.03), stiker('CUMA 2 JUTAAN!', .35, b1 - .4, x=540, y=1352, fs=82, warna='merah', rot=-.02)])
s(k).update(peta=peta(SEMUA if 'SEMUA' in globals() else (104.9, .6), *[G(q, lw(KM_[q]) - tt(k)) for q in ('jakarta', 'singapura', 'kl', 'bangkok')]), popup=[stiker('TANPA PESAWAT!', .15, c1 - .35, x=540, y=380, fs=78, warna='merah', rot=-.03), stiker('LAUTNYA|NAIK KAPAL', c1, c2 - c1 - .25, x=540, y=400, fs='52|82', warna='krem|biru', rot=.02), stiker('4 NEGARA', c2 - .05, l(k) - c2 - .3, x=540, y=300, fs=84, warna='kuning', rot=-.03), gambar('bendera', c2 + .1, l(k) - .32, 540, 492, 800)])
# ================ 2 KA Bengawan
k = 'jogja'; T = l(k); e2, e3 = tk(k, 'tujuh', 3.6), tk(k, 'paginya', 4.9); b = e3 - .72; P = J['bengawan']
s(k).update(peta=peta(TI['jogja'], G('jogja', b + .05), G('jakarta', T - .85)), popup=[liputan(.0, b + .2, [('lempuyangan', dict(lama=1.0, fokus_x=.72, fokus=.8, kredit='KERETA DI LEMPUYANGAN · FOTO: RIZAL FEBRI / WIKIMEDIA COMMONS')), ('papan', {}), ('ka', dict(bunyi='klakson', bunyi_jeda=.3)), ('plat', {})], panel(1, 'oranye', 'KA Bengawan', 'Lempuyangan ke Pasar Senen', 'Rp74.000', e2 - .05, 0, 74000), k, langsung=True), stiker('JOGJA KE JAKARTA', b + .35, 1.0, x=540, y=380, fs=56, warna='krem', rot=-.02), stiker('PAGINYA SUDAH|DI JAKARTA', b + 1.6, T - b - 1.85, x=540, y=400, fs='46|78', warna='krem|kuning', rot=-.03)])
t0 = tt(k, b); pindah(tt(k, 0), (110.0, -7.7), 260, 50, -30); KAM.pop(); ikuti(P, [(t0 + .2, 0), (ujung(k, -.75), 999)], [(bk(tt(k, 0)) - .001, 260, 50, -31, .25), (t0 - .9, 260, 50, -26, .25), (t0 + .2, 260, 50, -24, .03), (t0 + 1.4, 285, 48, -17, .03), (ujung(k, .1), 240, 50, -10, .03)], lebar=9, hilang=9)
# ================ 3 KRL
k = 'priok'; T = l(k); e1 = tk(k, 'tiga', 2.9)
s(k).update(peta=peta(TI['jakarta'], G('jakarta', .0)), popup=[liputan(0, T - .1, [('hall', {}), ('krl1', {}), ('krl2', {})], panel(2, 'merah', 'KRL Commuter Line', 'Pasar Senen ke Tanjung Priok', 'Rp3.000', e1 - .05, 74000, 3000), k, langsung=True, langsung_habis=True)])
pindah(tt(k, 0), (106.862, -6.145), 26, 50, -12, sampai=ujung(k, -.12))
# ================ 4 KM Kelud
k = 'kelud'; T = l(k); e1, e2, e3 = tk(k, 'empat', 3.1), tk(k, 'kapalnya', 4.4), tk(k, 'cek', 6.2); b = e2 - .35; P = J['kelud']
s(k).update(peta=peta(TI['batam'], G('batam', T - 1.0)), popup=[liputan(-.1, b + .2, [('kmkelud', dict(lama=.75, kredit='FOTO: MYBOTTLE6969 / WIKIMEDIA COMMONS')), ('kelud1', {}), ('cerobong', {}), ('kelud2', dict(bunyi='terompet'))], panel(3, 'biru', 'Kapal KM Kelud', 'Tanjung Priok ke Batam, ±30 jam', '±Rp407.000', e1 - .05, 77000, 407000), k, langsung=True), stiker('NGGAK|TIAP HARI!', e2, T - e2 - .1, x=540, y=400, fs='58|88', warna='krem|merah', rot=-.03), stiker('CEK JADWAL PELNI', e3 - .1, T - e3, x=540, y=615, fs=46, warna='kuning', rot=.02)])
t0 = tt(k, b); lompat(bk(tt(k, -.1)) - .002); ikuti(P, [(t0 + .2, 30), (ujung(k, -.4), 9999)], [(bk(tt(k, -.1)) - .001, 560, 48, -29, .25), (t0 - .9, 560, 48, -24, .25), (t0 + .2, 560, 48, -22, .05), (t0 + 2.0, 600, 46, -14, .05), (ujung(k, .1), 520, 48, -6, .05)], lebar=9, hilang=9, halus_km=12)
AKHIR = ujung(k, .0)
# ================ 5 bus Trans Batam
SBL = (104.9, .6); tetap = lambda t0, t1, p, d, m, a, off, da=5, dd_=.97: (KAM.append(dict(t=round(t0, 3), lon=p[0], lat=p[1], jarak_km=d, miring=m, arah=a, off=off, ease='lin')), KAM.append(dict(t=round(t1, 3), lon=p[0], lat=p[1], jarak_km=round(d * dd_, 3), miring=m, arah=a + da, off=off, ease='inOutSine')))      # peta tenang: hanya berputar pelan
k = 'batam'; T = l(k); e1, e2 = tk(k, 'naik', 1.3), tk(k, 'lima', 3.7); kunci(tt(k, 1.15), (104.03, 1.14), 52, 50, -12, 'inOutSine', .03); pindah(tt(k, e1 - .05), J['feri'][0], 78, 52, -40); KAM.pop()
s(k).update(peta=peta(TI['batam'], G('batam', .02)), popup=[stiker('SAMPAI BATAM', .1, e1 - .3, x=540, y=400, fs=72, warna='kuning', rot=-.03), liputan(e1 - .05, T - .05, [('bus', dict(bunyi='telolet')), ('busdalam', {}), ('halte', {})], panel(4, 'hijau', 'Bus Trans Batam', 'Batu Ampar ke Batam Center', 'Rp5.000', e2 - .05, 484000, 5000), k, langsung=True)])
# ================ 6 feri
k = 'feri'; T = l(k); e1, e2, e3 = tk(k, 'tiket', 2.3), tk(k, 'tiga', 3.1), tk(k, 'belum', 4.9); f0 = tt(k, .15); tb_ = bk(tt('batam', tk('batam', 'naik', 1.3) - .05)) - .001
ikuti(J['feri'], [(f0, 0), (tt(k, e1 - .1), 999)], [(tb_, 78, 52, -41, .22), (f0 - .9, 78, 52, -36, .22), (f0, 78, 52, -34, .03), (tt(k, e1 + .2), 74, 52, -22, .03)], lebar=9, hilang=9, halus_km=2)
s(k).update(peta=peta(TI['singapura'], G('batam', .02), G('singapura', e1 - .35)), popup=[stiker('NYEBRANG KE|SINGAPURA!', .35, e1 - .65, x=540, y=400, fs='50|84', warna='krem|merah', rot=-.03), liputan(e1 + .4, T - .05, [('feri', dict(bunyi='terompet')), ('ferikursi', {}), ('pelabuhan', {})], dict(panel(5, 'emas', 'Feri ke Singapura', 'Batam Center ke HarbourFront', '±Rp380.000', e2 - .05, 489000, 380000), tambahan=dict(teks='+ pajak dan biaya pelabuhan Rp165.000', pemicu=round(e3, 2), total=[869000, 1034000])), k, langsung=True, langsung_habis=True)]); pindah(tt(k, e1 + .4), (103.822, 1.262), 13, 54, -20, sampai=ujung(k, -.08))
# ================ 7 MRT, bus, Shuttle Tebrau
k = 'singapura'; T = l(k); e1, e2, e3, e4 = tk(k, 'tiga', 2.8), tk(k, 'sambung', 4.2), tk(k, 'terus', 6.1), tk(k, 'lima', 8.1); pindah(tt(k, -.06), (103.815, 1.345), 46, 50, -12, sampai=tt(k, e3) - .01); lompat(bk(tt(k, e3)) - .002)
ikuti(J['tebrau'], [(tt(k, e4 - .1), 0), (ujung(k, -.55), 99)], [(bk(tt(k, e3)) - .001, 7.5, 54, -37, .25), (tt(k, e4 - .95), 7.5, 54, -32, .25), (tt(k, e4 - .25), 7.5, 54, -30, .04), (ujung(k, .1), 6.8, 54, -18, .04)], lebar=11, hilang=9, halus_km=.1)
s(k).update(peta=peta(TI['johor'], G('johor', T - .7)), popup=[liputan(-.06, e2 + .02, [('mrtfoto', dict(lama=1.1, kredit='FOTO: LN9267 / WIKIMEDIA COMMONS')), ('mrt', {}), ('mrtperon', {}), ('wdl', {})], panel(6, 'merah', 'MRT Singapura', 'HarbourFront ke Woodlands', '±Rp36.000', e1 - .05, 1034000, 36000), k, langsung=True, langsung_habis=True), liputan(e2, e3 + .02, [('berth', {})], panel(7, 'hijau', 'Bus ke perbatasan', 'Woodlands Train Checkpoint', '±Rp20.000', e2 + .55, 1070000, 20000), k, langsung=True, langsung_habis=True),
    liputan(e3, e4 - .2, [('tebraukursi', {}), ('tebrau', {})], panel(8, 'biru', 'KTM Shuttle Tebrau', 'Woodlands ke JB Sentral, Johor', '±Rp70.000', e3 + .7, 1090000, 70000), k, langsung=True), stiker('5 MENIT|SAMPAI JOHOR!', e4 + .2, T - e4 - .45, x=540, y=400, fs='84|62', warna='kuning|krem', rot=-.03)])
# ================ 8 Malaysia: garis langsung putus, ganti di KL (peta diam)
k = 'malaysia'; T = l(k); g1, g2, g3, g4, g5 = tk(k, 'mulai', 1.2), tk(k, 'nggak', 4.4), tk(k, 'kamu', 7.1), tk(k, 'totalnya', 9.1), tk(k, 'ambil', 11.4); SMJ = (102.1, 4.0)
k0 = ujung('singapura', .15); terbang(J['tebrau'][-1], SMJ, k0, tt(k, g1 + .55), 6.8, 1180, -4, 54, 40, .04, .07); kunci(ujung(k, .1), SMJ, 1120, 40, 2, 'inOutSine', .07)
LGS = J['jbkl'] + J['klpb']; fl, Jl = jalur(LGS); garis([fl(i / 400) for i in range(401)], tt(k, g1 + .6), 1.9, '#ff5a5a', 9, hilang=round(g2 + .75 - g1 - .6, 2), bunyi=False)
fk, _ = jalur(J['jbkl']); garis([fk(i / 300) for i in range(301)], tt(k, g3 + .1), 1.5, '#ffd84a', 10, hilang=99, bunyi=False); fp, _ = jalur(J['klpb']); garis([fp(i / 300) for i in range(301)], tt(k, g5 + .5), 2.4, '#ffd84a', 10, hilang=99, bunyi=False)
s(k).update(peta=peta(SMJ, G('johor', .02), G('padang', g1 + 2.3), G('kl', g3 + 1.5)), popup=[stiker('JADWAL BARU!', .1, g1 - .4, x=540, y=400, fs=84, warna='merah', rot=-.03), stiker('MULAI|1 JANUARI 2027', g1, g2 - g1 - .3, x=540, y=400, fs='46|76', warna='krem|kuning', rot=-.03), stiker('KERETA LANGSUNG', g2 - .05, g3 - g2 - .25, x=540, y=345, fs=56, warna='krem', rot=-.03), stiker('DIHAPUS!', g2 + .75, g3 - g2 - 1.05, x=540, y=495, fs=104, warna='merah', rot=-.04, masuk='jleb', jatuh=.22),
    stiker('GANTI KERETA DI|KUALA LUMPUR', g3, g4 - g3 - .3, x=540, y=400, fs='46|78', warna='krem|kuning', rot=-.03), liputan(g4 - .05, g5 + .05, [('ets', dict(bunyi='klakson')), ('etskursi', {})], panel(9, 'emas', 'Kereta ETS, 2 tiket', 'Johor ke KL, lalu KL ke Padang Besar', '±Rp900.000', g4 + .85, 1160000, 900000), k, langsung=True), gambar('jadwal', g5 + .15, T - .15, 540, 590, 940)])
# ================ 9 Padang Besar
k = 'padang'; T = l(k); h1, h2 = tk(k, 'keluar', 3.0), tk(k, 'masuk', 4.2)
s(k).update(peta=peta(TI['padang']), popup=[liputan(-.1, T - .02, [('pbperon', {}), ('gerbang', {}), ('gerbangfoto', dict(lama=9))], dict(nomor=None, warna='ungu', nama='Stasiun Padang Besar', rute='perbatasan Malaysia dan Thailand'), k, langsung=True, langsung_habis=True), gambar('cap_keluar', h1 - .1, T - .1, 320, 620, 470, -.12), gambar('cap_masuk', h2 - .1, T - .1, 750, 860, 470, .10)])
pindah(tt(k, -.1), TI['padang'], 9, 54, -14, sampai=ujung(k, -.08))
# ================ 10 kereta malam, sampai Bangkok
k = 'bangkok'; T = l(k); i1, i2, i3 = tk(k, 'dua', 3.4), tk(k, 'enam', 4.7), tk(k, 'sampai', 6.2); m0 = tt(k, i2 - .42); lompat(bk(tt(k, -.06)) - .002)
ikuti(J['thai'], [(m0, 0), (tt(k, i3 - .05), 9999)], [(bk(tt(k, -.06)) - .001, 640, 46, -18, .25), (m0 - .9, 640, 46, -12, .25), (m0, 640, 46, -10, .05), (tt(k, i3 + .2), 600, 46, 2, .05)], lebar=9, hilang=9, halus_km=12)
s(k).update(peta=peta(TI['bangkok'], G('padang', i2 - .2), G('bangkok', i3 - .2)), popup=[liputan(-.06, i2 - .38, [('thai', dict(bunyi='klakson')), ('wastafel', {}), ('rel', {}), ('bkkperon', {})], dict(panel(10, 'ungu', 'Kereta malam ke Bangkok', 'Padang Besar ke Krung Thep Aphiwat', '±Rp200.000', i1 - .05, 2060000, 200000), tambahan=dict(teks='kalau mau kasur ±Rp460.000', pemicu=round(i1 + .5, 2))), k, langsung=True), stiker('16 JAM|KEMUDIAN...', i2 + .05, i3 - i2 - .25, x=540, y=400, fs='92|52', warna='kuning|krem', rot=-.03),
    liputan(i3 - .03, T + .36, [('wat2', {})], None, k, tinggi=1380, langsung=True, langsung_habis=True), stiker('SAMPAI', i3, T - i3 - .1, x=540, y=330, fs=66, warna='krem', rot=-.03), stiker('BANGKOK!', i3 + .2, T - i3 - .3, x=540, y=490, fs=118, warna='merah', rot=-.04, masuk='jleb', jatuh=.22)])
pindah(tt(k, i3 - .03), (100.4893, 13.7440), 16, 54, -10, sampai=ujung(k, 1.1))
# ================ 11 rincian di atas bumi yang tenang
k = 'rekap'; T = l(k); j1, j2 = tk(k, 'ini', 5.0), tk(k, 'sekali', 2.7); cut_ = bk(tt(k, .35)) + 25 / 30; lompat(cut_ - .002); AKH = sum(L) + .5 + EKOR
ikuti(UTUH, [(tt(k, 1.75), 0), (tt(k, j1 - .2), Ju)], [(cut_ - .001, 4300, 34, -6, -.005), (tt(k, j1), 4250, 34, -4, -.005)], lebar=10, hilang=99, halus_km=1); [KAM.pop() for _ in range(sum(q['t'] > cut_ - .0015 for q in KAM))]
KAM.append(dict(t=round(cut_ - .001, 3), lon=SBL[0], lat=SBL[1], jarak_km=4300, miring=34, arah=-7, off=-.005, ease='lin')); kunci(AKH, (105.4, -.6), 3900, 36, 8, 'inOutSine', -.005)
s(k).update(peta=peta(SBL, *[G(q, 1.75 + .14 * n) for n, q in enumerate(('jogja', 'jakarta', 'singapura', 'kl', 'bangkok'))]), popup=[liputan(.35, 1.9, [('bangsue', {}), ('wat', {})], None, k, tinggi=1380, langsung=True), stiker('TOTALNYA|±Rp2,3 JUTA', .15, j1 - .4, x=540, y=400, fs='56|100', warna='krem|merah', rot=-.03), stiker('SEKALI JALAN, BELUM MAKAN', j2, j1 - j2 - .2, x=540, y=605, fs=38, warna='kuning', rot=.02), gambar('rincian', j1 - .1, T - .05, 540, 830, 1000)])
# ================ 12 penutup
k = 'penutup'; T = l(k); s(k).update(peta=peta(SBL, *[G(q, .02) for q in ('jogja', 'jakarta', 'singapura', 'kl', 'bangkok')]), popup=[stiker('MAU NGAJAK|SIAPA?', .1, T + EKOR - .5, x=540, y=300, fs='56|92', warna='krem|kuning', rot=-.03)])
AKHIR = AKH
KAM.sort(key=lambda q: q['t']); AKH = sum(L) + .5 + EKOR
for q in KAM:
    a = max(i for i in range(len(VO)) if T0[i] <= q['t'] + 1e-6 or i == 0); t_ = q.pop('t'); S[a].setdefault('kamera3d', []).append(dict(pemicu=round(t_ - T0[a], 3), **q))
for a in S:
    a.setdefault('peta', peta(TI['bangkok']))
    for q in a['popup'] + a['info']:
        for k in [k for k, v in q.items() if v is None]: q.pop(k)
TT = json.load(open('titik.json')); G3 = dict(acuan='bumi_3d', huruf='komik', logo_akun=True, cta_durasi=3.2, hud=False, video_hemat=True, awan_bumi=.16, guncang=0, goyang=.3)
KKT = json.load(open('../bangkok/storyboard.json'))['kata_kunci']
SB = dict(judul_video='Jogja ke Bangkok tanpa pesawat', kredit='Citra: Esri · Peta: © OpenStreetMap, Overture · Harga dan jadwal dicek 1 Januari 2027', label_wilayah='', kata_kunci=KKT, jeda_antar_adegan=JEDA, ekor=EKOR, peta=dict(bumi=dict(zoom_umum=16, zoom_min=4, tinggi_awan_km=3.2), kamera=dict(lon=TT['pusat'][0], lat=TT['pusat'][1], zoom=6), penanda=PINA, rute=RUTE, model=[]), **{'3d': G3}, adegan=S)
json.dump(SB, open('storyboard.json', 'w'), ensure_ascii=False, indent=1); print('adegan', len(S), 'kunci', sum(len(a.get('kamera3d', [])) for a in S), 'akhir bagian jadi', round(AKHIR, 2))
