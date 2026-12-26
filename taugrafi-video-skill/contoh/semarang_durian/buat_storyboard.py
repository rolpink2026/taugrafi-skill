"""Penyusun storyboard.json 16 Titik Durian Semarang (draf 2, patokan Wonogiri): 8 tempat dengan polaroid + foto + kartu, rute tidak terputus, 8 lagi di dua papan. Jalankan: python3 buat_sb.py"""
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
LEG = dict(pemuda=('tugumuda', 420), pakrt=('pemuda', 560), grebek=('pakrt', 900), sarkoni=('grebek', 900), surga=('sarkoni', 260), muhibin=('surga', 560), gardenida=('muhibin', 640), kholil=('gardenida', 900))      # rantai rute tidak boleh terputus (patokan Wonogiri)
JL = {k: jarang(garis(f'osrm_{a}_{k}.json'), n) for k, (a, n) in LEG.items()}
S1 = dict(pemuda=[110.4218585, -6.9716003], pakrt=[110.4477847, -6.9765152], grebek=[110.4014435, -6.992974], sarkoni=[110.386992, -7.074631], surga=[110.3788871, -7.0768575], muhibin=[110.3944974, -7.0951046], gardenida=[110.3671568, -7.0919682], kholil=[110.3255573, -7.0927786],
          yanto=[110.4386201, -6.9732393], fajar=[110.4458931, -6.9619433], kupas=[110.4235212, -6.9947378], restu=[110.4694484, -6.9843918], maknyuss=[110.4501192, -7.0132476], pasgun=[110.3588087, -7.0713981], pusat=[110.3947564, -7.0565221], tolib=[110.3357247, -7.0648012])
NM = dict(pemuda=('PASAR DURIAN', 'ungu'), yanto=('MAS YANTO', 'pink'), pakrt=('PAK RT', 'hijau'), grebek=('GREBEK DUREN', 'biru'), fajar=('MAS FAJAR', 'hijau'), kupas=('DURIAN KUPAS', 'ungu'), restu=('RESTU 58', 'tosca'), maknyuss=('MAKNYUSS', 'merah'),
          sarkoni=('RAJA DURIAN', 'emas'), surga=('SURGA DURIAN', 'emas'), gardenida=('GARDENIDA', 'emas'), kholil=('DURIAN KHOLIL', 'oranye'), muhibin=('PAK MUHIBIN', 'emas'), pasgun=('PASAR GUNUNGPATI', 'emas'), pusat=('PUSAT DURIAN', 'emas'), tolib=('PAK TOLIB', 'oranye'))
KU = list(S1); KOTA = KU[8:13]; ATAS = KU[13:]                      # KU = urutan nomor
KU0 = ['kholil', 'tolib', 'pasgun', 'gardenida', 'surga', 'sarkoni', 'muhibin', 'pusat', 'grebek', 'pemuda', 'kupas', 'yanto', 'fajar', 'pakrt', 'maknyuss', 'restu']      # urutan jatuh pin: dari pohon Kholil ke timur
LB = {k: f'{i + 1} · {NM[k][0]}' for i, k in enumerate(KU)}; PIN = {LB[k]: (S1[k], NM[k][1]) for k in KU0}; PIN['TUGU MUDA'] = ([110.4093, -6.9841], 'merah')
PG = S1['kholil']; TENGAH = (110.3965, -7.032); IKK = dict(jarak_km=62, miring=20, arah=-6); SK = 24.8 / 14.8      # ukuran pin/riak relatif terhadap luas wilayah: Karanganyar 24,8 km, Semarang 14,8 km
DP, MP, OP = 1.7, 50, -.015
S = [dict(vo=vo, wav=f'vo/{i}_{k}.wav', kartu=None, radar=False) for i, (k, vo) in enumerate(VO)]; L = [dur(i, k) + JEDA for i, (k, _) in enumerate(VO)]
s = lambda k: S[NO[k]]; l = lambda k: L[NO[k]]
foto = lambda n: f'foto/{n}.jpg'
T0 = [.5]; [T0.append(T0[-1] + x) for x in L]           # awal tiap adegan pada garis waktu video
KAM = []                                                # semua kunci kamera (detik video), dibagi ke adegan di akhir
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
OBJEK = dict(sargantung='buah', pemdaging='daging', rtpiramida='buah', gredaging='daging', sartumpuk='buah', surtumpuk='buah', muhtumpuk='buah', garbesar='orang + durian', kholbapak='orang + durian')
def layar(n, t, d, pin=None, kr=None, **k): return dict(jenis='layar', gambar=foto(n), objek=OBJEK[n], pemicu=round(t, 2), durasi=round(d, 2), penanda=pin, kredit=kr, **k)
foto = lambda n: f'foto/{n}' if n.endswith('.png') else f'foto/{n}.jpg'
def benda(n, t, sampai, x=540, y=770, lebar=600, rot=-.03, ketuk=()):      # benda 3D di atas peta (poster tanpa latar)
    return dict(jenis='poster', pemicu=round(t, 2), durasi=round(sampai - t, 2), kecil=99, sinar=False, y=960, baris=[], gambar_isi=[dict(gambar=foto(n + '_stiker.png'), x=x - 540, y=y - 960, lebar=lebar, rot=rot, tunda=.02, **({'ketuk': [round(v, 2) for v in ketuk]} if ketuk else {}))])
# ================ 0. poster + peta menyala, pin jatuh mulai dari kampung si pohon
a1, a2, a3 = tk('ikhtisar', 'penangkal', 3.0), tk('ikhtisar', 'serius!', 4.2), tk('ikhtisar', 'seratus', 6.0); T = l('ikhtisar')
JP = {k: round(1.2 + .14 * i, 2) for i, k in enumerate(KU0)}
KLP = [('kholil', 'kholbatang', -20, 235, [.6, .5]), ('gardenida', 'garbesar', 35, 260, [.5, .62]), ('muhibin', 'muhkuning', 165, 215, [.5, .5]), ('sarkoni', 'sargantung', 365, -60, [.4, .5]), ('grebek', 'gredaging', -235, -95, [.5, .45]), ('pakrt', 'rtpiramida', 150, 150, [.5, .5])]
GB = {k: 3.3 + .18 * i for i, (k, *_) in enumerate(KLP)}
VID = lambda n: json.load(open(f'foto/vid_{n}.json'))      # potongan video kiriman user (lembar.py --video)
def kv(n, t, judul, kr, x=540, y=870, w=560, h=700, rot=-.03, **k): return dict(video=VID(n), masuk='impak', pemicu=round(t, 2), judul=judul, kredit='VIDEO: ' + kr, x=x, y=y, w=w, h=h, rot=rot, **k)
def susun(t, d, isi, **k): return dict(jenis='susun', pemicu=round(t, 2), durasi=round(d, 2), isi=isi, **k)
def gel(t, akhir, jeda=0): return [dict(jenis='gelembung', gambar=foto(g), penanda=LB[k], pemicu=round((GB[k] if jeda == 0 else t + jeda * i), 2), durasi=round(akhir - (GB[k] if jeda == 0 else t + jeda * i), 2), dx=dx, dy=dy, r=70, warna=NM[k][1], nomor=KU.index(k) + 1, nama=NM[k][0], fokus=fk) for i, (k, g, dx, dy, fk) in enumerate(KLP)]
s('ikhtisar').update(judul=None, radar=False, wilayah_pemicu=.75, label_wilayah_pemicu=99, pil=[dict(pil('CATATAN RADAR SEMARANG, 2021', 'oranye', round(a3 - .5, 2)), y=1390)], peta=peta(TENGAH, 11, *[G(LB[k], JP[k], label=False) for k in KU0]),
  popup=[dict(jenis='poster', pemicu=-1.25, durasi=round(T + .98, 2), kecil=1.7, y=640, y_kecil=318, skala_kecil=.47, lencana='ADA PENANGKAL PETIRNYA!', baris=[dict(teks='16 TITIK', warna='oranye', fs=250), dict(teks='DURIAN', warna='krem', fs=262), dict(teks='SEMARANG!', warna='biru', fs=165)],
      gambar_isi=[dict(gambar='foto/petir_stiker.png', x=10, y=830, lebar=425, rot=.02)])] + gel(0, T - .1)
      + [stiker('PAKAI PENANGKAL|PETIR?!', a1 - .1, T - a1 - .1, penanda=LB['kholil'], x=195, y=-190, fs='32|48', warna='krem|merah', rot=-.03, panah=[-60, 95, -14, -34])])
# ================ hook: pohon disambar petir
h1, h2, h3, h4, h6, h5 = tk('hook', 'disambar', 2.6), tk('hook', 'separuhnya', 4.0), tk('hook', 'terbakar!', 4.6), tk('hook', 'namanya', 5.4), tk('hook', 'nih,', 8.6), tk('hook', 'ikutin', 10.4); h0 = max(0, round(h4 - 3.9, 2)); MEND = round(tt('hook', h4) + 1.15, 2)
s('hook').update(judul='DURIAN KHOLIL', judul_pemicu=round(h4 + .85, 2), pil=[pil('BUBAKAN · KEC. MIJEN', 'oranye', round(h4 + 1.3, 2))], peta=peta(PG, 15),
  popup=[dict(jenis='belah', gambar='foto/petir_stiker.png', pemicu=h0, cincin=True, dari=LB['kholil'], buka=.7, masuk='lingkaran', iris=round(h4 - h0 - .1, 2), sudut=-14, tengah=.52, zoom=1.0, serpihan=['kuning', 'krem'],
              poster=dict(sinar_warna=['#cfd8ff', '#5b6fe0', '#1c1f63', 'rgba(8,10,50,0.42)'], y=960, teks_y=-620, baris=[dict(teks='DISAMBAR', warna='krem', fs=178, tunda=round(h1 - h0 - .1, 2)), dict(teks='PETIR!', warna='kuning', fs=290, tunda=round(tk('hook', 'petir,', h1 + .4) - h0 - .05, 2))],
                          gambar_isi=[dict(gambar='foto/petir_stiker.png', x=0, y=305, lebar=520, rot=.0, tunda=.05, ketuk=[round(h1 - h0 + .1, 2), round(h2 - h0, 2)])], uap=[0, 150, 150])),
         stiker('KATA DINAS PERTANIAN SEMARANG, 2023', max(.1, h0 + .3), h4 - max(.1, h0 + .3) - .1, x=540, y=1745, fs=21, warna='krem', rot=.0), dict(jenis='hujan', pemicu=round(h5 - .1, 2), durasi=1.9, n=20, belakang=True), stiker('IKUTIN|YUK!', h5 + .1, l('hook') - h5 - .5, x=205, y=860, fs='44|60', warna='krem|kuning', rot=-.06)],
  foto=[pola('kholtiang', h6 - .15, h5 - h6 + 1.6, 'PENANGKAL PETIRNYA', 'YEAR OF THE DURIAN · 2021', 1, 800)])
# ================ 1. Tugu Muda -> Pasar Durian Jl. Pemuda.  Pola tiap tempat (patokan Wonogiri): rute tiba -> polaroid -> kartu berfoto -> foto selayar/lebar
b1, b2, b3, b4, b5, bh = tk('pemuda', 'dua', 2.0), tk('pemuda', 'pasar', 3.8), tk('pemuda', 'es', 9.6), tk('pemuda', 'sini', 6.0), tk('pemuda', 'icip', 6.6), tk('pemuda', 'habis', 8.7); T = l('pemuda'); RS = (max(1.9, b1 - .2), max(4.0, b2)); b6 = bh - .15 - 2.0
RUTE.append(dict(titik=JL['pemuda'], warna='#fff06a', terang=4.0, lebar=10, naik=.06, kepala_naik=.06, adegan=NO['pemuda'], pemicu=RS[0], durasi=round(RS[1] - RS[0], 2)))
s('pemuda').update(judul='PASAR DURIAN PEMUDA', judul_pemicu=round(b2 - .2, 2), pil=[pil('MULAI DARI TUGU MUDA', 'merah', .6), pil('JL. PEMUDA · SEMARANG TENGAH', 'ungu', round(b2 + .3, 2))], peta=peta(S1['pemuda'], 16, G('TUGU MUDA', .3), G(LB['pemuda'], RS[1] - .25)),
  popup=[layar('pemdaging', b6, 2.0, LB['pemuda'], GM('Pasar Durian Official'), fokus=[.5, .66]), stiker('MELELEH!', b6 + .45, 1.35, x=540, y=560, fs=84, warna='kuning', rot=-.05), susun(bh - .1, T - bh - .35, [kv('pemes', bh - .1, 'FREE ICE CREAM!', 'GOOGLE MAPS · PASAR DURIAN', w=600, h=740, y=860, fokus=[.56, .5], zoom=1.16, warna='pink')])],
  info=[kartu('pemuda', b2 + .3, b6 - .05, 'Pasar Durian Official', 'Jl. Pemuda No.11', 4.7, 359, 'pemrak', [('jam', '11.00–23.00'), ('cek', 'Boleh icip')], cepat=2.0)])
# ================ 2. Pak RT: piramida
d1, d2, d3, d4, d5 = tk('pakrt', 'piramida!', 2.8), tk('pakrt', 'ini', 3.8), tk('pakrt', 'sebelah', 5.6), tk('pakrt', 'awal', 11.0), 0; d6 = tk('pakrt', 'kata', 7.0); T = l('pakrt'); dp = max(TB('pakrt') + .05, d1 - .9)
s('pakrt').update(judul='KAMPUNG DURIAN PAK RT', judul_pemicu=round(d2 - .1, 2), pil=[dict(pil('PALEBON · GAYAMSARI', 'hijau', round(d2, 2)), sampai=round(d6 - .1, 2))], peta=peta(S1['pakrt'], 16, G(LB['pakrt'], TB('pakrt') - .3)),
  popup=[susun(dp, d4 - dp - .1, [dict(gambar=foto('rtpiramida'), objek='buah', masuk='penuh', penanda=LB['pakrt'], pemicu=round(dp, 2), kecil=round(d3 - dp - .1, 2), x=298, y=840, w=468, h=640, rot=-.055, judul='PIRAMIDA DURIAN', kredit='GOOGLE MAPS · PAK RT', fs=36, fokus=[.5, .45]), kv('rtpilih', d6 - .2, 'WAJIB DICOBA DULU!', 'GOOGLE MAPS · PAK RT', x=772, y=890, w=486, h=690, rot=.05, fs=37, fokus=[.5, .6], warna='hijau')]),
         stiker('PIRAMIDA!', d1 - .15, d3 - d1 - .1, x=540, y=590, fs=76, warna='kuning', rot=-.04)],
  info=[kartu('pakrt', d4 + .02, T - .5, 'Kampung Durian Pak RT', 'Jl. Soekarno Hatta, Palebon', 4.9, 425, 'rtrak', [('jam', '11.00–23.00'), ('cek', 'Coba dulu'), ('uang', 'Rp50–100 rb/buah'), ('kalender', 'Harga Des 2026')], cepat=2.2)])
# ================ 3. Grebek Duren: AC
e1, e2, e3, e4, e5 = tk('grebek', 'gerah?', 1.8), tk('grebek', 'grebek', 2.2), tk('grebek', 'ac.', 4.2), tk('grebek', 'ada', 4.8), tk('grebek', 'kalau', 7.8); T = l('grebek'); te = max(TB('grebek') + .1, e2 + .1); tm_ = te + 1.75
s('grebek').update(judul='GREBEK DUREN', judul_pemicu=round(e2 - .3, 2), pil=[pil('SIMONGAN · SEMARANG BARAT', 'biru', round(e2 + .4, 2))], peta=peta(S1['grebek'], 16, G(LB['grebek'], TB('grebek') - .3)),
  popup=[susun(te, 3.0, [kv('gre', te, 'ADEM, ADA AC!', 'GOOGLE MAPS · GREBEK DUREN', w=640, h=760, y=850, rot=-.025, fokus=[.5, .3], warna='biru')]), stiker('KALAU LAGI|BERUNTUNG!', e5 - .1, T - e5 - .3, x=540, y=545, fs='32|46', warna='krem|kuning', rot=-.05)],
  info=[kartu('grebek', te + 3.05, T - .5, 'Grebek Duren', 'Jl. Simongan No.12', 4.6, 130, 'gredaging', [('jam', '10.00–21.00'), ('cek', 'Ruangan ber-AC')], cepat=2.0)])
# ================ 4. Raja Durian Pak Sarkoni
f1, f2, f3, f4, f5 = tk('sarkoni', 'sentra', 2.0), tk('sarkoni', 'raja', 4.0), tk('sarkoni', 'ulasannya', 5.6), tk('sarkoni', 'seribu', 7.2), tk('sarkoni', 'namanya', 9.4); T = l('sarkoni'); tf = max(TB('sarkoni') + .1, f2)
s('sarkoni').update(judul='RAJA DURIAN PAK SARKONI', judul_pemicu=round(f2 - .3, 2), pil=[pil('GUNUNGPATI · SENTRANYA DURIAN', 'hijau', round(f1, 2)), pil('NGIJO · GUNUNGPATI', 'emas', round(f2 + .3, 2))], peta=peta(S1['sarkoni'], 15, G(LB['sarkoni'], TB('sarkoni') - .3)),
  popup=[layar('sargantung', tf, f3 - tf + .3, LB['sarkoni'], GM('Raja Durian Pak Sarkoni'), fokus=[.5, .55], kuat=1.35), susun(f3 + .35, f5 - f3 - .4, [kv('sar', f3 + .35, 'TUMPUKANNYA SEGINI!', 'GOOGLE MAPS · PAK SARKONI', w=980, h=640, y=905, rot=-.02, fs=44, warna='emas')]), stiker('1.600+ ULASAN!', f4 + .1, f5 - f4 - .3, x=540, y=515, fs=50, warna='merah', rot=-.03), dict(jenis='hujan', pemicu=round(f4 + .1, 2), durasi=1.8, n=22, belakang=True), stiker('TUNAI SAJA YA!', f5 + .9, T - f5 - 1.5, x=540, y=548, fs=52, warna='kuning', rot=.03)],
  info=[kartu('sarkoni', f5 + .02, T - .5, 'Raja Durian Pak Sarkoni', 'Jl. Muntal, Ngijo', 4.4, 1619, 'sartumpuk', [('jam', '07.00–18.00'), ('uang', 'Bayar tunai')], cepat=1.9)])
# ================ 5. Surga Durian
g1, g2, g3, g4, g5, g6 = tk('surga', 'surga.', 2.4), tk('surga', 'tenang,', 3.0), tk('surga', 'surga', 4.8, 1), tk('surga', 'kata', 8.8), tk('surga', 'manis-manis', 10.2), tk('surga', 'persis', 11.4); T = l('surga'); ts = max(TB('surga') + .1, g2 - .1)
s('surga').update(judul='SURGA DURIAN', judul_pemicu=round(g3 - .3, 2), pil=[pil('PUNTAN, NGIJO · GUNUNGPATI', 'emas', round(g3 + .3, 2))], peta=peta(S1['surga'], 16, G(LB['surga'], TB('surga') - .3)),
  popup=[stiker('RAJA KE SURGA|CUMA 1 KM', .3, ts - .75, x=540, y=535, fs='40|56', warna='krem|merah', rot=-.04), dict(jenis='hujan', pemicu=round(max(.2, g1 - .3), 2), durasi=2.0, n=24, belakang=True), stiker('TENANG,|MASIH HIDUP!', ts, g3 - ts - .4, x=540, y=560, fs='58|88', warna='krem|kuning', rot=-.05),
         susun(g4 + .05, T - g4 - .5, [kv('surmotor', g4 + .05, 'SEKERANJANG PENUH', 'GOOGLE MAPS · SURGA DURIAN', x=300, y=892, w=474, h=640, rot=-.055, fs=35, fokus=[.55, .3], warna='emas'), kv('surbuka', g5 - .1, 'MANIS-MANIS PAHIT', 'GOOGLE MAPS · SURGA DURIAN', x=772, y=920, w=482, h=640, rot=.05, fs=36, fokus=[.5, .5], warna='oranye')]), stiker('KAYAK MANTAN!', g6 - .1, T - g6 - .35, x=540, y=512, fs=52, warna='pink', rot=-.03)],
  info=[kartu('surga', g3 + .1, g4 - .02, 'Surga Durian', 'Puntan, Ngijo', 4.8, 87, 'surtumpuk', [('jam', 'Buka 24 jam'), ('cek', 'Malam, chat dulu')], cepat=1.8)])
# ================ 6. Pak Muhibin
n1, n2, n3, n4, n5 = tk('muhibin', 'pak', 1.6), tk('muhibin', 'tapi', 8.4), tk('muhibin', 'kata', 4.2), tk('muhibin', 'ditelepon', 6.8), tk('muhibin', 'kosong.', 7.8); T = l('muhibin'); tn = max(TB('muhibin') + .1, n1 + .1); nk = tk('muhibin', 'kalau', 5.4); nl = round(min(3.6, nk - tn - .02), 2)
s('muhibin').update(judul='DURIAN PAK MUHIBIN', judul_pemicu=round(n1 - .2, 2), pil=[pil('PAKINTELAN · GUNUNGPATI', 'emas', round(n1 + .4, 2))], peta=peta(S1['muhibin'], 16, G(LB['muhibin'], TB('muhibin') - .3)),
  popup=[layar('muhtumpuk', tn, nl, LB['muhibin'], GM('Durian Pak Muhibin'), utuh=True, latar='peta'), susun(nk + .02, n2 - nk - .1, [kv('muh', nk + .02, 'DIBELAH, BARU KETAHUAN', 'GOOGLE MAPS · PAK MUHIBIN', w=700, h=680, y=922, rot=.025, fs=42, fokus=[.5, .42], warna='merah')]), stiker('"LAGI KOSONG"', n4 + .2, n2 - n4 - .35, x=540, y=508, fs=50, warna='merah', rot=-.03), stiker('TANYA HARGA DULU!', n2 + .3, T - n2 - .9, x=540, y=548, fs=46, warna='kuning', rot=.03)],
  info=[kartu('muhibin', n2 + .02, T - .5, 'Durian Pak Muhibin', 'Gg. Anyelir, Pakintelan', 4.5, 339, 'muhkuning', [('jam', '07.30–21.30'), ('uang', 'Tanya harga dulu')], cepat=2.0)])
# ================ 7. Kebun Gardenida
k1, k2, k3, k4 = tk('gardenida', 'ke', 1.8), tk('gardenida', 'buahnya', 4.4), tk('gardenida', 'dan', 6.2), tk('gardenida', 'segede', 7.2); T = l('gardenida'); tg_ = max(TB('gardenida') + .1, k1 + .3)
s('gardenida').update(judul='KEBUN DURIAN GARDENIDA', judul_pemicu=round(k1 - .1, 2), pil=[pil('PLALANGAN · GUNUNGPATI', 'emas', round(k1 + .6, 2))], peta=peta(S1['gardenida'], 16, G(LB['gardenida'], TB('gardenida') - .3)),
  popup=[susun(k2 - .1, k3 - k2 + .05, [kv('gar', k2 - .1, 'DIBUNGKUS SATU-SATU', 'GOOGLE MAPS · GARDENIDA', w=620, h=750, y=860, rot=.03, fs=42, fokus=[.45, .55], warna='pink')]), layar('garbesar', k3 + .05, T - k3 - .65, LB['gardenida'], GM('Kebun Durian Gardenida'), fokus=[.5, .6]), stiker('SEGEDE INI!', k4 - .15, T - k4 - .75, x=540, y=985, fs=72, warna='kuning', rot=-.05)],
  info=[kartu('gardenida', tg_, k2 - .3, 'Kebun Durian Gardenida', 'Jl. Durian VA, Plalangan', 4.9, 134, 'garrak', [('jam', 'Tanya jam dulu'), ('pohon', 'Makan di kebun')], cepat=2.2)])
# ================ 8. Durian Kholil: kampung si pohon
m1, m2, m3, m4, m5 = tk('kholil', 'bubakan,', 1.2), tk('kholil', 'ini', 3.4), tk('kholil', 'pak', 6.6), tk('kholil', 'tapi', 9.0), tk('kholil', 'pesan', 10.4); T = l('kholil'); tm = max(TB('kholil') + .1, m1 + .2)
s('kholil').update(judul='DURIAN KHOLIL', judul_pemicu=round(tm - .28, 2), pil=[pil('KEC. MIJEN · TITIK PERKIRAAN', 'oranye', round(m1 + .4, 2))], peta=peta(S1['kholil'], 15, G(LB['kholil'], TB('kholil') - .3)),
  foto=[pola('kholbatang', max(tm + .2, m2 - .15), m3 - max(tm + .2, m2 - .15) - .05, 'POHON INDUKNYA, 2021', 'FOTO: YEAR OF THE DURIAN', -1, 800)], popup=[stiker('PERKIRAAN|100+ TAHUN', m2 + .7, m3 - m2 - .9, x=885, y=880, fs='28|38', warna='krem|merah', rot=.05), layar('kholbapak', m3 + .05, m4 - m3 - .1, LB['kholil'], 'Foto: Year of the Durian · Kholil & Fadly, 2021', utuh=True, latar='peta')],
  info=[dict(info(m4 + .05, T - .55, cepat=2.0, nomor=KU.index('kholil') + 1, warna='oranye', nama='Durian Kholil', lokasi='Kuncen, Bubakan, Mijen', foto=foto('kholradar'), kredit='RADAR SEMARANG', baris=[dict(ikon='cek', teks='Pesan dulu'), dict(ikon='pin', teks='Titik perkiraan')]))])
# ================ papan: masih di kota / daerah atas
FKT = json.load(open('fakta.json'))['tempat']
def baris(k, nama, lokasi):      # bintang dan ulasan selalu dari fakta.json
    x = min(FKT, key=lambda x: math.dist(x['koordinat'][::-1], S1[k])); return dict(nama=f"{KU.index(k) + 1} · {nama}", lokasi=lokasi, warna=NM[k][1], rating=x['rating'], ulasan=x['ulasan'])
DK = [baris('yanto', 'Mas Yanto', 'Bugangan · buka 24 jam'), baris('fajar', 'Mas Fajar', 'Jl. Sawah Besar · sampai 23.00'), baris('kupas', 'Durian Kupas', 'Jl. Imam Bardjo · sampai 21.00'), baris('restu', 'Restu 58', 'Pedurungan · sampai 22.30'), baris('maknyuss', 'Maknyuss', 'Jl. Kedungmundu · sampai 00.00')]
DA = [baris('pasgun', 'Pasar Durian', 'Gunungpati · buka 24 jam'), baris('pusat', 'Pusat Durian', 'Jl. Taman Siswa · mulai 08.00'), baris('tolib', 'Pak Tolib', 'Mijen · sampai 21.00')]
def papan(t, d, judul, warna, isi, tb, mulai, sela): return dict(jenis='kilat', pemicu=t, durasi=round(d, 2), y=960, tinggi_baris=tb, judul=judul, warna=warna, isi=[dict(q, pemicu=round(mulai + sela * i, 2)) for i, q in enumerate(isi)])
T = l('kota'); s('kota').update(judul='MASIH KURANG?', judul_pemicu=.15, pil=[], peta=peta(TENGAH, 11), popup=[papan(.75, T - .9, 'DI KOTA', 'ungu', DK, 104, 1.05, .2)])
T = l('atas'); s('atas').update(judul='SCREENSHOT DULU!', judul_pemicu=.15, pil=[], peta=peta(TENGAH, 11), popup=[papan(.1, T - .25, 'DAERAH ATAS', 'oranye', DA, 112, .35, .2)])
# ================ jawaban
q1, q2, q3, q4 = tk('jawaban', 'sepakati', 1.4), tk('jawaban', 'dibelah', 2.8), tk('jawaban', 'baru', 4.0), tk('jawaban', 'soalnya', 5.2); T = l('jawaban')
s('jawaban').update(judul='BIAR NGGAK ZONK', judul_pemicu=.1, pil=[], peta=peta(TENGAH, 12),
  popup=[dict(jenis='cek', pemicu=.2, durasi=round(q4 + .5, 2), y=935, tinggi_foto=290, judul='BIAR NGGAK ZONK', gambar=foto('gardaging'), fokus=[.5, .5], kredit=GM('Kebun Durian Gardenida'), warna='hijau', isi=[dict(teks='Sepakati harganya', pemicu='sepakati'), dict(teks='Belah di tempat', pemicu='dibelah'), dict(teks='Baru bawa pulang', pemicu='bawa')]),
         stiker('SAMPAI RUMAH|BUSUK!', q4 + 1.0, T - q4 - 1.2, x=540, y=600, fs='40|64', warna='krem|merah', rot=-.05)], info=[])
# ================ penutup
tq, T = tk('penutup', 'tulis', 4.0), l('penutup')
s('penutup').update(judul='KAMU TIM MANA?', judul_y=300, judul_pemicu=.2, pil=[dict(teks='TULIS DI KOMENTAR YA!', warna='oranye', pemicu=round(tq, 2), sampai=round(tq + 1.7, 2))], peta=peta(TENGAH, 12),
  popup=[dict(jenis='kipas', pemicu=.1, durasi=round(tq + .15, 2), y=880, catatan='FOTO: GOOGLE MAPS', isi=[dict(gambar=foto(g), judul=j, sub=u, warna=w, fokus=f, pemicu=p, cap=c) for g, j, u, w, f, p, c in (('gredaging', 'TIM NGADEM', 'pakai AC', 'biru', [.5, .45], tk('penutup', 'ngadem,', .8), 'ADEM!'), ('rtpiramida', 'TIM PIRAMIDA', 'Kampung Durian Pak RT', 'oranye', [.5, .45], tk('penutup', 'piramida,', 1.6), 'TINGGI!'), ('garpohon', 'TIM KEBUN', 'di bawah pohonnya', 'hijau', [.5, .5], tk('penutup', 'makan', 2.6), 'SEGER!'))])]
    + gel(tq + 1.5, T - .1, .1) + [stiker('SIMPAN DULU!', tk('penutup', 'simpan', 4.8), T - tk('penutup', 'simpan', 4.8) - .1, x=540, y=1735, fs=40, warna='merah', rot=-.03)])
# ================ sumber data (kartu bukti) lalu ajakan follow bersuara
EKOR = .5; tf = tk('sumber', 'follow', 4.13); UL = sum(x.get('ulasan') or 0 for x in json.load(open('fakta.json'))['tempat'] if x.get('rating'))
s('sumber').update(judul='BUKAN NGARANG!', judul_y=318, judul_pemicu=.1, pil=[], peta=peta(TENGAH, 12), popup=[dict(jenis='bukti', logo='gmaps', pemicu=.05, durasi=round(l('sumber') + EKOR + 1, 2), y=860, naik=round(tf - .35, 2), y_naik=570, warna='hijau', atas='Rating di video ini dari', angka=UL, judul='ulasan asli', bawah='Google Maps · dicek 25 Des 2026', isi=[dict(teks='Rating', pemicu=1.0), dict(teks='Jam buka', pemicu=1.35), dict(teks='Kata pembeli', pemicu=1.7)])])
# ================ kamera
def ikk(t, dd=0, dm=0, da=None): kunci(t, TENGAH, IKK['jarak_km'] + dd, IKK['miring'] + dm, rumpang(ARAH['v'], IKK['arah']) if da is None else ARAH['v'] + da, 'inOutSine')
kunci(0, TENGAH, 68, 18, -36); kunci(tt('ikhtisar', 1.6), TENGAH, IKK['jarak_km'] + 3, IKK['miring'], IKK['arah'] - 8, 'inOutSine'); ikk(ujung('ikhtisar', -.05), da=6); ikk(tt('hook', .1), da=.3)
kunci(tt('hook', h0 + .25), PG, 14, 40, IKK['arah'] - 14, 'inOutCubic', fov=58); kunci(MEND - 1.75, PG, 12, 40, -50, fov=58); kunci(MEND - .3, PG, 2.5, 50, -7, 'inCubic', fov=60); kunci(MEND, PG, DP, 52, 0, 'outCubic')
def naik_turun(p, q, t0, t1, d0, d1, m0, m1, da, off0, off1, puncak=0):      # geser hanya saat kamera tinggi, supaya tidak ngebut
    a0 = ARAH['v']; n = round((t1 - t0) / .12)
    for i in range(n + 1): w = i / n; h = hl(w); j = hl(w / .55) if d1 < d0 / 3 else hl((w - .45) / .55) if d1 > d0 * 3 else hl((w - .15) / .7); kunci(t0 + (t1 - t0) * w, [lem(p[0], q[0], j), lem(p[1], q[1], j)], math.exp(lem(math.log(d0), math.log(d1), h) + puncak * math.sin(math.pi * w)), lem(m0, m1, h), a0 + da * h, off=lem(off0, off1, h))
def pindah(k, a, akhir=None):                                       # berputar di tempat sampai detik a, lalu susuri jalan ke titik k
    global kini
    d_, pk = tiba(k); d_ = akhir - a if akhir else d_; da = batasi(ARAH['v'], bidik(kini, S1[k]), 42) - ARAH['v']; da = math.copysign(max(14, abs(da)), da or 1); t_ = KAM[-1]['t']
    if a > t_ + .15: putar(a, kini, da * min(1, (a - t_) / 4))
    terbang(JL[k], a, a + d_, KAM[-1]['jarak_km'], DP, pk, turun=.6, putar=45)
    if not akhir: jalan(k, a, a + d_)
    kini = S1[k]
ST = PIN['TUGU MUDA'][0]; putar(ujung('hook', -.7), PG, 16, off=0); naik_turun(PG, ST, ujung('hook', -.7), tt('pemuda', RS[0] - .05), DP, 1.9, MP, 48, 24, 0, OP, 2.0)
kini = ST; terbang(JL['pemuda'], tt('pemuda', RS[0]), tt('pemuda', RS[1]), 1.9, DP, 2.4, m0=48, putar=30); kini = S1['pemuda']; ke = lambda k, sebelum: pindah(k, ujung(sebelum, -BERANGKAT))
for a_, b_ in zip(('pemuda', 'pakrt', 'grebek', 'sarkoni', 'surga', 'muhibin', 'gardenida'), ('pakrt', 'grebek', 'sarkoni', 'surga', 'muhibin', 'gardenida', 'kholil')): ke(b_, a_)
PT_ = [110.402, -7.035]; T5 = ujung('kholil', -.6); T6 = tt('kota', 1.5); putar(T5, kini, 16); BA = rumpang(ARAH['v'], IKK['arah']) - ARAH['v']; naik_turun(kini, PT_, T5, T6, DP, 48, MP, 24, max(-60, min(60, BA)), OP, 0)
kunci(ujung('atas', -.1), PT_, 45, 24, ARAH['v'] + 5, 'lin'); kunci(ujung('jawaban', -.1), PT_, 40, 30, ARAH['v'] + 14, 'inOutSine')
A0 = ARAH['v']; PT = rumpang(A0, IKK['arah']) - A0; print('putaran penutup', round(PT))
kunci(tt('penutup', tq + 1.2), TENGAH, IKK['jarak_km'], IKK['miring'], A0 + PT, 'inOutSine'); ikk(ujung('penutup', 2.6), dd=-1.5, dm=2, da=8); ikk(ujung('sumber', EKOR), dd=-3, dm=3, da=6)
for q in KAM:
    a = max(i for i in range(len(L)) if T0[i] <= q['t'] + 1e-6 or i == 0); t_ = q.pop('t'); S[a].setdefault('kamera3d', []).append(dict(pemicu=round(t_ - T0[a], 3), **q))
assert all(a.get('kamera3d') for a in S), [i for i, a in enumerate(S) if not a.get('kamera3d')]
for a in S:
    for q in a.get('popup', []) + a.get('info', []):
        for k in [k for k, v in q.items() if v is None]: q.pop(k)
        assert q.get('durasi', 1) > .3, (VO[S.index(a)][0], q.get('teks') or q.get('gambar') or q.get('nama'), q.get('durasi'))
# ================ area kecamatan menyala (mesin: maks 8)
def nyala(a, t0, t1, kuat=1): return dict(adegan=NO[a], pemicu=round(t0, 2), durasi=round(t1 - t0, 2), kuat=kuat)
def di_sini(a, dari, z, lebih=.9): return nyala(a, dari, ujung(z, -BERANGKAT + lebih) - T0[NO[a]])
E_ = l('ikhtisar'); BR = BERANGKAT; DD = lambda i: nyala('kota', 1.0 + .1 * i, ujung('kota', .2) - T0[NO['kota']]); DB = lambda i: nyala('atas', .4 + .1 * i, ujung('jawaban', -.2) - T0[NO['atas']])
KEC = [('Mijen', 'oranye', 'kholil', [nyala('hook', h4 - .3, l('hook') + .3), di_sini('gardenida', l('gardenida') - BR + 1.6, 'kholil', 1.0), DB(0)]), ('Gunung Pati', 'emas', 'gardenida', [di_sini('grebek', l('grebek') - BR + 1.8, 'gardenida', 1.8), DB(1)]), ('Semarang Barat', 'biru', 'grebek', [di_sini('pakrt', l('pakrt') - BR + 1.6, 'grebek', 1.4)]),
       ('Tengah-Selatan', 'ungu', 'pemuda', [nyala('hook', l('hook') + .4, ujung('pemuda', -.3) - T0[NO['hook']]), DD(1)]), ('Semarang Timur', 'pink', 'yanto', [DD(0)]), ('Gayamsari', 'hijau', 'pakrt', [di_sini('pemuda', l('pemuda') - BR + .8, 'pakrt'), DD(2)]), ('Tembalang', 'merah', 'maknyuss', [DD(3)]), ('Pedurungan', 'tosca', 'restu', [DD(4)])]
AREA = dict(berkas='data/kec.geojson', isi=[dict(nama=n, warna=w, asal=S1[k], nyala=[nyala('ikhtisar', min(JP[q] for q in KU if NM[q][1] == w), E_)] + N_ + [nyala('penutup', tq + .6 + .08 * i, l('penutup') + l('sumber') + 3)]) for i, (n, w, k, N_) in enumerate(KEC)])
RINCI = [f'rinci/{n}.jpg' for n in ('kota16', 'gunungpati16', 'pemuda', 'yanto', 'pakrt', 'grebek', 'sarkoni', 'surga', 'muhibin', 'gardenida', 'tugumuda', 'kholil')]
SB = dict(judul_video='16 Titik Durian Semarang', kredit='Citra: Esri · Peta: © OpenStreetMap, BPS/OCHA · Rating & foto: Google Maps 25 Des 2026 · Ilustrasi 3D/AI', label_wilayah='SEMARANG',
  kata_kunci=['durian', 'Semarang', 'penangkal', 'petir', 'seratus', 'disambar', 'terbakar', 'mati', 'Kholil', 'Mijen', 'Muhibin', 'Pakintelan', 'es krim', 'raja', 'tunai', 'kosong', 'dawet', 'promo', 'dibungkus', 'menumpuk', 'Tugu', 'Muda', 'Pasar', 'Pemuda', 'icip', 'menteganya', 'meleleh', 'malam', 'Gubug', 'Yanto', 'dua', 'puluh', 'empat', 'Jumat', 'ramai', 'piramida', 'Kampung', 'RT', 'bensin', 'lima', 'ribu', 'gerah', 'Grebek', 'Simongan', 'AC', 'musang', 'king', 'beruntung', 'kota', 'screenshot', 'Gunungpati', 'sentra', 'Raja', 'Sarkoni', 'seribu', 'enam', 'ratus', 'surga', 'manis', 'pahit', 'kebunnya', 'Gardenida', 'Plalangan', 'segede', 'Bubakan', 'terbatas', 'sepakati', 'dibelah', 'busuk', 'begadang', 'ngadem', 'kebun'],
  jeda_antar_adegan=JEDA, ekor=EKOR, peta=dict(mosaic=['mosaic_esri_z12.jpg', 'mosaic_esri_z15.jpg'], rinci=RINCI, jalan_putih=True, area=AREA, wilayah='data/kab.json', kamera=dict(lon=TENGAH[0], lat=TENGAH[1], zoom=11), penanda={k: dict(lonlat=v[0], warna=v[1], tanpa_label_sampai=round(ujung('hook', -.6), 2), gumpal=round(.022 * SK, 4)) for k, v in PIN.items()}, rute=RUTE, model=[]),
  **{'3d': dict(acuan='jelajah_popup', logo_akun=True, cta_durasi=round(l('sumber') + EKOR - tf + .1, 2), bangunan_pusat=PG, mendarat_t=MEND, terjun_dari=1.5, pembuka_jauh=.12, pin_min=round(.005 * SK, 5), pin_skala=.7, riak_skala=round(.018 * SK, 5), tilt_shift=0, blur_gerak=.2, riak_lebar=round(.0005 * SK, 6), rona_wilayah=.62, kabut_rapat=.0018, kilat_transisi=.3, pohon=False, bangunan=False, terang=1.4, tirai=1, tirai_jauh=True, redup=1.05, huruf='komik', kamera_min=round(.012 * SK, 5), foto_hidup=True, subtitle_rapi=True, pin_sembunyi_dekat=round(.035 * SK, 5), peningkatan=['pin_min', 'riak_skala', 'riak_lebar', 'kamera_min', 'pin_sembunyi_dekat'])}, adegan=S)
json.dump(SB, open('storyboard.json', 'w'), ensure_ascii=False, indent=1); print('adegan', len(S), 'durasi %.1f' % (T0[-1] + 1.5), 'mendarat', MEND, 'terbang', {k: tuple(round(x, 1) for x in tiba(k)) for k in JL if k != 'pemuda'})
