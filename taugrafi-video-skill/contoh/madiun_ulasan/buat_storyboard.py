"""Penyusun storyboard.json 11 Titik Durian Madiun (patokan gaya 14, Jelajah Ulasan). Jalankan di folder proyek: python3 buat_storyboard.py
Butuh: scenes_vo.json, vo/, kata.json, fakta_semua.json (fakta_maps.py --ulasan), osrm_<dari>_<ke>.json (rute_ruas.py), foto/ dan foto/vid_*.json (lembar.py --halus).
Yang diganti untuk kota baru:
  S1 titik [lon, lat], urutannya = nomor pin · LEG tempat = asal ruasnya, angka di sebelahnya jumlah titik garis · NM nama label + warna kecamatan · KU0 urutan pin jatuh · NF tempat = "no" di fakta_semua.json
  KLP enam foto bundar (geser x, y) · PG titik hook · TENGAH tengah peta, IKK jarak dan arah peta ikhtisar · KEC kecamatan yang menyala · SK pembesar pin = 24,8 / jari-jari wilayah (km), lihat references/spek-menyala/3-peta-kamera.md
Fungsi: kata() komentar pengunjung · rk() kartu rating + telepon · kv() kartu video · layar() foto selayar · susun() wadah kartu video · tk(adegan, kata, cadangan) detik kata itu diucapkan"""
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
A_ = False      # True = kalimat "ratingnya asli" baru diucapkan di perjalanan sesudah tempat 1. Sudah dicoba, user memilih di depan (False)
S1 = dict(kuning=[111.6416227, -7.7192166], win=[111.6038006, -7.7433055], organik=[111.6052459, -7.7456038], upin=[111.6083377, -7.7475037], parmin=[111.5887111, -7.7832905], kliwon=[111.5873974, -7.7815807], gin=[111.5296264, -7.7419722],
          harwadi=[111.6087039, -7.7512179], sultan=[111.6476676, -7.7228261], glatik=[111.6039943, -7.7579265], petani=[111.5966854, -7.7519342])
LEG = dict(kuning='alun', win='kuning', organik='win', upin='organik', parmin='upin', kliwon='parmin', gin='kliwon'); JL = {k: jarang(garis(f'osrm_{a}_{k}.json'), n) for (k, a), n in zip(LEG.items(), (900, 800, 200, 200, 900, 120, 700))}
NM = dict(kuning=('KEMBANG KUNING', 'hijau'), win=('PAK WIN', 'emas'), organik=('MAS EGA', 'emas'), upin=('UPIN IPIN', 'emas'), parmin=('PAK PARMIN', 'oranye'), kliwon=('MBAH KLIWON', 'oranye'), gin=('PAK GIN', 'oranye'), harwadi=('PAK HARWADI', 'emas'), sultan=('KEBUN SULTAN', 'hijau'), glatik=('KIOS GLATIK', 'emas'), petani=('ASLI PETANI', 'emas'))
KU = list(S1); KU0 = ['gin', 'parmin', 'kliwon', 'petani', 'glatik', 'harwadi', 'win', 'organik', 'upin', 'sultan', 'kuning']
LB = {k: f'{i + 1} · {NM[k][0]}' for i, k in enumerate(KU)}; PIN = {LB[k]: (S1[k], NM[k][1]) for k in KU0}; PIN['ALUN-ALUN'] = ([111.5239, -7.6298], 'ungu')
PG = S1['kliwon']; TENGAH = (111.590, -7.712); IKK = dict(jarak_km=54, miring=20, arah=6); SK = 24.8 / 24.0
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
if os.path.exists('fakta_semua.json'): F_ = {x['no']: x for x in json.load(open('fakta_semua.json'))['tempat']}      # proyek: hasil fakta_maps.py --ulasan (ada telepon dan semua ulasan)
else: UL_ = {x['no']: x['ulasan_teks'] for x in json.load(open('ulasan_dipakai.json'))['tempat']}; F_ = {x['no']: {'telepon': 'NOMOR DARI DATA', **x, 'ulasan_teks': UL_.get(x['no'], [])} for x in json.load(open('fakta.json'))['tempat']}      # contoh di repo: tanpa telepon
NF = dict(organik=1, petani=2, kuning=3, parmin=4, win=5, kliwon=6, upin=7, harwadi=8, gin=9, glatik=10, sultan=11); FK = {k: F_[n] for k, n in NF.items()}
OBJEK = dict(winpapan='tempat', egarak='buah', winbuah='daging', upbuah='daging', parbuah='daging', gingantung='buah', winview='pemandangan', kundaging='daging')
def layar(n, t, d, pin=None, kr=None, **k): return dict(jenis='layar', gambar=foto(n), objek=OBJEK.get(n, 'tempat'), pemicu=round(t, 2), durasi=round(d, 2), penanda=pin, kredit=kr, **k)
VID = lambda n: json.load(open(f'foto/vid_{n}.json'))   # 30 gambar/detik, sudah pas ukuran kartu (lembar.py --halus)
def kv(n, t, judul, kr, x=540, y=870, w=560, h=700, rot=-.03, **k): return dict(video=VID(n), masuk='impak', pemicu=round(t, 2), judul=judul, kredit='VIDEO: GOOGLE MAPS · ' + kr, x=x, y=y, w=w, h=h, rot=rot, **dict(dict(zoom=1.0, fokus=[.5, .5]), **k))
def susun(t, d, isi, **k): return dict(jenis='susun', pemicu=round(t, 2), durasi=round(d, 2), isi=isi, **k)
def kata(k, t, sampai, bintang, waktu, teks, sorot, y=690, **o):      # komentar pengunjung: teks wajib potongan persis dari data kiriman user
    U = [u for u in FK[k]['ulasan_teks'] if teks in u['teks'] and u['bintang'] == bintang and u['waktu'] == waktu]; assert len(U) == 1, (k, 'ulasan tidak persis', teks); assert all(s in teks for s, _ in sorot), (k, sorot)
    kiri = '' if U[0]['teks'].startswith(teks) else '… '; kanan = '' if U[0]['teks'].endswith(teks) else ' …'
    return dict(jenis='ulasan', pemicu=round(t, 2), durasi=round(sampai - t, 2), y=y, bintang=bintang, waktu=waktu, teks=kiri + teks + kanan, nama=U[0].get('nama'), isi=[dict(teks=s, pemicu=round(p, 2)) for s, p in sorot], warna=o.pop('warna', 'biru'), sumber='Ulasan Google Maps · dibaca 26 Des 2026', **o)
def rk(k, t, sampai, nama, lokasi, ft, baris, cepat=2.0, **o):      # kartu rating + telepon dari data lapaknya sendiri
    f = FK[k]; q = kartu(k, t, sampai, nama, lokasi, f['rating'], f['ulasan'], ft, [(i, f['telepon'] if b == 'TELP' else b) for i, b in baris], cepat=cepat); q.update(o); return q
# ================ 0. poster + pin jatuh
a1 = tk('ikhtisar', 'lereng', 4.9); T = l('ikhtisar'); JP = {k: round(1.2 + .17 * i, 2) for i, k in enumerate(KU0)}
KLP = [('gin', 'gingantung', -40, 190, [.5, .7]), ('kliwon', 'klimbah', -170, 150, [.62, .45]), ('parmin', 'parbuah', 80, 190, [.5, .5]), ('win', 'winbuah', -250, -60, [.45, .7]), ('upin', 'upbuah', 260, 60, [.35, .75]), ('kuning', 'kungantung', 190, -150, [.5, .5])]
GB = {k: 2.8 + .15 * i for i, (k, *_) in enumerate(KLP)}
def gel(t, akhir, jeda=0): return [dict(jenis='gelembung', gambar=foto(g), penanda=LB[k], pemicu=round((GB[k] if jeda == 0 else t + jeda * i), 2), durasi=round(akhir - (GB[k] if jeda == 0 else t + jeda * i), 2), dx=dx, dy=dy, r=70, warna=NM[k][1], nomor=KU.index(k) + 1, nama=NM[k][0], fokus=fk) for i, (k, g, dx, dy, fk) in enumerate(KLP)]
s('ikhtisar').update(judul=None, radar=False, wilayah_pemicu=.75, label_wilayah_pemicu=99, pil=[], peta=peta(TENGAH, 11, *[G(LB[k], JP[k], label=False) for k in KU0]),
  popup=[dict(jenis='poster', pemicu=-1.25, durasi=round(T + .98, 2), kecil=1.7, y=640, y_kecil=318, skala_kecil=.47, lencana='BUKAN CUMA PECEL!', baris=[dict(teks='11 TITIK', warna='oranye', fs=250), dict(teks='DURIAN', warna='krem', fs=262), dict(teks='MADIUN!', warna='biru', fs=215)],
      gambar_isi=[dict(gambar='foto/durian_utuh_belah_stiker.png', x=0, y=800, lebar=680, rot=.02)])] + gel(0, T - .1)
      + [stiker('LERENG|WILIS!', a1 - .25, T - a1 + .1, penanda=LB['harwadi'], x=-60, y=-285, fs='32|52', warna='krem|hijau', rot=-.03, panah=[15, 80, 0, -70])])
# ================ hook: pecel -> sekali terbelah -> Mbah Kliwon + ulasannya
hk, hl_, h4, hs, hb = tk('hook', 'kotanya', .5), tk('hook', 'pecel.', 1.0), tk('hook', 'tapi', 1.9), tk('hook', 'setengah', 5.4), tk('hook', 'baru', 6.7); hn = tk('hook', 'nyuruh', 4.0) - .25; hg = tk('hook', 'gratis,', 6.6); h0 = 0; T = l('hook'); MEND = round(tt('hook', h4) + 1.15, 2)
s('hook').update(judul='MBAH KLIWON', judul_pemicu=round(h4 + .85, 2), pil=[pil('SULUK · KEC. DOLOPO', 'oranye', round(h4 + 1.3, 2))], peta=peta(PG, 15),
  popup=[dict(jenis='belah', gambar='foto/pecel_pincuk_stiker.png', pemicu=.0, masuk='lingkaran', iris=round(h4 + .05, 2), sudut=-14, tengah=.55, zoom=1.0,
              poster=dict(sinar_warna=['#ffc08a', '#d93a26', '#5a0a12', 'rgba(84,6,12,0.42)'], y=960, teks_y=-600, baris=[dict(teks='KOTANYA', warna='krem', fs=200, tunda=round(hk - .08, 2)), dict(teks='PECEL!', warna='kuning', fs=300, tunda=round(hl_ - .05, 2))], gambar_isi=[dict(gambar='foto/pecel_pincuk_stiker.png', x=0, y=140, lebar=900, rot=.0, tunda=.05)], uap=[0, -250, 110])),
         kata('kliwon', hn, T - .35, 5, '2 tahun lalu', 'di suruh mencoba durian nya dulu, setengah buah suruh habisin katanya bonus setelah itu baru boleh beli 😄', [('setengah buah suruh habisin', hs), ('katanya bonus', hg), ('baru boleh beli', hb)], y=1015)])
# ================ 1. alun-alun -> Kembang Kuning
b1, b2, b3, b4, b5 = tk('kuning', 'kembang', 1.9), tk('kuning', 'duriannya', 3.1), tk('kuning', 'kolam', 4.8), tk('kuning', 'kata', 6.4), tk('kuning', 'karaokenya', 7.4); T = l('kuning'); RS = (1.1, max(5.0, b2 + 1.95))
RUTE.append(dict(titik=JL['kuning'], warna='#fff06a', terang=4.0, lebar=10, naik=.06, kepala_naik=.06, adegan=NO['kuning'], pemicu=RS[0], durasi=round(RS[1] - RS[0], 2)))
s('kuning').update(judul='KEBUN KEMBANG KUNING', judul_pemicu=round(b1 - .1, 2), pil=[pil('MULAI DARI ALUN-ALUN', 'ungu', .5), pil('BOLO · KEC. KARE', 'hijau', round(b1 + .3, 2))], peta=peta(S1['kuning'], 15, G('ALUN-ALUN', .2), G(LB['kuning'], RS[1] - .3)),
  popup=[susun(b2 - .1, b3 - b2, [kv('kun', b2 - .1, 'DARI POHONNYA!', 'KEMBANG KUNING', w=600, h=760, y=860, rot=.025, warna='hijau')]), susun(b3 + .02, b4 - b3 - .05, [kv('kolam', b3 + .02, 'KOLAMNYA BAYAR YA', 'KEMBANG KUNING', w=860, h=600, y=860, rot=-.02, fs=46, warna='biru')]),
         kata('kuning', b4, T - .45, 5, '10 bulan lalu', 'Tmp juga enak. Ada free karaoke.', [('Ada free karaoke.', b5)], y=700, fs=44, ekor='bawah', warna='hijau')],
  info=[rk('kuning', b4 + .05, T - .45, 'Kebun Durian Kembang Kuning', 'Jl. Raya Dungus, Bolo, Kare', 'kunpohon', [('jam', '09.30–17.00'), ('telp', 'TELP')], cepat=2.4)])
# ================ rating asli: diucapkan di perjalanan
r1, r2, r3, r4 = tk('sumber', 'rating', 0), tk('sumber', 'seribu', 2.2), tk('sumber', 'yuk', 5.2), tk('sumber', 'ulasan', 3.4); T = l('sumber'); UL = sum(x['ulasan'] for x in F_.values() if x['rating'])
s('sumber').update(judul='RATINGNYA ASLI!', judul_pemicu=round(max(.1, r1), 2), pil=[], peta=peta(S1['win'] if A_ else PIN['ALUN-ALUN'][0], 13),
  popup=[dict(jenis='bukti', logo='gmaps', pemicu=round(max(.1, r1), 2), durasi=round(T - max(.1, r1) - .2, 2), y=860, warna='hijau', atas='Rating di video ini dari', angka=UL, judul='ulasan asli', bawah='Google Maps · dicek 26 Des 2026', isi=[dict(teks='Rating', pemicu=round(r2, 2)), dict(teks='Jam buka', pemicu=round(r2 + .55, 2)), dict(teks='Kata pembeli', pemicu=round(r2 + 1.1, 2))]),
         stiker('YUK|IKUTIN!', r3 - .1, T - r3 + .05, x=540, y=1190, fs='46|76', warna='krem|kuning', rot=-.04), dict(jenis='hujan', pemicu=round(r3 - .1, 2), durasi=1.6, n=20, belakang=True)])
# ================ 2. Pak Win
c1, c2, c3, c4, c5 = tk('win', 'segulung,', .8), tk('win', 'pak', 2.7), tk('win', 'kata', 4.9), tk('win', 'jaminan', 6.3), tk('win', 'pemandangannya', 7.7); T = l('win'); tw_ = .9 if A_ else TB('win'); cw = max(c2 - .1, tw_ + .1)
s('win').update(judul='PONDOK DURIAN PAK WIN', judul_pemicu=round(c2 - .2, 2), pil=[pil('SEGULUNG · DESANYA DURIAN', 'emas', round(c1, 2))], peta=peta(S1['win'], 15, G(LB['win'], max(.1, tw_ - .3))),
  popup=[layar('winpapan', cw, c3 - cw + .3, LB['win'], GM('Pondok Durian Pak Win'), fokus=[.5, .5], kuat=.8), kata('win', c3 + .25, c5 - .1, 5, '5 hari lalu', 'macem2 jenis ... tidak enak, jaminan diganti ...', [('tidak enak, jaminan diganti', c4)], y=700, ekor='bawah', warna='emas'), layar('winview', c5 - .05, T - c5 - .5, LB['win'], GM('Pondok Durian Pak Win'), utuh=True, latar='peta')],
  info=[rk('win', c3 + .3, c5 - .1, 'Pondok Durian Pak Win', 'Jl. Gondoriyo, Segulung', 'winteras', [('jam', '07.00–22.00'), ('telp', 'TELP')], cepat=2.4)])
# ================ 3. Mas Ega (Kebun Durian Organik): video + komentar bersamaan
d1, d2, d3, d4 = tk('ega', 'kebunnya', 1.3), tk('ega', 'desember', 2.6), tk('ega', 'enak', 4.8), tk('ega', 'tapi', 7.0); d5 = tk('ega', 'nggak', 5.4); T = l('ega'); te = TB('organik') + .1
s('ega').update(judul='KEBUN MAS EGA', judul_pemicu=round(d1 - .2, 2), pil=[], peta=peta(S1['organik'], 16, G(LB['organik'], TB('organik') - .3)),
  popup=[layar('egarak', te, d2 + .25 - te, LB['organik'], GM('Kebun Durian Organik Mas Ega'), fokus=[.5, .5], kuat=.8), susun(d2 - .05, d4 - d2 - .1, [kv('ega', d2 - .05, 'DAGINGNYA KUNING!', 'MAS EGA', w=640, h=560, y=735, rot=.02, fs=38, warna='emas')]), kata('organik', d2 + .5, d4 - .1, 5, 'seminggu lalu', 'duriannya enak semuaa, gak ada yang mengecewakan', [('duriannya enak semuaa', d3 - .1), ('gak ada yang mengecewakan', d5)], y=1175, fs=42, warna='emas')],
  info=[rk('organik', d4, T - .45, 'Kebun Durian Organik Mas Ega', 'Jl. Gondoriyo, Gemagah, Segulung', 'egabuka', [('jam', '07.00–22.00'), ('telp', 'TELP'), ('pin', 'Jalannya sempit'), ('cek', 'Enakan motor')], cepat=2.4)])
# ================ 4. Upin Ipin
e1, e2, e3, e4, e5, e6 = tk('upin', 'durian', .9), tk('upin', 'betul,', 2.6), tk('upin', 'musim', 4.6), tk('upin', 'sisa', 5.9), tk('upin', 'dijual', 7.0), tk('upin', 'tapi', 8.2); T = l('upin'); tu = max(TB('upin') + .1, e1 + .5)
s('upin').update(judul='DURIAN UPIN IPIN', judul_pemicu=round(e1 - .1, 2), pil=[pil('MAS JOKO · SEGULUNG', 'emas', round(e1 + .5, 2))], peta=peta(S1['upin'], 16, G(LB['upin'], TB('upin') - .3)),
  popup=[layar('upbuah', tu, e3 - tu - .05, LB['upin'], GM('Durian Upin Ipin Mas Joko'), fokus=[.45, .6]), stiker('BETUL!|BETUL!|BETUL!', e2 - .05, e3 - e2 - .25, x=540, y=715, fs='52|60|72', warna='krem|kuning|oranye', rot=-.04),
         susun(e3 + .05, e6 - e3 - .15, [kv('upin', e3 + .05, 'PILIH SENDIRI!', 'UPIN IPIN', w=620, h=560, y=735, rot=-.02, fs=40, warna='emas')]), kata('upin', e4 - .1, e6 - .1, 5, '11 bulan lalu', 'Durian sisa musang dijual murah.', [('Durian sisa musang', e4), ('dijual murah.', e5)], y=1135, fs=44, warna='emas'), stiker('TANYA DULU:|BOLEH TUKAR?', e6 + .3, T - e6 - .9, x=540, y=585, fs='36|50', warna='krem|kuning', rot=.03)],
  info=[rk('upin', e6, T - .45, 'Durian Upin Ipin Mas Joko', 'Segulung, Kec. Dagangan', 'uplantai', [('jam', '08.00–19.00'), ('telp', 'TELP')], cepat=2.4)])
# ================ 5. Pak Parmin
f1, f2, f3, f4, f5, f6, f7 = tk('parmin', 'pak', 1.2), tk('parmin', 'dulu', 2.3), tk('parmin', 'sekarang', 4.3), tk('parmin', 'empat', 6.0), tk('parmin', 'pernah', 7.3), tk('parmin', 'nggak', 8.2), tk('parmin', 'telepon', 9.6); T = l('parmin')
s('parmin').update(judul='DUREN PAK PARMIN', judul_pemicu=round(f1 - .1, 2), pil=[pil('SULUK · KEC. DOLOPO', 'oranye', round(f1 + .4, 2))], peta=peta(S1['parmin'], 15, G(LB['parmin'], TB('parmin') - .3)),
  popup=[stiker('DULU|TUKANG PANJAT!', f2 - .05, f3 - f2 - .15, x=540, y=620, fs='40|54', warna='krem|oranye', rot=-.04), susun(f3 - .05, f5 - f3 - .05, [kv('par', f3 - .05, 'DURIANNYA SEGUNUNG!', 'PAK PARMIN', w=620, h=700, y=900, rot=.02, fs=40, warna='oranye')]), stiker('400+ ULASAN!', f4 - .05, f5 - f4 - .15, x=540, y=545, fs=52, warna='merah', rot=-.03), dict(jenis='hujan', pemicu=round(f4 - .1, 2), durasi=1.5, n=18, belakang=True),
         kata('parmin', f5, T - .45, 5, '4 tahun lalu', 'kadang gak kebagian krn banykny pembeli..saya sarankan utk pesan terlebih dulu 1 atau 2 hari sebelumny', [('kadang gak kebagian', f6), ('pesan terlebih dulu', f7)], y=690, ekor='bawah', warna='oranye')],
  info=[rk('parmin', f5 + .05, T - .45, 'Duren Pak Parmin', 'Krajan, Suluk, Kec. Dolopo', 'parbuah', [('jam', '08.00–21.00'), ('telp', 'TELP')], cepat=2.2)])
# ================ 6. Mbah Kliwon: kartu dulu, lalu video Mbah + komentar
g1, g2, g3, g4, g5 = tk('kliwon', 'ini', 1.3), tk('kliwon', 'ada', 3.4), tk('kliwon', 'bonus', 5.0), tk('kliwon', 'alpukat,', 6.4), tk('kliwon', 'manggis!', 9.0); T = l('kliwon'); tk_ = max(TB('kliwon') + .1, g1 - .1)
s('kliwon').update(judul='OMAH DUREN MBAH KLIWON', judul_pemicu=round(g1 - .1, 2), pil=[], peta=peta(S1['kliwon'], 16, G(LB['kliwon'], TB('kliwon') - .3)),
  popup=[susun(g2 + .25, T - g2 - .75, [kv('kli', g2 + .25, 'DIBUKAIN LANGSUNG', 'MBAH KLIWON', w=660, h=560, y=735, rot=-.02, fs=38, warna='oranye')]), kata('kliwon', g3 - .5, T - .45, 5, '11 bulan lalu', 'Mbahnya ramah banget..... Dikasih bonus duren juga..... Beli apokat juga dilebihin .... + bonus manggis juga........ Muantappppppp', [('bonus duren', g3), ('Beli apokat juga dilebihin', g4 - .3), ('bonus manggis', g5 - .1)], y=1190, warna='oranye')],
  info=[rk('kliwon', tk_, g2 + .2, 'Omah Duren Mbah Kliwon', 'Mojo, Suluk, Kec. Dolopo', 'klibuka', [('jam', '08.00–21.00'), ('telp', 'TELP')], cepat=2.8)])
# ================ 7. Pak Gin, pinggir jalan raya
i1, i2, i3, i4, i5 = tk('gin', 'nggak', 0), tk('gin', 'ada', 3.2), tk('gin', 'dulu', 4.4), tk('gin', 'jelek,', 6.6), tk('gin', 'bilang', 7.8); T = l('gin')
s('gin').update(judul='CENTRAL DURIAN PAK GIN', judul_pemicu=round(i2 - .2, 2), pil=[pil('JALUR MADIUN–PONOROGO', 'merah', .6), pil('MBATIL · KEC. DOLOPO', 'oranye', round(i2 + .3, 2))], peta=peta(S1['gin'], 15, G(LB['gin'], TB('gin') - .3)),
  popup=[layar('gingantung', max(i2 - .1, TB('gin') + .1), i3 - max(i2 - .1, TB('gin') + .1) + .45, LB['gin'], GM('Central Durian Pak Gin'), fokus=[.5, .5]), kata('gin', i3 + .45, T - .45, 5, '5 tahun lalu', 'Pas buka ada yang jelek, diganti sama ibunya. Padahal kami tidak melihat, ibunya yang bilang sendiri.', [('ada yang jelek, diganti', i4 - .3), ('ibunya yang bilang sendiri.', i5)], y=690, ekor='bawah', warna='oranye')],
  info=[rk('gin', i3 + .5, T - .45, 'Central Durian Pak Gin', 'Jl. Raya Ponorogo, Bangunsari', 'ginlapak', [('jam', '09.00–21.00'), ('telp', 'TELP')], cepat=2.2)])
# ================ papan
def baris(k, nama, lokasi): return dict(nama=f"{KU.index(k) + 1} · {nama}", lokasi=f"{lokasi} · {FK[k]['telepon']}", warna=NM[k][1], rating=FK[k]['rating'], ulasan=FK[k]['ulasan'])
T = l('papan'); s('papan').update(judul='SCREENSHOT DULU!', judul_pemicu=.15, pil=[], peta=peta(TENGAH, 11), popup=[dict(jenis='kilat', pemicu=.35, durasi=round(T - .5, 2), y=960, tinggi_baris=112, judul='EMPAT LAGI', warna='hijau', isi=[dict(q, pemicu=round(.6 + .16 * i, 2)) for i, q in enumerate([baris('harwadi', 'Pak Harwadi', 'Segulung'), baris('sultan', 'Kebun Sultan', 'Jl. Raya Kresek'), baris('glatik', 'Kios Glatik', 'Glatik'), baris('petani', 'Lokal Asli Petani', 'Baca ulasannya dulu')])])])
# ================ tips: ulasan bintang 3
q1, q2, q3, q4 = tk('jawaban', 'buka', 1.1), tk('jawaban', 'baru', 1.9), tk('jawaban', 'soalnya', 2.9), tk('jawaban', 'anyep', 6.0); q5, q6 = tk('jawaban', 'mantap.', 4.6), tk('jawaban', 'bawa', 5.1); T = l('jawaban')
s('jawaban').update(judul='BIAR NGGAK ZONK', judul_pemicu=.1, pil=[], peta=peta(TENGAH, 12),
  popup=[dict(jenis='cek', pemicu=.2, durasi=round(q3 - .3, 2), y=900, tinggi_foto=300, judul='BIAR NGGAK ZONK', gambar=foto('gindaging'), fokus=[.5, .5], kredit=GM('Central Durian Pak Gin'), warna='hijau', isi=[dict(teks='Buka di tempat', pemicu='buka'), dict(teks='Baru dibungkus', pemicu='baru')]),
         kata('gin', q3 + .1, T - .4, 3, '11 bulan lalu', 'Kemarin beli nyobain 1 buah dimakan ditempat, rasanya emang mantap. Dan beli lagi 6 buah dibawa pulang, begitu dibuka semuanya anyep', [('rasanya emang mantap.', q5 - .1), ('6 buah dibawa pulang', q6), ('semuanya anyep', q4)], y=840, fs=42, ekor=False, warna='merah'), stiker('ANYEP|SEMUA!', q4 + .15, T - q4 - .55, x=540, y=1210, fs='46|72', warna='krem|merah', rot=-.05)], info=[])
# ================ penutup
tq, T = tk('penutup', 'tulis', 3.6), l('penutup'); ts_ = tk('penutup', 'simpan', 4.8)
s('penutup').update(judul='KAMU TIM MANA?', judul_y=300, judul_pemicu=.2, pil=[dict(teks='TULIS DI KOMENTAR YA!', warna='oranye', pemicu=round(tq, 2), sampai=round(tq + 1.7, 2))], peta=peta(TENGAH, 12),
  popup=[dict(jenis='kipas', pemicu=.1, durasi=round(tq + .15, 2), y=880, catatan='FOTO: GOOGLE MAPS', isi=[dict(gambar=foto(g), judul=j, sub=u, warna=w, fokus=f, pemicu=p, cap=c) for g, j, u, w, f, p, c in (('tim_renang', 'TIM NYEMPLUNG', 'Kebun Kembang Kuning', 'biru', [.5, .5], tk('penutup', 'nyemplung,', .7), 'BYUR!'), ('tim_musang', 'TIM SISA MUSANG', 'Durian Upin Ipin', 'oranye', [.5, .5], tk('penutup', 'sisa', 1.5), 'SISAAN!'), ('tim_bonus', 'TIM DAPAT BONUS', 'Omah Duren Mbah Kliwon', 'hijau', [.5, .5], tk('penutup', 'dapat', 2.7), 'HOKI!'))])]
    + gel(tq + 1.4, T - .1, .1) + [stiker('SIMPAN DULU!', ts_, T - ts_ - .1, x=540, y=1735, fs=40, warna='merah', rot=-.03)])
EKOR = 3.1
# ================ kamera
def ikk(t, dd=0, dm=0, da=None): kunci(t, TENGAH, IKK['jarak_km'] + dd, IKK['miring'] + dm, rumpang(ARAH['v'], IKK['arah']) if da is None else ARAH['v'] + da, 'inOutSine')
kunci(0, TENGAH, 68, 18, -24); kunci(tt('ikhtisar', 1.6), TENGAH, IKK['jarak_km'] + 3, IKK['miring'], IKK['arah'] - 8, 'inOutSine'); ikk(ujung('ikhtisar', -.05), da=6); ikk(tt('hook', .1), da=.3)
kunci(tt('hook', .25), PG, 14, 40, IKK['arah'] - 14, 'inOutCubic', fov=58); kunci(MEND - 1.75, PG, 12, 40, -50, fov=58); kunci(MEND - .3, PG, 2.5, 50, -7, 'inCubic', fov=60); kunci(MEND, PG, DP, 52, 0, 'outCubic')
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
ST = PIN['ALUN-ALUN'][0]; putar(ujung('hook', -.7), PG, 16, off=0); naik_turun(PG, ST, ujung('hook', -.7), tt('kuning', RS[0] - .05), DP, 3.2, MP, 46, 24, 0, OP, 2.2 if A_ else 1.5)
kini = ST; terbang(JL['kuning'], tt('kuning', RS[0]), tt('kuning', RS[1]), 3.2, DP, 9.0, m0=46, putar=40); kini = S1['kuning']; ke = lambda k, sebelum: pindah(k, ujung(sebelum, -BERANGKAT))
def panjang_ke(k, a, akhir, pk):      # perjalanan panjang yang diisi kalimat: garis dan kamera berjalan bersama
    global kini
    terbang(JL[k], a, akhir, KAM[-1]['jarak_km'], DP, pk, turun=.6, putar=60); jalan(k, a, akhir); kini = S1[k]
if A_: putar(ujung('kuning', -.8), kini, 14); panjang_ke('win', ujung('kuning', -.8), tt('win', .9), 5.2)
else: ke('win', 'kuning')
for k_, sb in (('organik', 'win'), ('upin', 'ega'), ('parmin', 'upin'), ('kliwon', 'parmin'), ('gin', 'kliwon')): ke(k_, sb)
PT_ = [111.592, -7.722]; T5 = ujung('gin', -.6); T6 = tt('papan', 1.3); putar(T5, kini, 16); BA = rumpang(ARAH['v'], IKK['arah']) - ARAH['v']; naik_turun(kini, PT_, T5, T6, DP, 44, MP, 24, max(-60, min(60, BA)), OP, 0)
kunci(ujung('jawaban', -.1), PT_, 38, 30, ARAH['v'] + 14, 'inOutSine'); A0 = ARAH['v']; PT = rumpang(A0, IKK['arah']) - A0; print('putaran penutup', round(PT))
kunci(tt('penutup', tq + 1.2), TENGAH, IKK['jarak_km'], IKK['miring'], A0 + PT, 'inOutSine'); ikk(ujung('penutup', EKOR), dd=-3, dm=3, da=5)
for q in KAM:
    a = max(i for i in range(len(L)) if T0[i] <= q['t'] + 1e-6 or i == 0); t_ = q.pop('t'); S[a].setdefault('kamera3d', []).append(dict(pemicu=round(t_ - T0[a], 3), **q))
assert all(a.get('kamera3d') for a in S), [VO[i][0] for i, a in enumerate(S) if not a.get('kamera3d')]
for a in S:
    for q in a.get('popup', []) + a.get('info', []):
        for k in [k for k, v in q.items() if v is None]: q.pop(k)
        assert q.get('durasi', 1) > .3, (VO[S.index(a)][0], q.get('teks') or q.get('gambar') or q.get('nama') or q['jenis'], q.get('durasi'))
def nyala(a, t0, t1, kuat=1): return dict(adegan=NO[a], pemicu=round(t0, 2), durasi=round(t1 - t0, 2), kuat=kuat)
def dari_ke(a, dari, z, x): return nyala(a, dari, ujung(z, x) - T0[NO[a]])
BR = BERANGKAT; E_ = l('ikhtisar'); PP = lambda i: dari_ke('papan', .9 + .1 * i, 'jawaban', -.2)
KEC = [('Dolopo', 'oranye', 'gin', [nyala('hook', h4 - .3, l('hook') + .3), dari_ke('upin', l('upin') - BR + 2.5, 'gin', .3), PP(0)]), ('Dagangan', 'emas', 'glatik', [dari_ke('sumber' if A_ else 'kuning', l('sumber') - 4 if A_ else l('kuning') - BR + 1.5, 'upin', .6), PP(1)]), ('Kare', 'hijau', 'kuning', [dari_ke('kuning', 2.6, 'kuning', 1.4), PP(2)]), ('Kota Madiun', 'ungu', 'alun', [dari_ke('hook', l('hook') + .2, 'kuning' if A_ else 'sumber', -l('kuning') + 2.4 if A_ else 2.4), PP(3)])]
AS_ = lambda k: PIN['ALUN-ALUN'][0] if k == 'alun' else S1[k]
AREA = dict(berkas='data/kec.geojson', isi=[dict(nama=n, warna=w, asal=AS_(k), nyala=[nyala('ikhtisar', min([JP[q] for q in KU if NM[q][1] == w] or [2.2]), E_)] + N_ + [nyala('penutup', tq + .6 + .08 * i, l('penutup') + EKOR + 1)]) for i, (n, w, k, N_) in enumerate(KEC)])
SB = dict(judul_video='11 Titik Durian Madiun', kredit='Citra: Esri · Peta: © OpenStreetMap, BPS/OCHA · Rating & foto: Google Maps 26 Des 2026 · Ilustrasi 3D/AI', label_wilayah='MADIUN',
  kata_kunci=['Request', 'gunung', 'sebelas', 'durian', 'Madiun', 'Wilis', 'pecel', 'Mbah', 'setengah', 'Kembang', 'Kuning', 'kolam', 'karaokenya', 'gratis', 'asli', 'seribu', 'empat', 'ratus', 'Segulung', 'Win', 'jaminan', 'Ega', 'enak', 'motor', 'Upin', 'Ipin', 'musang', 'murah', 'Suluk', 'Parmin', 'panjat', 'pesan', 'Kliwon', 'bonus', 'alpukat', 'manggis', 'Ponorogo', 'Gin', 'ngaku', 'screenshot', 'anyep', 'enam', 'nyemplung', 'kota'],
  jeda_antar_adegan=JEDA, ekor=EKOR, peta=dict(mosaic=['mosaic_esri_z12.jpg', 'mosaic_esri_z14.jpg'], rinci=[f'rinci/{n}.jpg' for n in ('dagangan16', 'alun', 'kuning', 'segulung', 'suluk', 'gin')], jalan_putih=True, area=AREA, wilayah='data/kab.json', kamera=dict(lon=TENGAH[0], lat=TENGAH[1], zoom=11), penanda={k: dict(lonlat=v[0], warna=v[1], tanpa_label_sampai=round(ujung('hook', -.6), 2), gumpal=round(.022 * SK, 4)) for k, v in PIN.items()}, rute=RUTE, model=[]),
  **{'3d': dict(acuan='jelajah_ulasan', cta_durasi=round(EKOR - .1, 2), bangunan_pusat=PG, mendarat_t=MEND, terjun_dari=1.5, pembuka_jauh=.12, pin_min=round(.005 * SK, 5), pin_skala=.7, riak_skala=round(.018 * SK, 5), tilt_shift=0, blur_gerak=.2, riak_lebar=round(.0005 * SK, 6), rona_wilayah=.62, kabut_rapat=.0018, kilat_transisi=.3, pohon=False, bangunan=False, terang=1.4, tirai=1, tirai_jauh=True, redup=1.05, huruf='komik', kamera_min=round(.012 * SK, 5), foto_hidup=True, subtitle_rapi=True, pin_sembunyi_dekat=round(.035 * SK, 5), peningkatan=['pin_min', 'riak_skala', 'riak_lebar', 'kamera_min', 'pin_sembunyi_dekat'])}, adegan=S)
json.dump(SB, open('storyboard.json', 'w'), ensure_ascii=False, indent=1); print('adegan', len(S), 'durasi %.1f' % (T0[-1] + EKOR), 'mendarat', MEND, {k: tuple(round(x, 1) for x in tiba(k)) for k in JL})
