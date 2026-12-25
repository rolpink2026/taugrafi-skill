"""Penyusun storyboard.json Raja Durian Indonesia (Jawa Timur) + kalender panen 7 kabupaten. Jalankan: python3 buat_sb.py"""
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
F = 108 / 1.7                                            # semua jarak kamera dekat dikali F: bidikan "pas" satu kabupaten = 108 km (contoh lapak: 1,7 km)
URUT = ['nganjuk', 'pasuruan', 'jombang', 'lumajang', 'malang', 'banyuwangi', 'trenggalek']
S1 = dict(nganjuk=[111.7703, -7.7296], pasuruan=[112.9411, -7.7982], jombang=[112.3709, -7.7089], lumajang=[113.2673, -7.9878], malang=[112.7513, -8.2129], banyuwangi=[114.2211, -8.2372], trenggalek=[111.6981, -8.2612])
NM = dict(nganjuk=('NGANJUK', 'ungu'), pasuruan=('PASURUAN', 'oranye'), jombang=('JOMBANG', 'hijau'), lumajang=('LUMAJANG', 'emas'), malang=('MALANG', 'biru'), banyuwangi=('BANYUWANGI', 'merah'), trenggalek=('TRENGGALEK', 'pink'))
KU = URUT; KU0 = ['trenggalek', 'nganjuk', 'jombang', 'malang', 'pasuruan', 'lumajang', 'banyuwangi']      # urutan jatuh pin: barat ke timur
LB = {k: f'{i + 1} · {NM[k][0]}' for i, k in enumerate(KU)}; PIN = {LB[k]: (S1[k], NM[k][1]) for k in KU0}
NUSA = (107.6, -3.4); SOAL = ['?', '? ', ' ?', ' ? ', '?  ']; TANYA = {**{k: (p, w) for k, p, w in zip(SOAL, ([101.0, 2.0], [104.0, -3.6], [107.4, -6.9], [110.4, .6], [114.3, 1.2]), ('kuning', 'oranye', 'pink', 'hijau', 'biru'))}, 'DI SUMATRA?': ([102.4, -.8], 'merah'), 'DI KALIMANTAN?': ([112.8, -1.7], 'merah')}; TENGAH = (112.78, -7.86); IKK = dict(jarak_km=1000, miring=16, arah=0)
JL = {b: jarang(garis(f'osrm_{a}_{b}.json'), 500) for a, b in zip(URUT, URUT[1:])}; LURUS = {b: jarang([S1[a], S1[b]], 300) for a, b in zip(URUT, URUT[1:])}
S = [dict(vo=vo, wav=f'vo/{i}_{k}.wav', kartu=None, radar=False) for i, (k, vo) in enumerate(VO)]; L = [dur(i, k) + JEDA for i, (k, _) in enumerate(VO)]
s = lambda k: S[NO[k]]; l = lambda k: L[NO[k]]
foto = lambda n: f'foto/{n}'
T0 = [.5]; [T0.append(T0[-1] + x) for x in L]
KAM = []; DP, MP, OP = 108, 36, -.03; ARAH = {'v': 0}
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
RUTE = []; BERANGKAT = 1.2
def jalan(k, t0, t1):
    a = max(i for i in range(len(L)) if T0[i] <= t0 + 1e-6); RUTE.append(dict(titik=JL[k], warna='#fff06a', terang=4.0, lebar=10, naik=.06, kepala_naik=.06, adegan=a, pemicu=round(t0 - T0[a], 3), durasi=round(t1 - t0, 3)))
def tiba(k): s_ = panjang(LURUS[k]) / F; d = max(2.0, min(5.0, 1.6 + .21 * s_)); return d, max(2.4, s_ * 1.57 / d / .73 / .85) * F
TB = lambda k: tiba(k)[0] - BERANGKAT
tt = lambda k, x=0: T0[NO[k]] + x
ujung = lambda k, x=0: T0[NO[k]] + l(k) + x
def benda(n, t, sampai, x=540, y=770, lebar=600, rot=-.03, ketuk=()):      # benda 3D di atas peta (poster tanpa latar)
    return dict(jenis='poster', pemicu=round(t, 2), durasi=round(sampai - t, 2), kecil=99, sinar=False, y=960, baris=[], gambar_isi=[dict(gambar=foto(n + '_stiker.png'), x=x - 540, y=y - 960, lebar=lebar, rot=rot, tunda=.02, **({'ketuk': [round(v, 2) for v in ketuk]} if ketuk else {}))])
def kartu(k, t, sampai, nama, lokasi, baris, cepat=1.6, y=1150): return dict(info(t, sampai, cepat=cepat, nomor=KU.index(k) + 1, warna=NM[k][1], nama=nama, lokasi=lokasi, baris=[dict(ikon=i, teks=b) for i, b in baris]), y=y)
# ================ 0. poster + peta provinsi
a1, bk1, a2, bk2, a3 = tk('ikhtisar', 'sumatra?', 3.0), tk('ikhtisar', 'bukan.', 3.7), tk('ikhtisar', 'kalimantan?', 4.7), tk('ikhtisar', 'bukan', 5.5, 1), tk('ikhtisar', 'jawa', 6.6); T = l('ikhtisar')
JP = {k: round(a3 + .1 + .13 * i, 2) for i, k in enumerate(KU0)}
KLP = [('trenggalek', 'TRENGGALEK', 'rebahan', -60, 250), ('nganjuk', 'NGANJUK', 'juara', -90, -260), ('jombang', 'JOMBANG', 'gunungan', 20, -270), ('malang', 'MALANG', 'pikap', 0, 260), ('pasuruan', 'PASURUAN', 'kasmin', 130, -255), ('lumajang', 'LUMAJANG', 'satu', 110, 250), ('banyuwangi', 'BANYUWANGI', 'merah', 60, -230)]
def gel(t, akhir, jeda=.1): return [dict(jenis='gelembung', gambar=foto(g + '_stiker.png'), penanda=LB[k], pemicu=round(t + jeda * i, 2), durasi=round(akhir - t - jeda * i, 2), dx=dx, dy=dy, r=74, warna=NM[k][1], nama=n) for i, (k, n, g, dx, dy) in enumerate(KLP)]
s('ikhtisar').update(judul=None, radar=False, wilayah_pemicu=round(a3 - .25, 2), label_wilayah_pemicu=99, pil=[], peta=peta(NUSA, 7, *[G(k, .75 + .14 * i) for i, k in enumerate(SOAL)], G('DI SUMATRA?', a1 - .35), G('DI KALIMANTAN?', a2 - .35), *[G(LB[k], JP[k], label=False) for k in KU0]),
  popup=[dict(jenis='poster', pemicu=-1.25, durasi=round(a3 + 1.0, 2), kecil=1.7, y=640, y_kecil=318, skala_kecil=.47, lencana='PRODUKSI TERBANYAK · BPS 2025', sinar_warna=['#e9b8ff', '#8a35c8', '#34105e', 'rgba(34,6,70,0.45)'], baris=[dict(teks='RAJA', warna='oranye', fs=300), dict(teks='DURIAN', warna='krem', fs=262), dict(teks='INDONESIA', warna='merah', fs=170)],
      gambar_isi=[dict(gambar='foto/raja_stiker.png', x=0, y=770, lebar=520, rot=-.02)])]
      + [stiker('BUKAN!', bk1 - .1, a2 - bk1 + .3, x=300, y=905, fs=66, warna='merah', rot=-.1), stiker('BUKAN JUGA!', bk2 - .1, a3 - bk2 - .1, x=655, y=915, fs=56, warna='merah', rot=.08), stiker('JAWA|TIMUR!', a3 - .05, T - a3 - .05, x=540, y=430, fs='104|118', warna='kuning|oranye', rot=-.04)])
# ================ hook: raja durian di singgasana, lalu angka BPS
h0, h1, h2, h3, h4 = tk('hook', 'lahir', 3.4), tk('hook', 'sepuluh', 2.4), tk('hook', 'dua', 4.8, 2), tk('hook', 'turun,', 5.6), tk('hook', 'mahkotanya', 6.4); T = l('hook'); MEND = round(tt('hook', h2) + .95, 2)
s('hook').update(judul='RAJANYA JAWA TIMUR', judul_pemicu=round(h2 + .75, 2), pil=[pil('SUMBER: BPS LEWAT GOODSTATS & DETIKJATIM', 'biru', round(h2 + 1.0, 2))], peta=peta(TENGAH, 9),
  popup=[dict(jenis='belah', gambar='foto/raja_stiker.png', pemicu=0.95, masuk='lingkaran', iris=round(h2 - 1.05, 2), sudut=-14, tengah=.52, zoom=1.0, serpihan=['emas', 'krem'], poster=dict(sinar_warna=['#ffe9a8', '#e0912a', '#6d1f0c', 'rgba(80,16,4,0.42)'], y=960, teks_y=-640, baris=[], gambar_isi=[dict(gambar='foto/raja_stiker.png', x=0, y=150, lebar=760, rot=-.015, tunda=.05)])),
         stiker('2024: HAMPIR|3 DARI 10!', 1.2, h2 - 1.5, x=540, y=300, fs='58|92', warna='krem|kuning', rot=-.04), stiker('580 RIBU TON!', h0 - .25, h2 - h0 - .05, x=540, y=1300, fs=74, warna='merah', rot=.04),
         stiker('2025: 425 RIBU TON', h2 + .75, T - h2 - .95, x=540, y=760, fs=50, warna='oranye', rot=.03), stiker('TETAP NOMOR 1!', h4 + .1, T - h4 - .3, x=540, y=960, fs=62, warna='merah', rot=-.04)])
# ================ bulan ini ke mana?
q1, q2 = tk('tanya', 'mana?', 2.0), tk('tanya', 'kalendernya.', 4.4); T = l('tanya')
s('tanya').update(judul='BULAN INI KE MANA?', judul_pemicu=.15, pil=[pil('PANENNYA GANTIAN TIAP DAERAH', 'hijau', round(q1 + .5, 2))], peta=peta(TENGAH, 9), popup=[benda('motor', .25, T - .5, y=880, lebar=700, ketuk=(.9, 1.7, 2.5))])
# ================ 1. Nganjuk
n1, n2, n3, n4, n5 = tk('nganjuk', 'nganjuk.', 2.0), tk('nganjuk', 'desa', 3.8), tk('nganjuk', 'ngetos', 6.6), tk('nganjuk', 'mirip', 9.4), tk('nganjuk', 'unggulan', 10.8) - .25; T = l('nganjuk')
s('nganjuk').update(judul='NGANJUK', judul_pemicu=round(max(.3, n1 - 1.0), 2), pil=[pil('PANEN: NOVEMBER–FEBRUARI', 'ungu', round(n1 + .2, 2))], peta=peta(S1['nganjuk'], 11, G(LB['nganjuk'], 1.6, label=False)),
  popup=[benda('gerbang', n2 - .15, n3 - .15, lebar=760, y=790), stiker('NAMA DESANYA|BENERAN!', n2 + .7, n3 - n2 - 1.0, x=540, y=1105, fs='36|56', warna='krem|kuning', rot=-.04), benda('juara', n3 + .1, T - .75, x=420, y=800, lebar=540, rot=.02), stiker('MIRIP|MUSANG KING?', n4 - .1, n5 - n4 - .15, x=800, y=640, fs='38|42', warna='krem|merah', rot=.08)],
  info=[kartu('nganjuk', n3 + .3, T - .55, 'Durian Waginem', 'Kec. Ngetos, Nganjuk', [('kalender', 'Sampai Feb'), ('uang', '< Rp150 ribu/buah · 2026')])])
# ================ 2. Pasuruan
p1, p2, p3, p4, p5 = tk('pasuruan', 'pasuruan.', 3.0), tk('pasuruan', 'kasmin', 4.0), tk('pasuruan', 'kasmin', 8.0, 1), tk('pasuruan', 'jangan', 10.6), tk('pasuruan', 'dilarang', 13.4); T = l('pasuruan')
s('pasuruan').update(judul='PASURUAN', judul_pemicu=round(p1 - .3, 2), pil=[pil('PANEN: DESEMBER–APRIL', 'oranye', round(p1 + .2, 2)), pil('PEDAGANG DILARANG · 24 DES 2026', 'merah', round(p4 + .35, 2))], peta=peta(S1['pasuruan'], 11, G(LB['pasuruan'], TB('pasuruan') - .3, label=False)),
  popup=[benda('kasmin', p2 - .1, p4 - .2, x=420, y=790, lebar=580), stiker('KASMIN =|NAMA ORANG!', p3 - .05, p4 - p3 - .35, x=805, y=620, fs='38|40', warna='krem|biru', rot=.07), benda('ibu', p4 + .05, T - .3, y=750, lebar=520, rot=.02, ketuk=(p5 - p4,)), stiker('PASAR CHENG HOO|NGGAK JUAL LAGI!', p4 + .55, T - p4 - .85, x=540, y=1090, fs='40|50', warna='krem|merah', rot=-.05)],
  info=[kartu('pasuruan', p2 + .6, p4 - .1, 'Durian Kronto & Pasrepan', 'Pasar Pasrepan: datang pagi', [('kalender', 'Des–Apr'), ('uang', 'Rp25–100 ribu/buah · 2025')])])
# ================ 3. Jombang
j1, j2, j3, j4, j5, j6 = tk('jombang', 'wonosalam,', 2.2), tk('jombang', 'festival', 4.0), tk('jombang', 'batal,', 6.6), tk('jombang', 'mau', 8.4), tk('jombang', 'menolak.', 10.4), tk('jombang', 'salut!', 11.2); T = l('jombang')
s('jombang').update(judul='WONOSALAM, JOMBANG', judul_pemicu=round(j1 - .2, 2), pil=[pil('PERKIRAAN PANEN: JAN–MAR 2027', 'hijau', round(j1 + .4, 2))], peta=peta(S1['jombang'], 11, G(LB['jombang'], TB('jombang') - .3, label=False)),
  popup=[benda('gunungan', j2 - .1, j3 - .05, y=800, lebar=640), benda('ludes', j3 + .0, j4 - .1, y=800, lebar=640), stiker('FESTIVAL 2026|BATAL!', j3 + .1, j4 - j3 - .35, x=540, y=760, fs='56|118', warna='krem|merah', rot=-.08), benda('ibu', j4 + .1, T - .3, x=430, y=800, lebar=560, rot=.02, ketuk=(j5 - j4,)), stiker('NGGAK MAU!', j5 - .25, j6 - j5 + .05, x=800, y=620, fs=48, warna='merah', rot=.08), stiker('SALUT!', j6 + .05, T - j6 - .05, x=800, y=620, fs=58, warna='kuning', rot=-.06)],
  info=[kartu('jombang', j4 + .2, T - .5, 'Durian lokal Wonosalam', 'Kec. Wonosalam, Jombang', [('kalender', 'Perkiraan Jan–Mar'), ('uang', 'Rp25–80 ribu/kg · 2026')], cepat=2.0)])
# ================ 4. Lumajang
u1, u2, u3 = tk('lumajang', 'lumajang,', 1.9), tk('lumajang', 'lato-lato,', 3.2), tk('lumajang', 'mulai', 7.2); T = l('lumajang')
s('lumajang').update(judul='LUMAJANG', judul_pemicu=round(max(.3, u1 - .4), 2), pil=[pil('LATO-LATO: OKTOBER–DESEMBER', '#a86400', round(u1 + .3, 2))], peta=peta(S1['lumajang'], 11, G(LB['lumajang'], TB('lumajang') - .2, label=False)),
  popup=[benda('latolato', max(TB('lumajang') - .2, u2 - .5), T - .3, y=800, lebar=560, ketuk=(.9, 1.35, 1.8, 2.25, 2.7)), stiker('TOK|TOK!', u2 + .1, max(.9, u3 - u2 - 1.9), x=540, y=960, fs='46|58', warna='kuning|oranye', rot=-.05)],
  info=[kartu('lumajang', u3 - 1.7, T - .4, 'Durian Lato-lato', 'Kec. Klakah, Lumajang', [('kalender', 'Okt–Des'), ('uang', 'Rp6–10 ribu/buah · 2026')], cepat=2.2)])
# ================ 5. Malang
m1, m2, m3, m4, m5 = max(TB('malang') - .1, tk('malang', 'januari', 2.0) - .3), tk('malang', 'juaranya', 6.0), tk('malang', 'seratus', 6.8), tk('malang', 'waktu', 8.8), tk('malang', 'mulai', 11.2); T = l('malang')
s('malang').update(judul='KABUPATEN MALANG', judul_pemicu=round(max(.3, m1 - .5), 2), pil=[pil('PANEN: JANUARI–JUNI', 'biru', round(m1 + .3, 2)), pil('NOMOR 1 DI JATIM · DATA 2023', '#a86400', round(m2 - .2, 2))], peta=peta(S1['malang'], 11, G(LB['malang'], TB('malang') - .2, label=False)),
  popup=[benda('pikap', m1 + .5, T - .75, y=810, lebar=700, ketuk=(m3 - m1 - .4, m5 - m1 - .4)), stiker('141 RIBU TON!', m3 - .1, m4 - m3 - .1, x=540, y=575, fs=63, warna='kuning', rot=-.04), stiker('KEPANJEN, JUNI 2026|MULAI 5 RIBU!', m5 - .6, T - m5 + .35, x=540, y=590, fs='38|68', warna='krem|merah', rot=.04)],
  info=[kartu('malang', m4 + .2, T - .5, 'Durian lokal Malang', 'Ngantang, Kasembon, lapak Kepanjen', [('kalender', 'Jan–Jun'), ('uang', 'mulai Rp5 ribu/buah · 2026')], cepat=1.8)])
# ================ 6. Banyuwangi
b1, b2, b3, b4, b5, b6 = tk('banyuwangi', 'banyuwangi.', 3.0), tk('banyuwangi', 'merah!', 4.6), tk('banyuwangi', 'ditebang,', 6.6), tk('banyuwangi', 'beracun.', 8.0), tk('banyuwangi', 'terdaftar', 9.4), tk('banyuwangi', 'pesan', 11.0); T = l('banyuwangi')
s('banyuwangi').update(judul='BANYUWANGI', judul_pemicu=round(max(.5, b1 - .6), 2), pil=[pil('PANEN RAYA: MARET–APRIL', 'merah', round(b1 + .1, 2))], peta=peta(S1['banyuwangi'], 11, G(LB['banyuwangi'], TB('banyuwangi') - .3, label=False)),
  popup=[benda('merah', max(TB('banyuwangi') + .1, b2 - .5), T - .75, x=440, y=800, lebar=500, rot=-.05, ketuk=(b2 - max(TB('banyuwangi') + .1, b2 - .5) + .1,)), stiker('DAGINGNYA|MERAH!', b2 - .1, b3 - b2 - .5, x=800, y=620, fs='38|54', warna='merah', rot=-.04), stiker('DIKIRA|BERACUN?!', b4 - .35, b5 - b4 + .05, x=800, y=600, fs='40|46', warna='krem|ungu', rot=.08), stiker('INDIKASI GEOGRAFIS|RESMI!', b5 + .1, b6 - b5 - .15, x=770, y=600, fs='25|60', warna='krem|hijau', rot=-.07), stiker('PESAN DULU!', b6 + .1, T - b6 - .3, x=790, y=600, fs=50, warna='kuning', rot=.06)],
  info=[kartu('banyuwangi', b5 - .1, T - .5, 'Durian Merah Banyuwangi', 'Songgon & Glagah', [('kalender', 'Mar–Apr'), ('uang', 'Rp150–500 ribu/buah · 2026')], cepat=1.8)])
# ================ 7. Trenggalek
r1, r2, r3, r4 = tk('trenggalek', 'watulimo,', 2.2), tk('trenggalek', 'panennya', 5.0), tk('trenggalek', 'belinya', 7.0), tk('trenggalek', 'lanjut', 10.2); T = l('trenggalek')
s('trenggalek').update(judul='WATULIMO, TRENGGALEK', judul_pemicu=round(max(.9, r1 - .3), 2), pil=[pil('BIASANYA: FEBRUARI–MEI', 'pink', round(r1 + .7, 2)), pil('2026: MUNDUR SAMPAI JUNI', 'pink', round(r2 + .2, 2))], peta=peta(S1['trenggalek'], 11, G(LB['trenggalek'], TB('trenggalek') - .2, label=False)),
  popup=[stiker('KELEWATAN|SEMUA?', .2, r1 - .5, x=540, y=560, fs='54|74', warna='krem|merah', rot=-.04), benda('rebahan', max(TB('trenggalek') + .1, r1 + .4), r4 - .1, y=800, lebar=660), benda('renang', r4 + .02, T - .25, y=800, lebar=600, rot=-.03), stiker('MANTAI!', r4 + .2, T - r4 - .5, x=810, y=570, fs=66, warna='biru', rot=.08)],
  info=[kartu('trenggalek', r3 - .1, T - .45, 'Durian Watulimo', 'Desa Sawahan, Kec. Watulimo', [('kalender', 'Feb–Mei'), ('uang', 'Rp10–28 ribu · 2025')], cepat=1.8)])
# ================ kalender panen
ISI = [('lumajang', 'Lumajang · Okt–Des', 'Klakah, durian lato-lato', 'Rp6–10 ribu', 'satu', 'per buah · 2026'), ('nganjuk', 'Nganjuk · Nov–Feb', 'Sawahan, Ngetos', 'Rp10–150 ribu', 'juara', 'per buah · 2026'), ('pasuruan', 'Pasuruan · Des–Apr', 'Kronto, Pasar Pasrepan', 'Rp25–100 ribu', 'kasmin', 'per buah · 2025'),
       ('jombang', 'Jombang · Jan–Mar', 'Wonosalam, perkiraan 2027', 'Rp25–80 ribu', 'gunungan', 'PER KILO · 2026'), ('malang', 'Malang · Jan–Jun', 'Ngantang, Dampit, Kepanjen', 'mulai Rp5 ribu', 'pikap', 'per buah · Juni 2026'), ('trenggalek', 'Trenggalek · Feb–Mei', 'Watulimo, 2026 sampai Juni', 'Rp10–28 ribu', 'rebahan', 'tergantung ukuran · 2025'), ('banyuwangi', 'Banyuwangi · Mar–Apr', 'Songgon, Glagah, durian merah', 'Rp150–500 ribu', 'merah', 'per buah · 2026')]
T = l('kalender')
s('kalender').update(judul='SCREENSHOT INI!', judul_pemicu=.2, pil=[], peta=peta(TENGAH, 9), popup=[dict(jenis='kilat', pemicu=.1, durasi=round(T - .5, 2), y=975, tinggi_baris=104, judul='KALENDER DURIAN JATIM', warna='merah', isi=[dict(nama=n, lokasi=lo, kanan=h, kanan_kecil=hk, warna=NM[k][1], gambar=foto(g + '_stiker.png'), pemicu=round(.3 + .2 * i, 2)) for i, (k, n, lo, h, g, hk) in enumerate(ISI)])])
# ================ penutup
z1, z2 = tk('penutup', 'tulis', 3.2), tk('penutup', 'rajanya', 6.0); T = l('penutup')
s('penutup').update(judul='PILIH RAJAMU!', judul_y=300, judul_pemicu=.2, pil=[], peta=peta(TENGAH, 9), popup=gel(.5, T - .1) + [stiker('TULIS DAERAHMU!', z1, z2 - z1 - .25, x=540, y=1395, fs=40, warna='kuning', rot=-.03), stiker('SIMPAN DULU!', z2, max(1.2, T - z2 - 1.9), x=540, y=1395, fs=42, warna='merah', rot=.03)])
# ================ kamera
def ikk(t, dd=0, dm=0, da=0, e='inOutSine'): kunci(t, TENGAH, IKK['jarak_km'] + dd, IKK['miring'] + dm, da, e)
def naik_turun(p, q, t0, t1, d0, d1, m0, m1, a1, off0, off1):
    a0 = ARAH['v']; n = round((t1 - t0) / .12)
    for i in range(n + 1): w = i / n; h = hl(w); j = hl(w / .6) if d1 < d0 / 3 else hl((w - .4) / .6); kunci(t0 + (t1 - t0) * w, [lem(p[0], q[0], j), lem(p[1], q[1], j)], math.exp(lem(math.log(d0), math.log(d1), h)), lem(m0, m1, h), lem(a0, a1, h), off=lem(off0, off1, h))
kunci(0, NUSA, 4700, 6, -8); kunci(tt('ikhtisar', bk2 + .35), NUSA, 4300, 9, 0, 'inOutSine'); kunci(tt('ikhtisar', a3 + .12), TENGAH, IKK['jarak_km'] + 30, IKK['miring'], 1, 'inOutCubic'); ikk(ujung('ikhtisar', -.05), da=3); ikk(tt('hook', 1.42), da=3.4)
kunci(tt('hook', 1.44), TENGAH, 2600, 6, -40, 'lin'); kunci(MEND - 1.0, TENGAH, 2300, 8, -34); kunci(MEND, TENGAH, 1010, 18, -3, 'inOutCubic'); ikk(ujung('hook', 0), dd=-20, dm=6, da=5); ikk(ujung('tanya', -1.5), dd=-60, dm=10, da=9); kini = S1['nganjuk']
naik_turun(TENGAH, kini, ujung('tanya', -1.5), tt('nganjuk', 1.7), IKK['jarak_km'] - 60, DP, IKK['miring'] + 10, MP, -8, 0, OP)
for sebelum, k in zip(URUT, URUT[1:]):
    a = ujung(sebelum, -BERANGKAT); d_, pk = tiba(k); arah0 = {'pasuruan': 8, 'jombang': -10, 'lumajang': 8, 'malang': -8, 'banyuwangi': 10, 'trenggalek': -10}[k]
    putar(a, kini, (14 if ARAH['v'] < 0 else -14)); terbang(LURUS[k], a, a + d_, DP, DP, pk, a1=arah0, turun=.6, putar=10); jalan(k, a, a + d_); kini = S1[k]
putar(ujung('trenggalek', -1.0), kini, 12); naik_turun(kini, TENGAH, ujung('trenggalek', -1.0), tt('kalender', 1.7), DP, IKK['jarak_km'] - 30, MP, IKK['miring'] + 6, -4, OP, 0); ikk(ujung('kalender', 0), dm=4, da=2); ikk(ujung('penutup', 2.6), dd=-30, dm=6, da=7)
for q in KAM:
    a = max(i for i in range(len(L)) if T0[i] <= q['t'] + 1e-6 or i == 0); t_ = q.pop('t'); S[a].setdefault('kamera3d', []).append(dict(pemicu=round(t_ - T0[a], 3), **q))
assert all(a.get('kamera3d') for a in S), [i for i, a in enumerate(S) if not a.get('kamera3d')]
for a in S:
    for q in a.get('popup', []) + a.get('info', []):
        for k in [k for k, v in q.items() if v is None]: q.pop(k)
        assert q.get('durasi', 1) > .3, (VO[S.index(a)][0], q.get('teks') or q.get('nama') or q.get('gambar_isi') or q.get('gambar'), q.get('durasi'))
# ================ kabupaten menyala
def nyala(a, t0, t1, kuat=1): return dict(adegan=NO[a], pemicu=round(t0, 2), durasi=round(t1 - t0, 2), kuat=kuat)
SBL = dict(zip(URUT, ['tanya'] + URUT))
AREA = dict(berkas='data/kab_semua.geojson', jangkau=32, isi=[dict(nama=NM[k][0].title(), warna=NM[k][1], asal=S1[k], nyala=[nyala('ikhtisar', JP[k], l('ikhtisar') + .2), nyala('hook', h2 + .3 + .08 * i, ujung('tanya', -.6 if k != 'nganjuk' else 0) - T0[NO['hook']]), nyala(SBL[k], l(SBL[k]) - .9, ujung(k, -.2) - T0[NO[SBL[k]]]), nyala('kalender', .3 + .2 * [q[0] for q in ISI].index(k), ujung('penutup', 3) - T0[NO['kalender']])]) for i, k in enumerate(URUT)])
k_ = 24.8 / 195
SB = dict(judul_video='Raja Durian Indonesia: Jawa Timur', kredit='Citra: Esri · Peta: © OpenStreetMap, BPS/OCHA · Data: BPS lewat media · Benda 3D & AI', label_wilayah='JAWA TIMUR',
  kata_kunci=['kerajaan', 'durian', 'Indonesia', 'Sumatra', 'Kalimantan', 'Jawa', 'Timur', 'tiga', 'sepuluh', 'turun', 'mahkotanya', 'kalendernya', 'November', 'Desember', 'Februari', 'Nganjuk', 'unggulan', 'Desa', 'Duren', 'Waginem', 'musang', 'king', 'ribu', 'Pasuruan', 'Kasmin', 'Kronto', 'Pasrepan', 'pagi', 'orang', 'Jangan', 'Cheng', 'Hoo', 'dilarang', 'Januari', 'Maret', 'Wonosalam', 'Jombang', 'batal', 'anjlok', 'menolak', 'Salut', 'Lemongan', 'Lumajang', 'lato-lato', 'enam', 'Malang', 'Juni', 'juaranya', 'ton', 'Kepanjen', 'lima', 'April', 'Banyuwangi', 'merah', 'beracun', 'resmi', 'pesan', 'Watulimo', 'Trenggalek', 'mundur', 'Prigi', 'mantai', 'Screenshot', 'hujan', 'enak', 'daerahmu', 'rajanya'],
  jeda_antar_adegan=JEDA, peta=dict(mosaic=['mosaic_esri_z8.jpg', 'mosaic_esri_z11.jpg'], rinci=[f'rinci/{k}.jpg' for k in URUT], jalan_putih=True, jalan_luas=dict(dekat=8, jauh=7, jarak=1800), area=AREA, wilayah='data/prov.json', kamera=dict(lon=TENGAH[0], lat=TENGAH[1], zoom=9), penanda={k: dict(lonlat=v[0], warna=v[1], tanpa_label_sampai=round(ujung('hook'), 2), gumpal=round(.022 * k_ * 3.2, 4)) for k, v in {**TANYA, **PIN}.items()}, rute=RUTE, model=[]),
  **{'3d': dict(acuan='jelajah_popup', bangunan_pusat=TENGAH, mendarat_t=MEND, terjun_dari=1.5, pembuka_jauh=.12, pin_min=.0145, pin_maks=230, pin_skala=.7, riak_skala=.03, tilt_shift=0, blur_gerak=.2, riak_lebar=.0009, rona_wilayah=.62, kabut_rapat=.00007, kilat_transisi=.3, pohon=False, bangunan=False, terang=1.4, tirai=1, tirai_jauh=True, redup=1.05, huruf='komik', kamera_min=.012, foto_hidup=True, subtitle_rapi=True, pin_sembunyi_dekat=0, osm_zoom=9, jalan_putih_alfa=.55, jenis_isi='kalender', peningkatan=['pin_min', 'pin_maks', 'riak_skala', 'riak_lebar', 'kabut_rapat', 'pin_sembunyi_dekat', 'osm_zoom', 'kamera_min', 'jalan_putih_alfa'])}, adegan=S)
json.dump(SB, open('storyboard.json', 'w'), ensure_ascii=False, indent=1); print('adegan', len(S), 'durasi %.1f' % (T0[-1] + 1.5), 'mendarat', MEND, 'terbang', {k: tuple(round(x, 1) for x in tiba(k)) for k in LURUS})
