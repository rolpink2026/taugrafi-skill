"""Penyusun storyboard.json 18 Titik Durian Karanganyar VERSI PENDEK ±2 menit: 7 tempat dijelaskan, 11 sisanya di papan daftar (popup "kilat"). Jalankan: python3 buat_sb.py"""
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
LEG = dict(barokah=700, gemblong=620, parno=520, ndeso=1100, tamansari=560, narto=600); BARU = ('gemblong', 'ndeso', 'narto')      # BARU = jalan yang dilompati tempat lain
A = jarang(garis('osrm_imam.json'), 620); JL = {k: jarang(garis(f"osrm_{'p_' if k in BARU else ''}{k}.json"), n) for k, n in LEG.items()}
S1 = dict(imam=[110.8742725, -7.5495671], barokah=[110.9458554, -7.5997245], duri=[110.980499, -7.6213234], gemblong=[110.9978681, -7.6142301], parno=[110.9888562, -7.6537162], loso=[110.9917111, -7.6729383], sampleng=[111.0051919, -7.6634042], sayogya=[111.0136557, -7.6588607], tarni=[111.0160491, -7.6595431],
          javenir=[111.0664966, -7.6154728], sentul=[111.0347441, -7.5920472], ndeso=[111.0082931, -7.5812205], tamansari=[111.0538477, -7.5631105], yanto=[111.0702834, -7.5378735], andri=[111.0718553, -7.554733], kesongo=[111.0735625, -7.5525625], darsono=[111.08433, -7.5640166], narto=[111.0879618, -7.5721344])
NM = dict(imam=('MBAH IMAM', 'biru'), barokah=('BAROKAH', 'ungu'), duri=('DURI DURIAN', 'ungu'), gemblong=('GEMBLONG 357', 'ungu'), parno=('PAK PARNO', 'oranye'), loso=('PAK LOSO', 'oranye'), sampleng=('SAMPLENG', 'oranye'), sayogya=('SAYOGYA86', 'oranye'), tarni=('MBAK TARNI', 'oranye'),
          javenir=('JAVENIR', 'pink'), sentul=('KEBUN SENTUL', 'hijau'), ndeso=('NDESO BUAH', 'hijau'), tamansari=('OMAH TAMANSARI', 'emas'), yanto=('MAS YANTO', 'emas'), andri=('MAS ANDRI', 'emas'), kesongo=('KESONGO', 'emas'), darsono=('MBAH DARSONO', 'emas'), narto=('PAK NARTO', 'emas'))
KU0 = list(S1); UTAMA = ['imam', 'barokah', 'gemblong', 'parno', 'ndeso', 'tamansari']; SISA = [k for k in KU0 if k not in UTAMA and k != 'narto']; KU = UTAMA + SISA + ['narto']      # KU0 = urutan jatuh pin (sama dengan versi panjang)
LB = {k: f'{i + 1} · {NM[k][0]}' for i, k in enumerate(KU)}; PIN = {LB[k]: (S1[k], NM[k][1]) for k in KU0}; PIN['SOLO'] = ([110.8290, -7.5716], 'merah')
PG = S1['narto']; TENGAH = (111.036, -7.603); IKK = dict(jarak_km=97, miring=22, arah=82); KABT = (110.955, -7.62); GP = (111.0800, -7.5615)      # GP = tengah empat titik Gempolan
S = [dict(vo=vo, wav=f'vo/{i}_{k}.wav', kartu=None, radar=False) for i, (k, vo) in enumerate(VO)]; L = [dur(i, k) + JEDA for i, (k, _) in enumerate(VO)]
s = lambda k: S[NO[k]]; l = lambda k: L[NO[k]]
foto = lambda n: f'foto/{n}.jpg'
T0 = [.5]; [T0.append(T0[-1] + x) for x in L]           # awal tiap adegan pada garis waktu video
KAM = []                                                # semua kunci kamera (detik video), dibagi ke adegan di akhir
DP, MP, OP = 1.7, 50, -.015                              # bidikan "pas" di pin: jarak km, miring, geser pin ke atas kartu
ARAH = {'v': 0}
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
OBJEK = {'imamrak': 'buah', 'barteras': 'lapak', 'parnodaging': 'daging', 'parnotumpuk': 'buah', 'ndesodahan': 'pohon berbuah', 'tamtunggul': 'buah', 'nartobesar': 'buah'}   # isi tiap foto selayar, wajib (references/selera-user.md)
def layar(n, t, d, pin=None, kr=None, **k): return dict(jenis='layar', gambar=foto(n), objek=OBJEK.get(n), pemicu=round(t, 2), durasi=round(d, 2), penanda=pin, kredit=kr, **k)
def info(t, sampai, **k): return dict(pemicu=round(t, 2), durasi=round(sampai - t, 2), y=940, cap_y=-34, **k)
def stiker(teks, t, d, fs=50, **k): return dict(jenis='stiker', teks=teks, pemicu=round(t, 2), durasi=round(d, 2), fs='|'.join(str(round(float(f) * 1.75)) for f in str(fs).split('|')), **k)
pil = lambda teks, warna, t: dict(teks=teks, warna=warna, pemicu=t)
G = lambda pin, t, **k: dict(penanda=pin, pemicu=round(t, 2), **k)
peta = lambda p, z=15, *g: dict(lon=p[0], lat=p[1], zoom=z, gumpalan=list(g))
RUTE = []; BERANGKAT = 1.2
def jalan(k, t0, t1):
    a = max(i for i in range(len(L)) if T0[i] <= t0 + 1e-6); RUTE.append(dict(titik=JL[k], warna='#fff06a', terang=4.0, lebar=10, naik=.06, kepala_naik=.06, adegan=a, pemicu=round(t0 - T0[a], 3), durasi=round(t1 - t0, 3)))
def tiba(k): s_ = panjang(JL[k]); d = max(1.7, min(5.0, 1.55 + .21 * s_)); return d, max(2.1, s_ * 1.57 / d / .73 / .85)
TB = lambda k: tiba(k)[0] - BERANGKAT
GM = lambda n: f'Foto: Google Maps · {n}'
hidup = lambda n, t, d, k, kr, **o: layar(n, t, d, LB[k], kr, **{'fokus': [.5, .5], **o})
def pola(n, t, d, judul, kr, sisi=-1, y=800): return dict(gambar=foto(n), pemicu=round(t, 2), judul=judul, kredit=kr, y=y, durasi=round(d, 2), sisi=sisi)
def kartu(k, t, sampai, nama, lokasi, rating, ulasan, ft, baris, cap=None, cepat=1.5, kredit='GOOGLE MAPS'):
    q = info(t, sampai, cepat=cepat, nomor=KU.index(k) + 1, warna=NM[k][1], nama=nama, lokasi=lokasi, rating=rating, ulasan=ulasan, baris=[dict(ikon=i, teks=b) for i, b in baris])
    if ft: q.update(foto=foto(ft), kredit=kredit)
    if cap: q['cap'] = cap
    return q
tt = lambda k, x=0: T0[NO[k]] + x
ujung = lambda k, x=0: T0[NO[k]] + l(k) + x
# ================ 0. poster + peta menyala
tk1, tk2, tg = tk('ikhtisar', 'kebunnya', 3.7), tk('ikhtisar', 'lapaknya', 4.8), tk('ikhtisar', 'gemblong', 6.6)
# pembuka cepat (permintaan user): poster penuh cuma 1 detik, pin pertama menancap sebelum detik 2, lalu beruntun sampai nama daerah selesai disebut
LP = [k for k in KU0 if k not in ('sentul', 'ndeso', 'gemblong')]; JA = [1.2, 1.46, 1.68]; JZ = max(2.9, min(3.4, tk('ikhtisar', 'karanganyar.', 2.4) + .75)); JA += [JA[-1] + (JZ - JA[-1]) * i / (len(LP) - 3) for i in range(1, len(LP) - 2)]
JP = {'sentul': tk1 - .05, 'ndeso': tk1 + .3, 'gemblong': tg - .1}; JP.update({k: JA[i] for i, k in enumerate(LP)})
KLP = [('imam', 'JATEN · 1', 'imamrak', -132, -250, [.5, .6]), ('barokah', 'KOTA · 3', 'barkartu', -340, -232, [.5, .5]), ('sampleng', 'JUMANTONO · 5', 'samdaging', 235, -90, [.5, .45]), ('javenir', 'KARANGPANDAN · 1', 'javpapan', 310, -110, [.5, .42]), ('ndeso', 'MOJOGEDANG · 2', 'ndesodahan', -314, -230, [.5, .55]), ('narto', 'KERJO · 6', 'nartobesar', -314, -205, [.5, .45])]
GB = {k: tk2 - .1 + .13 * i for i, (k, *_) in enumerate(q for q in KLP if q[0] != 'ndeso')}; GB['ndeso'] = JP['ndeso'] + .3      # gelembung foto: kebun saat "kebunnya", lapak saat "lapaknya"
def gel(t, akhir, jeda=0): return [dict(jenis='gelembung', gambar=foto(g), penanda=LB[k], pemicu=round((GB[k] if jeda == 0 else t + jeda * i), 2), durasi=round(akhir - (GB[k] if jeda == 0 else t + jeda * i), 2), dx=dx, dy=dy, r=67, warna=NM[k][1], nama=n, fokus=fk) for i, (k, n, g, dx, dy, fk) in enumerate(KLP)]
s('ikhtisar').update(judul=None, radar=False, wilayah_pemicu=.75, label_wilayah_pemicu=99, pil=[], peta=peta(TENGAH, 11, *[G(LB[k], JP[k], label=False) for k in KU0]),
  popup=[dict(jenis='poster', pemicu=-1.25, durasi=round(l('ikhtisar') + .98, 2), kecil=1.7, y=640, y_kecil=318, skala_kecil=.47, lencana='PETA LENGKAP', baris=[dict(teks='18 TITIK', warna='oranye', fs=250), dict(teks='DURIAN', warna='krem', fs=262), dict(teks='DI KARANGANYAR!', warna='biru', fs=122)],
      gambar_isi=[dict(gambar='foto/durian_stiker.png', x=10, y=590, lebar=690, rot=-.04)])] + gel(0, l('ikhtisar') - .1)
      + [stiker('KOK|GEMBLONG?', tg - .05, l('ikhtisar') - tg - .2, penanda=LB['gemblong'], x=270, y=345, fs='44|44', warna='krem|merah', rot=.05, panah=[-60, -90, -8, -14])])
# ================ hook: ketuk-ketuk durian
h1, h2, h5, h6 = tk('hook', 'ngetuk', .3), tk('hook', 'sama', 3.2), tk('hook', 'biar', 3.9), tk('hook', 'jawabannya', 5.0); MEND = round(tt('hook', h5) + 1.15, 2)      # ketuk durian maksimal 4 detik (permintaan user)
KT = [round(.36 + .4 * i, 2) for i in range(3)]; KT2 = [round(h2 + .12, 2)]
s('hook').update(judul='BIAR NGGAK ZONK?', judul_pemicu=round(h5 + .85, 2), pil=[], peta=peta(PG, 15),
  popup=[dict(jenis='belah', gambar='foto/ketuk_stiker.png', pemicu=0.0, masuk='lingkaran', iris=round(h5 - .1, 2), sudut=-14, tengah=.52, zoom=1.0,
              poster=dict(sinar_warna=['#d7a6ff', '#7a3fd6', '#260f5e', 'rgba(30,8,84,0.42)'], y=960, teks_y=-640, baris=[], gambar_isi=[dict(gambar='foto/ketuk_stiker.png', x=30, y=-10, lebar=850, rot=-.02, tunda=.05, ketuk=KT + KT2)])),
         *[stiker('TOK!', KT[i], h2 - KT[i] - .08, x=(800, 905, 760)[i], y=(330, 520, 700)[i] - 60, fs=(64, 72, 58)[i], warna=('kuning', 'krem', 'oranye')[i], rot=(-.1, .1, -.05)[i]) for i in range(3)],
         stiker('SAMA!', h2 - .06, h5 - h2 + .02, x=540, y=330, fs=104, warna='merah', rot=-.05),
         stiker('DI TITIK|TERAKHIR!', h6 + .1, l('hook') - h6 - .3, x=540, y=1080, fs='50|66', warna='krem|merah', rot=-.04)])
# ================ rute Solo -> Jaten
r1, r2, r3 = tk('rute', 'timur', 2.0), tk('rute', 'jaten.', 2.8), tk('rute', 'jodohkan', 4.4); RS = (3.1, l('rute') + 2.2)
RUTE.append(dict(titik=A, warna='#fff06a', terang=4.0, lebar=10, naik=.06, kepala_naik=.06, adegan=NO['rute'], pemicu=RS[0], durasi=round(RS[1] - RS[0], 2)))
s('rute').update(judul='MULAI DARI SOLO', judul_pemicu=.35, pil=[pil('KE TIMUR LEWAT JATEN', 'biru', round(r2 - .2, 2))], peta=peta((110.86, -7.56), 12, G('SOLO', 1.0)), popup=[stiker('KAMU|TIPE MANA?', r3 - .1, l('rute') - r3 + .1, x=540, y=760, fs='52|66', warna='krem|merah', rot=-.05)])
# ================ 1. Mbah Imam
a1, a2, a3, a4 = tk('imam', 'rumah', 3.0), tk('imam', 'katanya', 5.4), tk('imam', 'teh,', 6.6), tk('imam', 'kopi.', 8.2); T = l('imam')
s('imam').update(judul='RUMAH DURIAN MBAH IMAM', judul_pemicu=round(a1 - .3, 2), pil=[pil('NGRINGO · KEC. JATEN', 'biru', round(a1 + .4, 2))], peta=peta(S1['imam'], 15, G(LB['imam'], 1.5)),
  popup=[stiker('BUAT YANG MAGER!', .2, a1 - .5, x=540, y=760, fs=48, warna='biru', rot=-.04), hidup('imamrak', a1 - .05, a2 - a1 + .1, 'imam', GM('Rumah Durian Mbah Imam'), fokus=[.5, .6]), stiker('DAPAT TEH!', a3 - .15, T - a3 - .1, x=300, y=720, fs=46, warna='hijau', rot=-.06), stiker('+ KOPI?', a4 - .1, T - a4 + .15, x=835, y=605, fs=44, warna='oranye', rot=.07)],
  info=[kartu('imam', a2 + .1, T - .6, 'Rumah Durian Mbah Imam', 'Gunungsari, Ngringo, Jaten', 4.7, 218, 'imamdaging', [('jam', '24 jam (G-Maps)'), ('parkir', 'Parkir gratis')])])
# ================ 2. Barokah
b1, b2, b3 = tk('barokah', 'barokah', 3.0), tk('barokah', 'digantung', 4.6), tk('barokah', 'jemuran.', 6.8); T = l('barokah')
s('barokah').update(judul='BAROKAH DURIAN', judul_pemicu=round(b1 - .3, 2), pil=[pil('JUNGKE · KARANGANYAR KOTA', 'ungu', round(b1 + .5, 2))], peta=peta(S1['barokah'], 15, G(LB['barokah'], TB('barokah') - .3)),
  popup=[layar('barteras', b2 + .05, T - b2 - .6, LB['barokah'], GM('Barokah Durian, 2024'), utuh=True, latar='peta'), stiker('KAYAK JEMURAN!', b3 - .45, T - b3 + .2, x=540, y=1165, fs=50, warna='pink', rot=-.04)],
  info=[kartu('barokah', TB('barokah') - .1, b2, 'Barokah Durian', 'Mandungan, Jungke, Karanganyar', 4.7, 72, 'bardaging', [('cek', 'Makan di tempat')], cepat=1.0)])
# ================ 3. Gemblong 357
c1, c2, c3 = tk('gemblong', 'gemblong', 1.7), tk('gemblong', 'singkong', 3.8), tk('gemblong', 'selai', 4.6); T = l('gemblong'); tj = max(TB('gemblong') + .1, c1 + .15)
s('gemblong').update(judul='GEMBLONG DUREN 357', judul_pemicu=round(c1 - .3, 2), pil=[pil('POPONGAN · KARANGANYAR', 'ungu', round(c1 + .3, 2))], peta=peta(S1['gemblong'], 15, G(LB['gemblong'], TB('gemblong') - .3)),
  popup=[stiker('TAKUT DURI?', .15, c1 - .2, x=540, y=760, fs=56, warna='kuning', rot=.04), stiker('ISI SELAI DURIAN!', c2 - .05, T - c2 - .2, x=540, y=720, fs=46, warna='oranye', rot=-.04)],
  info=[kartu('gemblong', tj, T - .6, 'Gemblong Duren 357', 'Jl. Raya Solo–Tawangmangu Km 20', 4.6, 248, None, [('keranjang', 'Jajanan singkong')], cepat=1.4)])
# ================ 5. Pak Parno
d1, d2, d3, d4, d5 = tk('parno', 'duren', 2.8), tk('parno', 'musim', 5.2), tk('parno', 'seratus', 6.6), tk('parno', 'busuk,', 9.0), tk('parno', 'dipotong.', 11.0); T = l('parno')
s('parno').update(judul='DUREN PAK PARNO', judul_pemicu=round(d1 - .3, 2), pil=[pil('NGUNUT · KEC. JUMANTONO', 'oranye', round(d1 + .3, 2)), pil('HARGA MUSIM LALU · FEB 2026', 'emas', round(d2 + .1, 2))], peta=peta(S1['parno'], 15, G(LB['parno'], TB('parno') - .3)),
  popup=[hidup('parnodaging', max(TB('parno') + .1, d1 - .1), d2 - max(TB('parno') + .1, d1 - .1) + .35, 'parno', GM('Duren Pak Parno')), layar('parnotumpuk', d2 + .3, d4 - d2 - .55, LB['parno'], GM('Duren Pak Parno'), fokus=[.5, .5]), stiker('100 RIBU|DAPAT TIGA!', d3 - .1, d4 - d3 - .2, x=540, y=560, fs='70|58', warna='merah|krem', rot=-.05), stiker('BUSUK? DIPOTONG!', d5 - .55, T - d5 + .3, x=540, y=720, fs=44, warna='hijau', rot=.04)],
  info=[kartu('parno', d4 - .1, T - .65, 'Duren Pak Parno / Mbak Tari', 'Ngunut, Jumantono', 4.4, 294, 'parnodaging', [('jam', '08.00–20.00'), ('cek', 'Makan di tempat')], cepat=1.3)])
# ================ 12. Ndeso Buah
i1, i2, i3, i4 = tk('ndeso', 'ndeso', 2.0), tk('ndeso', 'katanya,', 3.0), tk('ndeso', 'nggak', 4.8), tk('ndeso', 'ditolak,', 7.2); T = l('ndeso'); tj = max(TB('ndeso') + .05, i1 - .2)
s('ndeso').update(judul='KEBUN NDESO BUAH', judul_pemicu=.4, pil=[pil('BULUREJO · SEWUREJO', 'hijau', .9)], peta=peta(S1['ndeso'], 15, G(LB['ndeso'], TB('ndeso') - .3)),
  popup=[hidup('ndesodahan', tj, i4 - tj - .7, 'ndeso', GM('Ndeso Buah'), fokus=[.5, .55]), stiker('BELUM LAYAK?|NGGAK DIJUAL!', i3 - .1, i4 - i3 - .65, x=540, y=560, fs='48|54', warna='krem|merah', rot=-.05), stiker('JANGAN BAPER!', i4 + .15, T - i4 - .3, x=540, y=715, fs=50, warna='pink', rot=.05)],
  info=[kartu('ndeso', i4 - .5, T - .55, 'Ndeso Buah Durian Plantation', 'Bulurejo, Sewurejo, Mojogedang', 4.5, 130, 'ndesokebun', [('jam', '06.00–18.00'), ('cek', 'Tanya stok dulu')], cepat=1.0)])
# ================ 13. Omah Durian Tamansari
j1, j2, j3, j4 = tk('tamansari', 'omah', 3.2), tk('tamansari', 'bulat', 4.8), tk('tamansari', 'duriannya', 7.4), tk('tamansari', 'tunggul', 8.8); T = l('tamansari')
s('tamansari').update(judul='OMAH DURIAN TAMANSARI', judul_pemicu=round(j1 - .3, 2), pil=[pil('TAMANSARI · KEC. KERJO', 'emas', round(j1 + .2, 2))], peta=peta(S1['tamansari'], 15, G(LB['tamansari'], TB('tamansari') - .3)),
  popup=[stiker('TIM CEK|BINTANG?', .9, j1 - 1.3, x=540, y=760, fs='46|62', warna='krem|kuning', rot=-.04), stiker('MASIH 5,0!', j2 - .05, j3 - j2 - .2, x=540, y=705, fs=72, warna='merah', rot=-.05), hidup('tamtunggul', j3 - .15, T - j3 - .15, 'tamansari', GM('Omah Durian Tamansari'), fokus=[.5, .4])],
  info=[kartu('tamansari', j1 + .3, j3 - .15, 'Omah Durian Tamansari', 'Sidomulyo, Tamansari, Kerjo', 5.0, 81, 'tamlogo', [('jam', '24 jam (G-Maps)'), ('kalender', 'Dibaca 24 Des 2026')], cepat=1.3)])
# ================ papan daftar 11 titik
FK = {round(x['koordinat'][1], 3): x for x in json.load(open('fakta.json'))['tempat']}
def baris(k, nama, lokasi, jam, gb=None, fk=None):      # bintang dan ulasan selalu dari fakta.json
    x = min(json.load(open('fakta.json'))['tempat'], key=lambda x: math.dist(x['koordinat'][::-1], S1[k])); q = dict(nama=f"{KU.index(k) + 1} · {nama}", lokasi=lokasi, warna=NM[k][1], rating=x['rating'], ulasan=x['ulasan'], jam=jam)
    if gb: q.update(gambar=foto(gb))
    if fk: q.update(fokus=fk)
    return q
DF = [baris('duri', 'Duri Durian', 'Jantiharjo, Karanganyar', '07.00–21.00', 'durigudang', [.5, .8]), baris('loso', 'Pak Loso', 'Kebak, Jumantono', '08.00–18.00', 'losotumpuk'), baris('sampleng', 'Durian Sampleng', 'Genengan, Jumantono', '24 jam (G-Maps)', 'samdaging'), baris('sayogya', 'Sayogya86', 'Genengan, Jumantono', '07.30–22.00', 'sayotumpuk'),
      baris('tarni', 'Mbak Tarni', 'Genengan · ada durpas', '07.00–21.00', 'tarnikotak', [.5, .6]), baris('javenir', 'Javenir', 'Karangpandan · cek dulu', '07.00–19.00', 'javpapan', [.5, .4]), baris('sentul', 'Kebun Sentul', 'Sewurejo, Mojogedang', '09.00–17.00'), baris('yanto', 'Mas Yanto', 'Karangrejo, Kerjo', '24 jam (G-Maps)', 'yantotumpuk'),
      baris('andri', 'Mas Andri', 'Gempolan · sejak 1974', '07.00–20.00', 'andrimalam', [.5, .6]), baris('kesongo', 'Wisata Kesongo', 'Gempolan, Kerjo', '09.00–23.00'), baris('darsono', 'Mbah Darsono', 'Gempolan, Kerjo', '07.00–21.00', 'darpapan')]
assert [int(q['nama'].split(' ')[0]) for q in DF] == list(range(7, 18))
T = l('daftar'); y1 = tk('daftar', 'screenshot', 4.6)
s('daftar').update(judul='SCREENSHOT INI!', judul_pemicu=.25, pil=[], peta=peta(TENGAH, 11),
  popup=[dict(jenis='kilat', pemicu=.1, durasi=round(T - .55, 2), y=968, tinggi_baris=76, judul='11 TITIK LAINNYA', warna='merah', isi=[dict(q, pemicu=round(.32 + .28 * i, 2)) for i, q in enumerate(DF)])])
# ================ 18. Pak Narto
o1, o2, o3, o4, o5 = tk('narto', 'pak', 1.8), tk('narto', 'dahan', 3.8), tk('narto', 'dipegang', 6.0), tk('narto', 'dipegang', 8.0, 1), tk('narto', 'dipetik.', 9.2); T = l('narto')
s('narto').update(judul='DURIAN PAK NARTO', judul_pemicu=round(o1 - .3, 2), pil=[pil('GEMPOLAN · KEC. KERJO', 'emas', round(o1 + .3, 2)), pil('FOTO JANUARI 2026', 'hijau', round(o2, 2))], peta=peta(PG, 15, G(LB['narto'], 1.7)),
  foto=[pola('nartodahan', o2 - .35, o4 - o2 + .1, 'DAHANNYA RENDAH', 'GOOGLE MAPS · PAK NARTO', -1, 800)],
  popup=[stiker('TITIK TERAKHIR!', .2, o1 - .1, x=540, y=760, fs=50, warna='merah', rot=-.04), stiker('BISA DIPEGANG!', o3 - .1, o4 - o3 - .1, x=540, y=1165, fs=50, warna='hijau', rot=.04), hidup('nartobesar', o4 - .15, T - o4 - .1, 'narto', GM('Durian Pak Narto')), stiker('BUKAN DIPETIK!', o5 - .5, T - o5 + .2, x=540, y=560, fs=52, warna='merah', rot=-.05)], info=[])
# ================ jawaban
q1, q2, q3, q4, q5, q6 = tk('jawaban', 'pengulas', 2.4), tk('jawaban', 'cicip', 4.4), tk('jawaban', 'sepakati', 6.6), tk('jawaban', 'dibuka', 8.6), tk('jawaban', 'biar', 10.0, 1), tk('jawaban', 'rasanya,', 11.4); T = l('jawaban')
s('jawaban').update(judul='BIAR NGGAK ZONK', judul_pemicu=.1, pil=[], peta=peta(PG, 15),
  popup=[stiker('CICIP DULU!', q2 - .1, q3 - q2 - .95, x=540, y=690, fs=84, warna='kuning', rot=-.05), dict(jenis='cek', pemicu=round(q3 - .85, 2), durasi=round(T - q3 + .3, 2), y=935, tinggi_foto=290, judul='BIAR NGGAK ZONK', gambar=foto('samdaging'), fokus=[.5, .42], kredit=GM('Durian Sampleng'), warna='hijau', isi=[dict(teks='Cicip dulu kalau boleh', pemicu=round(q3 - .3, 2)), dict(teks='Sepakati harga dulu', pemicu='sepakati'), dict(teks='Buka di tempat', pemicu='dibuka')])],
  info=[kartu('narto', .7, q2 - .2, 'Durian Pak Narto', 'Gempolan, Kerjo', 4.8, 38, 'nartobesar', [('jam', '24 jam (G-Maps)'), ('cek', 'Boleh cicip')], cepat=1.3), kartu('narto', q2 + .05, q3 - 1.0, 'Durian Pak Narto', 'Gempolan, Kerjo', 4.8, 38, 'nartobesar', [], cepat=.2)][:1])
# ================ penutup
tq, T = tk('penutup', 'tulis', 4.0), l('penutup')
def tiga(ta, tb_, tc, t, d): return dict(jenis='kipas', pemicu=t, durasi=round(d, 2), y=930, catatan='FOTO: GOOGLE MAPS', isi=[dict(gambar=foto(g), judul=j, sub=u, warna=w, fokus=f, pemicu=p, cap=c) for g, j, u, w, f, p, c in (('imamrak', 'TIM MAGER', 'yang dekat dari Solo', 'biru', [.5, .6], ta, 'DEKAT!'), ('parnodaging', 'TIM HEMAT', 'seratus ribu dapat tiga', 'oranye', [.5, .5], tb_, 'HEMAT!'), ('nartobesar', 'TIM CICIP', 'coba dulu, baru buka', 'hijau', [.5, .45], tc, 'CICIP!'))])
s('penutup').update(judul='KAMU TIM MANA?', judul_y=300, judul_pemicu=.2, pil=[dict(teks='TULIS DI KOMENTAR YA!', warna='oranye', pemicu=round(tq, 2), sampai=round(tq + 1.7, 2))], peta=peta(TENGAH, 12),
  popup=[tiga(tk('penutup', 'mager,', .8), tk('penutup', 'hemat,', 1.8), tk('penutup', 'cicip', 2.9), .1, tq + .15)] + gel(tq + 1.5, T - .1, .1) + [stiker('SIMPAN DULU!', tk('penutup', 'simpan', 5.0), T - tk('penutup', 'simpan', 5.0) - .1, x=540, y=1735, fs=40, warna='merah', rot=-.03)])
# ================ kamera
def ikk(t, dd=0, dm=0, da=None): kunci(t, TENGAH, IKK['jarak_km'] + dd, IKK['miring'] + dm, rumpang(ARAH['v'], IKK['arah']) if da is None else ARAH['v'] + da, 'inOutSine')
kunci(0, TENGAH, 124, 20, 54); kunci(tt('ikhtisar', 1.6), TENGAH, IKK['jarak_km'] + 7, IKK['miring'], IKK['arah'] - 8, 'inOutSine'); ikk(ujung('ikhtisar', -.05), da=6); ikk(tt('hook', .45), da=.3)
kunci(tt('hook', .47), PG, 15, 38, -58, 'lin', fov=58); kunci(MEND - 1.75, PG, 12, 40, -50, fov=58); kunci(MEND - .3, PG, 2.5, 50, -7, 'inCubic', fov=60); kunci(MEND, PG, DP, 52, 0, 'outCubic')
putar(ujung('hook', -2.0), PG, 10, off=0); SL = PIN['SOLO'][0]; kunci(tt('rute', 1.0), (111.02, -7.571), 38, 34, ARAH['v'] + 24, 'inOutSine'); kunci(tt('rute', RS[0]), SL, 13, 42, ARAH['v'] + 30, 'inOutSine')
terbang(A, tt('rute', RS[0]), tt('rute', RS[1]), 13, DP, 6.4, m0=42, off0=0, putar=36); kini = S1['imam']
def pindah(k, a):                                       # berputar di tempat sampai detik a, lalu susuri jalan ke titik k
    global kini
    d_, pk = tiba(k); da = batasi(ARAH['v'], bidik(kini, S1[k]), 42) - ARAH['v']; da = math.copysign(max(14, abs(da)), da or 1); t_ = KAM[-1]['t']
    if a > t_ + .15: putar(a, kini, da * min(1, (a - t_) / 4))
    terbang(JL[k], a, a + d_, DP, DP, pk, turun=.6, putar=45); jalan(k, a, a + d_); kini = S1[k]
ke = lambda k, sebelum: pindah(k, ujung(sebelum, -BERANGKAT))
ke('barokah', 'imam'); ke('gemblong', 'barokah'); ke('parno', 'gemblong'); ke('ndeso', 'parno'); ke('tamansari', 'ndeso')
# papan daftar: naik sampai semua pin tampak, lalu turun ke titik terakhir (jarak berubah secara logaritmik supaya halus)
def naik_turun(p, q, t0, t1, d0, d1, m0, m1, da, off0, off1):
    a0 = ARAH['v']; n = round((t1 - t0) / .12)
    for i in range(n + 1): w = i / n; h = hl(w); kunci(t0 + (t1 - t0) * w, [lem(p[0], q[0], h), lem(p[1], q[1], h)], math.exp(lem(math.log(d0), math.log(d1), h)), lem(m0, m1, h), a0 + da * h, off=lem(off0, off1, h))
PT_ = [111.022, -7.598]; T1 = ujung('tamansari', -.9); T2 = tt('daftar', 2.3); putar(T1, kini, 14); naik_turun(kini, PT_, T1, T2, DP, 58, MP, 26, 24, OP, 0)
T3 = ujung('daftar', -1.5); kunci(T3, PT_, 56, 26, ARAH['v'] + 14, 'lin'); T4 = tt('narto', 1.9); naik_turun(PT_, PG, T3, T4, 56, DP, 26, MP, 30, 0, OP); kini = PG; jalan('narto', tt('daftar', .3), tt('daftar', 3.2))
putar(ujung('narto', -.2), kini, 24); BT = rumpang(ARAH['v'], IKK['arah']) - ARAH['v']; print('sisa putaran', round(BT)); putar(ujung('jawaban', -.2), kini, max(-100, min(100, BT * .55)), ease='lin')
A0 = ARAH['v']; PT = rumpang(A0, IKK['arah']) - A0; PT = PT if abs(PT) < 125 else math.copysign(60, PT); print('putaran penutup', round(PT))
kunci(tt('penutup', 1.5), PG, 13, 42, A0 + PT * .22, 'inOutSine'); kunci(tt('penutup', 3.5), TENGAH, 40, 36, A0 + PT * .72, 'inOutSine'); kunci(tt('penutup', tq + 1.2), TENGAH, IKK['jarak_km'], IKK['miring'], A0 + PT, 'inOutSine'); ikk(ujung('penutup', 2.6), dd=-3, dm=2, da=12)
for q in KAM:
    a = max(i for i in range(len(L)) if T0[i] <= q['t'] + 1e-6 or i == 0); t_ = q.pop('t'); S[a].setdefault('kamera3d', []).append(dict(pemicu=round(t_ - T0[a], 3), **q))
assert all(a.get('kamera3d') for a in S), [i for i, a in enumerate(S) if not a.get('kamera3d')]
for a in S:
    for q in a.get('popup', []):
        for k in [k for k, v in q.items() if v is None]: q.pop(k)
        assert q.get('durasi', 1) > .3, (VO[S.index(a)][0], q.get('teks') or q.get('gambar'), q.get('durasi'))
# ================ area kecamatan menyala: saat pinnya jatuh, saat kamera di sana, dan semuanya di penutup
def nyala(a, t0, t1, kuat=1): return dict(adegan=NO[a], pemicu=round(t0, 2), durasi=round(t1 - t0, 2), kuat=kuat)
def di_sini(a, dari, z, lebih=.9): return nyala(a, dari, ujung(z, -BERANGKAT + lebih) - T0[NO[a]])
E_ = l('ikhtisar'); BR = BERANGKAT
DD = lambda i: nyala('daftar', .5 + .15 * i, l('daftar') - .3)
KEC = [('Jaten', 'biru', 'imam', JP['imam'], [di_sini('rute', RS[0] + .4, 'imam'), DD(0)]), ('Karanganyar', 'ungu', 'barokah', JP['barokah'], [di_sini('imam', l('imam') - BR + 1.2, 'gemblong'), DD(1)]), ('Jumantono', 'oranye', 'parno', JP['parno'], [di_sini('gemblong', l('gemblong') - BR + .8, 'parno'), DD(2)]),
       ('Karangpandan', 'pink', 'javenir', JP['javenir'], [DD(3)]), ('Mojogedang', 'hijau', 'sentul', JP['sentul'], [di_sini('parno', l('parno') - BR + 2.6, 'ndeso'), DD(4)]), ('Kerjo', 'emas', 'tamansari', JP['tamansari'], [nyala('hook', h5 - .3, l('hook') + 1.6), di_sini('ndeso', l('ndeso') - BR + .7, 'tamansari', 1.0), nyala('daftar', 1.25, ujung('jawaban', 1.2) - T0[NO['daftar']], .42)])]
AREA = dict(berkas='data/kec.geojson', isi=[dict(nama=n, warna=w, asal=S1[k], nyala=[nyala('ikhtisar', j, E_)] + N_ + [nyala('penutup', tq + .6 + .15 * i, l('penutup') + 3)]) for i, (n, w, k, j, N_) in enumerate(KEC)])
RINCI = [f'rinci/{n}.jpg' for n in ('jalurA', 'kota17', 'parnoloso17', 'andriyanto17', 'imam', 'barokah', 'genengan', 'javenir', 'ndeso', 'sentul', 'tamansari', 'gempolan')]      # mesin: maks 12 petak
SB = dict(judul_video='18 Titik Durian Karanganyar', kredit='Citra: Esri · Peta: © OpenStreetMap, BPS/OCHA · Rating & foto: Google Maps 24 Des 2026 · Ilustrasi AI', label_wilayah='KAB. KARANGANYAR',
  kata_kunci=['durian', 'Karanganyar', 'delapan', 'belas', 'kebunnya', 'lapaknya', 'gemblong', 'zonk', 'terakhir', 'Solo', 'Jaten', 'Mbah', 'Imam', 'teh', 'kopi', 'Barokah', 'digantung', 'jemuran', 'Duri', 'dipilah', 'singkong', 'selai', 'Jumantono', 'Parno', 'Tari', 'seratus', 'tiga', 'dipotong', 'Loso', 'Sampleng', 'harga', 'Sayogya', 'Tri', 'dua', 'puluh', 'ribuan', 'Tarni', 'durpas', 'telur', 'Karangpandan', 'Javenir', 'Mojogedang', 'Sentul', 'jatuhan', 'runtuh', 'Ndeso', 'Buah', 'Kerjo', 'Omah', 'Tamansari', 'bintang', 'lima', 'tunggul', 'Yanto', 'dipisah', 'empat', 'Gempolan', 'Andri', 'Kesongo', 'sebelas', 'Darsono', 'Narto', 'dahan', 'dipegang', 'cicip', 'sepakati', 'mager', 'hemat', 'sebelas', 'daftar', 'screenshot'],
  jeda_antar_adegan=JEDA, peta=dict(mosaic=['mosaic_esri_z12.jpg', 'mosaic_esri_z14.jpg'], rinci=RINCI, jalan_putih=True, area=AREA, wilayah='data/kab.json', kamera=dict(lon=TENGAH[0], lat=TENGAH[1], zoom=11), penanda={k: dict(lonlat=v[0], warna=v[1], tanpa_label_sampai=round(tt('narto', .5) if 'NARTO' in k else ujung('hook'), 2), gumpal=.010 if any(n in k for n in ('SAYOGYA', 'TARNI', 'ANDRI', 'KESONGO')) else .022) for k, v in PIN.items()}, rute=RUTE, model=[]),
  **{'3d': dict(acuan='jelajah_popup', bangunan_pusat=PG, mendarat_t=MEND, terjun_dari=1.5, pembuka_jauh=.12, pin_min=.005, pin_skala=.7, riak_skala=.018, tilt_shift=0, blur_gerak=.2, riak_lebar=.0005, rona_wilayah=.62, kabut_rapat=.0018, kilat_transisi=.3, pohon=False, bangunan=False, terang=1.4, tirai=1, tirai_jauh=True, redup=1.05, huruf='komik', kamera_min=.012, foto_hidup=True, subtitle_rapi=True, pin_sembunyi_dekat=.035)}, adegan=S)
json.dump(SB, open('storyboard.json', 'w'), ensure_ascii=False, indent=1); print('adegan', len(S), 'durasi %.1f' % (T0[-1] + 1.5), 'mendarat', MEND, 'terbang', {k: tuple(round(x, 1) for x in tiba(k)) for k in JL})
