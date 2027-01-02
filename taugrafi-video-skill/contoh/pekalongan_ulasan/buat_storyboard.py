"""8 Titik Durian Pekalongan, gaya 14 Jelajah Ulasan (patokan contoh/madiun_ulasan). Jalankan di folder proyek: python3 buat_storyboard.py. Penjelasan fungsi ada di kepala berkas Madiun."""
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
S1 = dict(sulis=[109.6619014, -6.9095619], kaso=[109.6928542, -7.0373251], saung=[109.6863554, -7.0405424], mutiara=[109.6893571, -7.0446219], baihaqi=[109.6915397, -7.0510858], wasro=[109.6913771, -7.0510219], dade=[109.6409692, -7.0651239], sigarung=[109.6411528, -7.0752158])
LEG = dict(sulis='kota', kaso='sulis', saung='kaso', mutiara='saung', baihaqi='mutiara', wasro='baihaqi', dade='wasro', sigarung='dade'); JL = {k: jarang(garis(f'osrm_{a}_{k}.json'), n) for (k, a), n in zip(LEG.items(), (500, 1000, 300, 150, 200, 20, 1000, 200))}
NM = dict(sulis=('SULIS DUREN', 'ungu'), kaso=('DURIAN CRISTAL', 'oranye'), saung=('SAUNG DURIAN', 'oranye'), mutiara=('MUTIARA', 'oranye'), baihaqi=('BAIHAQI', 'oranye'), wasro=('WASRO', 'oranye'), dade=('OMAH DADE', 'hijau'), sigarung=('SIGARUNG', 'hijau'))
KU = list(S1); KU0 = ['sulis', 'kaso', 'saung', 'mutiara', 'baihaqi', 'wasro', 'dade', 'sigarung']
LB = {k: f'{i + 1} · {NM[k][0]}' for i, k in enumerate(KU)}; PIN = {LB[k]: (S1[k], NM[k][1]) for k in KU0}; PIN['STASIUN'] = ([109.66437, -6.88973], 'merah')
PG = S1['baihaqi']; TENGAH = (109.640, -7.003); IKK = dict(jarak_km=52, miring=20, arah=6); SK = 24.8 / 23.0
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
NF = dict(mutiara=1, kaso=2, baihaqi=3, wasro=4, saung=5, sulis=6, sigarung=7, dade=8); FK = {k: F_[n] for k, n in NF.items()}
OBJEK = dict(sulbuah='daging', kasdepan='tempat', baibaris='buah', waspohon='buah', dadedepan='tempat', sigduduk='tempat')
def kf(n, t, judul, kr, w=640, h=560, x=540, y=735, rot=.02, **k): return dict(gambar=foto(n), gerak3d=dict(zoom=[1.04, 1.22], geser=[.05, 0], kuat=1.3), masuk='impak', pemicu=round(t, 2), judul=judul, kredit='FOTO: GOOGLE MAPS · ' + kr, x=x, y=y, w=w, h=h, rot=rot, **k)
def layar(n, t, d, pin=None, kr=None, **k): return dict(jenis='layar', gambar=foto(n), objek=OBJEK.get(n, 'tempat'), pemicu=round(t, 2), durasi=round(d, 2), penanda=pin, kredit=kr, **k)
VID = lambda n: json.load(open(f'foto/vid_{n}.json'))   # 30 gambar/detik, sudah pas ukuran kartu (lembar.py --halus)
def kv(n, t, judul, kr, x=540, y=870, w=560, h=700, rot=-.03, **k): return dict(video=VID(n), masuk='impak', pemicu=round(t, 2), judul=judul, kredit='VIDEO: GOOGLE MAPS · ' + kr, x=x, y=y, w=w, h=h, rot=rot, **dict(dict(zoom=1.0, fokus=[.5, .5]), **k))
def susun(t, d, isi, **k): return dict(jenis='susun', pemicu=round(t, 2), durasi=round(d, 2), isi=isi, **k)
def kata(k, t, sampai, bintang, waktu, teks, sorot, y=690, **o):      # komentar pengunjung: teks wajib potongan persis dari data kiriman user
    U = [u for u in FK[k]['ulasan_teks'] if teks in u['teks'] and u['bintang'] == bintang and u['waktu'] == waktu]; assert len(U) == 1, (k, 'ulasan tidak persis', teks); assert all(s in teks for s, _ in sorot), (k, sorot)
    kiri = '' if U[0]['teks'].startswith(teks) else '… '; kanan = '' if U[0]['teks'].endswith(teks) else ' …'
    return dict(jenis='ulasan', pemicu=round(t, 2), durasi=round(sampai - t, 2), y=y, bintang=bintang, waktu=waktu, teks=kiri + teks + kanan, nama=U[0].get('nama'), isi=[dict(teks=s, pemicu=round(p, 2)) for s, p in sorot], warna=o.pop('warna', 'biru'), sumber='Ulasan Google Maps · dibaca 2 Jan 2027', **o)
def rk(k, t, sampai, nama, lokasi, ft, baris, cepat=2.0, **o):      # kartu rating + telepon dari data lapaknya sendiri
    f = FK[k]; q = kartu(k, t, sampai, nama, lokasi, f['rating'], f['ulasan'], ft, [(i, f['telepon'] if b == 'TELP' else b) for i, b in baris], cepat=cepat); q.update(o); return q
# ================ 0. poster + pin jatuh
a1 = tk('ikhtisar', 'kampung', 5.2); T = l('ikhtisar'); JP = {k: round(1.2 + .17 * i, 2) for i, k in enumerate(KU0)}
KLP = [('sulis', 'suldaging', 150, 95, [.5, .5]), ('kaso', 'kasisi', 235, -210, [.4, .5]), ('baihaqi', 'baidaging', 200, 120, [.5, .5]), ('dade', 'dadetumpuk', -262, -320, [.5, .5]), ('sigarung', 'sigrumah', -245, -20, [.55, .4])]
GB = {k: 2.8 + .15 * i for i, (k, *_) in enumerate(KLP)}
def gel(t, akhir, jeda=0): return [dict(jenis='gelembung', gambar=foto(g), penanda=LB[k], pemicu=round((GB[k] if jeda == 0 else t + jeda * i), 2), durasi=round(akhir - (GB[k] if jeda == 0 else t + jeda * i), 2), dx=dx, dy=dy, r=70, warna=NM[k][1], nomor=KU.index(k) + 1, nama=NM[k][0], fokus=fk) for i, (k, g, dx, dy, fk) in enumerate(KLP)]
s('ikhtisar').update(judul=None, radar=False, wilayah_pemicu=.75, label_wilayah_pemicu=99, pil=[], peta=peta(TENGAH, 11, *[G(LB[k], JP[k], label=False) for k in KU0]),
  popup=[dict(jenis='poster', pemicu=-1.25, durasi=round(T + .98, 2), kecil=1.7, y=640, y_kecil=318, skala_kecil=.47, lencana='BUKAN CUMA BATIK!', baris=[dict(teks='8 TITIK', warna='oranye', fs=250), dict(teks='DURIAN', warna='krem', fs=262), dict(teks='PEKALONGAN!', warna='biru', fs=158)],
      gambar_isi=[dict(gambar='foto/durian_utuh_belah_stiker.png', x=0, y=800, lebar=680, rot=.02)])] + gel(0, T - .1)
      + [stiker('KAMPUNG|DURIAN!', a1 - .15, T - a1, penanda=LB['dade'], x=-45, y=-285, fs='32|46', warna='krem|hijau', rot=-.03, panah=[15, 75, 0, -60])])
# ================ hook: batik -> sekali terbelah -> Doro + komentarnya
hk, hl_, h4, hs, hd = tk('hook', 'kotanya', .6), tk('hook', 'batik.', 1.1), tk('hook', 'tapi', 1.9), tk('hook', 'seratus', 4.0), tk('hook', 'delapan', 5.0); T = l('hook'); MEND = round(tt('hook', h4) + 1.15, 2); hn = h4 + 1.25
s('hook').update(judul='DI DORO, 2023', judul_pemicu=round(h4 + .85, 2), pil=[pil('KEC. DORO · KAB. PEKALONGAN', 'oranye', round(h4 + 1.2, 2))], peta=peta(PG, 15),
  popup=[dict(jenis='belah', gambar='foto/kain_batik_stiker.png', pemicu=.0, masuk='lingkaran', iris=round(h4 + .05, 2), sudut=-14, tengah=.55, zoom=1.0,
              poster=dict(sinar_warna=['#ffc08a', '#d93a26', '#5a0a12', 'rgba(84,6,12,0.42)'], y=960, teks_y=-600, baris=[dict(teks='KOTANYA', warna='krem', fs=200, tunda=round(hk - .08, 2)), dict(teks='BATIK!', warna='kuning', fs=300, tunda=round(hl_ - .05, 2))], gambar_isi=[dict(gambar='foto/kain_batik_stiker.png', x=0, y=140, lebar=940, rot=.0, tunda=.05)])),
         kata('baihaqi', hn, T - .35, 5, '3 tahun lalu', 'Ada yang 100 RB DAPAT 8 DURIAN Ada yang 100 RB DAPAT 3 DURIAN Ada yang 100 RB DAPAT 2 DURIAN Semuanya tergantung besar kecilnya ya', [('100 RB DAPAT 8 DURIAN', hs)], y=1015, warna='oranye'),
         stiker('100 RIBU|DAPAT 8!', hd - .1, T - hd - .2, x=540, y=700, fs='44|66', warna='krem|kuning', rot=-.03)])
# ================ rating asli
r1, r2, r3 = tk('sumber', 'rating', 0), tk('sumber', 'tujuh', 2.0), tk('sumber', 'yuk', 4.8); T = l('sumber'); UL = sum(x['ulasan'] for x in F_.values() if x['rating'])
s('sumber').update(judul='RATINGNYA ASLI!', judul_pemicu=round(max(.1, r1), 2), pil=[], peta=peta(PIN['STASIUN'][0], 13),
  popup=[dict(jenis='bukti', logo='gmaps', pemicu=round(max(.1, r1), 2), durasi=round(T - max(.1, r1) - .2, 2), y=860, warna='hijau', atas='Rating di video ini dari', angka=UL, judul='ulasan asli', bawah='Google Maps · dicek 2 Jan 2027', isi=[dict(teks='Rating', pemicu=round(r2, 2)), dict(teks='Jam buka', pemicu=round(r2 + .55, 2)), dict(teks='Kata pembeli', pemicu=round(r2 + 1.1, 2))]),
         stiker('YUK|IKUTIN!', r3 - .1, T - r3 + .05, x=540, y=1190, fs='46|76', warna='krem|kuning', rot=-.04), dict(jenis='hujan', pemicu=round(r3 - .1, 2), durasi=1.6, n=20, belakang=True)])
# ================ 1. Sulis Duren
b1, b2, b3, b4, b5 = tk('sulis', 'sulis', 1.8), tk('sulis', 'empat', 2.9), tk('sulis', 'dicicipi', 5.2), tk('sulis', 'dibawa', 6.4), tk('sulis', 'bukanya', 7.4); T = l('sulis'); RS = (.5, max(2.5, b1 + .55)); ts = RS[1] - .25
s('sulis').update(judul='SULIS DUREN', judul_pemicu=round(b1 - .1, 2), pil=[pil('MULAI DARI STASIUN', 'merah', .3), dict(pil('KRADENAN · KOTA PEKALONGAN', 'ungu', round(b1 + .3, 2)), sampai=round(b2 + 1.5, 2))], peta=peta(S1['sulis'], 15, G('STASIUN', .2), G(LB['sulis'], RS[1] - .3)),
  popup=[layar('sulbuah', ts, b2 + 1.55 - ts, LB['sulis'], GM('Sulis Duren'), fokus=[.5, .5]), susun(b2 + 1.3, b5 - b2 - 1.35, [kv('sulis', b2 + 1.3, 'DIBUNGKUS JUGA BISA', 'SULIS DUREN', w=640, h=560, y=735, rot=.02, fs=38, warna='ungu')]), kata('sulis', b2 + 1.55, b5 - .05, 5, '4 bulan lalu', 'Durian lokalnya bagus Bisa dicicipi sebelum di bawa pulang Minta d bungkus juga dilayani', [('Bisa dicicipi', b3 - .05), ('sebelum di bawa pulang', b4 - .15)], y=1175, fs=40, warna='ungu')],
  info=[rk('sulis', b5, T - .45, 'Sulis Duren', 'Jl. Urip Sumoharjo 196, Kradenan', 'suldaging', [('jam', '10.00–22.00'), ('telp', 'TELP')], cepat=2.6)])
# ================ 2. Kedai Durian Cristal
c1, c2, c3, c4, c5 = tk('kaso', 'doro.', 1.9), tk('kaso', 'kedai', 2.8), tk('kaso', 'bintangnya', 4.0), tk('kaso', 'ada', 5.6), tk('kaso', 'lokal', 6.7); c6 = tk('kaso', 'bakulnya', 7.7); T = l('kaso'); tc = max(TB('kaso') + .1, c2 - .2)
s('kaso').update(judul='KEDAI DURIAN CRISTAL', judul_pemicu=round(c2 - .1, 2), pil=[dict(pil('KASOGUNUNG · KEC. DORO', 'oranye', round(c1, 2)), sampai=round(c3 + .3, 2))], peta=peta(S1['kaso'], 15, G(LB['kaso'], TB('kaso') - .3)),
  popup=[layar('kasdepan', tc, c3 + .5 - tc, LB['kaso'], GM('Kedai Durian Cristal'), fokus=[.5, .5]), susun(c3 + .2, c4 - c3 - .1, [kv('kaso', c3 + .2, 'LANGSUNG DISIKAT!', 'DURIAN CRISTAL', w=620, h=700, y=935, rot=-.02, fs=40, warna='oranye')]), stiker('BINTANG 4,8!', c3 + .35, c4 - c3 - .3, x=540, y=560, fs=52, warna='kuning', rot=-.03),
         kata('kaso', c4 + .15, T - .45, 5, 'setahun lalu', 'Duren lokal premium sih ini. Harga worth it. Bakule best', [('Duren lokal premium', c5), ('Bakule best', c6)], y=690, ekor='bawah', warna='oranye')],
  info=[rk('kaso', c4 + .2, T - .45, 'Kedai Durian Cristal', 'Jl. Raya Doro, Kasogunung', 'kasisi', [('jam', 'Tanya jam dulu'), ('telp', 'TELP')], cepat=2.4)])
# ================ 3-4. Saung Durian + Mutiara
d1, d2, d3, d4 = tk('dua', 'saung', 1.8), tk('dua', 'mutiara', 3.3), tk('dua', 'mutiara', 4.9, 1), tk('dua', 'dua', 6.5, 1); T = l('dua'); td = max(TB('saung') + .1, d1 - .3); AM = d2 - .55
s('dua').update(judul='DUA LAGI DI DORO', judul_pemicu=.35, pil=[pil('MASIH KEC. DORO', 'oranye', .7)], peta=peta(S1['mutiara'], 15, G(LB['saung'], TB('saung') - .3), G(LB['mutiara'], AM + 1.3)),
  popup=[stiker('ULASAN|PALING BANYAK!', d3 + .3, T - d3 - .9, x=540, y=610, fs='40|54', warna='krem|merah', rot=-.03), dict(jenis='hujan', pemicu=round(d4 - .1, 2), durasi=1.5, n=18, belakang=True)],
  info=[rk('saung', td, AM + 1.0, 'Saung Durian Doro', 'Kec. Doro', None, [('jam', 'Tanya jam dulu'), ('telp', 'TELP')], cepat=3.0), rk('mutiara', AM + 1.15, T - .45, 'Mutiara Durian Farm', 'Jl. Raya Dororejo', None, [('jam', 'Tanya jam dulu'), ('telp', 'TELP')], cepat=2.6)])
# ================ 5. Baihaqi
e1, e2, e3, e4, e5, e6, e7 = tk('baihaqi', 'seratus', .6), tk('baihaqi', 'sini,', 2.4), tk('baihaqi', 'tapi', 3.9), tk('baihaqi', 'setahun', 5.1), tk('baihaqi', 'tujuh', 7.1), tk('baihaqi', 'kirain', 8.3), tk('baihaqi', 'bukanya', 10.0); T = l('baihaqi'); te = TB('baihaqi') + .1
s('baihaqi').update(judul='DURIAN LOKAL BAIHAQI', judul_pemicu=round(e2 - .1, 2), pil=[dict(pil('SUROLOYO · KEC. DORO', 'oranye', round(e2 + .3, 2)), sampai=round(e4 + .2, 2))], peta=peta(S1['baihaqi'], 16, G(LB['baihaqi'], TB('baihaqi') - .3)),
  popup=[layar('baibaris', te, e4 + .2 - te, LB['baihaqi'], GM('Durian Lokal Baihaqi'), fokus=[.5, .6]), stiker('100 RIBU|DAPAT 8!', max(te + .35, e1), e3 - max(te + .35, e1) - .1, x=540, y=700, fs='46|70', warna='krem|kuning', rot=-.03), stiker('ITU 2023,|DULU YA!', e3 - .05, e4 - e3 - .05, x=540, y=700, fs='46|66', warna='krem|merah', rot=.03),
         susun(e4 - .05, e7 - e4 - .05, [kf('baidaging', e4 - .05, 'LOKALNYA KUNING!', 'BAIHAQI', fs=40, warna='oranye')]), kata('baihaqi', e4 + .35, e7 - .05, 4, 'setahun lalu', 'Bli durian lokal nya ukuran sedeng ga terlalu besar ga terlalu kecil 70k kupikir 50 heheh', [('70k', e5), ('kupikir 50 heheh', e6)], y=1180, warna='oranye')],
  info=[rk('baihaqi', e7, T - .4, 'Durian Lokal Baihaqi', 'Suroloyo, Lemah Abang, Doro', 'baitumpuk', [('jam', 'Buka 24 jam'), ('telp', 'TELP'), ('uang', 'Bayarnya tunai')], cepat=3.0)])
# ================ 6. Wasro
f1, f2, f3, f4, f5, f6 = tk('wasro', 'wasro.', 1.4), tk('wasro', 'kata', 2.2), tk('wasro', 'minta', 3.2), tk('wasro', 'jujur,', 4.9), tk('wasro', 'dinego!', 6.0), tk('wasro', 'kalau', 6.8); T = l('wasro'); tf = .45
s('wasro').update(judul='DURIAN LOKAL WASRO', judul_pemicu=.35, pil=[dict(pil('SEBELAHNYA BAIHAQI', 'oranye', .6), sampai=round(f6 - .1, 2))], peta=peta(S1['wasro'], 16, G(LB['wasro'], .1)),
  popup=[layar('waspohon', tf, f2 + .2 - tf, LB['wasro'], GM('Durian Lokal Wasro'), fokus=[.5, .5]), kata('wasro', f2 + .1, f6 - .05, 5, 'Diedit 11 bulan lalu', 'Bisa minta dipilihin Penjualnya jujur Harga bisa dinego', [('Bisa minta dipilihin', f3 - .1), ('Penjualnya jujur', f4 - .5), ('Harga bisa dinego', f5 - .5)], y=690, ekor='bawah', warna='oranye'),
         susun(f6, T - f6 - .45, [kv('wasro', f6, 'PULANGNYA BEGINI', 'WASRO', w=620, h=690, y=1010, rot=.02, fs=42, warna='oranye')]), stiker('IKAT YANG|KENCANG!', f6 + .5, T - f6 - 1.05, x=540, y=580, fs='40|56', warna='krem|kuning', rot=-.03)],
  info=[rk('wasro', f2 + .15, f6 - .05, 'Durian Lokal Wasro', 'Suroloyo, Lemah Abang, Doro', 'wasbuah', [('jam', '07.00–21.00'), ('telp', 'TELP')], cepat=2.4)])
# ================ 7. Omah Duren Dade
g1, g2, g3, g4, g5, g6 = tk('dade', 'omah', 2.8), tk('dade', 'ada', 4.1), tk('dade', 'eh,', 6.3), tk('dade', 'beda-beda!', 8.8), tk('dade', 'katanya,', 9.7), tk('dade', 'beda', 10.3); g7 = tk('dade', 'percaya', 5.3); T = l('dade'); tg = max(TB('dade') + .1, g1 - .2); gv = max(g2 + .45, tg + 1.3)
s('dade').update(judul='OMAH DUREN DADE', judul_pemicu=round(g1 - .1, 2), pil=[dict(pil('LOLONG · KAMPUNGNYA DURIAN', 'hijau', .9), sampai=round(gv + .1, 2))], peta=peta(S1['dade'], 15, G(LB['dade'], TB('dade') - .3)),
  popup=[layar('dadedepan', tg, gv + .25 - tg, LB['dade'], GM('Omah Duren Dade'), fokus=[.5, .5]), susun(gv, g5 - gv - .05, [kv('dade', gv, 'BUKA DI TEMPAT', 'OMAH DUREN DADE', w=660, h=560, y=735, rot=-.02, fs=40, warna='hijau')]), kata('dade', gv + .2, g5 - .05, 5, '11 bulan lalu', 'awalnya agak gak percaya kalau ada duren yang katanya enak Dan benar saja setelah kesini, nyoba beberapa buah rasanya beda beda dan enak', [('awalnya agak gak percaya', gv + .5), ('nyoba beberapa buah', g3 + .3), ('rasanya beda beda dan enak', g4 - .4)], y=1200, fs=36, warna='hijau'),
         stiker('BEDA POHON,|BEDA RASA!', g6 - .05, T - g6 - .45, x=540, y=585, fs='44|60', warna='krem|hijau', rot=-.03)],
  info=[rk('dade', g5, T - .45, 'Omah Duren Dade', 'Sampel, Lolong, Karanganyar', 'dadetumpuk', [('jam', '07.00–21.00'), ('telp', 'TELP')], cepat=2.6)])
# ================ 8. Sigarung
i1, i2, i3, i4, i5 = tk('sigarung', 'sigarung.', 1.6), tk('sigarung', 'makan', 2.5), tk('sigarung', 'ngopi!', 4.6), tk('sigarung', 'tiga', 5.3), tk('sigarung', 'kalau', 7.0); i6 = tk('sigarung', 'tukar.', 8.3); T = l('sigarung'); ti = max(TB('sigarung') + .1, i1 - .2); im = (i2 + i3) / 2 + .35
s('sigarung').update(judul='KEBUN DURIAN SIGARUNG', judul_pemicu=round(i1 - .2, 2), pil=[pil('LOLONG · ARAH LEBAKBARANG', 'hijau', .6)], peta=peta(S1['sigarung'], 15, G(LB['sigarung'], TB('sigarung') - .3)),
  popup=[layar('sigduduk', ti, im + .25 - ti, LB['sigarung'], GM('Kebun Durian Sigarung'), fokus=[.5, .5]), susun(im, i4 - im + .15, [kv('sig', im, 'SAMBIL NGOPI!', 'SIGARUNG', w=620, h=700, y=880, rot=.02, fs=44, warna='hijau')]),
         kata('sigarung', i4 + .2, T - .4, 5, '3 bulan lalu', 'Suasana asri..nyaman...garansi klo ga manis bisa tuker...ada musholla bagi yg muslim', [('garansi klo ga manis bisa tuker', i5)], y=690, ekor='bawah', warna='hijau')],
  info=[rk('sigarung', i4 + .25, T - .4, 'Kebun Durian Sigarung', 'Jl. Raya Lebakbarang, Lolong', 'sigdaging', [('jam', '10.00–22.00'), ('telp', 'TELP')], cepat=2.4)])
# ================ tips: ulasan bintang 1, nama tempatnya tidak disebut
q1, q2, q3, q4 = tk('jawaban', 'makan', 1.0), tk('jawaban', 'soalnya', 2.2), tk('jawaban', 'stok', 3.9), tk('jawaban', 'mahal!', 5.6); T = l('jawaban')
s('jawaban').update(judul='BIAR NGGAK ZONK', judul_pemicu=.1, pil=[], peta=peta(TENGAH, 12),
  popup=[dict(jenis='cek', pemicu=.2, durasi=round(q2 - .25, 2), y=900, tinggi_foto=300, judul='BIAR NGGAK ZONK', gambar=foto('sultips'), fokus=[.5, .5], kredit=GM('Sulis Duren'), warna='hijau', isi=[dict(teks='Makan di tempat', pemicu='makan')]),
         kata('kaso', q2 + .05, T - .4, 1, '2 tahun lalu', 'Sebenernya duriannya joss tpi sayang penjualnya milihin stok lama yg udah busuk dengan harga yang masih mahal. Buat yg bawa pulang kalau gak ngerti durian mending makan disana aja', [('stok lama', q3 - .05), ('harga yang masih mahal.', q4 - .5), ('mending makan disana aja', q4 + .35)], y=840, fs=40, ekor=False, warna='merah'), stiker('MAKAN DI SANA|AJA!', q4 + .2, T - q4 - .6, x=540, y=1230, fs='44|72', warna='krem|hijau', rot=-.04)], info=[])
# ================ penutup
tq, T = tk('penutup', 'tulis', 3.9), l('penutup'); ts_ = tk('penutup', 'simpan', 5.0)
s('penutup').update(judul='KAMU TIM MANA?', judul_y=300, judul_pemicu=.2, pil=[dict(teks='TULIS DI KOMENTAR YA!', warna='oranye', pemicu=round(tq, 2), sampai=round(tq + 1.7, 2))], peta=peta(TENGAH, 12),
  popup=[dict(jenis='kipas', pemicu=.1, durasi=round(tq + .15, 2), y=880, catatan='FOTO: GOOGLE MAPS', isi=[dict(gambar=foto(g), judul=j, sub=u, warna=w, fokus=f, pemicu=p, cap=c) for g, j, u, w, f, p, c in (('tim_icip', 'TIM ICIP DULU', 'Sulis Duren', 'ungu', [.5, .5], tk('penutup', 'icip', .6), 'NYAM!'), ('tim_pohon', 'TIM BEDA POHON', 'Omah Duren Dade', 'oranye', [.5, .5], tk('penutup', 'beda', 1.5), 'PILIH!'), ('tim_ngopi', 'TIM NGOPI', 'Kebun Durian Sigarung', 'hijau', [.5, .5], tk('penutup', 'ngopi', 2.8), 'ADEM!'))])]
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
ST = PIN['STASIUN'][0]; putar(ujung('hook', -.7), PG, 16, off=0); naik_turun(PG, ST, ujung('hook', -.7), tt('sulis', RS[0] - .05), DP, 2.6, MP, 46, 24, 0, OP, 1.5)
kini = ST; terbang(JL['sulis'], tt('sulis', RS[0]), tt('sulis', RS[1]), 2.6, DP, 4.2, m0=46, putar=40); jalan('sulis', tt('sulis', RS[0]), tt('sulis', RS[1])); kini = S1['sulis']; ke = lambda k, sebelum: pindah(k, ujung(sebelum, -BERANGKAT))
ke('kaso', 'sulis'); ke('saung', 'kaso'); pindah('mutiara', tt('dua', AM))
for k_, sb in (('baihaqi', 'dua'), ('wasro', 'baihaqi'), ('dade', 'wasro'), ('sigarung', 'dade')): ke(k_, sb)
PT_ = [109.645, -7.035]; T5 = ujung('sigarung', -.6); T6 = tt('jawaban', 1.3); putar(T5, kini, 16); BA = rumpang(ARAH['v'], IKK['arah']) - ARAH['v']; naik_turun(kini, PT_, T5, T6, DP, 44, MP, 24, max(-60, min(60, BA)), OP, 0)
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
BR = BERANGKAT; E_ = l('ikhtisar')
KEC = [('Doro', 'oranye', 'baihaqi', [nyala('hook', h4 - .3, l('hook') + .3), dari_ke('sulis', l('sulis') - BR + 1.5, 'wasro', .6)]), ('Karanganyar', 'hijau', 'dade', [dari_ke('wasro', l('wasro') - BR + 1.5, 'sigarung', .3)]), ('Kota Pekalongan', 'ungu', 'sulis', [dari_ke('hook', l('hook') + .2, 'sumber', 2.4)])]
AREA = dict(berkas='data/kec.geojson', isi=[dict(nama=n, warna=w, asal=S1[k], nyala=[nyala('ikhtisar', min(JP[q] for q in KU if NM[q][1] == w), E_)] + N_ + [nyala('jawaban', .9 + .1 * i, l('jawaban')), nyala('penutup', tq + .6 + .08 * i, l('penutup') + EKOR + 1)]) for i, (n, w, k, N_) in enumerate(KEC)])
SB = dict(judul_video='8 Titik Durian Pekalongan', kredit='Citra: Esri · Peta: © OpenStreetMap, BIG · Rating & foto: Google Maps 2 Jan 2027 · Ilustrasi 3D/AI', label_wilayah='PEKALONGAN',
  kata_kunci=['Pekalongan', 'delapan', 'durian', 'Lolong', 'batik', 'Doro', 'seratus', 'ribu', 'asli', 'tujuh', 'ratus', 'Sulis', 'dicicipi', 'sepuluh', 'Cristal', 'premium', 'best', 'Saung', 'Mutiara', 'Baihaqi', 'puluh', 'Wasro', 'jujur', 'dinego', 'kencang', 'Omah', 'Duren', 'Dade', 'enak', 'beda-beda', 'pohon', 'rasa', 'Sigarung', 'ngopi', 'tukar', 'zonk', 'tempat', 'mahal', 'icip', 'simpan'],
  jeda_antar_adegan=JEDA, ekor=EKOR, peta=dict(mosaic=['mosaic_esri_z12.jpg', 'mosaic_esri_z14.jpg'], rinci=[f'rinci/{n}.jpg' for n in ('doro16', 'kota', 'sulis', 'doro', 'lolong')], jalan_putih=True, area=AREA, wilayah='data/kab.json', kamera=dict(lon=TENGAH[0], lat=TENGAH[1], zoom=11), penanda={k: dict(lonlat=v[0], warna=v[1], tanpa_label_sampai=round(ujung('hook', -.6), 2), tanpa_label_antara=[[round(tt('jawaban', -.2), 2), round(ujung('jawaban', .2), 2)]], gumpal=round(.022 * SK, 4)) for k, v in PIN.items()}, rute=RUTE, model=[]),
  **{'3d': dict(acuan='jelajah_ulasan', cta_durasi=round(EKOR - .1, 2), bangunan_pusat=PG, mendarat_t=MEND, terjun_dari=1.5, pembuka_jauh=.12, pin_min=round(.005 * SK, 5), pin_skala=.7, riak_skala=round(.018 * SK, 5), tilt_shift=0, blur_gerak=.2, riak_lebar=round(.0005 * SK, 6), rona_wilayah=.62, kabut_rapat=.0018, kilat_transisi=.3, pohon=False, bangunan=False, terang=1.4, tirai=1, tirai_jauh=True, redup=1.05, huruf='komik', kamera_min=round(.012 * SK, 5), foto_hidup=True, subtitle_rapi=True, pin_sembunyi_dekat=round(.035 * SK, 5), peningkatan=['pin_min', 'riak_skala', 'riak_lebar', 'kamera_min', 'pin_sembunyi_dekat'])}, adegan=S)
json.dump(SB, open('storyboard.json', 'w'), ensure_ascii=False, indent=1); print('adegan', len(S), 'durasi %.1f' % (T0[-1] + EKOR), 'mendarat', MEND, {k: tuple(round(x, 1) for x in tiba(k)) for k in JL})
