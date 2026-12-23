"""Penyusun storyboard.json 14 Toko Durian Premium se-Jawa (gaya Bumi 3D). Jalankan: python3 buat_sb.py"""
import json, wave, os, math
VO = json.load(open('scenes_vo.json')); JEDA = 0.5; NO = {k: i for i, (k, _) in enumerate(VO)}
def dur(i, k): w = wave.open(f'vo/{i}_{k}.wav'); return w.getnframes() / w.getframerate()
KATA = json.load(open('kata.json')) if os.path.exists('kata.json') else {}
bersih = lambda w: w.lower().strip('.,?!')
def tk(a, kata, bawaan, n=0):
    c = [t for w, t in KATA.get(str(NO[a]), []) if bersih(w) == kata.lower()]; return round(c[n], 2) if len(c) > n else bawaan
JD = dict(hook=.75, alasan=1.2, nyidam=.7, tom=2.0, solo=1.7, semarang=1.9, kenzo=1.2, jogja=2.0, bawor=2.4, bandung=2.0, duree=1.0, kenji=.5, tips=.9)      # jeda lebih panjang sebelum terbang jauh, supaya kamera tidak ngebut
L = [dur(i, k) + JD.get(k, JEDA) for i, (k, _) in enumerate(VO)]; T0 = [.5]; [T0.append(T0[-1] + x) for x in L]
l = lambda k: L[NO[k]]; tt = lambda k, x=0: T0[NO[k]] + x; ujung = lambda k, x=0: T0[NO[k]] + l(k) + x
lepas = lambda k: l(k) - JD.get(k, JEDA) - .4            # detik kamera berangkat ke toko berikutnya
TT = json.load(open('titik.json')); TI = {t['nama']: (t['lon'], t['lat']) for t in TT['titik']}; TI['monas'] = (106.8272, -6.1783)
foto = lambda n: f'foto/{n}.jpg'
S = [dict(vo=vo, wav=f'vo/{i}_{k}.wav', kartu=None, radar=False, pil=[], popup=[], info=[], judul=None, jeda=JD.get(k, JEDA)) for i, (k, vo) in enumerate(VO)]; s = lambda k: S[NO[k]]

# ---------------------------------------------------------------- pin (nama, titik, warna, ragam durian raksasa)
PN = {'nyidam': ('NYIDAM DUREN', TI['nyidam'], 'oranye', 'musangking'), 'tom': ('TOM DURIAN', TI['tom'], 'merah', 'montong'), 'thooyib': ('DURIAN THOOYIB', TI['thooyib'], 'hijau', 'musangking'), 'semarang': ('PASAR DURIAN', TI['semarang'], 'emas', 'montong'),
      'kenzo': ('DURIAN KENZO', TI['kenzo'], 'hijau', 'musangking'), 'bronjong': ('BRONJONG DURIAN', TI['bronjong'], 'oranye', 'bawor'), 'balijogja': ('DURIAN BALI JOGJA', TI['balijogja'], 'biru', None), 'dking': ('D-KING', (110.4006, -7.7762), 'ungu', None),
      'bawor': ('BAWOR SARNO', TI['bawor'], 'emas', 'bawor'), 'excellence': ('DURIAN EXCELLENCE', TI['excellence'], 'hijau', 'blackthorn'), 'collector': ('COLLECTOR DURIAN', (107.66402, -6.9218), 'biru', None), 'garasi': ('GARASI DURIAN', (107.59827, -6.87858), 'pink', None),
      'duree': ('DUREE PIK', TI['duree'], 'emas', 'blackthorn'), 'kenji': ('DUREN KENJI', TI['kenji'], 'hijau', 'musangking')}
NM = {k: v[0] for k, v in PN.items()}; PINA = {}
for k, (n, p, w, r) in PN.items(): PINA[n] = dict(lonlat=[p[0], p[1]], warna=w, gumpal=.02)
PINA['MONAS'] = dict(tanpa_label=True, lonlat=list(TI['monas']), warna='emas', gumpal=.02)

# ---------------------------------------------------------------- kamera
KAM = []; ARAH = {'v': 0}; DP, MP, OP = .74, 59, -.085
hl = lambda u: (lambda x: x * x * (3 - 2 * x))(max(0, min(1, u))); lem = lambda a, b, u: a + (b - a) * max(0, min(1, u)); rumpang = lambda a, b: a + ((b - a + 180) % 360 - 180)
def kunci(t, p, d, m, a, ease='lin', off=0., **k): KAM.append(dict(t=round(t, 3), lon=round(p[0], 6), lat=round(p[1], 6), jarak_km=round(d, 4), miring=round(m, 2), arah=round(a, 2), off=round(off, 3), ease=ease, **k)); ARAH['v'] = a
km = lambda a, b: math.hypot((b[0] - a[0]) * 110.6, (b[1] - a[1]) * 110.6)
bidik = lambda p, q: math.degrees(math.atan2(q[0] - p[0], q[1] - p[1])); batasi = lambda a, b, m: a + max(-m, min(m, rumpang(a, b) - a))
def jalur(G):                                            # fungsi posisi pada pecahan jarak
    q = [0]; [q.append(q[-1] + km(a, b)) for a, b in zip(G, G[1:])]
    def f(u):
        t = max(0, min(1, u)) * q[-1]; lo, hi = 0, len(q) - 1
        while hi - lo > 1: m = (lo + hi) // 2; lo, hi = (m, hi) if q[m] <= t else (lo, m)
        k = (t - q[lo]) / ((q[hi] - q[lo]) or 1); return (G[lo][0] + (G[hi][0] - G[lo][0]) * k, G[lo][1] + (G[hi][1] - G[lo][1]) * k)
    return f, q[-1]
def halus(G, n=240, w=26):                               # jalur kamera: jalan yang dihaluskan
    f, _ = jalur(G); P = [f(i / n) for i in range(n + 1)]; R = []
    for i in range(n + 1): r = min(w, i, n - i); c = P[i - r:i + r + 1]; R.append((sum(p[0] for p in c) / len(c), sum(p[1] for p in c) / len(c)))
    return R
RUTE = []
def rata(u, r=.28):                                      # 0..1 dengan kecepatan tetap di tengah, halus di kedua ujung
    u = max(0, min(1, u)); v = 1 / (1 - r); I = lambda x: x / 2 - r / (2 * math.pi) * math.sin(math.pi * x / r)
    return v * I(u) if u < r else (1 - v * I(1 - u) if u > 1 - r else v * (r / 2 + u - r))
gunung = lambda w: rata(1 - abs(2 * w - 1), .28)           # naik lalu turun, puncak & ujungnya halus
def terbang(G, t0, t1, d0, d1, pk, a1=None, m0=MP, m1=MP, off0=OP, off1=OP, putar=70, garis=True, mt=None):
    """naik - melaju - turun: kecepatan di layar tetap (laju sebanding ketinggian), garis jalan digambar persis di bawah kamera"""
    f, J = jalur(halus(G)); g, _ = jalur(G); a0 = ARAH['v']; satu = pk is None; tgh = (rumpang(a0, a1) if satu and a1 is not None else batasi(a0, bidik(G[0], G[-1]), putar)); a1 = tgh if a1 is None else rumpang(tgh, a1); N = 500; B = 0 if satu else math.log(pk / math.sqrt(d0 * d1))
    dw = lambda w: math.exp(lem(math.log(d0), math.log(d1), rata(w)) + B * gunung(w)); sw = [0]
    for i in range(N): w = (i + .5) / N; sw.append(sw[-1] + dw(w) ** .95 * hl(w / .16) * hl((1 - w) / .16))
    pos = lambda w: (lambda x: (sw[int(x)] + (sw[min(N, int(x) + 1)] - sw[int(x)]) * (x - int(x))) / sw[-1])(max(0, min(1, w)) * N); rebah = 0 if satu else (MP - (mt or 36)) * min(1, max(0, math.log(pk / 2) / math.log(25))); n = max(10, round((t1 - t0) / .09))
    for i in range(n + 1): w = i / n; kunci(t0 + (t1 - t0) * w, f(pos(w)), dw(w), lem(m0, m1, rata(w)) - rebah * gunung(w), lem(a0, tgh, rata(w) if satu else rata(w / .7)) + lem(0, a1 - tgh, rata((w - .3) / .7)), off=lem(off0, off1, rata(w)))
    if garis:
        a = max(i for i in range(len(L)) if T0[i] <= t0 + 1e-6); M = 900; P = [g(pos(math.acos(1 - 2 * i / M) / math.pi)) for i in range(M + 1)]
        RUTE.append(dict(titik=[[round(p[0], 6), round(p[1], 6)] for p in P], warna='#ffd84a', terang=3.4, lebar=8, naik=.5, kepala_naik=.5, langkah=1e6, tembus=True, adegan=a, pemicu=round(t0 - T0[a], 3), durasi=round(t1 - t0, 3), hilang=round(t1 - t0 + .1, 3)))
def putar(t1, p, da, d=DP, m=MP, off=OP, ease='inOutSine'): kunci(t1, p, d, m, ARAH['v'] + da, ease, off)
def jalan(k, awal=None): return ([list(awal)] if awal else []) + json.load(open(f'rute_{k}.json')) + [list(TI[k])]      # berakhir tepat di titik toko, bukan di tepi jalan terdekat
def ke(k, sebelum, tiba, pk=None, dari=None, adegan=None, **o):
    G = jalan(k, TI.get({'solo': 'thooyib'}.get(sebelum, sebelum))); a = tt(sebelum, lepas(sebelum)); b = tt(adegan or k, tiba); J = jalur(G)[1]; pk = pk or max(1.6, min(95, J / ((b - a) * .60))); terbang(G, a, b, dari or DP, DP, pk, **o); return b

# ---------------------------------------------------------------- isi adegan
def pil(teks, warna, t): return dict(teks=teks, warna=warna, pemicu=t)
def layar(n, t, d, pin=None, kr=None, **k): return dict(kuat=k.pop('kuat', .75), jenis='layar', gambar=foto(n), pemicu=round(t, 2), durasi=round(d, 2), kredit=kr, **(dict(penanda=pin) if pin else {}), **k)
def info(t, sampai, **k): return dict(pemicu=round(t, 2), durasi=round(sampai - t, 2), y=k.pop('y', 965), cap_y=-34, cepat=k.pop('cepat', 1.8), masuk='samping', **k)
def stiker(teks, t, d, **k): return dict(jenis='stiker', teks=teks, pemicu=round(t, 2), durasi=round(d, 2), **k)
def G_(k, t, **o): return dict(penanda=NM.get(k, k), pemicu=round(t, 2), **o)
peta = lambda p, *g: dict(lon=p[0], lat=p[1], zoom=15, gumpalan=list(g))

# 0 hook: Monas, durian anyep
tb, ty = tk('hook', 'dibuka', 1.75), tk('hook', 'anyep', 2.35); PINA['MONAS']['durian'] = dict(jenis='anyep', jari_m=62, belah=round(max(.35, tb - .75), 2)); s('hook').update(peta=peta(TI['monas'], G_('MONAS', .45, label=False)), judul='DURIAN MAHAL', judul_y=330, judul_pemicu=0.0,
  popup=[stiker('ANYEP?!', ty, l('hook') - ty - .55, x=540, y=1190, fs=92, warna='merah', rot=-.06)])
kunci(0, TI['monas'], 1.15, 64, -34, off=-.06); putar(tt('hook', l('hook') - .80), TI['monas'], 26, d=.70, m=61, off=-.06, ease='outCubic')
# 1 janji: naik ke angkasa, 14 pin berjatuhan
JAWA = (109.95, -7.27); s('janji').update(judul='14 TOKO DURIAN PREMIUM', judul_y=330, judul_pemicu=tk('janji', 'empat', .7), peta=peta(JAWA, *[G_(k, 2.1 + .15 * j, label=False) for j, k in enumerate(['kenji', 'duree', 'garasi', 'excellence', 'collector', 'bawor', 'dking', 'bronjong', 'balijogja', 'semarang', 'kenzo', 'thooyib', 'tom', 'nyidam'])]), pil=[pil('SE-PULAU JAWA', 'oranye', 'Pulau')])
terbang([TI['monas'], JAWA], tt('hook', l('hook') - .80), tt('janji', 3.1), .70, 1780, None, a1=-62, m0=61, m1=24, off0=-.06, off1=0, garis=False, putar=60); kunci(ujung('janji', 0), (109.9, -7.27), 1690, 26, ARAH['v'] + 5, 'inOutSine')
# 2 alasan: bukti garansi, kamera hanyut ke timur
d2 = l('alasan'); s('alasan').update(judul='KENAPA LEBIH AMAN?', judul_y=330, judul_pemicu=.1, peta=peta(JAWA), popup=[dict(jenis='kipas', pemicu=.3, durasi=round(lepas('alasan') - .25, 2), y=790, catatan='FOTO: DUREE · NEZA094 · DUREN KENJI (YOUTUBE)', isi=[dict(gambar=foto('duree1'), judul='DIPILIHKAN', sub='sesuai seleramu', warna='biru', fokus=[.5, .55], pemicu=tk('alasan', 'memilihkan', 1.2)), dict(gambar=foto('nyidam1'), judul='BISA DITUKAR', sub='kalau tidak enak', warna='oranye', fokus=[.5, .6], pemicu=tk('alasan', 'juga', 2.8), cap='GANTI!'), dict(gambar=foto('kenji1'), judul='UANG KEMBALI', sub='ada yang berani garansi', warna='hijau', fokus=[.5, .5], pemicu=tk('alasan', 'kalau', 3.7), cap='100%')])])
kunci(tt('alasan', lepas('alasan')), (111.6, -7.3), 1050, 30, ARAH['v'] + 8, 'inOutSine')
# 3 Nyidam Duren
def mendarat(k, tiba, adegan=None): PINA[NM[k]]['durian'] = dict(jenis=PN[k][3], jari_m=50, belah=.60, t=round(tt(adegan or k, tiba + .15), 3)); return G_(k, tiba + .15, label=False)
a, b = 2.35, l('nyidam'); terbang([(111.6, -7.3), TI['nyidam']], tt('alasan', lepas('alasan')), tt('nyidam', a), 1050, DP, None, a1=-20, m0=30, off0=0, garis=False)
tc = tk('nyidam', 'cicipnya', 3.4); s('nyidam').update(judul='NYIDAM DUREN', judul_pemicu=a - .2, pil=[pil('MULYOSARI · SURABAYA', 'oranye', 'Surabaya,')], peta=peta(TI['nyidam'], mendarat('nyidam', a)), popup=[layar('nyidam1', max(tc, a + 1.55), 2.0, NM['nyidam'], 'Foto: YouTube Neza094', fokus=[.5, .5]), stiker('DITUKAR!', tk('nyidam', 'ditukar', 7.4) - .1, 1.0, x=835, y=905, fs=48, warna='hijau', rot=.08)],
  info=[info(max(tc, a + 1.55) + 2.0, lepas('nyidam') + .05, nama='Nyidam Duren', lokasi='Mulyosari, ada juga cabang Darmo', warna='oranye', rating=4.8, ulasan=1300, foto=foto('nyidam2'), kredit='NYIDAM DUREN', baris=[dict(ikon='jam', teks='09.00–23.50'), dict(ikon='cek', teks='Cicip satu biji')])]); putar(tt('nyidam', lepas('nyidam')), TI['nyidam'], 34)
# 4 Tom Durian
def toko(k, sebelum, tiba, judul, pils, foto_, info_, jarak_foto=1.45, lama=1.7, putar_=30, foto_di=None, **o):
    ke(k, sebelum, tiba, **o); T = l(k); tf = tiba + jarak_foto
    if not foto_ or foto_di:      # adegan pendek: kartu info dulu (cukup waktu membaca), foto selayar pas katanya diucapkan
        a = tiba + 1.15; b = (foto_di or lepas(k) + .05); s(k).update(judul=judul, judul_pemicu=round(max(.1, tiba - .5), 2), pil=pils, peta=peta(TI[k], mendarat(k, tiba)), info=[info(a, b - .25 if foto_ else b, nomor=None, **info_)], popup=[layar(foto_[0], b, T - .70 - b, NM[k], foto_[1])] if foto_ else []); putar(tt(k, lepas(k)), TI[k], putar_); return b
    s(k).update(judul=judul, judul_pemicu=round(max(.1, tiba - .5), 2), pil=pils, peta=peta(TI[k], mendarat(k, tiba)), popup=[layar(foto_[0], tf, lama, NM[k], foto_[1], **(foto_[2] if len(foto_) > 2 else {}))], info=[info(tf + lama, lepas(k) + .05, nomor=None, **info_)] if info_ else []); putar(tt(k, lepas(k)), TI[k], putar_); return tf + lama
toko('tom', 'nyidam', 1.5, 'TOM DURIAN', [pil('NGAGEL · SURABAYA', 'merah', 'Ngagel,')], ('tom', 'FOTO SUASANA · TOM DURIAN JAKARTA (YOUTUBE)'), dict(nama='Tom Durian Surabaya', lokasi='Ngagel Tirtosari, Wonokromo', warna='merah', rating=4.9, ulasan=125, foto=foto('tom'), kredit='SUASANA', baris=[dict(ikon='jam', teks='Buka s.d. 21.00'), dict(ikon='cek', teks='Banyak varietas')]))
# 5 Solo (lewat cepat, pin biasa + kartu)
G5 = jalan('thooyib', TI['tom']); terbang(G5, tt('tom', lepas('tom')), tt('solo', 2.1), DP, .9, 92); s('solo').update(judul='GARASI DURIAN THOOYIB', judul_pemicu=.9, pil=[pil('MOJOSONGO · SOLO', 'hijau', 'Solo,')], peta=peta(TI['thooyib'], G_('thooyib', 2.1, label=False)), info=[info(2.35, lepas('solo') + .3, nama='Garasi Durian Thooyib', lokasi='Mojosongo, Jebres, Solo', warna='hijau', rating=4.9, ulasan=87, foto=foto('solo'), kredit='KOTA SOLO', baris=[dict(ikon='jam', teks='07.00–23.00'), dict(ikon='pin', teks='Titik perkiraan')])]); putar(tt('solo', lepas('solo')), TI['thooyib'], 14, d=.82)
PINA[NM['thooyib']]['durian'] = dict(jenis='musangking', jari_m=46, belah=.5, t=round(tt('solo', 2.1), 3))
# 6 Semarang, 7 Kenzo
G6 = jalan('semarang', TI['thooyib']); terbang(G6, tt('solo', lepas('solo')), tt('semarang', 2.0), .82, DP, 46); T = l('semarang'); s('semarang').update(judul='PASAR DURIAN', judul_pemicu=1.4, pil=[pil('JALAN PEMUDA · SEMARANG', 'emas', 'Jalan')], peta=peta(TI['semarang'], mendarat('semarang', 2.0)), popup=[layar('pasar2', 3.45, 1.7, NM['semarang'], 'Foto: YouTube Agus Sanifin', utuh=True)], info=[info(5.15, lepas('semarang') + .05, nama='Pasar Durian Official', lokasi='Jl. Pemuda No. 11, Semarang', warna='emas', rating=4.7, ulasan=358, foto=foto('pasar2'), kredit='YOUTUBE', baris=[dict(ikon='jam', teks='11.00–23.00'), dict(ikon='uang', teks='Bisa debit')])]); putar(tt('semarang', lepas('semarang')), TI['semarang'], -30)
toko('kenzo', 'semarang', 1.9, 'DURIAN KENZO', [pil('JALAN JOGJA-SOLO · KLATEN', 'hijau', 'Klaten,')], None, dict(nama='Durian Kenzo', lokasi='Belang Wetan, Klaten Utara', warna='hijau', rating=4.7, ulasan=138, foto=foto('kenzo'), kredit='SIDETOSIDE', baris=[dict(ikon='jam', teks='10.00–21.00'), dict(ikon='cek', teks='Ada kopi durian')]), putar_=30); s('kenzo')['popup'].append(stiker('KOPI DURIAN!', tk('kenzo', 'kopi', 5.2) - .1, 1.0, x=800, y=880, fs=44, warna='oranye', rot=.08))
# 8 Jogja: Bronjong, lalu naik memperlihatkan tiga pin
ke('bronjong', 'kenzo', 1.8, adegan='jogja'); T = l('jogja'); tq = tk('jogja', 'terus', 5.2)
def papan(judul, warna, isi, t, d, kr=None): return dict(jenis='kilat', kredit=kr, pemicu=round(t, 2), durasi=round(d, 2), y=1010, tinggi_baris=104, judul=judul, warna=warna, ikon='pin', isi=isi)
def br(nama, lokasi, warna, pemicu, rating, ulasan, jam, f=None): return dict(nama=nama, lokasi=lokasi, warna=warna, pemicu=pemicu, rating=rating, ulasan=ulasan, jam=jam, **(dict(gambar=foto(f)) if f else {}))
PUSAT = {}
def tiga(k, titik, tiba, tq, pusat, jauh, arah, judul, pils, foto_, papan_, da, naik=-.10):      # satu kota tiga toko: mendarat di satu toko, lalu naik memperlihatkan ketiganya
    T = l(k); s(k).update(judul=judul, judul_pemicu=.3, pil=pils, peta=peta(TI[titik], mendarat(titik, tiba, k), *[G_(q, tq + .5 + .5 * j) for j, q in enumerate(papan_[1])]), popup=([layar(foto_[0], tiba + 1.4, tq - tiba - 1.75, NM[titik], foto_[1])] if tq - tiba > 2.9 else []) + [papan(papan_[0], papan_[2], papan_[3], tq - .1, lepas(k) + .25 - tq, 'Foto: YouTube Durian Excellence, Collector, EL-Durian' if k == 'bandung' else 'Foto: YouTube Bronjong Durian')])
    putar(tt(k, tq - .55), TI[titik], da); kunci(tt(k, tq + 1.25), pusat, jauh, 30, rumpang(ARAH['v'], arah), 'inOutSine', off=naik); kunci(tt(k, lepas(k)), pusat, jauh * .93, 32, ARAH['v'] + 7, 'inOutSine', off=naik); PUSAT[k] = (pusat, jauh * .93)
tiga('jogja', 'bronjong', 1.8, tq, (110.4403, -7.7835), 48, -138, 'JOGJA ADA TIGA!', [pil('MAGUWOHARJO · SLEMAN', 'oranye', 'Bronjong')], ('bronjong', 'Foto: YouTube Shorts · Bronjong Durian'), ('JOGJA', ['balijogja', 'dking'], 'oranye', [
    br('Bronjong Durian', 'Maguwoharjo, Sleman', 'oranye', round(tq, 2), 4.9, 305, '15.00–22.30', 'bronjong'), br('Durian Bali Jogja', 'Jogotirto, Berbah', 'biru', tk('jogja', 'Bali', 6.0), 4.9, 219, '07.00–21.00'), br('D-King Premium', 'Nologaten, Caturtunggal', 'ungu', tk('jogja', 'D-King', 8.0), 5.0, 21, 's.d. 18.00–21.00')]), 24, naik=-.077)
# 9 Bawor Sarno, Kemranjen
G9 = jalan('bawor', None); terbang([[110.4403, -7.7835]] + G9[len(G9) // 40:], tt('jogja', lepas('jogja')), tt('bawor', 2.1), PUSAT['jogja'][1], .80, 62, m0=32, off0=-.077, garis=True); T = l('bawor'); td = tk('bawor', 'dagingnya', 6.0)
s('bawor').update(judul='ASALNYA BHINEKA BAWOR', judul_pemicu=1.2, pil=[pil('KEMRANJEN · BANYUMAS', 'emas', 'Kemranjen,')], peta=peta(TI['bawor'], mendarat('bawor', 2.1)), popup=[layar('bawor2', 3.5, td - 3.6, NM['bawor'], 'Foto: blog resmi Sarno Ahmad Darsono'), layar('bawor1', td + .05, 2.0, NM['bawor'], 'Foto: blog resmi Sarno Ahmad Darsono', kuat=.9)],
  info=[info(td + 2.05, lepas('bawor') + .05, nama='Durian Bhineka Bawor', lokasi='Alasmalang, Kemranjen', warna='emas', rating=4.3, ulasan=793, foto=foto('bawor1'), kredit='BLOG SARNO', baris=[dict(ikon='jam', teks='08.00–20.00'), dict(ikon='pin', teks='Titik perkiraan')])]); PINA[NM['bawor']]['durian'].update(jari_m=46); putar(tt('bawor', lepas('bawor')), TI['bawor'], 40, d=.70)
# 10 Bandung
ke('excellence', 'bawor', 2.0, adegan='bandung', pk=92); tq = tk('bandung', 'collector', 4.7)
tiga('bandung', 'excellence', 2.0, tq, (107.6310, -6.9002), 31, 31, 'BANDUNG JUGA TIGA!', [pil('SUPRATMAN · BANDUNG', 'hijau', 'Supratman,')], ('exc1', 'Foto: YouTube Durian Excellence Bandung'), ('BANDUNG', ['collector', 'garasi'], 'hijau', [
    br('Durian Excellence', 'Jl. Supratman No. 76', 'hijau', round(tq, 2), 4.8, 659, 's.d. 21.00–22.00', 'exc1'), br('Collector Durian', 'Cibodas Raya, Antapani', 'biru', round(tq + .35, 2), 4.8, 348, '08.00–21.00', 'coll'), br('Garasi Durian', 'Setiabudi, Cidadap', 'pink', tk('bandung', 'Garasi', 6.4), 4.9, 189, 's.d. 00.00', 'garasi')]), 22)
# 11 Duree, 12 Kenji
G11 = jalan('duree', None); terbang([[107.6310, -6.9002]] + G11[len(G11) // 40:], tt('bandung', lepas('bandung')), tt('duree', 2.2), PUSAT['bandung'][1], DP, 66, m0=32, off0=-.10); T = l('duree'); ta = tk('duree', 'punya', 4.4)
s('duree').update(judul='DUREE', judul_pemicu=1.5, pil=[pil('PIK · JAKARTA UTARA', 'emas', 'PIK'), pil('CABANG GADING SERPONG · 4,9', 'emas', 'Gading')], peta=peta(TI['duree'], mendarat('duree', 2.2)), popup=[layar('duree1', 3.6, 2.2, NM['duree'], 'Foto: YouTube Duree Official'), stiker('GANTI 1:1!', tk('duree', 'ganti', 5.0), 1.5, x=790, y=1010, fs=56, warna='merah', rot=.08)],
  info=[info(6.6, lepas('duree') + .05, nama='Duree PIK', lokasi='Soho Rodeo Drive, Jakarta Utara', warna='emas', rating=4.6, ulasan=245, foto=foto('duree1'), kredit='DUREE', cap='1 : 1', baris=[dict(ikon='jam', teks='11.00–23.00'), dict(ikon='cek', teks='Ganti 1 : 1')])]); putar(tt('duree', lepas('duree')), TI['duree'], 36)
toko('kenji', 'duree', 1.6, 'DUREN KENJI', [pil('TANAH TINGGI · KOTA TANGERANG', 'hijau', 'Kota')], None, dict(nama='Duren Kenji', lokasi='Jl. Jend. Sudirman, Tangerang', warna='hijau', rating=4.7, ulasan=379, foto=foto('kenji1'), kredit='DUREN KENJI', baris=[dict(ikon='jam', teks='10.00–21.00'), dict(ikon='jam', teks='Jumat dari 13.00')]), putar_=26)
# 13 ragam: empat foto hidup
T = l('ragam'); R = [('mk', 'MUSANG KING', 'Musang', 'emas', 'MANIS · PAHITNYA NENDANG', 'Foto: Johor Kaki'), ('bt', 'BLACK THORN', 'Black', 'oranye', 'CREAMY · PAHITNYA TIPIS', 'Foto: Johor Kaki'), ('bw', 'BAWOR', 'Bawor', 'merah', 'TEBAL · LEGIT', 'Foto: blog resmi Sarno Ahmad Darsono'), ('mt', 'MONTONG', 'Kalau', 'hijau', 'NYARIS TANPA PAHIT', 'Foto: Year of the Durian')]; W = [tk('ragam', q[2], 1.8 + 2.7 * i) for i, q in enumerate(R)] + [T - .15]
s('ragam').update(judul=None, peta=peta(TI['kenji']), pil=[pil(q[4], q[3], round(W[i] + .12, 2)) for i, q in enumerate(R)], popup=[p for i, q in enumerate(R) for p in (layar(q[0], W[i] - .30, W[i + 1] - W[i] + .42, None, q[5], x=540, y=960, warna=q[3], kuat=1.0, gerak=[1 if i % 2 else -1, .4]), dict(jenis='judul', teks=q[1], pemicu=round(W[i] + .05, 2), durasi=round(W[i + 1] - W[i] - .12, 2), y=400))])
putar(ujung('ragam', -.3), TI['kenji'], -25)
# 14 tips
s('tips').update(judul='BIAR NGGAK ZONK', judul_pemicu=.1, peta=peta(TI['kenji']), popup=[dict(jenis='cek', pemicu=.3, durasi=round(l('tips') - .8, 2), y=935, tinggi_foto=250, judul='URUTANNYA BEGINI', kredit='Foto: YouTube Durian Excellence Bandung', gambar=foto('exc2'), fokus=[.5, .70], warna='hijau', isi=[dict(teks='Tanya garansinya', pemicu='garansinya.'), dict(teks='Minta cicip dulu', pemicu='cicip,'), dict(teks='Tanya harga per kilo', pemicu='harga'), dict(teks='Baru bayar', pemicu='kaget.')])]); putar(tt('tips', lepas('tips')), TI['kenji'], -20)
# 15 penutup: kembali ke angkasa
tq = tk('penutup', 'tulis', 5.4); terbang([TI['kenji'], JAWA], tt('tips', lepas('tips')), tt('penutup', 3.0), DP, 1760, None, a1=-62, m1=24, off1=0, garis=False, putar=80); kunci(ujung('penutup', 2.9), (109.9, -7.27), 1600, 27, ARAH['v'] + 14, 'inOutSine')
s('penutup').update(judul='KAMU TIM MANA?', judul_y=300, judul_pemicu=.2, pil=[pil('TULIS DI KOMENTAR YA!', 'oranye', 'Tulis')], peta=peta(JAWA), popup=[dict(jenis='kipas', pemicu=.35, durasi=round(tq - .3, 2), y=930, lebar=230, isi=[dict(gambar=foto(q[0]), judul=j, sub=u, warna=q[3], fokus=[.5, .55], pemicu=tk('penutup', w, 1.2 + i)) for i, (q, j, u, w) in enumerate(zip(R, ('MUSANG KING', 'BLACK THORN', 'BAWOR', 'MONTONG'), ('manis, pahitnya nendang', 'creamy, pahitnya tipis', 'tebal dan legit', 'nyaris tanpa pahit'), ('Musang', 'Black', 'Bawor', 'Montong')))]), dict(jenis='hujan', pemicu=round(tq + .4, 2), durasi=2.4, n=28)])
print('arah', [(k, round(next((q['arah'] for q in KAM if q['t'] >= T0[NO[k]]), 0))) for k in NO])
for q in KAM:
    a = max(i for i in range(len(L)) if T0[i] <= q['t'] + 1e-6 or i == 0); t_ = q.pop('t'); S[a].setdefault('kamera3d', []).append(dict(pemicu=round(t_ - T0[a], 3), **q))
for k in ('alasan', 'nyidam', 'tom', 'solo', 'semarang', 'kenzo', 'jogja', 'bawor', 'bandung', 'duree', 'kenji', 'tips'): s(k)['judul_sampai'] = round(lepas(k) + .45, 3)      # judul & pil selesai begitu kamera berangkat
for a in S:
    a['pil'] = [p for p in a['pil'] if p]
    for q in a.get('popup', []) + a.get('info', []):
        for k in [k for k, v in q.items() if v is None]: q.pop(k)
G3 = dict(acuan='jelajah_popup', mode='siang', cahaya='bersih', relief=1.35, neon=False, pohon=False, bangunan=False, pembuka='biasa', langsung=True, foto_hidup=True, kaca=True, tilt_shift=0, awan_pembuka=0, blur_gerak=.05, terang=1.24, jenuh=1.24, awan_bumi=.62, hangat=.08, vinyet=.30, kilat_transisi=0, riak_skala=.02, bulatan=0, pin_min=.002, pin_maks=100, pin_skala=.64, guncang=.35, awan3d=True, subtitle_rapi=True, label_gelap=True, pin_jatuh=6, pin_lembut=dict(dekat=2.6, jauh=22))
INTRO = dict(adegan=1, mundur=.15, judul='14 TOKO DURIAN PREMIUM!', teks='Cari durian premium?|Ini empat belas toko|di Pulau Jawa!', transisi='lingkaran', transisi_detik=.7, pusat='PASAR DURIAN', warna='#ffd23f', mbps=20)
SB = dict(intro=INTRO, judul_video='14 Toko Durian Premium se-Jawa', kredit='Citra: Esri · Bangunan: Overture, Google Open Buildings · © OpenStreetMap · Rating: Google Maps, Des 2026', label_wilayah='', kata_kunci=['durian', 'premium', 'Jawa', 'anyep', 'zonk', 'Surabaya', 'Nyidam', 'Duren', 'ditukar', 'Tom', 'Ngagel', 'Solo', 'Thooyib', 'Semarang', 'Pasar', 'Pemuda', 'Klaten', 'Kenzo', 'kopi', 'Jogja', 'Bronjong', 'Bali', 'Berbah', 'D-King', 'Nologaten', 'Kemranjen', 'Banyumas', 'Sarno', 'Bawor', 'Bandung', 'Excellence', 'Supratman', 'Collector', 'Antapani', 'Garasi', 'Setiabudi', 'Jakarta', 'Tangerang', 'Duree', 'PIK', 'Serpong', 'Kenji', 'Musang', 'King', 'Black', 'Thorn', 'Montong', 'cicip', 'garansinya'],
  jeda_antar_adegan=JEDA, peta=dict(bumi=dict(zoom_umum=16, zoom_min=5, tinggi_awan_km=3.2, tengara=[dict(jenis='monas', lonlat=[106.82715, -6.17539], bersih_m=75)]), kamera=dict(lon=TT['pusat'][0], lat=TT['pusat'][1], zoom=6), penanda=PINA, rute=RUTE, model=[]), **{'3d': G3}, adegan=S)
json.dump(SB, open('storyboard.json', 'w'), ensure_ascii=False, indent=1); print('adegan', len(S), 'durasi', round(sum(L), 1), 'kata terukur' if KATA else 'perkiraan', 'kunci kamera', len(KAM) if KAM else sum(len(a.get('kamera3d', [])) for a in S))
