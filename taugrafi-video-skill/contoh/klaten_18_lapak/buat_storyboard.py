"""Penyusun storyboard.json 18 Lapak Durian Klaten (gaya Jelajah Popup). Jalankan: python3 buat_sb.py"""
import json, wave, os, math
VO = json.load(open('scenes_vo.json')); JEDA = 0.5; NO = {k: i for i, (k, _) in enumerate(VO)}
def dur(i, k): w = wave.open(f'vo/{i}_{k}.wav'); return w.getnframes() / w.getframerate()
KATA = json.load(open('kata.json')) if os.path.exists('kata.json') else {}
def tk(a, kata, bawaan, n=0):       # detik kata di dalam adegan (terukur), atau perkiraan
    c = [t for w, t in KATA.get(str(NO[a]), []) if w.lower().strip('.,?!') == kata.lower()]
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
A = jarang(garis('osrm_1.json'), 900); JL = {k: jarang(garis(f'osrm_{k}.json'), 520) for k in ('dalmi', 'pasar', 'aris', 'wahyu', 'wur', 'kenzo', 'ponggok')}
S1 = json.load(open('singgah.json'))
UT = [('1 · ROSYID', S1['rosyid'], 'merah'), ('2 · MBOK DALMI', S1['dalmi'], 'ungu'), ('3 · PASAR DURIAN KEMBANG', S1['pasar'], 'oranye'), ('4 · OMAH DURIAN ARIS', S1['aris'], 'hijau'),
      ('5 · WAHYU DURIAN', S1['wahyu'], 'biru'), ('6 · MBAK WUR', S1['wur'], 'pink'), ('7 · DURIAN KENZO', S1['kenzo'], 'emas')]
LAIN = [('BU SOGIRAH', [110.554953, -7.648413]), ('JACK DURIAN', [110.554859, -7.662288]), ('PAK SEHONO', [110.553018, -7.63421]), ('PAK KEBO', [110.561203, -7.652963]), ('RIDHO DURIAN', [110.561328, -7.658387]),
        ('BU SUNARNI', [110.545672, -7.659412]), ('DURIAN RARA', [110.523416, -7.643038]), ('MBAK YANI', [110.52771, -7.658146]), ('LK DURIAN', [110.5395, -7.664]), ('MAS WIJI', [110.511641, -7.658012]), ('BOBY DUREN', [110.611516, -7.715338])]
PIN = {n: (p, w) for n, p, w in UT}; PIN.update({n: (p, 'hijau' if i < 5 else 'ungu' if i < 10 else 'merah') for i, (n, p) in enumerate(LAIN)})
PIN.update({'TUGU JOGJA': ([110.367071, -7.782909], 'merah'), 'PRAMBANAN': ([110.4915, -7.7552], 'biru'), 'UMBUL PONGGOK': (S1['ponggok'], 'tosca')})
P7 = [n for n, _, _ in UT]; TENGAH = (110.565, -7.672); JAT = (110.5585, -7.6530)
S = [dict(vo=vo, wav=f'vo/{i}_{k}.wav', kartu=None, radar=False) for i, (k, vo) in enumerate(VO)]; L = [dur(i, k) + JEDA for i, (k, _) in enumerate(VO)]
s = lambda k: S[NO[k]]; l = lambda k: L[NO[k]]
foto = lambda n: f'foto/{n}.jpg'
T0 = [.5]; [T0.append(T0[-1] + x) for x in L]           # awal tiap adegan pada garis waktu video
KAM = []                                                # semua kunci kamera (detik video), dibagi ke adegan di akhir
DP, MP, OP = 1.7, 50, -.07                              # bidikan "pas" di pin: jarak km, miring, geser pin ke atas kartu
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
def terbang(G, t0, t1, d0, d1, puncak, a1=None, m0=MP, m1=MP, off0=OP, off1=OP, putar=45, turun=.7):
    """susuri G dari t0 ke t1 (detik video): naik sedikit di tengah, arah mengikuti perjalanan, tiba tepat di d1"""
    H = halus(G, len(G) // 9); a0 = ARAH['v']; tgh = batasi(a0, bidik(G[0], G[-1]), putar); a1 = tgh if a1 is None else rumpang(tgh, a1); n = max(8, round((t1 - t0) / .12))
    for i in range(n + 1):
        w = i / n; u = ios(w); d = math.exp(lem(math.log(d0), math.log(d1), hl(w)) + math.log(puncak / math.sqrt(d0 * d1)) * math.sin(math.pi * w) ** 1.5) if puncak else math.exp(lem(math.log(d0), math.log(d1), hl((w - turun) / (1 - turun))))
        kunci(t0 + (t1 - t0) * w, di(H, u), d, lem(m0, m1, hl(w)) , lem(a0, tgh, hl(w / .85)) + lem(0, a1 - tgh, hl((w - .3) / .7)), off=lem(off0, off1, hl(w)))
def putar(t1, p, da, d=DP, m=MP, off=OP, ease='inOutSine'):   # zoom terkunci, kamera hanya berputar pelan mengitari pin
    kunci(t1, p, d, m, ARAH['v'] + da, ease, off)
def layar(n, t, d, pin=None, kr=None, **k): return dict(jenis='layar', gambar=foto(n), pemicu=round(t, 2), durasi=round(d, 2), penanda=pin, kredit=kr, **k)
def info(t, sampai, **k): return dict(pemicu=round(t, 2), durasi=round(sampai - t, 2), y=940, cap_y=-34, **k)
def stiker(teks, t, d, **k): return dict(jenis='stiker', teks=teks, pemicu=round(t, 2), durasi=round(d, 2), **k)
pil = lambda teks, warna, t: dict(teks=teks, warna=warna, pemicu=t)
G = lambda pin, t, **k: dict(penanda=pin, pemicu=round(t, 2), **k)
peta = lambda p, z=15, *g: dict(lon=p[0], lat=p[1], zoom=z, gumpalan=list(g))
RUTE = []
def jalan(k, t0, t1):                                   # garis jalan digambar bersamaan dengan kamera
    a = max(i for i in range(len(L)) if T0[i] <= t0 + 1e-6); RUTE.append(dict(titik=JL[k], warna='#fff06a', terang=4.0, lebar=10, naik=.06, kepala_naik=.06, adegan=a, pemicu=round(t0 - T0[a], 3), durasi=round(t1 - t0, 3)))
BERANGKAT = 1.2                                          # kamera mulai berangkat sekian detik sebelum adegan sebelumnya selesai
def tiba(k): S_ = panjang(JL[k]); return max(2.1, min(4.0, 1.75 + .21 * S_)), max(2.1, min(4.3, 1.6 + .28 * S_))

# ---------------- pembuka
t1, t2 = tk('hook', 'sepuluh', 1.9), tk('hook', 'dua', 3.0)
s('hook').update(radar=True, wilayah_pemicu=.9, label_wilayah_pemicu=2.0, judul='DURIAN KLATEN', judul_pemicu=0.0, pil=[], peta=peta(JAT, 15),
  popup=[dict(jenis='belah', gambar=foto('jumbo'), pemicu=-.5, iris=1.0, sudut=-24, tengah=.5, fokus=[.47, .46], zoom=1.0),
         stiker('10 RIBU?', t1, t2 - t1 + .1, x=300, y=900, fs=62, warna='hijau', rot=-.1), stiker('200 RIBU?!', t2, l('hook') - t2 - .1, x=740, y=1060, fs=66, warna='merah', rot=.08), dict(jenis='hujan', pemicu=round(t2 - .4, 2), durasi=2.0, n=22)])
def tiga(k, ta, tb, tc, T, judul):
    return dict(jenis='kipas', pemicu=.35, durasi=round(T, 2), y=930, catatan='FOTO: YOUTUBE INFO BUDHE · SOLOPOS · DETIKFINANCE', isi=[
        dict(gambar=foto('pasar4'), judul=judul[0], sub='pagi-pagi di lereng Merapi', warna='oranye', fokus=[.5, .55], pemicu=ta, cap='RAMAI!'), dict(gambar=foto('wur'), judul=judul[1], sub='lesehan di Jatinom', warna='hijau', fokus=[.22, .62], pemicu=tb, cap='SANTAI!'),
        dict(gambar=foto('kota'), judul=judul[2], sub='tinggal parkir, langsung makan', warna='emas', fokus=[.72, .5], pemicu=tc, cap='PRAKTIS!')])
s('tiga').update(judul='3 CARA MAKAN DURIAN', judul_pemicu=.1, pil=[], peta=peta(JAT, 14),
  
  popup=[tiga('tiga', tk('tiga', 'berburu', 3.4), tk('tiga', 'nongkrong', 6.0), tk('tiga', 'tinggal', 8.2), l('tiga') - .9, ('PASAR', 'KAMPUNG', 'PINGGIR JALAN'))])
# ---------------- peta 18 lapak (dipakai juga sebagai intro)
urut = [P7[0], 'BOBY DUREN', P7[6], 'LK DURIAN', 'BU SUNARNI', P7[2], 'MAS WIJI', P7[1], 'MBAK YANI', 'DURIAN RARA', 'JACK DURIAN', P7[5], 'RIDHO DURIAN', P7[4], 'PAK KEBO', 'BU SOGIRAH', 'PAK SEHONO', P7[3]]
assert len(urut) == 18 == len(set(urut))
IK = dict(zip(P7, [('jogonalan', -150, 40), ('dalmi2', -215, -120), ('pasar4', -240, 120), ('panjat', 200, -190), ('wahyumeja', 260, -20), ('wur', 235, 170), ('kenzo', 160, 40)])); IKK = json.load(open('ikhtisar.json'))
s('ikhtisar').update(judul='18 LAPAK DURIAN', judul_y=300, judul_pemicu=.1, pil=[], peta=peta(TENGAH, 13, *[G(p, .1 + .15 * j, label=False) for j, p in enumerate(urut)]),
  
  popup=[dict(jenis='gelembung', gambar=foto(IK[p][0]), penanda=p, pemicu=round(.5 + .15 * urut.index(p), 2), durasi=round(l('ikhtisar') - .15 - (.5 + .15 * urut.index(p)), 2), dx=IK[p][1], dy=IK[p][2], r=80, warna=PIN[p][1], nomor=int(p[0])) for p in P7])
# ---------------- rute dari Jogja
t0, tp, ts = tk('rute', 'jogja', .4), tk('rute', 'prambanan', 3.4), tk('rute', 'jogonalan', 5.0); T = l('rute')
RUTE.append(dict(titik=A, warna='#fff06a', terang=4.0, lebar=10, naik=.06, kepala_naik=.06, adegan=NO['rute'], pemicu=.8, durasi=5.5))
s('rute').update(judul='LEWAT MANA?', judul_pemicu=.2, pil=[pil('JL. JOGJA-SOLO · LURUS TERUS', 'biru', 'lurus'), pil('LEWAT PRAMBANAN', 'hijau', round(tp + .5, 2)), pil('±24 KM DARI TUGU JOGJA', 'emas', 5.5)], peta=peta((110.46, -7.76), 12, G('TUGU JOGJA', .55), G('PRAMBANAN', tp + .2), G(P7[0], 5.5)), 
  popup=[stiker('SAMPAI!', 6.3, T - 6.4, x=800, y=1050, warna='merah', rot=.08)])
# ---------------- tujuh lapak utama
TB = lambda k: tiba(k)[0] - BERANGKAT                  # kamera tiba sekian detik sesudah adegan mulai
def tempat(k, no, judul, pils, t_in, kartu, popup=(), fo=None, dari=None):
    pin = P7[no - 1]; T = l(k)
    s(k).update(judul=judul, judul_pemicu=.2, pil=pils, peta=peta(PIN[pin][0], 15, G(pin, TB(dari) - .3 if dari else .3)),  popup=list(popup),
      info=[info(t_in, T - (.35 if k == 'kenzo' else .95), nomor=no, warna=PIN[pin][1], **kartu)])
    if fo: s(k)['foto'] = [fo]
P = P7
tempat('rosyid', 1, 'ROSYID DURIAN', [pil('PRAWATAN · JOGONALAN', 'merah', 'Rosyid')], 3.6, dict(nama='Rosyid Durian Klaten', lokasi='Talun, Prawatan, Jogonalan', rating=4.6, ulasan=118, foto=foto('jogonalan'), kredit='FOTO SUASANA', cap='SAMPAI MALAM', baris=[dict(ikon='jam', teks='09.00–22.00'), dict(ikon='cek', teks='Parkir gratis')]),
  [layar('jogonalan', .95, 2.4, P[0], 'FOTO SUASANA · KEBUN DURIAN JOGONALAN · KOMPAS.COM', fokus=[.55, .55], geser=.3)])
tu = tk('dalmi', 'tapi', 6.6)
tempat('dalmi', 2, 'MBOK DALMI', [pil('LOGEDE · KARANGNONGKO', 'ungu', 'Karangnongko.')], 5.75, dict(nama='Mbok Dalmi Raja Durian', lokasi='Logede, Karangnongko', rating=4.8, ulasan=111, foto=foto('dalmi2'), kredit='NASIRULLAHSITAM.COM', cap='TUNAI!', baris=[dict(ikon='uang', teks='Tunai saja'), dict(ikon='pohon', teks='Punya kebun sendiri')]),
  fo=dict(gambar=foto('dalmi1'), pemicu=3.1, judul='RUMAH MBOK DALMI', kredit='NASIRULLAHSITAM.COM', y=780, durasi=2.6, sisi=1), dari='dalmi')
tk1 = tk('pasar', 'namanya', 4.6)
tempat('pasar', 3, 'PASAR DURIAN KEMBANG', [pil('SEBELAH PASAR KEMBANG · KEMALANG', 'oranye', 'Pasar')], 7.0, dict(nama='Pasar Durian Kembang', lokasi='Dusun Tempel, Kemalang', rating=4.3, ulasan=452, foto=foto('pasar3'), kredit='MARIMENYERU.COM', cap='MULAI SUBUH', baris=[dict(ikon='jam', teks='05.00–18.00'), dict(ikon='uang', teks='±Rp15–200 ribu')]),
  [layar('pasar4', 1.9, 2.3, P[2], 'Foto: YouTube Info Budhe', fokus=[.45, .6]), layar('pasar1', tk1 + .1, 6.95 - tk1 - .1, P[2], 'Foto: Tribun Jogja via Kompas.com', fokus=[.62, .55], geser=.25)], dari='pasar')
ta = tk('aris', 'yang', 3.6)
tempat('aris', 4, 'OMAH DURIAN ARIS', [pil('BENGKING · JATINOM', 'hijau', 'Jatinom.'), pil('ULASAN TERBANYAK DI JATINOM', 'hijau', round(ta + .3, 2))], 5.6, dict(nama='Omah Durian Aris', lokasi='Kijon, Bengking, Jatinom', rating=4.6, ulasan=174, foto=foto('jalan2025'), kredit='FOTO SUASANA', cap='24 JAM!', baris=[dict(ikon='jam', teks='Buka 24 jam'), dict(ikon='uang', teks='Tunai saja')]),
  [layar('jalan2025', 3.1, 2.4, P[3], 'FOTO SUASANA · LAPAK DURIAN JATINOM · RADAR SOLO', fokus=[.3, .55], geser=.25)], dari='aris')
tr, tt = tk('wahyu', 'rasanya', 4.6), tk('wahyu', 'kalau', 9.0)
tempat('wahyu', 5, 'WAHYU DURIAN', [pil('DESA RANDULANANG', 'biru', 'Randulanang,')], tr + 1.95, dict(nama='Wahyu Durian Randulanang', lokasi='Dukuh, Randulanang', rating=4.9, ulasan=48, foto=foto('wahyu'), kredit='RADAR SOLO', cap='4,9!', baris=[dict(ikon='uang', teks='Rp35 rb+ (2026)'), dict(ikon='cek', teks='Manis-pahit')]),
  [layar('wahyumeja', 2.0, tr - 2.05, P[4], 'Foto: Radar Solo · Randulanang', fokus=[.72, .6]), layar('dagingfest', tr + .05, 1.85, P[4], 'Foto: NET. Biro Yogyakarta · Randulanang', fokus=[.87, .5]), stiker('BISA TUKAR!', tt + .3, l('wahyu') - tt - .7, x=880, y=1300, fs=40, warna='hijau', rot=.08)], dari='wahyu')
# Mbak Wur: foto lapak, lalu adu 10 ribu lawan 50 ribu
w0, w1, w2 = tk('wur', 'sepuluh', 2.6), tk('wur', 'lima', 6.0), tk('wur', 'boleh', 7.0); T = l('wur')
s('wur').update(judul='MBAK WUR', judul_pemicu=.2, pil=[pil('SELATAN LAPANGAN RANDULANANG', 'pink', .9), pil('HARGA DESEMBER 2025 · BISA BERUBAH', 'emas', round(w1, 2))], peta=peta(PIN[P[5]][0], 15, G(P[5], TB('wur') - .3)), 
  popup=[layar('wur', .95, w0 - 1.05, P[5], 'Foto: Solopos via Harian Jogja', utuh=True), dict(jenis='duel', pemicu=round(w0 - .1, 2), durasi=round(T - w0 - .3, 2), y=868, kiri=dict(gambar=foto('wurtumpuk'), judul='RP10 RIBU', sub='apa adanya', warna='hijau', fokus=[.4, .6], pemicu='sepuluh', sampai=round(w1 - .4, 2)), kanan=dict(gambar=foto('dagingfest'), judul='RP50 RIBU', sub='cicip dulu baru bayar', warna='oranye', fokus=[.87, .5], pemicu=round(w1 - .3, 2)))])
s('lotre').update(judul='AWAS ANYEP!', judul_pemicu=.1, pil=[], peta=peta(JAT, 14), 
  popup=[dict(jenis='lotre', pemicu=.4, durasi=round(l('lotre') - .8, 2), y=900, judul='DURIAN LOTRE', sub='murah boleh, tapi untung-untungan', hasil=['MANIS', 'LEGIT', 'ANYEP'], henti=['manis,', 'legit,', 'anyep.'])])
tf, T = tk('festival', 'februari', 2.7), l('festival')
s('festival').update(judul='FESTIVAL DURIAN', judul_pemicu=.2, pil=[pil('LAPANGAN MERDEKA RANDULANANG', 'pink', .6), pil('8 FEBRUARI 2026', 'emas', 'Februari')], peta=peta((110.55399, -7.660551), 15), 
  popup=[layar('fest26', .35, tf - .3, P[5], 'Foto: detikJateng · 8 Februari 2026', fokus=[.7, .5]), layar('festpaket', tf + .15, T - tf - .4, P[5], 'Foto: Pemkab Klaten via Halo Semarang · Februari 2026', utuh=True), stiker('6.000 PAKET!', tk('festival', 'enam', 3.6), 2.1, x=560, y=1075, fs=52, warna='merah', rot=-.05)])
kd = tk('kenzo', 'di', 4.6, 1)
tempat('kenzo', 7, 'DURIAN KENZO', [pil('JL. JOGJA-SOLO · KLATEN UTARA', 'emas', 'pinggir')], kd + 2.15, dict(nama='Durian Kenzo', lokasi='Belang Wetan, Klaten Utara', rating=4.7, ulasan=138, foto=foto('kenzo'), kredit='UMKM KLATEN', cap='ADA KOPINYA!', baris=[dict(ikon='jam', teks='10.00–21.00'), dict(ikon='cek', teks='Parkir luas gratis')]),
  [layar('kopi', kd + .35, 1.75, P[6], 'FOTO CONTOH · KOPI & ES DURIAN · KOMPAS.COM', utuh=True)], fo=dict(gambar=foto('kenzo'), pemicu=2.75, judul='DURIAN KENZO', kredit='UMKM KLATEN', y=780, durasi=round(kd - 2.45, 2), sisi=-1), dari='kenzo')
s('tips').update(judul='SEBELUM BERANGKAT', judul_pemicu=.1, pil=[], peta=peta(JAT, 14), 
  popup=[dict(jenis='cek', pemicu=.3, durasi=round(l('tips') - .7, 2), y=935, tinggi_foto=250, judul='BIAR NGGAK ZONK', gambar=foto('pasar1'), fokus=[.62, .5], warna='hijau', isi=[dict(teks='Bawa uang tunai', pemicu='tunai'), dict(teks='Cek status Merapi', pemicu='Merapi.'), dict(teks='Minta dicicipi dulu', pemicu='dicicipi,'), dict(teks='Sepakati harga di awal', pemicu='harganya')])])
# ---------------- daftar kilat, dua papan
def br(nama, lokasi, warna, pemicu, rating=None, ulasan=None, jam=None, f=None, fk=None):
    q = dict(nama=nama, lokasi=lokasi, warna=warna, pemicu=pemicu)
    if rating: q.update(rating=rating, ulasan=ulasan)
    if jam: q['jam'] = jam
    if f: q['gambar'] = foto(f)
    if fk: q['fokus'] = fk
    return q
tj, T = tk('kilat1', 'di', 3.0), l('kilat1')
s('kilat1').update(judul=None, pil=[], peta=peta(JAT, 14, *[G(n, tj + .2 + .25 * j, label=False) for j, (n, _) in enumerate(LAIN[:5])]), 
  popup=[layar('lapak2026', .1, tj - .15, P[5], 'FOTO SUASANA · LAPAK RANDULANANG · DETIKJATENG', fokus=[.63, .62]), dict(jenis='kilat', pemicu=round(tj - .3, 2), durasi=round(T - .3 - (tj - .3), 2), y=1000, tinggi_baris=92, judul='JATINOM', warna='hijau', isi=[
    br('Jack Durian', 'Ngargopuspito', 'hijau', 'Jack', 4.7, 33, '08.00–18.00'), br('Bu Sogirah', 'Ngargopuro', 'hijau', 'Sogirah,', 4.3, 26, '08.00–20.00'), br('Pak Sehono', 'Mojopuro, Beteng', 'hijau', 'Sehono,', 4.8, 18, 'Buka 24 jam'), br('Pak Kebo', 'Dukuh, Randulanang', 'hijau', 'Kebo,', 4.7, 14, '08.30–20.00'), br('Ridho Durian', 'Mangis Tengah', 'hijau', 'Ridho')])])
tb, T = tk('kilat2', 'terus', 6.4), l('kilat2')
s('kilat2').update(judul=None, pil=[], peta=peta((110.53, -7.655), 14, *[G(n, .3 + .3 * j, label=False) for j, (n, _) in enumerate(LAIN[5:10])], G('BOBY DUREN', tb + .9)), 
  popup=[dict(jenis='kilat', pemicu=.1, durasi=round(T - .4, 2), y=1000, tinggi_baris=88, judul='LERENG MERAPI & KOTA', warna='ungu', isi=[br('Bu Sunarni', 'Kanoman, Karangnongko', 'ungu', 'Sunarni,', 3.3, 190, 'Buka 24 jam', 'sunarni', [.5, .6]), br('Durian Rara', 'Jatisari, Logede', 'ungu', 'Rara,', 4.4, 37, '06.00–19.00'), br('Mbak Yani', 'Logede', 'ungu', 'Yani,', 4.3, 16, '06.30–23.21'),
    br('LK Durian', 'Kanoman', 'ungu', 'LK', 4.5, 8, '09.00–21.00'), br('Mas Wiji', 'Keputran, Kemalang', 'ungu', 'Wiji.', 4.5, 2, 'Buka 24 jam'), br('Boby Duren', 'Gumulan, Klaten Tengah', 'merah', 'Boby', 4.7, 78, '09.00–23.00')]), stiker('SIMPAN DULU!', T - 2.0, 1.6, x=872, y=300, fs=36, warna='kuning', rot=.07)])
# ---------------- bonus & penutup
ta, T = tk('bonus', 'airnya', 3.6), l('bonus'); PG = 'UMBUL PONGGOK'
s('bonus').update(judul='UMBUL PONGGOK', judul_pemicu=.2, pil=[pil('POLANHARJO · KLATEN', 'tosca', 'Umbul')], peta=peta(PIN[PG][0], 13, G(PG, 2.0)), 
popup=[layar('ponggok', ta + .15, 1.55, PG, 'Foto: Anton Wisuda / Mongabay Indonesia', fokus=[.6, .55], geser=.3)], info=[info(ta + 1.75, T - .25, nama='Umbul Ponggok', lokasi='Ponggok, Polanharjo', warna='tosca', rating=4.5, ulasan=23400, foto=foto('ponggokatas'), kredit='MONGABAY', baris=[dict(ikon='jam', teks='Sen–Jum 08–16'), dict(ikon='jam', teks='Sab–Min 07–17')])])
tq, T = tk('penutup', 'tulis', 4.8), l('penutup')
s('penutup').update(judul='KAMU TIM MANA?', judul_y=300, judul_pemicu=.2, pil=[pil('TULIS DI KOMENTAR YA!', 'oranye', 'Tulis')], peta=peta(TENGAH, 13), 
  popup=[tiga('penutup', tk('penutup', 'pasar', 1.4), tk('penutup', 'kampung', 2.4), tk('penutup', 'pinggir', 3.4), tq + .1, ('TIM PASAR', 'TIM KAMPUNG', 'PINGGIR JALAN')), dict(jenis='hujan', pemicu=round(tq + .6, 2), durasi=2.4, n=30)])
# ================ kamera: satu jalur menerus untuk seluruh video
tt = lambda k, x=0: T0[NO[k]] + x
ujung = lambda k, x=0: T0[NO[k]] + l(k) + x
def ikk(t, dd=0, dm=0, da=None): kunci(t, (IKK['lon'], IKK['lat']), IKK['jarak_km'] + dd, IKK['miring'] + dm, rumpang(ARAH['v'], IKK['arah']) if da is None else ARAH['v'] + da, 'inOutSine')
kunci(0, JAT, 30, 38, -200, fov=58); kunci(1.55, JAT, 2.7, 50, -18, 'inCubic', fov=64); kunci(1.85, JAT, DP, 52, 0, 'outCubic')      # terjun, mendarat dekat
putar(ujung('hook'), JAT, 28, off=0); putar(ujung('tiga', -2.4), JAT, 38, d=1.9, off=0, ease='lin')
ikk(tt('ikhtisar', .3)); ikk(ujung('ikhtisar', -.55), dd=-.8, da=4)
kunci(tt('rute', .05), A[0], 34, 34, 64, 'inOutSine'); terbang(A, tt('rute', .8), tt('rute', 6.3), 6.0, DP, None, off0=0)
kini = S1['rosyid']
def ke(k, sebelum):                                     # berputar di tempat, lalu susuri jalan ke lapak berikutnya
    global kini
    dur_, pk = tiba(k); a = ujung(sebelum, -BERANGKAT); da = batasi(ARAH['v'], bidik(kini, S1[k]), 42) - ARAH['v']; da = math.copysign(max(24, abs(da)), da or 1)
    putar(a, kini, da); terbang(JL[k], a, a + dur_, DP, DP, pk); jalan(k, a, a + dur_); kini = S1[k]
ke('dalmi', 'rosyid'); ke('pasar', 'dalmi'); ke('aris', 'pasar'); ke('wahyu', 'aris'); ke('wur', 'wahyu')
LAP = (110.55399, -7.660551); putar(ujung('wur'), kini, 34); putar(ujung('lotre', -.2), LAP, 36, off=0, ease='lin')
ke('kenzo', 'festival'); putar(ujung('kenzo'), kini, 34); putar(ujung('tips'), kini, 40, off=0, ease='lin')
KL, KM_ = (110.5575, -7.6480), (110.5270, -7.6550)       # dua gugus daftar kilat; lompatan ke KL tertutup foto selayar
putar(tt('kilat1', .6), kini, 2); kunci(tt('kilat1', 1.0), KL, 5.4, 46, rumpang(ARAH['v'], 185), off=-.2); putar(ujung('kilat1', -.7), KL, 22, d=5.0, m=47, off=-.2)
tb = tk('kilat2', 'terus', 6.4); kunci(tt('kilat2', .9), KM_, 5.2, 47, ARAH['v'], 'inOutSine', off=-.2); putar(tt('kilat2', tb - .7), KM_, -18, d=5.0, m=47, off=-.2)
lurus = lambda p, q: [[p[0] + (q[0] - p[0]) * i / 60, p[1] + (q[1] - p[1]) * i / 60] for i in range(61)]
BB, PO = PIN['BOBY DUREN'][0], PIN['UMBUL PONGGOK'][0]
terbang(lurus(KM_, BB), tt('kilat2', tb - .7), tt('kilat2', tb + 1.9), 5.0, 2.2, 6.4, m0=47, off0=-.2, off1=-.2); putar(ujung('kilat2', -1.0), BB, 12, d=2.2, off=-.2)
terbang(lurus(BB, PO), ujung('kilat2', -1.0), tt('bonus', 2.3), 2.2, DP, 5.2, off0=-.2); putar(ujung('bonus', -.9), PO, 36)
kunci(tt('penutup', .6), PO, 13, 42, batasi(ARAH['v'], IKK['arah'], 20), 'inOutSine'); kunci(tt('penutup', 2.2), TENGAH, 18, 40, batasi(ARAH['v'], IKK['arah'], 60), 'inOutSine'); tq = tk('penutup', 'tulis', 4.8); ikk(tt('penutup', tq + .6)); ikk(ujung('penutup', 2.8), dd=-2, dm=3, da=18)
for q in KAM:
    a = max(i for i in range(len(L)) if T0[i] <= q['t'] + 1e-6 or i == 0); t_ = q.pop('t'); S[a].setdefault('kamera3d', []).append(dict(pemicu=round(t_ - T0[a], 3), **q))
for a in S:
    for q in a.get('popup', []):
        for k in [k for k, v in q.items() if v is None]: q.pop(k)
RINCI = ['jalur1', 'jalur2', 'jalur3', 'randulanang', 'dalmi', 'pasar', 'aris', 'rosyid', 'kenzo', 'boby', 'ponggok']
EKSTRA = json.load(open('ekstra.json')) if os.path.exists('ekstra.json') else {}
INTRO = dict(adegan=NO['ikhtisar'], mundur=1.0, judul='BERBURU DURIAN!', teks='Mau berburu durian?|Ini delapan belas lapak|di Klaten, lengkap!', transisi='lingkaran', transisi_detik=.7, pusat=P7[4], warna='#ffd23f', mbps=14)
SB = dict(intro=INTRO, judul_video='18 Lapak Durian Klaten', kredit='Citra: Esri · Peta: © OpenStreetMap (OpenFreeMap) · Batas: BIG · Rating: Google Maps · Foto: sumber tertera',
  label_wilayah='KAB. KLATEN', kata_kunci=['durian', 'Klaten', 'Jatinom', 'Randulanang', 'Merapi', 'Prambanan', 'Jogonalan', 'Karangnongko', 'Rosyid', 'Dalmi', 'Kembang', 'Aris', 'Wahyu', 'Wur', 'Kenzo', 'lotre', 'anyep', 'legit', 'manis', 'pahit', 'cicipi', 'dicicipi', 'tunai', 'gratis', 'smoothie', 'Jack', 'Sogirah', 'Sehono', 'Kebo', 'Ridho', 'Sunarni', 'Rara', 'Yani', 'LK', 'Wiji', 'Boby', 'Ponggok'],
  jeda_antar_adegan=JEDA, peta=dict(mosaic=['mosaic_esri_z14.jpg', 'mosaic_esri_z16.jpg'], rinci=[f'rinci/{n}.jpg' for n in RINCI], jalan_putih=True, wilayah='data/kab.json', kamera=dict(lon=TENGAH[0], lat=TENGAH[1], zoom=12), penanda={k: dict(lonlat=v[0], warna=v[1], gumpal=.022) for k, v in PIN.items()}, rute=RUTE, model=[]),
  **{'3d': dict(acuan='jelajah_popup', bangunan_pusat=[110.5575, -7.6575], terjun_dari=1.5, pembuka_jauh=.12, pin_min=.005, pin_skala=.7, riak_skala=.018, tilt_shift=0, blur_gerak=.2, riak_lebar=.0005, rona_wilayah=.12, kilat_transisi=.3, pohon=False, bangunan=False, terang=1.4, **EKSTRA)}, adegan=S)
json.dump(SB, open('storyboard.json', 'w'), ensure_ascii=False, indent=1); print('adegan', len(S), 'durasi', round(sum(L), 1), 'kata terukur' if KATA else 'perkiraan')
