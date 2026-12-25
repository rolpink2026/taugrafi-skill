"""Penyusun storyboard.json 7 Titik Durian Madiun (varian data, tanpa foto): Kawuk Raja dan enam tempat lain. Jalankan: python3 buat_sb.py"""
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
LEG = dict(pagotan=('alun', 900), segulung=('pagotan', 760), organik=('segulung', 200), tileng=('organik', 760), suluk=('tileng', 900), kuning=('bodag', 460))
JL = {k: jarang(garis(f'osrm_{a}_{k}.json'), n) for k, (a, n) in LEG.items()}
S1 = dict(kenzie=[111.5182271, -7.6301819], pagotan=[111.5371775, -7.7048837], segulung=[111.6001006, -7.7403508], organik=[111.605246, -7.745604], suluk=[111.588703, -7.7832875], bodag=[111.6382857, -7.7296331], kuning=[111.6457857, -7.7216258], tileng=[111.61248, -7.77121])
NM = dict(kenzie=('DURIAN KENZIE', 'ungu'), pagotan=('PAGOTAN', 'merah'), segulung=('SEGULUNG', 'emas'), organik=('KEBUN ORGANIK', 'emas'), suluk=('SULUK', 'hijau'), bodag=('BODAG', 'biru'), kuning=('KEMBANG KUNING', 'biru'), tileng=('DESA TILENG', 'tosca'))
KU = ['kenzie', 'pagotan', 'segulung', 'organik', 'suluk', 'bodag', 'kuning']; KU0 = ['segulung', 'organik', 'kuning', 'bodag', 'suluk', 'pagotan', 'kenzie']      # KU = urutan nomor; KU0 = urutan jatuh pin, dari rumahnya Kawuk Raja
LB = {k: f'{KU.index(k) + 1} · {NM[k][0]}' for k in KU}; LB['tileng'] = NM['tileng'][0]; PIN = {LB[k]: (S1[k], NM[k][1]) for k in KU0}; PIN[LB['tileng']] = (S1['tileng'], 'tosca')
PG = S1['segulung']; TENGAH = (111.586, -7.716); IKK = dict(jarak_km=66, miring=20, arah=8); SK = 24.8 / 28.8      # ukuran pin/riak relatif terhadap luas wilayah: Karanganyar 24,8 km, Madiun 28,8 km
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
foto = lambda n: f'foto/{n}' if n.endswith('.png') else f'foto/{n}.jpg'
def benda(n, t, sampai, x=540, y=790, lebar=560, rot=-.03, ketuk=()):      # benda 3D di atas peta (poster tanpa latar)
    return dict(jenis='poster', pemicu=round(t, 2), durasi=round(sampai - t, 2), kecil=99, sinar=False, y=960, baris=[], gambar_isi=[dict(gambar=foto(n + '_stiker.png'), x=x - 540, y=y - 960, lebar=lebar, rot=rot, tunda=.02, **({'ketuk': [round(v, 2) for v in ketuk]} if ketuk else {}))])
def kartu(k, t, sampai, nama, lokasi, baris, cepat=1.7, y=1150): return dict(info(t, sampai, cepat=cepat, nomor=KU.index(k) + 1, warna=NM[k][1], nama=nama, lokasi=lokasi, baris=[dict(ikon=i, teks=b) for i, b in baris]), y=y)
def pilx(teks, warna, t, sampai=None): return dict(pil(teks, warna, round(t, 2)), **({'sampai': round(sampai, 2)} if sampai else {}))
# ================ 0. poster + peta menyala
a1, a2, a3, a4 = tk('ikhtisar', 'kusam,', .6), tk('ikhtisar', 'tapi', 3.6), tk('ikhtisar', 'sertifikat', 5.4), tk('ikhtisar', 'tujuh', 6.6); T = l('ikhtisar')
JP = {k: round(1.2 + .24 * i, 2) for i, k in enumerate(KU0)}
KLP = [('segulung', 'DAGANGAN · 2', 'kawukkartu', 235, 60, [.5, .5]), ('suluk', 'DOLOPO · 1', 'pohonkartu', -215, 60, [.5, .5]), ('kuning', 'KARE · 2', 'renangkartu', 190, -120, [.5, .5]), ('pagotan', 'GEGER · 1', 'lorikartu', -235, 20, [.5, .5]), ('kenzie', 'KOTA MADIUN · 1', 'paketkartu', -240, -20, [.5, .5])]
GB = {k: 3.3 + .2 * i for i, k in enumerate(['segulung', 'suluk', 'kuning', 'pagotan', 'kenzie'])}
def gel(t, akhir, jeda=0): return [dict(jenis='gelembung', gambar=foto(g), penanda=LB[k], pemicu=round((GB[k] if jeda == 0 else t + jeda * i), 2), durasi=round(akhir - (GB[k] if jeda == 0 else t + jeda * i), 2), dx=dx, dy=dy, r=67, warna=NM[k][1], nama=n, fokus=fk) for i, (k, n, g, dx, dy, fk) in enumerate(KLP)]
s('ikhtisar').update(judul=None, radar=False, wilayah_pemicu=.75, label_wilayah_pemicu=99, pil=[pil('SERTIFIKAT DISERAHKAN 7 DES 2026', 'emas', round(a3 - .1, 2))], peta=peta(TENGAH, 11, *[G(LB[k], JP[k], label=False) for k in KU0]),
  popup=[dict(jenis='poster', pemicu=-1.25, durasi=round(T + .98, 2), kecil=1.7, y=640, y_kecil=318, skala_kecil=.47, lencana='BARU DAPAT SERTIFIKAT!', baris=[dict(teks='7 TITIK', warna='oranye', fs=250), dict(teks='DURIAN', warna='krem', fs=262), dict(teks='DI MADIUN!', warna='biru', fs=160)],
      gambar_isi=[dict(gambar='foto/kawuk_stiker.png', x=10, y=720, lebar=640, rot=-.03)])] + gel(0, T - .1)
      + [stiker('KULITNYA|KUSAM?!', 1.85, a2 - 1.9, penanda=LB['segulung'], x=-40, y=250, fs='40|56', warna='krem|merah', rot=-.04, panah=[20, -60, 40, -170])])
# ================ hook: arti kawuk
h1, h2, h3, h4, h5 = tk('hook', 'kawuk', .7), tk('hook', 'biawak', 3.0), tk('hook', 'tapi', 4.0), tk('hook', 'namanya', 5.6, 1), tk('hook', 'ikutin', 8.0); IR = round(min(4.0, h3 - .05), 2); MEND = round(tt('hook', IR) + 1.25, 2)
s('hook').update(judul='DURIAN KAWUK RAJA', judul_pemicu=round(IR + .95, 2), pil=[pil('DESA SEGULUNG · KEC. DAGANGAN', 'emas', round(IR + 1.5, 2))], peta=peta(PG, 15),
  popup=[dict(jenis='belah', gambar='foto/kawuk_stiker.png', pemicu=0.0, masuk='lingkaran', iris=IR, sudut=-14, tengah=.52, zoom=1.0, serpihan=['emas', 'krem'],
              poster=dict(sinar_warna=['#fff3c4', '#e8b84a', '#8a5a14', 'rgba(70,40,4,0.42)'], y=960, teks_y=-640, baris=[], gambar_isi=[dict(gambar='foto/kawuk_stiker.png', x=0, y=90, lebar=860, rot=-.02, tunda=.05, ketuk=[round(h2 + .1, 2)])])),
         stiker('KAWUK RAJA!', h1 - .3, h2 - h1 - .35, x=540, y=300, fs=82, warna='kuning', rot=-.04), stiker('DI KAMUS:|BIAWAK BESAR?!', h2 - .35, IR - h2 + .2, x=540, y=300, fs='44|68', warna='krem|merah', rot=.03),
         stiker('CUMA|KEBETULAN!', IR + .35, h4 - IR - .3, x=540, y=1080, fs='44|66', warna='krem|hijau', rot=-.04), stiker('DARI WARNA|KULITNYA', h4 + .35, h5 - h4 - .5, x=540, y=1080, fs='44|66', warna='krem|oranye', rot=.03), stiker('IKUTIN YUK!', h5 - .05, l('hook') - h5 - .4, x=540, y=1080, fs=66, warna='kuning', rot=-.04)])
# ================ 1. Durian Kenzie, tengah kota
b1, b2, b3, b4 = tk('kenzie', 'di', 1.8), tk('kenzie', 'durian', 2.8), tk('kenzie', 'utuh,', 4.2), tk('kenzie', 'dikupas.', 5.8); T = l('kenzie')
s('kenzie').update(judul='DURIAN KENZIE', judul_pemicu=round(b2 - .3, 2), pil=[pilx('TENGAH KOTA MADIUN', 'ungu', b2, b2 + 1.0)], peta=peta(S1['kenzie'], 15, G(LB['kenzie'], 1.9)),
  popup=[stiker('NGGAK SEMPAT|NAIK GUNUNG?', .5, b2 - .95, x=540, y=560, fs='44|58', warna='krem|merah', rot=-.04), benda('durian_utuh', b3 - .55, b4 - .45, y=800, lebar=560), benda('paket', b4 - .4, T - .55, y=810, lebar=600, rot=.02), stiker('TINGGAL HAP!', b4 - .1, T - b4 - .5, x=540, y=590, fs=60, warna='kuning', rot=-.04)],
  info=[kartu('kenzie', b2 + 1.05, T - .5, 'Durian Kenzie', 'Pandean, Kota Madiun', [('cek', 'Utuh & kupas'), ('pin', 'Titik perkiraan')])])
# ================ 2. Pasar durian Pagotan
c1, c2, c3, c4, c5, c6 = tk('pagotan', 'pagotan.', 2.2), tk('pagotan', 'tiap', 2.9), tk('pagotan', 'rel', 5.0), tk('pagotan', 'subuh.', 7.4), tk('pagotan', 'tapi', 8.0), tk('pagotan', 'kabar', 9.2); T = l('pagotan'); tp = max(TB('pagotan') + .1, c2)
s('pagotan').update(judul='PASAR DURIAN PAGOTAN', judul_pemicu=round(c1 - .2, 2), pil=[pilx('KEC. GEGER · 10 KM DARI ALUN-ALUN', 'merah', c1 + .2, c3 - .5), pil('LAPORAN TERAKHIR: FEB 2024', 'oranye', round(c6 + .1, 2))], peta=peta(S1['pagotan'], 15, G(LB['pagotan'], TB('pagotan') - .3)),
  popup=[stiker('KE SELATAN|10 KILO', .3, c1 - .6, x=540, y=560, fs='40|64', warna='krem|merah', rot=-.04), benda('lori', c3 - .5, T - .55, y=865, lebar=660, rot=-.02, ketuk=(.5, 1.0, 1.5)), stiker('DEKAT REL|LORI TEBU!', c3 + .15, c4 - c3 - 1.0, x=540, y=560, fs='42|62', warna='krem|kuning', rot=-.04), stiker('SUBUH|PALING PAS!', c4 - .55, c5 - c4 + .35, x=540, y=560, fs='62|44', warna='biru|krem', rot=.04), stiker('CEK DULU YA!', c5 + .1, T - c5 - .8, x=540, y=560, fs=66, warna='merah', rot=-.04)],
  info=[kartu('pagotan', c3 + .3, c6 - .05, 'Pasar Durian Pagotan', 'Pagotan, Kec. Geger', [('kalender', 'Hanya saat musim'), ('pin', 'Titik perkiraan')])])
# ================ 3. Segulung: rumahnya Kawuk Raja
d1, d2, d3, d4 = tk('segulung', 'segulung,', 1.0), tk('segulung', 'belinya', 3.0), tk('segulung', 'desember', 5.0), tk('segulung', 'enam', 6.8); T = l('segulung'); ts = max(TB('segulung') + .1, d1 + .4)
s('segulung').update(judul='RUMAHNYA KAWUK RAJA', judul_pemicu=round(d1 + .1, 2), pil=[pilx('SEGULUNG · KEC. DAGANGAN', 'emas', d1 + .5, d2 - .1), pil('HARGA DES 2026 · KATA JTV MADIUN', 'oranye', round(d3 + .1, 2))], peta=peta(S1['segulung'], 15, G(LB['segulung'], TB('segulung') - .3)),
  popup=[benda('kawuk', ts, T - .5, x=400, y=790, lebar=520, rot=-.04, ketuk=(d4 - ts,)), stiker('BELI DI|RUMAH PETANI!', d2 + .1, d3 - d2 - .15, x=790, y=640, fs='38|42', warna='krem|hijau', rot=.05), stiker('RP65–85 RIBU|PER KILO', d4 - .1, T - d4 - .5, x=775, y=640, fs='44|38', warna='merah|krem', rot=-.05)],
  info=[kartu('segulung', d2 - .05, d3 - .05, 'Petani Kawuk Raja', 'Desa Segulung, Dagangan', [('cek', 'Langsung ke rumah'), ('pin', 'Titik perkiraan')], cepat=2.0)])
# ================ ciri yang asli
f1, f2, f3, f4 = tk('asli', 'cek', 1.2), tk('asli', 'kulitnya', 2.2), tk('asli', 'dagingnya', 4.0), tk('asli', 'nggak', 5.6, 1); T = l('asli')
s('asli').update(judul='KAWUK RAJA ASLI?', judul_pemicu=.1, pil=[], peta=peta(S1['segulung'], 15),
  popup=[dict(jenis='cek', pemicu=.25, durasi=round(T - .55, 2), y=935, tinggi_foto=330, judul='CEK TIGA INI', gambar=foto('kawuklebar'), fokus=[.5, .5], kredit='Ciri: dokumen DJKI · Gambar: ilustrasi', warna='hijau', isi=[dict(teks='Kulit abu-abu kehijauan', pemicu='kulitnya'), dict(teks='Daging kuning muda', pemicu='dagingnya'), dict(teks='Nggak lengket di biji', pemicu='lengket')])], info=[])
# ================ 4. Pak Win & Kebun Organik
g1, g2, g3, g4 = tk('organik', 'pak', 1.8), tk('organik', 'bisa', 3.8), tk('organik', 'kalau', 5.0), tk('organik', 'boleh', 6.4); T = l('organik'); to = max(TB('organik') + .1, g1)
s('organik').update(judul='MAKAN DI KEBUNNYA', judul_pemicu=round(g1 - .3, 2), pil=[pilx('GEMAGAH, SEGULUNG', 'emas', g1, g1 + 1.1)], peta=peta(S1['organik'], 16, G(LB['organik'], TB('organik') - .3)),
  popup=[benda('rebahan', to + .1, T - .55, x=420, y=790, lebar=560), stiker('DI BAWAH|POHONNYA!', g2 - .1, g3 - g2 - .05, x=800, y=650, fs='36|44', warna='krem|hijau', rot=.05), stiker('NGGAK ENAK?|BOLEH TUKAR!', g3 + .1, T - g3 - .7, x=790, y=640, fs='34|42', warna='krem|merah', rot=-.05)],
  info=[kartu('organik', g1 + 1.15, T - .5, 'Pak Win & Kebun Organik', 'Gemagah, Segulung', [('cek', 'Pastikan bisa tukar'), ('pin', 'Titik perkiraan')])])
# ================ Tileng: durian rasa mint
m1, m2, m3, m4 = tk('tileng', 'tileng,', .8), tk('tileng', 'juri', 4.2), tk('tileng', 'rasa', 6.0), tk('tileng', 'kalau', 7.4); T = l('tileng'); tm = max(TB('tileng') + .1, m1 + .4)
s('tileng').update(judul='DURIAN RASA MINT?', judul_pemicu=round(m1 + .1, 2), pil=[pil('LOMBA DURIAN TILENG · MARET 2020', 'tosca', round(m2 - .9, 2))], peta=peta(S1['tileng'], 15, G(LB['tileng'], TB('tileng') - .3)),
  popup=[benda('durian_beku_es', max(tm, m2 - .6), T - .55, y=885, lebar=540, ketuk=(.7,)), stiker('CERITA|ANEH!', m1 + .5, m2 - m1 - 1.2, x=540, y=560, fs='46|68', warna='krem|ungu', rot=-.04), stiker('BRRR, MINT!', m3 - .1, m4 - m3 - .05, x=540, y=560, fs=78, warna='biru', rot=.04), stiker('KETEMU?|KABARIN YA!', m4 + .1, T - m4 - .7, x=540, y=560, fs='46|60', warna='krem|kuning', rot=-.04)], info=[])
# ================ 5. Suluk: Pak Parmin & Mbah Kliwon
p1, p2, p3, p4, p5 = tk('suluk', 'pak', 1.4), tk('suluk', 'dulu', 2.4), tk('suluk', 'sekarang', 4.8), tk('suluk', 'sejak', 6.0), tk('suluk', 'tetangganya,', 9.2); T = l('suluk'); tl = max(TB('suluk') + .1, p1)
s('suluk').update(judul='PAK PARMIN, SULUK', judul_pemicu=round(p1 - .2, 2), pil=[pilx('DESA SULUK · KEC. DOLOPO', 'hijau', p1 + .2, p3 - .3)], peta=peta(S1['suluk'], 16, G(LB['suluk'], TB('suluk') - .3)),
  popup=[benda('pohon', tl + .1, p4 - .1, x=410, y=790, lebar=520), stiker('DULU: BURUH|PANJAT DURIAN', p2 + .1, p3 - p2 - .15, x=780, y=640, fs='36|40', warna='krem|oranye', rot=.05), stiker('SEKARANG|JUALAN SENDIRI', p3, p4 - p3 - .1, x=780, y=640, fs='40|36', warna='kuning|krem', rot=-.05),
         benda('warung', p4 - .05, T - .55, x=420, y=790, lebar=600), stiker('SEJAK|1985!', p4 + .7, p5 - p4 - .8, x=820, y=640, fs='44|74', warna='krem|merah', rot=.06), stiker('MBAH KLIWON:|ICIP DULU!', p5 + .25, T - p5 - .85, x=780, y=640, fs='36|46', warna='krem|hijau', rot=-.05)],
  info=[kartu('suluk', p3 - .2, T - .5, 'Pak Parmin & Mbah Kliwon', 'Desa Suluk, Kec. Dolopo', [('cek', 'Boleh icip dulu'), ('pin', 'Titik perkiraan')], cepat=1.4)])
# ================ 6. Bodag: nggak pasang plang
q1, q2, q3, q4, q5 = tk('bodag', 'tahun', 1.2), tk('bodag', 'bodag', 3.6), tk('bodag', 'nggak', 4.4), tk('bodag', 'takut', 5.8), tk('bodag', 'padahal', 7.2); T = l('bodag')
s('bodag').update(judul='BODAG: MANA PLANGNYA?', judul_pemicu=round(q2 - .4, 2), pil=[pilx('CERITA TAHUN 2020 · JAWA POS', 'biru', q1 + .3, q3 - .1)], peta=peta(S1['bodag'], 15, G(LB['bodag'], 1.9)),
  popup=[stiker('YANG INI|LUCU!', .5, q2 - 1.1, x=540, y=560, fs='46|72', warna='krem|kuning', rot=-.04), benda('maskot_kaget_a', q3 - .15, T - .55, x=400, y=800, lebar=480, ketuk=(q4 - q3 + .2,)), stiker('NGGAK ADA|PLANGNYA!', q3 + .05, q4 - q3 - .15, x=790, y=640, fs='38|44', warna='krem|merah', rot=.05), stiker('TAKUT|DIGERUDUK!', q4, q5 - q4 - .05, x=790, y=640, fs='44|46', warna='krem|oranye', rot=-.05), stiker('STOKNYA|TIPIS!', q5 + .05, T - q5 - .65, x=800, y=640, fs='42|56', warna='krem|merah', rot=.05)],
  info=[kartu('bodag', q3, T - .5, 'Kebun Warga Bodag', 'Desa Bodag, Kec. Kare', [('cek', 'Tanya warga sana'), ('pin', 'Titik perkiraan')], cepat=1.6)])
# ================ 7. Kembang Kuning
k1, k2, k3, k4 = tk('kuning', 'ke', 1.0), tk('kuning', 'ada', 3.2), tk('kuning', 'taman', 4.4), tk('kuning', 'bukanya', 5.6); T = l('kuning'); tk_ = max(TB('kuning') + .1, k1 + .4)
s('kuning').update(judul='KEBUN KEMBANG KUNING', judul_pemicu=round(k1 - .1, 2), pil=[pilx('DESA BOLO · KEC. KARE', 'biru', k1 + .3, k2 - .1)], peta=peta(S1['kuning'], 15, G(LB['kuning'], TB('kuning') - .3)),
  popup=[stiker('BAWA ANAK?', .15, max(.8, k1 - .4), x=540, y=560, fs=62, warna='merah', rot=-.04), benda('durian_renang', max(tk_, k2 - .5), T - .55, x=420, y=790, lebar=560), stiker('ADA KOLAM|RENANGNYA!', k2, k4 - k2 - .1, x=790, y=640, fs='38|42', warna='krem|biru', rot=.05), stiker('BUKA|09.30', k4 + .05, T - k4 - .65, x=810, y=640, fs='42|64', warna='krem|merah', rot=-.05)],
  info=[kartu('kuning', k2 - .05, T - .5, 'Kebun Kembang Kuning', 'Desa Bolo, Kec. Kare', [('jam', 'Senin–Sabtu 09.30'), ('pin', 'Titik perkiraan')])])
# ================ jawaban
r1, r2, r3, r4 = tk('jawaban', 'stoknya.', 1.8), tk('jawaban', 'sepakati', 2.4), tk('jawaban', 'pagi', 5.4), tk('jawaban', 'soalnya', 6.0); T = l('jawaban')
s('jawaban').update(judul='SEBELUM BERANGKAT', judul_pemicu=.1, pil=[], peta=peta(TENGAH, 12),
  popup=[dict(jenis='cek', pemicu=.2, durasi=round(T - .5, 2), y=935, tinggi_foto=290, judul='SEBELUM BERANGKAT', gambar=foto('durianlebar'), fokus=[.5, .5], kredit='Gambar: ilustrasi', warna='hijau', isi=[dict(teks='Tanya stoknya', pemicu='tanya'), dict(teks='Sepakati harganya', pemicu='sepakati'), dict(teks='Naik pagi, awas longsor', pemicu='pagi')])], info=[])
# ================ penutup
tq, T = tk('penutup', 'tulis', 4.4), l('penutup')
s('penutup').update(judul='KAMU TIM MANA?', judul_y=300, judul_pemicu=.2, pil=[dict(teks='TULIS DI KOMENTAR YA!', warna='oranye', pemicu=round(tq, 2), sampai=round(tq + 1.7, 2))], peta=peta(TENGAH, 12),
  popup=[dict(jenis='kipas', pemicu=.1, durasi=round(tq + .15, 2), y=880, catatan='ILUSTRASI', isi=[dict(gambar=foto(g), judul=j, sub=u, warna=w, fokus=[.5, .5], pemicu=p, cap=c) for g, j, u, w, p, c in (('kawukkartu', 'TIM KUSAM', 'Kawuk Raja', 'emas', tk('penutup', 'kulit', .8), 'KUSAM!'), ('rebahankartu', 'TIM KEBUN', 'makan di tempat', 'hijau', tk('penutup', 'makan', 1.8), 'NYAMAN!'), ('renangkartu', 'TIM NYEMPLUNG', 'Kembang Kuning', 'biru', tk('penutup', 'nyemplung?', 3.2), 'BYUR!'))])]
    + gel(tq + 1.4, T - .1, .1) + [stiker('SIMPAN DULU!', tk('penutup', 'simpan', 5.4), T - tk('penutup', 'simpan', 5.4) - .1, x=540, y=1735, fs=40, warna='merah', rot=-.03)])
# ================ kamera
def ikk(t, dd=0, dm=0, da=None): kunci(t, TENGAH, IKK['jarak_km'] + dd, IKK['miring'] + dm, rumpang(ARAH['v'], IKK['arah']) if da is None else ARAH['v'] + da, 'inOutSine')
kunci(0, TENGAH, 84, 18, -20); kunci(tt('ikhtisar', 1.6), TENGAH, IKK['jarak_km'] + 4, IKK['miring'], IKK['arah'] - 8, 'inOutSine'); ikk(ujung('ikhtisar', -.05), da=6); ikk(tt('hook', .45), da=.3)
kunci(tt('hook', .47), PG, 15, 38, -58, 'lin', fov=58); kunci(MEND - 1.75, PG, 12, 40, -50, fov=58); kunci(MEND - .3, PG, 2.5, 50, -7, 'inCubic', fov=60); kunci(MEND, PG, DP, 52, 0, 'outCubic')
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
putar(ujung('hook', -.9), PG, 16, off=0); naik_turun(PG, S1['kenzie'], ujung('hook', -.9), tt('kenzie', 1.9), DP, DP, MP, MP, 24, 0, OP, 2.45); kini = S1['kenzie']
ke = lambda k, sebelum: pindah(k, ujung(sebelum, -BERANGKAT)); ke('pagotan', 'kenzie'); ke('segulung', 'pagotan'); putar(ujung('asli', -BERANGKAT), kini, 26); ke('organik', 'asli'); ke('tileng', 'organik'); ke('suluk', 'tileng')
T1 = ujung('suluk', -1.0); T2 = tt('bodag', 1.9); putar(T1, kini, 26); naik_turun(kini, S1['bodag'], T1, T2, DP, DP, MP, MP, 30, OP, OP, 2.1); kini = S1['bodag']; ke('kuning', 'bodag')
T5 = ujung('kuning', -.6); T6 = tt('jawaban', 1.7); putar(T5, kini, 18); BA = rumpang(ARAH['v'], IKK['arah']) - ARAH['v']; naik_turun(kini, TENGAH, T5, T6, DP, 58, MP, 24, max(-70, min(70, BA)), OP, 0)
kunci(ujung('jawaban', -.1), TENGAH, 54, 28, ARAH['v'] + 10, 'inOutSine')
A0 = ARAH['v']; PT = rumpang(A0, IKK['arah']) - A0; print('putaran penutup', round(PT))
kunci(tt('penutup', tq + 1.2), TENGAH, IKK['jarak_km'], IKK['miring'], A0 + PT, 'inOutSine'); ikk(ujung('penutup', 2.6), dd=-1.5, dm=2, da=8)
for q in KAM:
    a = max(i for i in range(len(L)) if T0[i] <= q['t'] + 1e-6 or i == 0); t_ = q.pop('t'); S[a].setdefault('kamera3d', []).append(dict(pemicu=round(t_ - T0[a], 3), **q))
assert all(a.get('kamera3d') for a in S), [VO[i][0] for i, a in enumerate(S) if not a.get('kamera3d')]
for a in S:
    for q in a.get('popup', []) + a.get('info', []):
        for k in [k for k, v in q.items() if v is None]: q.pop(k)
        assert q.get('durasi', 1) > .3, (VO[S.index(a)][0], q.get('teks') or q.get('gambar') or q.get('nama') or q.get('gambar_isi'), q.get('durasi'))
# ================ area kecamatan menyala
def nyala(a, t0, t1, kuat=1): return dict(adegan=NO[a], pemicu=round(t0, 2), durasi=round(t1 - t0, 2), kuat=kuat)
def di_sini(a, dari, z, lebih=.9): return nyala(a, dari, ujung(z, -BERANGKAT + lebih) - T0[NO[a]])
E_ = l('ikhtisar'); BR = BERANGKAT
KEC = [('Dagangan', 'emas', 'segulung', [nyala('hook', IR - .3, l('hook') + .3), di_sini('pagotan', l('pagotan') - BR + 1.6, 'tileng', 1.6)]), ('Kota Madiun', 'ungu', 'kenzie', [nyala('hook', l('hook') + .5, ujung('kenzie', .3) - T0[NO['hook']])]), ('Geger', 'merah', 'pagotan', [di_sini('kenzie', l('kenzie') - BR + 1.8, 'pagotan', 1.4)]),
       ('Dolopo', 'hijau', 'suluk', [di_sini('tileng', l('tileng') - BR + 1.6, 'suluk', 1.4)]), ('Kare', 'biru', 'kuning', [nyala('bodag', .6, ujung('kuning', .4) - T0[NO['bodag']])])]
AREA = dict(berkas='data/kec.geojson', isi=[dict(nama=n, warna=w, asal=S1[k], nyala=[nyala('ikhtisar', min(JP[q] for q in KU if NM[q][1] == w), E_)] + N_ + [nyala('jawaban', .6 + .08 * i, l('jawaban') + l('penutup') + 3)]) for i, (n, w, k, N_) in enumerate(KEC)])
RINCI = [f'rinci/{n}.jpg' for n in ('dagangan16', 'alun', 'pagotan', 'segulung', 'tileng', 'suluk', 'bodag', 'kuning')]
SB = dict(judul_video='7 Titik Durian Madiun', kredit='Citra: Esri · Peta: © OpenStreetMap, BPS/OCHA · Data: ANTARA, DJKI, JTV, IDN Times · Ilustrasi 3D/AI', label_wilayah='MADIUN',
  kata_kunci=['kusam', 'abu-abu', 'durian', 'Madiun', 'sertifikat', 'resmi', 'Desember', 'Kawuk', 'Raja', 'biawak', 'kebetulan', 'kulitnya', 'gunung', 'kota', 'Kenzie', 'utuh', 'dikupas', 'sepuluh', 'Pagotan', 'pasar', 'lori', 'tebu', 'subuh', 'Februari', 'Segulung', 'petani', 'enam', 'puluh', 'lima', 'ribu', 'kehijauan', 'kuning', 'lengket', 'Win', 'Organik', 'ditukar', 'Tileng', 'mint', 'Suluk', 'Parmin', 'panjat', 'Kliwon', 'icip', 'Bodag', 'plang', 'digeruduk', 'Kembang', 'Bolo', 'kolam', 'renang', 'stoknya', 'harganya', 'pagi', 'longsor', 'kebun', 'nyemplung'],
  jeda_antar_adegan=JEDA, peta=dict(mosaic=['mosaic_esri_z12.jpg', 'mosaic_esri_z14.jpg'], rinci=RINCI, jalan_putih=True, area=AREA, wilayah='data/kab.json', kamera=dict(lon=TENGAH[0], lat=TENGAH[1], zoom=11), penanda={k: dict(lonlat=v[0], warna=v[1], tanpa_label_sampai=round(ujung('hook', -.6), 2), gumpal=round(.022 * SK, 4)) for k, v in PIN.items()}, rute=RUTE, model=[]),
  **{'3d': dict(acuan='jelajah_popup', jenis_isi='kalender', bangunan_pusat=PG, mendarat_t=MEND, terjun_dari=1.5, pembuka_jauh=.12, pin_min=round(.005 * SK, 5), pin_skala=.7, riak_skala=round(.018 * SK, 5), tilt_shift=0, blur_gerak=.2, riak_lebar=round(.0005 * SK, 6), rona_wilayah=.62, kabut_rapat=.0018, kilat_transisi=.3, pohon=False, bangunan=False, terang=1.4, tirai=1, tirai_jauh=True, redup=1.05, huruf='komik', kamera_min=round(.012 * SK, 5), foto_hidup=True, subtitle_rapi=True, pin_sembunyi_dekat=round(.035 * SK, 5), peningkatan=['pin_min', 'riak_skala', 'riak_lebar', 'kamera_min', 'pin_sembunyi_dekat'])}, adegan=S)
json.dump(SB, open('storyboard.json', 'w'), ensure_ascii=False, indent=1); print('adegan', len(S), 'durasi %.1f' % (T0[-1] + 1.5), 'mendarat', MEND, 'terbang', {k: tuple(round(x, 1) for x in tiba(k)) for k in JL})
