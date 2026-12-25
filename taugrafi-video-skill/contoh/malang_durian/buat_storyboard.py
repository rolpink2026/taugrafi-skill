"""Penyusun storyboard.json 14 Titik Durian Malang: 6 tempat dijelaskan, 8 sisanya di dua papan daftar (tinggal mampir / chat dulu). Jalankan: python3 buat_sb.py"""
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
LEG = dict(balaikota=('stasiun', 80), masbur=('balaikota', 700), kamulyan=('masbur', 560), kamulyan2=('kamulyan', 480), happy=('og', 900))
JL = {k: jarang(garis(f'osrm_{a}_{k}.json'), n) for k, (a, n) in LEG.items()}
S1 = dict(balaikota=[112.6357558, -7.9793368], masbur=[112.6097939, -7.9484897], kamulyan=[112.6087736, -7.929685], kamulyan2=[112.6211587, -7.9060532], gusdurian=[112.6508413, -7.9607154], bunda=[112.5688912, -7.9214542], simon=[112.3668595, -7.8202028],
          harum=[112.6691735, -8.0071699], van=[112.5841073, -7.9258003], montong=[112.5980046, -8.0322372], arya=[112.7671175, -7.9624301], mukhlas=[112.3132331, -7.8230062], og=[112.663318, -8.1306309], happy=[112.617872, -8.0649472])
NM = dict(balaikota=('HAPPY BALAIKOTA', 'ungu'), masbur=('MAS BUR', 'ungu'), kamulyan=('KAMULYAN', 'ungu'), kamulyan2=('KAMULYAN 2', 'hijau'), gusdurian=('GUSDURIAN SULFAT', 'ungu'), bunda=("BUNDA FINN'S", 'hijau'), simon=('SIMON', 'biru'),
          harum=('DURIAN HARUM', 'ungu'), van=('VAN DURIAN', 'hijau'), montong=('KEBUN MONTONG', 'emas'), arya=('MAS ARYA', 'pink'), mukhlas=('PAK MUKHLAS', 'biru'), og=('OG DURIAN', 'emas'), happy=('HAPPY PAKISAJI', 'emas'))
KU = list(S1); MAMPIR = ['gusdurian', 'bunda', 'simon']; CHAT = ['harum', 'van', 'montong', 'arya', 'mukhlas']      # KU = urutan nomor; MAMPIR = pinggir jalan besar (cek OSM), CHAT = perumahan, kebun, dusun
KU0 = ['mukhlas', 'simon', 'bunda', 'arya', 'van', 'kamulyan2', 'kamulyan', 'gusdurian', 'masbur', 'harum', 'montong', 'balaikota', 'og', 'happy']                                # urutan jatuh pin: barat ke timur
LB = {k: f'{i + 1} · {NM[k][0]}' for i, k in enumerate(KU)}; PIN = {LB[k]: (S1[k], NM[k][1]) for k in KU0}; PIN['STASIUN MALANG'] = ([112.6370, -7.9775], 'merah')
PG = S1['happy']; TENGAH = (112.550, -7.914); IKK = dict(jarak_km=139, miring=20, arah=-24)      # dihitung supaya 14 pin muat di kotak x 160-920, y 600-1460
# ukuran pin, riak, dan batas kamera dikalikan 0.51 (jari-jari Karanganyar 24.8 km / Malang 48.7 km): mesin mengukurnya relatif terhadap luas wilayah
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
OBJEK = {'balkeranjang': 'buah', 'kamrak': 'buah', 'kam2depan': 'lapak', 'kam2daging': 'daging', 'hapkolam': 'keunikan'}   # isi tiap foto selayar, wajib (references/selera-user.md)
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
tk1, tk2, tg = tk('ikhtisar', 'kota,', 4.4), tk('ikhtisar', 'kebun,', 5.4), tk('ikhtisar', 'kolam', 6.8)
LP = [k for k in KU0 if k not in ('balaikota', 'og', 'happy')]; JA = [1.2, 1.46, 1.68]; JZ = max(2.6, min(3.3, tk('ikhtisar', 'malang!', 2.6) + .6)); JA += [JA[-1] + (JZ - JA[-1]) * i / (len(LP) - 3) for i in range(1, len(LP) - 2)]
JP = {'balaikota': tk1 - .05, 'og': tk2 - .05, 'happy': tg - .1}; JP.update({k: JA[i] for i, k in enumerate(LP)})
KLP = [('simon', 'NGANTANG–KASEMBON · 2', 'durian_bulat', -140, 177, [.5, .5]), ('kamulyan2', 'KARANGPLOSO–DAU · 3', 'kam2tangan', 330, -150, [.5, .5]), ('masbur', 'KOTA MALANG · 5', 'kamking', -480, -62, [.5, .4]), ('arya', 'JABUNG · 1', 'durian_bulat', 170, 60, [.5, .5]), ('happy', 'SELATAN · 3', 'hapkeranjang', -360, 305, [.5, .55])]
GB = dict(simon=JZ + .25, kamulyan2=JZ + .45, arya=JZ + .65, masbur=tk1 + .25, happy=tg + .2)
def gel(t, akhir, jeda=0): return [dict(jenis='gelembung', gambar=foto(g), penanda=LB[k], pemicu=round((GB[k] if jeda == 0 else t + jeda * i), 2), durasi=round(akhir - (GB[k] if jeda == 0 else t + jeda * i), 2), dx=dx, dy=dy, r=67, warna=NM[k][1], nama=n, fokus=fk) for i, (k, n, g, dx, dy, fk) in enumerate(KLP)]
s('ikhtisar').update(judul=None, radar=False, wilayah_pemicu=.75, label_wilayah_pemicu=99, pil=[], peta=peta(TENGAH, 11, *[G(LB[k], JP[k], label=False) for k in KU0]),
  popup=[dict(jenis='poster', pemicu=-1.25, durasi=round(l('ikhtisar') + .98, 2), kecil=1.7, y=640, y_kecil=318, skala_kecil=.47, lencana='BUKAN ES DURIAN!', baris=[dict(teks='14 TITIK', warna='oranye', fs=250), dict(teks='DURIAN', warna='krem', fs=262), dict(teks='DI MALANG!', warna='biru', fs=150)],
      gambar_isi=[dict(gambar='foto/renang_stiker.png', x=10, y=640, lebar=700, rot=-.03)])] + gel(0, l('ikhtisar') - .1)
      + [stiker('KOLAM|RENANG?!', tg - .05, l('ikhtisar') - tg - .15, penanda=LB['happy'], x=275, y=130, fs='42|46', warna='krem|merah', rot=.04, panah=[-190, -40, 18, 2])])
# ================ hook: durian pakai kacamata renang
h2, h3, h5, h6 = tk('hook', 'baju', 1.3), tk('hook', 'serius,', 2.3), tk('hook', 'tempatnya', 3.3), tk('hook', 'terakhir.', 4.4); MEND = round(tt('hook', h5) + 1.15, 2)
s('hook').update(judul='DURIAN + RENANG?', judul_pemicu=round(h5 + .85, 2), pil=[], peta=peta(PG, 15),
  popup=[dict(jenis='belah', gambar='foto/renang_stiker.png', pemicu=0.0, masuk='lingkaran', iris=round(h5 - .1, 2), sudut=-14, tengah=.52, zoom=1.0, serpihan=['biru', 'krem'],
              poster=dict(sinar_warna=['#a8f0ff', '#1fa8e8', '#0a4a94', 'rgba(4,40,90,0.42)'], y=960, teks_y=-640, baris=[], gambar_isi=[dict(gambar='foto/renang_stiker.png', x=0, y=70, lebar=960, rot=-.02, tunda=.05)])),
         stiker('BYUR!', .35, h3 - .5, x=895, y=700, fs=62, warna='biru', rot=.12), stiker('BAWA|BAJU RENANG?', h2 - .35, h3 - h2 + .4, x=540, y=330, fs='62|70', warna='krem|kuning', rot=-.04), stiker('SERIUS, ADA!', h3 + .28, h5 - h3 - .42, x=540, y=330, fs=80, warna='merah', rot=.03),
         stiker('DI TITIK|TERAKHIR!', h6 - .35, l('hook') - h6 + .15, x=540, y=1080, fs='50|66', warna='krem|merah', rot=-.04)])
# ================ 1. Stasiun -> Happy Durian Balaikota
RS = (2.0, max(3.3, tk('balaikota', 'happy', 3.6) - .1)); b1, b2, b3, b4 = tk('balaikota', 'happy', 3.6), tk('balaikota', 'pembeli', 5.6), tk('balaikota', 'busuk.', 7.0), tk('balaikota', 'diganti.', 9.8); T = l('balaikota')
RUTE.append(dict(titik=JL['balaikota'], warna='#fff06a', terang=4.0, lebar=10, naik=.06, kepala_naik=.06, adegan=NO['balaikota'], pemicu=RS[0], durasi=round(RS[1] - RS[0], 2)))
s('balaikota').update(judul='HAPPY DURIAN BALAIKOTA', judul_pemicu=round(b1 - .3, 2), pil=[pil('JL. GAJAHMADA · KLOJEN', 'ungu', round(b1 + .4, 2))], peta=peta(S1['balaikota'], 16, G('STASIUN MALANG', 1.0), G(LB['balaikota'], RS[1] - .25)),
  popup=[stiker('BARU TURUN|KERETA?', .5, RS[1] - 1.0, x=540, y=500, fs='46|60', warna='krem|merah', rot=-.04), hidup('balkeranjang', b1 + .35, b2 - b1 - .1, 'balaikota', GM('Happy Durian Balaikota'), fokus=[.5, .6]), stiker('DAPAT BUSUK?', b3 - .5, b4 - b3 - .1, x=540, y=715, fs=56, warna='merah', rot=-.04), stiker('LAPOR, DIGANTI!', b4 - .35, T - b4 + .2, x=540, y=715, fs=54, warna='hijau', rot=.04)],
  info=[kartu('balaikota', b2 + .2, T - .55, 'Happy Durian Balaikota', 'Jl. Gajahmada No.10, Klojen', 4.8, 298, 'baldaging', [('jam', '10.00–20.00'), ('keranjang', 'Jual keranjangan')])])
# ================ 2. Mas Bur
c1, c2, c3, c4, c5, c6 = tk('masbur', 'mas', 3.6), tk('masbur', 'bintangnya', 4.6), tk('masbur', 'bulat', 5.2), tk('masbur', 'tahun', 8.0), tk('masbur', 'sekarang?', 11.0), tk('masbur', 'sam!', 12.8); T = l('masbur')
s('masbur').update(judul='DURIAN MAS BUR', judul_pemicu=round(c1 - .4, 2), pil=[pil('KETAWANGGEDE · LOWOKWARU', 'ungu', round(c1 + .3, 2)), pil('PROMO LAMA · FEB 2025', 'emas', round(c4 + .1, 2))], peta=peta(S1['masbur'], 16, G(LB['masbur'], TB('masbur') - .3)),
  popup=[stiker('ANAK KOS|MERAPAT!', .35, c1 - .75, x=540, y=500, fs='46|60', warna='krem|kuning', rot=-.04), stiker('BULAT 5,0!', c3 - .05, c4 - c3 - .3, x=540, y=705, fs=72, warna='merah', rot=-.05), stiker('PERNAH MULAI|20 RIBUAN', c4 + .35, c5 - c4 - .65, x=540, y=700, fs='44|62', warna='krem|oranye', rot=.04), stiker('SAM = MAS', c6 - .3, T - c6 + .2, x=540, y=705, fs=54, warna='biru', rot=-.04)],
  info=[kartu('masbur', max(TB('masbur') + .1, c2 - .6), T - .55, 'Durian Mas Bur', 'Jl. Kertosentono No.65', 5.0, 90, None, [('keranjang', 'Durian lokal'), ('kalender', 'Dibaca 25 Des 2026')], cepat=1.3)])
# ================ 3. Kamulyan
d1, d2, d3, d4 = tk('kamulyan', 'musang', 1.0), tk('kamulyan', 'kamulyan', 2.4), tk('kamulyan', 'raknya', 4.4), tk('kamulyan', 'nggak', 6.6); T = l('kamulyan'); tj = max(TB('kamulyan') + .05, d2 + .2)
s('kamulyan').update(judul='KAMULYAN DURIAN', judul_pemicu=round(d2 - .3, 2), pil=[pil('TUNGGULWULUNG · LOWOKWARU', 'ungu', round(d2 + .5, 2))], peta=peta(S1['kamulyan'], 16, G(LB['kamulyan'], TB('kamulyan') - .3)),
  popup=[stiker('NGIDAM|MUSANG KING?', .3, d2 - .7, x=540, y=500, fs='46|60', warna='krem|hijau', rot=.04), hidup('kamrak', d3 - .15, T - d3 - .15, 'kamulyan', GM('Kamulyan Durian'), fokus=[.55, .5]), stiker('NGGAK PAKAI|NEBAK!', d4 - .1, T - d4 - .15, x=540, y=560, fs='46|72', warna='krem|merah', rot=-.05)],
  info=[kartu('kamulyan', tj, d3 - .1, 'Kamulyan Durian', 'Jl. Saxophone, Lowokwaru', 4.5, 294, 'kamking', [('jam', '10.00–21.00'), ('cek', 'Bisa cek matangnya')], cepat=1.6)])
# ================ 4. Kamulyan 2
e1, e2, e3, e4 = tk('kamulyan2', 'karangploso,', 1.2), tk('kamulyan2', 'kata', 3.2), tk('kamulyan2', 'satu', 5.4), tk('kamulyan2', 'nggak', 6.8); T = l('kamulyan2'); tj = max(TB('kamulyan2') + .05, e1)
s('kamulyan2').update(judul='KAMULYAN DURIAN 2', judul_pemicu=.35, pil=[pil('KEPUHARJO · KARANGPLOSO', 'hijau', .9)], peta=peta(S1['kamulyan2'], 16, G(LB['kamulyan2'], TB('kamulyan2') - .3)),
  popup=[hidup('kam2depan', tj, e2 - tj + .35, 'kamulyan2', GM('Kamulyan Durian 2'), fokus=[.45, .5]), hidup('kam2daging', e3 - .3, e4 - e3 + .35, 'kamulyan2', GM('Kamulyan Durian 2'), fokus=[.5, .5]), stiker('SATU BIJI!', e3 - .02, e4 - e3 - .05, x=540, y=560, fs=84, warna='kuning', rot=-.05), stiker('BOLEH TUKAR!', e4 + .45, T - e4 - .6, x=540, y=715, fs=58, warna='hijau', rot=.04)],
  info=[kartu('kamulyan2', e4 + .05, T - .5, 'Kamulyan Durian 2', 'Jl. Pulau Mas No.18', 4.6, 100, 'kam2tangan', [('jam', '10.00–21.00'), ('cek', 'Kata pengulas')], cepat=2.0)])
# ================ dua papan daftar: tinggal mampir / chat dulu
FKT = json.load(open('fakta.json'))['tempat']
def baris(k, nama, lokasi):      # bintang dan ulasan selalu dari fakta.json
    x = min(FKT, key=lambda x: math.dist(x['koordinat'][::-1], S1[k])); return dict(nama=f"{KU.index(k) + 1} · {nama}", lokasi=lokasi, warna=NM[k][1], rating=x['rating'], ulasan=x['ulasan'])
DM = [baris('gusdurian', 'Gusdurian', 'Jl. Sulfat, Blimbing'), baris('bunda', "Bunda Finn's", 'Jl. Raya Sumbersekar, Dau'), baris('simon', 'Durian Simon', 'Jl. Raya Jombok, Ngantang')]
DC = [baris('harum', 'Durian Harum', 'Perumahan · Kedungkandang'), baris('van', 'Van Durian', 'Perumahan · Dau'), baris('montong', 'Kebun Montong', 'Kebun · Wagir, musiman'), baris('arya', 'Mas Arya', 'Dusun · Sidomulyo, Jabung'), baris('mukhlas', 'Pak Mukhlas', 'Dusun Druju · Kasembon')]
def papan(t, d, judul, warna, isi, tb, mulai, sela): return dict(jenis='kilat', pemicu=t, durasi=round(d, 2), y=960, tinggi_baris=tb, judul=judul, warna=warna, isi=[dict(q, pemicu=round(mulai + sela * i, 2)) for i, q in enumerate(isi)])
T = l('mampir'); m1 = tk('mampir', 'tiga', 1.0)
s('mampir').update(judul='MASIH KURANG?', judul_pemicu=.2, pil=[], peta=peta(TENGAH, 11), popup=[papan(.15, T - .55, 'TINGGAL MAMPIR', 'hijau', DM, 112, m1 - .1, .22)])
T = l('chat'); n1 = tk('chat', 'screenshot', 6.4)
s('chat').update(judul='SCREENSHOT INI!', judul_pemicu=.25, pil=[], peta=peta(TENGAH, 11), popup=[papan(.1, T - .55, 'CHAT DULU YA', 'oranye', DC, 104, .5, .3)])
# ================ 13. OG Durian
o1, o2, o3, o4, o5, o6 = tk('og', 'waktu', 2.4), tk('og', 'og', 3.8), tk('og', 'ternyata', 6.6), tk('og', 'diikat!', 7.6), tk('og', 'sekarang', 8.4), tk('og', 'kebunnya', 11.0); T = l('og')
s('og').update(judul='OG DURIAN', judul_pemicu=round(o2 - .3, 2), pil=[pil('SUDIMORO · KEC. BULULAWANG', 'emas', round(o5 + .3, 2))], peta=peta(S1['og'], 15, G(LB['og'], 1.7)),
  popup=[stiker('CERITANYA|LUCU!', .3, o1 - .5, x=540, y=500, fs='46|64', warna='krem|pink', rot=-.04), stiker('NUNGGU JATUH...', o2 + .55, o3 - o2 - .8, x=540, y=720, fs=54, warna='kuning', rot=.04),
         dict(jenis='belah', gambar='foto/ikat_stiker.png', pemicu=round(o3 - .1, 2), masuk='lingkaran', iris=round(o5 - o3 + .05, 2), sudut=-14, tengah=.52, zoom=1.0, poster=dict(sinar_warna=['#fff3a0', '#f5a623', '#a8450a', 'rgba(90,30,4,0.42)'], y=960, teks_y=-640, baris=[], gambar_isi=[dict(gambar='foto/ikat_stiker.png', x=0, y=80, lebar=800, rot=.02, tunda=.05)])),
         stiker('DIIKAT!', o4 - .12, o5 - o4, x=540, y=250, fs=88, warna='merah', rot=-.05), stiker('PUNYA KEBUN|SENDIRI!', o5 + .75, o6 - o5 - 1.0, x=540, y=705, fs='48|62', warna='krem|hijau', rot=-.04), stiker('TANYA STOK DULU!', o6 + .1, T - o6 - .3, x=540, y=715, fs=50, warna='merah', rot=.04)],
  info=[kartu('og', o5 + .6, T - .55, 'OG Durian', 'Sudimoro, Bululawang', 4.6, 84, None, [('cek', 'Kebun petik durian'), ('kalender', 'Musiman')], cepat=1.3)])
# ================ 14. Happy Durian Pakisaji
p1, p2, p3, p4, p5, p6 = tk('happy', 'happy', 2.0), tk('happy', 'beneran', 3.6), tk('happy', 'tiketnya', 5.6), tk('happy', 'duriannya', 7.0), tk('happy', 'jadi', 9.0), tk('happy', 'bapaknya', 10.4); T = l('happy')
s('happy').update(judul='HAPPY DURIAN PAKISAJI', judul_pemicu=round(p1 - .3, 2), pil=[pil('JL. CERME · KEC. PAKISAJI', 'emas', round(p1 + .4, 2)), pil('TIKET KOLAM 12–15 RIBU · 2025–2026', 'biru', round(p3, 2)), pil('JL. CERME · KEC. PAKISAJI', 'emas', round(p4, 2))], peta=peta(PG, 15, G(LB['happy'], TB('happy') - .3)),
  foto=[pola('hapkeranjang', p4 - .1, p5 - p4 + .15, 'PILIH SENDIRI', 'GOOGLE MAPS · HAPPY DURIAN', -1, 860)],
  popup=[stiker('TITIK TERAKHIR!', .3, p1 - .6, x=540, y=500, fs=54, warna='merah', rot=-.04), layar('hapkolam', max(TB('happy') + .15, p2 - .1), p4 - max(TB('happy') + .15, p2 - .1) - .25, LB['happy'], GM('Happy Durian'), utuh=True, latar='peta'), stiker('BENERAN ADA!', p2 + .45, p3 - p2 - .55, x=540, y=1160, fs=62, warna='biru', rot=-.04), stiker('TIKET BELASAN RIBU', p3 + .05, p4 - p3 - .35, x=540, y=1165, fs=46, warna='kuning', rot=.03),
         stiker('ANAK NYEBUR,|BAPAK NGABISIN!', p5 + .4, T - p5 - .55, x=540, y=690, fs='48|52', warna='biru|merah', rot=-.04)],
  info=[kartu('happy', p5 - .1, T - .5, 'Happy Durian Pakisaji', 'Jl. Cerme No.1, Pakisaji', 4.4, 3339, 'hapkeranjang', [('jam', '10.00–21.00'), ('cek', 'Ada kolam renang')], cepat=1.6)])
# ================ jawaban
q1, q2, q3, q4 = tk('jawaban', 'garansinya,', 2.4), tk('jawaban', 'sepakati', 3.2), tk('jawaban', 'dibelah.', 5.0), tk('jawaban', 'jumat,', 6.6); T = l('jawaban')
s('jawaban').update(judul='BIAR NGGAK ZONK', judul_pemicu=.1, pil=[pil('HARI LAIN BUKA JAM 10.00', 'emas', round(q4 + .9, 2))], peta=peta(PG, 15),
  popup=[dict(jenis='cek', pemicu=.25, durasi=round(q4 - 1.0, 2), y=935, tinggi_foto=290, judul='BIAR NGGAK ZONK', gambar=foto('baldaging'), fokus=[.5, .38], kredit=GM('Happy Durian Balaikota'), warna='hijau', isi=[dict(teks='Tanya garansinya', pemicu='garansinya,'), dict(teks='Sepakati harganya', pemicu='sepakati'), dict(teks='Baru dibelah', pemicu='dibelah.')]),
         stiker('JUMAT BUKA|JAM 13.00!', q4 + .1, T - q4 - .3, x=540, y=690, fs='50|76', warna='krem|merah', rot=-.05)], info=[])
# ================ penutup
tq, T = tk('penutup', 'tulis', 4.0), l('penutup')
def tiga(ta, tb_, tc, t, d): return dict(jenis='kipas', pemicu=t, durasi=round(d, 2), y=930, catatan='FOTO: GOOGLE MAPS', isi=[dict(gambar=foto(g), judul=j, sub=u, warna=w, fokus=f, pemicu=p, cap=c) for g, j, u, w, f, p, c in (('kam2daging', 'TIM ICIP', 'satu biji dulu', 'hijau', [.5, .4], ta, 'ICIP!'), ('balkeranjang', 'TIM HEMAT', 'beli keranjangan', 'oranye', [.5, .65], tb_, 'HEMAT!'), ('hapkolam', 'TIM NYEBUR', 'bawa baju renang', 'biru', [.6, .5], tc, 'BYUR!'))])
s('penutup').update(judul='KAMU TIM MANA?', judul_y=300, judul_pemicu=.2, pil=[dict(teks='TULIS DI KOMENTAR YA!', warna='oranye', pemicu=round(tq, 2), sampai=round(tq + 1.7, 2))], peta=peta(TENGAH, 12),
  popup=[tiga(tk('penutup', 'icip,', .8), tk('penutup', 'hemat,', 1.6), tk('penutup', 'nyebur?', 2.6), .1, tq + .15)] + gel(tq + 1.5, T - .1, .1) + [stiker('SIMPAN DULU!', tk('penutup', 'simpan', 4.8), T - tk('penutup', 'simpan', 4.8) - .1, x=540, y=1735, fs=40, warna='merah', rot=-.03)])
# ================ kamera
def ikk(t, dd=0, dm=0, da=None): kunci(t, TENGAH, IKK['jarak_km'] + dd, IKK['miring'] + dm, rumpang(ARAH['v'], IKK['arah']) if da is None else ARAH['v'] + da, 'inOutSine')
kunci(0, TENGAH, 172, 18, -52); kunci(tt('ikhtisar', 1.6), TENGAH, IKK['jarak_km'] + 8, IKK['miring'], IKK['arah'] - 8, 'inOutSine'); ikk(ujung('ikhtisar', -.05), da=6); ikk(tt('hook', .45), da=.3)
kunci(tt('hook', .47), PG, 15, 38, -58, 'lin', fov=58); kunci(MEND - 1.75, PG, 12, 40, -50, fov=58); kunci(MEND - .3, PG, 2.5, 50, -7, 'inCubic', fov=60); kunci(MEND, PG, DP, 52, 0, 'outCubic')
def naik_turun(p, q, t0, t1, d0, d1, m0, m1, da, off0, off1, puncak=0):      # geser hanya saat kamera tinggi, supaya tidak ngebut
    a0 = ARAH['v']; n = round((t1 - t0) / .12)
    for i in range(n + 1): w = i / n; h = hl(w); j = hl(w / .55) if d1 < d0 / 3 else hl((w - .45) / .55) if d1 > d0 * 3 else hl((w - .15) / .7); kunci(t0 + (t1 - t0) * w, [lem(p[0], q[0], j), lem(p[1], q[1], j)], math.exp(lem(math.log(d0), math.log(d1), h) + puncak * math.sin(math.pi * w)), lem(m0, m1, h), a0 + da * h, off=lem(off0, off1, h))
ST = PIN['STASIUN MALANG'][0]; putar(ujung('hook', -.6), PG, 8, off=0); naik_turun(PG, ST, ujung('hook', -.6), tt('balaikota', RS[0] - .1), DP, 1.9, MP, 48, 24, 0, OP, 1.75)
def pindah(k, a, akhir=None):                                       # berputar di tempat sampai detik a, lalu susuri jalan ke titik k
    global kini
    d_, pk = tiba(k); d_ = akhir - a if akhir else d_; da = batasi(ARAH['v'], bidik(kini, S1[k]), 42) - ARAH['v']; da = math.copysign(max(14, abs(da)), da or 1); t_ = KAM[-1]['t']
    if a > t_ + .15: putar(a, kini, da * min(1, (a - t_) / 4))
    terbang(JL[k], a, a + d_, KAM[-1]['jarak_km'], DP, pk, turun=.6, putar=45)
    if not akhir: jalan(k, a, a + d_)
    kini = S1[k]
kini = ST; terbang(JL['balaikota'], tt('balaikota', RS[0]), tt('balaikota', RS[1]), 1.9, DP, 0, m0=48, putar=16); kini = S1['balaikota']; ke = lambda k, sebelum: pindah(k, ujung(sebelum, -BERANGKAT))
ke('masbur', 'balaikota'); ke('kamulyan', 'masbur'); ke('kamulyan2', 'kamulyan')
PT_ = [112.550, -7.950]; T1 = ujung('kamulyan2', -.9); T2 = tt('mampir', 2.2); putar(T1, kini, 14); BA = rumpang(ARAH['v'], IKK['arah']) - ARAH['v']; naik_turun(kini, PT_, T1, T2, DP, 112, MP, 24, max(-60, min(60, BA)), OP, 0)
T3 = ujung('chat', -1.6); kunci(T3, PT_, 109, 24, ARAH['v'] + 12, 'lin'); T4 = tt('og', 1.9); naik_turun(PT_, S1['og'], T3, T4, 109, DP, 24, MP, 34, 0, OP); kini = S1['og']
ke('happy', 'og'); putar(ujung('happy', -.2), kini, 24); BT = rumpang(ARAH['v'], IKK['arah']) - ARAH['v']; print('sisa putaran', round(BT)); putar(ujung('jawaban', -.2), kini, max(-100, min(100, BT * .55)), ease='lin')
A0 = ARAH['v']; PT = rumpang(A0, IKK['arah']) - A0; PT = PT if abs(PT) < 125 else math.copysign(60, PT); print('putaran penutup', round(PT))
kunci(tt('penutup', 1.5), PG, 13, 42, A0 + PT * .22, 'inOutSine'); kunci(tt('penutup', 3.5), TENGAH, 48, 34, A0 + PT * .72, 'inOutSine'); kunci(tt('penutup', tq + 1.2), TENGAH, IKK['jarak_km'], IKK['miring'], A0 + PT, 'inOutSine'); ikk(ujung('penutup', 2.6), dd=-3, dm=2, da=12)
for q in KAM:
    a = max(i for i in range(len(L)) if T0[i] <= q['t'] + 1e-6 or i == 0); t_ = q.pop('t'); S[a].setdefault('kamera3d', []).append(dict(pemicu=round(t_ - T0[a], 3), **q))
assert all(a.get('kamera3d') for a in S), [i for i, a in enumerate(S) if not a.get('kamera3d')]
for a in S:
    for q in a.get('popup', []) + a.get('info', []):
        for k in [k for k, v in q.items() if v is None]: q.pop(k)
        assert q.get('durasi', 1) > .3, (VO[S.index(a)][0], q.get('teks') or q.get('gambar') or q.get('nama'), q.get('durasi'))
# ================ area kecamatan menyala
def nyala(a, t0, t1, kuat=1): return dict(adegan=NO[a], pemicu=round(t0, 2), durasi=round(t1 - t0, 2), kuat=kuat)
def di_sini(a, dari, z, lebih=.9): return nyala(a, dari, ujung(z, -BERANGKAT + lebih) - T0[NO[a]])
E_ = l('ikhtisar'); BR = BERANGKAT; DD = lambda i: nyala('mampir', .5 + .1 * i, ujung('chat', -.3) - T0[NO['mampir']])
KEC = [('Ngantang-Kasembon', 'biru', 'simon', [DD(0)]), ('Dau', 'hijau', 'bunda', [DD(1)]), ('Jabung', 'pink', 'arya', [DD(2)]), ('Karangploso', 'hijau', 'kamulyan2', [di_sini('kamulyan', l('kamulyan') - BR + .6, 'kamulyan2'), DD(3)]),
       ('Kota Malang', 'ungu', 'masbur', [nyala('hook', l('hook') + .3, ujung('kamulyan', -.6) - T0[NO['hook']], .8), DD(4)]), ('Wagir', 'emas', 'montong', [DD(5)]),
       ('Bululawang', 'emas', 'og', [nyala('chat', .5, ujung('og', -.4) - T0[NO['chat']])]), ('Pakisaji', 'emas', 'happy', [nyala('hook', h5 - .3, l('hook') + .5), di_sini('og', l('og') - BR + 2.0, 'jawaban', 1.4)])]      # mesin: maks 8 area; lima kecamatan kota digabung (data/gabung.py)
AREA = dict(berkas='data/kec.geojson', isi=[dict(nama=n, warna=w, asal=S1[k], nyala=[nyala('ikhtisar', min(JP[q] for q in KU if NM[q][1] == w and (q == k or n == 'Kota Malang')), E_)] + N_ + [nyala('penutup', tq + .6 + .08 * i, l('penutup') + 3)]) for i, (n, w, k, N_) in enumerate(KEC)])
RINCI = [f'rinci/{n}.jpg' for n in ('kota16', 'selatan16', 'balaikota', 'masbur', 'kamulyan', 'kamulyan2', 'og', 'happy')]
SB = dict(judul_video='14 Titik Durian Malang', kredit='Citra: Esri · Peta: © OpenStreetMap, BPS/OCHA · Rating & foto: Google Maps 25 Des 2026 · Ilustrasi AI', label_wilayah='MALANG',
  kata_kunci=['durian', 'Malang', 'empat', 'belas', 'kota', 'kebun', 'kolam', 'renang', 'baju', 'terakhir', 'Stasiun', 'Happy', 'Balaikota', 'busuk', 'DM', 'diganti', 'kos', 'Brawijaya', 'Bur', 'bulat', 'lima', 'sembilan', 'puluh', 'promo', 'ribuan', 'Sam', 'musang', 'king', 'Kamulyan', 'Tunggulwulung', 'nebak', 'Karangploso', 'satu', 'biji', 'tukar', 'mampir', 'chat', 'perumahan', 'dusun', 'screenshot', 'OG', 'jatuh', 'diikat', 'Bululawang', 'musiman', 'stok', 'Pakisaji', 'renangnya', 'belasan', 'nyebur', 'garansinya', 'harganya', 'dibelah', 'Jumat', 'siang', 'icip', 'hemat'],
  jeda_antar_adegan=JEDA, peta=dict(mosaic=['mosaic_esri_z12.jpg', 'mosaic_esri_z14.jpg'], rinci=RINCI, jalan_putih=True, area=AREA, wilayah='data/kab.json', kamera=dict(lon=TENGAH[0], lat=TENGAH[1], zoom=11), penanda={k: dict(lonlat=v[0], warna=v[1], tanpa_label_sampai=round(tt('happy', .3) if 'PAKISAJI' in k else ujung('hook', -.6), 2), gumpal=0.0112) for k, v in PIN.items()}, rute=RUTE, model=[]),
  **{'3d': dict(acuan='jelajah_popup', bangunan_pusat=PG, mendarat_t=MEND, terjun_dari=1.5, pembuka_jauh=.12, pin_min=0.00254, pin_skala=.7, riak_skala=0.00914, tilt_shift=0, blur_gerak=.2, riak_lebar=0.000254, rona_wilayah=.62, kabut_rapat=.0018, kilat_transisi=.3, pohon=False, bangunan=False, terang=1.4, tirai=1, tirai_jauh=True, redup=1.05, huruf='komik', kamera_min=0.0061, foto_hidup=True, subtitle_rapi=True, pin_sembunyi_dekat=0.01778, peningkatan=['pin_min', 'riak_skala', 'riak_lebar', 'kamera_min', 'pin_sembunyi_dekat'])}, adegan=S)
json.dump(SB, open('storyboard.json', 'w'), ensure_ascii=False, indent=1); print('adegan', len(S), 'durasi %.1f' % (T0[-1] + 1.5), 'mendarat', MEND, 'terbang', {k: tuple(round(x, 1) for x in tiba(k)) for k in JL})
