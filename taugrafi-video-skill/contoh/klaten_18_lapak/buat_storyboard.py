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
A = jarang(garis('osrm_1.json'), 330); JL = {k: jarang(garis(f'osrm_{k}.json'), 160) for k in ('dalmi', 'pasar', 'aris', 'wahyu', 'wur', 'kenzo', 'ponggok')}
S1 = json.load(open('singgah.json'))
UT = [('1 · ROSYID', S1['rosyid'], 'merah'), ('2 · MBOK DALMI', S1['dalmi'], 'ungu'), ('3 · PASAR DURIAN KEMBANG', S1['pasar'], 'oranye'), ('4 · OMAH DURIAN ARIS', S1['aris'], 'hijau'),
      ('5 · WAHYU DURIAN', S1['wahyu'], 'biru'), ('6 · MBAK WUR', S1['wur'], 'pink'), ('7 · DURIAN KENZO', S1['kenzo'], 'emas')]
LAIN = [('BU SOGIRAH', [110.554953, -7.648413]), ('JACK DURIAN', [110.554859, -7.662288]), ('PAK SEHONO', [110.553018, -7.63421]), ('PAK KEBO', [110.561203, -7.652963]), ('RIDHO DURIAN', [110.561328, -7.658387]),
        ('BU SUNARNI', [110.545672, -7.659412]), ('DURIAN RARA', [110.523416, -7.643038]), ('MBAK YANI', [110.52691, -7.65125]), ('LK DURIAN', [110.5395, -7.664]), ('MAS WIJI', [110.511641, -7.658012]), ('BOBY DUREN', [110.611516, -7.715338])]
PIN = {n: (p, w) for n, p, w in UT}; PIN.update({n: (p, 'hijau' if i < 5 else 'ungu' if i < 10 else 'merah') for i, (n, p) in enumerate(LAIN)})
PIN.update({'TUGU JOGJA': ([110.367071, -7.782909], 'merah'), 'PRAMBANAN': ([110.4915, -7.7552], 'biru'), 'UMBUL PONGGOK': (S1['ponggok'], 'tosca')})
P7 = [n for n, _, _ in UT]; TENGAH = (110.565, -7.672); JAT = (110.5585, -7.6530)
S = [dict(vo=vo, wav=f'vo/{i}_{k}.wav', kartu=None, radar=False) for i, (k, vo) in enumerate(VO)]; L = [dur(i, k) + JEDA for i, (k, _) in enumerate(VO)]
s = lambda k: S[NO[k]]; l = lambda k: L[NO[k]]
foto = lambda n: f'foto/{n}.jpg'
def orbit(pin, k, a0, a1, d0=4.4, d1=2.1, m0=44, m1=56, dari=None, t0=.5):
    e = dict(penanda=pin); T = l(k); K = []
    if dari:                        # terbang menyusuri jalan dari tempat sebelumnya
        G, n = JL[dari], 3
        for j in range(n):
            u = (j + 1) / (n + 1); p = di(G, ios(u)); K.append(dict(pemicu=round(.15 + u * 1.5, 2), lon=p[0], lat=p[1], jarak_km=d0 + 1.2, miring=48, arah=a0, ease='lin'))
        t0 = 1.75
    return K + [dict(pemicu=t0, jarak_km=d0, miring=m0, arah=a0, ease='inOutSine', **e), dict(pemicu=round(max(T * .52, t0 + 1.6), 2), jarak_km=round((d0 + 2 * d1) / 3, 2), miring=round((m0 + 2 * m1) / 3), arah=round((a0 + a1) / 2), ease='inOutSine', **e),
            dict(pemicu=round(T - 1.0, 2), jarak_km=d1, miring=m1, arah=a1, ease='inOutSine', **e)]
def layar(n, t, d, pin=None, kr=None, **k): return dict(jenis='layar', gambar=foto(n), pemicu=round(t, 2), durasi=round(d, 2), penanda=pin, kredit=kr, **k)
def info(t, sampai, **k): return dict(pemicu=round(t, 2), durasi=round(sampai - t, 2), y=940, cap_y=-34, **k)
def stiker(teks, t, d, **k): return dict(jenis='stiker', teks=teks, pemicu=round(t, 2), durasi=round(d, 2), **k)
pil = lambda teks, warna, t: dict(teks=teks, warna=warna, pemicu=t)
G = lambda pin, t, **k: dict(penanda=pin, pemicu=round(t, 2), **k)
peta = lambda p, z=15, *g: dict(lon=p[0], lat=p[1], zoom=z, gumpalan=list(g))
RUTE = []
def jalan(k, ad, t, d): RUTE.append(dict(titik=JL[k], warna='#fff06a', terang=4.0, lebar=10, naik=.25, adegan=NO[ad], pemicu=t, durasi=d))

# ---------------- pembuka
t1, t2 = tk('hook', 'sepuluh', 1.9), tk('hook', 'dua', 3.0)
s('hook').update(radar=True, wilayah_pemicu=.9, label_wilayah_pemicu=2.0, judul='DURIAN KLATEN', judul_pemicu=0.0, pil=[], peta=peta(JAT, 15),
  popup=[dict(jenis='belah', gambar=foto('jumbo'), pemicu=-.5, iris=1.0, sudut=-24, tengah=.5, fokus=[.47, .46], zoom=1.0),
         stiker('10 RIBU?', t1, t2 - t1 + .1, x=300, y=900, fs=62, warna='hijau', rot=-.1), stiker('200 RIBU?!', t2, l('hook') - t2 - .1, x=740, y=1060, fs=66, warna='merah', rot=.08), dict(jenis='hujan', pemicu=round(t2 - .4, 2), durasi=2.0, n=22)])
def tiga(k, ta, tb, tc, T, judul):
    return dict(jenis='kipas', pemicu=.35, durasi=round(T, 2), y=930, catatan='FOTO: YOUTUBE INFO BUDHE · SOLOPOS · DETIKFINANCE', isi=[
        dict(gambar=foto('pasar4'), judul=judul[0], sub='pagi-pagi di lereng Merapi', warna='oranye', fokus=[.5, .55], pemicu=ta, cap='RAMAI!'), dict(gambar=foto('wur'), judul=judul[1], sub='lesehan di Jatinom', warna='hijau', fokus=[.22, .62], pemicu=tb, cap='SANTAI!'),
        dict(gambar=foto('kota'), judul=judul[2], sub='tinggal parkir, langsung makan', warna='emas', fokus=[.72, .5], pemicu=tc, cap='PRAKTIS!')])
s('tiga').update(judul='3 CARA MAKAN DURIAN', judul_pemicu=.1, pil=[pil('PILIH GAYAMU', 'oranye', round(l('tiga') - 2.6, 2))], peta=peta(JAT, 14),
  kamera3d=[dict(pemicu=.4, lon=JAT[0], lat=JAT[1], jarak_km=6, miring=48, arah=20, ease='inOutSine'), dict(pemicu=round(l('tiga') * .6, 2), lon=110.55, lat=-7.66, jarak_km=8, miring=44, arah=70, ease='inOutSine'), dict(pemicu=round(l('tiga') - .5, 2), lon=TENGAH[0], lat=TENGAH[1], jarak_km=26, miring=34, arah=62, ease='inOutSine')],
  popup=[tiga('tiga', tk('tiga', 'berburu', 3.4), tk('tiga', 'nongkrong', 6.0), tk('tiga', 'tinggal', 8.2), l('tiga') - .9, ('PASAR', 'KAMPUNG', 'PINGGIR JALAN'))])
# ---------------- peta 18 lapak (dipakai juga sebagai intro)
urut = [P7[0], 'BOBY DUREN', P7[6], 'LK DURIAN', 'BU SUNARNI', P7[2], 'MAS WIJI', P7[1], 'MBAK YANI', 'DURIAN RARA', 'JACK DURIAN', P7[5], 'RIDHO DURIAN', P7[4], 'PAK KEBO', 'BU SOGIRAH', 'PAK SEHONO', P7[3]]
assert len(urut) == 18 == len(set(urut))
IK = dict(zip(P7, [('jogonalan', -150, 40), ('dalmi2', -215, -120), ('pasar4', -240, 120), ('panjat', 200, -190), ('wahyumeja', 260, -20), ('wur', 235, 170), ('kenzo', 160, 40)])); IKK = json.load(open('ikhtisar.json'))
s('ikhtisar').update(judul='18 LAPAK DURIAN', judul_y=300, judul_pemicu=.1, pil=[], peta=peta(TENGAH, 13, *[G(p, .1 + .15 * j, label=False) for j, p in enumerate(urut)]),
  kamera3d=[dict(pemicu=.3, ease='inOutSine', **IKK), dict(pemicu=round(l('ikhtisar') - .3, 2), ease='inOutSine', **dict(IKK, jarak_km=IKK['jarak_km'] - .6, arah=IKK['arah'] + 5))],
  popup=[dict(jenis='gelembung', gambar=foto(IK[p][0]), penanda=p, pemicu=round(.5 + .15 * urut.index(p), 2), durasi=round(l('ikhtisar') - .15 - (.5 + .15 * urut.index(p)), 2), dx=IK[p][1], dy=IK[p][2], r=80, warna=PIN[p][1], nomor=int(p[0])) for p in P7])
# ---------------- rute dari Jogja
t0, tp, ts = tk('rute', 'jogja', .4), tk('rute', 'prambanan', 3.4), tk('rute', 'jogonalan', 5.0); T = l('rute')
RUTE.append(dict(titik=A, warna='#fff06a', terang=4.0, lebar=10, naik=.25, adegan=NO['rute'], pemicu=t0, durasi=round(ts + .3 - t0, 2)))
kam = []
for u in (0, .15, .3, .45, .6, .75, .9):
    p = di(A, ios(u)); kam.append(dict(pemicu=round(t0 + u * (ts + .3 - t0), 2), lon=p[0], lat=p[1], jarak_km=[6.5, 7.5, 8.5, 8.5, 8, 7, 5.5][len(kam)], miring=52, arah=66 - 10 * u, ease='lin'))
kam.append(dict(pemicu=round(ts + .6, 2), penanda=P7[0], jarak_km=4.6, miring=48, arah=50, ease='outCubic'))
s('rute').update(judul='LEWAT MANA?', judul_pemicu=.2, pil=[pil('JL. JOGJA-SOLO · LURUS TERUS', 'biru', 'lurus'), pil('LEWAT PRAMBANAN', 'hijau', round(tp - .15, 2)), pil('±24 KM DARI TUGU JOGJA', 'emas', round(ts + .2, 2))], peta=peta((110.46, -7.76), 12, G('TUGU JOGJA', t0), G('PRAMBANAN', tp - .3), G(P7[0], ts + .1)), kamera3d=kam,
  popup=[stiker('SAMPAI!', ts + .9, T - ts - 1.2, x=800, y=1050, warna='merah', rot=.08)])
# ---------------- tujuh lapak utama
def tempat(k, no, judul, pils, arah, t_in, kartu, popup=(), fo=None, dari=None, **o):
    pin = P7[no - 1]; T = l(k)
    s(k).update(judul=judul, judul_pemicu=.2, pil=pils, peta=peta(PIN[pin][0], 15, G(pin, 1.35 if dari else .3)), kamera3d=orbit(pin, k, *arah, dari=dari, **o), popup=list(popup),
      info=[info(t_in, T - .35, nomor=no, warna=PIN[pin][1], **kartu)])
    if fo: s(k)['foto'] = [fo]
    if dari: jalan(dari, k, .1, 1.5)
P = P7
tempat('rosyid', 1, 'ROSYID DURIAN', [pil('PRAWATAN · JOGONALAN', 'merah', 'Rosyid')], (50, 105), 3.6, dict(nama='Rosyid Durian Klaten', lokasi='Talun, Prawatan, Jogonalan', rating=4.6, ulasan=118, foto=foto('jogonalan'), kredit='FOTO SUASANA', cap='SAMPAI MALAM', baris=[dict(ikon='jam', teks='09.00–22.00'), dict(ikon='cek', teks='Parkir gratis')]),
  [layar('jogonalan', .95, 2.4, P[0], 'FOTO SUASANA · KEBUN DURIAN JOGONALAN · KOMPAS.COM', fokus=[.55, .55], geser=.3)], d0=3.6, d1=1.9)
tu = tk('dalmi', 'tapi', 6.6)
tempat('dalmi', 2, 'MBOK DALMI', [pil('LOGEDE · KARANGNONGKO', 'ungu', 'Karangnongko.')], (-10, 45), 4.75, dict(nama='Mbok Dalmi Raja Durian', lokasi='Logede, Karangnongko', rating=4.8, ulasan=111, foto=foto('dalmi2'), kredit='NASIRULLAHSITAM.COM', cap='TUNAI!', baris=[dict(ikon='uang', teks='Tunai saja'), dict(ikon='pohon', teks='Punya kebun sendiri')]),
  fo=dict(gambar=foto('dalmi1'), pemicu=2.0, judul='RUMAH MBOK DALMI', kredit='NASIRULLAHSITAM.COM', y=780, durasi=2.6, sisi=1), dari='dalmi')
tk1 = tk('pasar', 'namanya', 4.6)
tempat('pasar', 3, 'PASAR DURIAN KEMBANG', [pil('SEBELAH PASAR KEMBANG · KEMALANG', 'oranye', 'Pasar')], (30, 90), 7.0, dict(nama='Pasar Durian Kembang', lokasi='Dusun Tempel, Kemalang', rating=4.3, ulasan=452, foto=foto('pasar3'), kredit='MARIMENYERU.COM', cap='MULAI SUBUH', baris=[dict(ikon='jam', teks='05.00–18.00'), dict(ikon='uang', teks='±Rp15–200 ribu')]),
  [layar('pasar4', 1.9, 2.3, P[2], 'Foto: YouTube Info Budhe', fokus=[.45, .6]), layar('pasar1', tk1 + .1, 6.95 - tk1 - .1, P[2], 'Foto: Tribun Jogja via Kompas.com', fokus=[.62, .55], geser=.25)], dari='pasar')
ta = tk('aris', 'yang', 3.6)
tempat('aris', 4, 'OMAH DURIAN ARIS', [pil('BENGKING · JATINOM', 'hijau', 'Jatinom.'), pil('ULASAN TERBANYAK DI JATINOM', 'hijau', round(ta + .3, 2))], (-30, 40), 5.2, dict(nama='Omah Durian Aris', lokasi='Kijon, Bengking, Jatinom', rating=4.6, ulasan=174, foto=foto('jalan2025'), kredit='FOTO SUASANA', cap='24 JAM!', baris=[dict(ikon='jam', teks='Buka 24 jam'), dict(ikon='uang', teks='Tunai saja')]),
  [layar('jalan2025', 2.3, 2.7, P[3], 'FOTO SUASANA · LAPAK DURIAN JATINOM · RADAR SOLO', fokus=[.3, .55], geser=.25)], dari='aris')
tr, tt = tk('wahyu', 'rasanya', 4.6), tk('wahyu', 'kalau', 9.0)
tempat('wahyu', 5, 'WAHYU DURIAN', [pil('DESA RANDULANANG', 'biru', 'Randulanang,')], (-20, 50), tr + 1.95, dict(nama='Wahyu Durian Randulanang', lokasi='Dukuh, Randulanang', rating=4.9, ulasan=48, foto=foto('wahyu'), kredit='RADAR SOLO', cap='4,9!', baris=[dict(ikon='uang', teks='Rp35 rb+ (2026)'), dict(ikon='cek', teks='Manis-pahit')]),
  [layar('wahyumeja', 2.0, tr - 2.05, P[4], 'Foto: Radar Solo · Randulanang', fokus=[.72, .6]), layar('dagingfest', tr + .05, 1.85, P[4], 'Foto: NET. Biro Yogyakarta · Randulanang', fokus=[.87, .5]), stiker('BISA TUKAR!', tt + .3, l('wahyu') - tt - .7, x=880, y=1300, fs=40, warna='hijau', rot=.08)], dari='wahyu')
# Mbak Wur: foto lapak, lalu adu 10 ribu lawan 50 ribu
w0, w1, w2 = tk('wur', 'sepuluh', 2.6), tk('wur', 'lima', 6.0), tk('wur', 'boleh', 7.0); T = l('wur')
s('wur').update(judul='MBAK WUR', judul_pemicu=.2, pil=[pil('SELATAN LAPANGAN RANDULANANG', 'pink', .9), pil('HARGA DESEMBER 2025 · BISA BERUBAH', 'emas', round(w1, 2))], peta=peta(PIN[P[5]][0], 15, G(P[5], .7)), kamera3d=orbit(P[5], 'wur', 150, 215, dari='wur'),
  popup=[layar('wur', .95, w0 - 1.05, P[5], 'Foto: Solopos via Harian Jogja', utuh=True), dict(jenis='duel', pemicu=round(w0 - .1, 2), durasi=round(T - w0 - .3, 2), y=868, kiri=dict(gambar=foto('wurtumpuk'), judul='RP10 RIBU', sub='apa adanya', warna='hijau', fokus=[.4, .6], pemicu='sepuluh', sampai=round(w1 - .4, 2)), kanan=dict(gambar=foto('dagingfest'), judul='RP50 RIBU', sub='cicip dulu baru bayar', warna='oranye', fokus=[.87, .5], pemicu=round(w1 - .3, 2)))]); jalan('wur', 'wur', .1, 1.2)
s('lotre').update(judul='AWAS ANYEP!', judul_pemicu=.1, pil=[], peta=peta(JAT, 14), kamera3d=[dict(pemicu=.5, lon=JAT[0], lat=JAT[1], jarak_km=6, miring=46, arah=20, ease='inOutSine'), dict(pemicu=round(l('lotre') - 1, 2), lon=110.556, lat=-7.658, jarak_km=4.6, miring=50, arah=75, ease='inOutSine')],
  popup=[dict(jenis='lotre', pemicu=.4, durasi=round(l('lotre') - .8, 2), y=900, judul='DURIAN LOTRE', sub='murah boleh, tapi untung-untungan', hasil=['MANIS', 'LEGIT', 'ANYEP'], henti=['manis,', 'legit,', 'anyep.'])])
tf, T = tk('festival', 'februari', 2.7), l('festival')
s('festival').update(judul='FESTIVAL DURIAN', judul_pemicu=.2, pil=[pil('LAPANGAN MERDEKA RANDULANANG', 'pink', .6), pil('8 FEBRUARI 2026', 'emas', 'Februari')], peta=peta((110.55399, -7.660551), 15), kamera3d=[dict(pemicu=.4, lon=110.554, lat=-7.6606, jarak_km=3.4, miring=50, arah=75, ease='inOutSine'), dict(pemicu=round(T - .9, 2), lon=110.554, lat=-7.6606, jarak_km=2.4, miring=54, arah=140, ease='inOutSine')],
  popup=[layar('fest26', .35, tf - .3, P[5], 'Foto: detikJateng · 8 Februari 2026', fokus=[.7, .5]), layar('festpaket', tf + .15, T - tf - .4, P[5], 'Foto: Pemkab Klaten via Halo Semarang · Februari 2026', utuh=True), stiker('6.000 PAKET!', tk('festival', 'enam', 3.6), 2.1, x=560, y=1075, fs=52, warna='merah', rot=-.05)])
kd = tk('kenzo', 'di', 4.6, 1)
tempat('kenzo', 7, 'DURIAN KENZO', [pil('JL. JOGJA-SOLO · KLATEN UTARA', 'emas', 'pinggir')], (60, 120), kd + 2.55, dict(nama='Durian Kenzo', lokasi='Belang Wetan, Klaten Utara', rating=4.7, ulasan=138, foto=foto('kenzo'), kredit='UMKM KLATEN', cap='ADA KOPINYA!', baris=[dict(ikon='jam', teks='10.00–21.00'), dict(ikon='cek', teks='Parkir luas gratis')]),
  [layar('kopi', kd + .1, 2.4, P[6], 'FOTO CONTOH · KOPI & ES DURIAN · KOMPAS.COM', utuh=True)], fo=dict(gambar=foto('kenzo'), pemicu=2.0, judul='DURIAN KENZO', kredit='UMKM KLATEN', y=780, durasi=round(kd - 2.0, 2), sisi=-1), dari='kenzo', d0=4.0)
s('tips').update(judul='SEBELUM BERANGKAT', judul_pemicu=.1, pil=[], peta=peta(JAT, 14), kamera3d=[dict(pemicu=.5, lon=110.60, lat=-7.675, jarak_km=8, miring=48, arah=110, ease='inOutSine'), dict(pemicu=round(l('tips') - 1, 2), lon=110.575, lat=-7.665, jarak_km=6, miring=50, arah=165, ease='inOutSine')],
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
s('kilat1').update(judul=None, pil=[], peta=peta(JAT, 14, *[G(n, tj + .2 + .25 * j, label=False) for j, (n, _) in enumerate(LAIN[:5])]), kamera3d=[dict(pemicu=.5, lon=JAT[0], lat=JAT[1] , jarak_km=7, miring=46, arah=175, off=-.2, ease='inOutSine'), dict(pemicu=round(T - .6, 2), lon=JAT[0], lat=JAT[1], jarak_km=5.6, miring=48, arah=205, off=-.2, ease='inOutSine')],
  popup=[layar('lapak2026', .1, tj - .15, P[5], 'FOTO SUASANA · LAPAK RANDULANANG · DETIKJATENG', fokus=[.63, .62]), dict(jenis='kilat', pemicu=round(tj - .3, 2), durasi=round(T - .3 - (tj - .3), 2), y=1000, tinggi_baris=92, judul='JATINOM', warna='hijau', isi=[
    br('Jack Durian', 'Ngargopuspito', 'hijau', 'Jack', 4.7, 33, '08.00–18.00'), br('Bu Sogirah', 'Ngargopuro', 'hijau', 'Sogirah,', 4.3, 26, '08.00–20.00'), br('Pak Sehono', 'Mojopuro, Beteng', 'hijau', 'Sehono,', 4.8, 18, 'Buka 24 jam'), br('Pak Kebo', 'Dukuh, Randulanang', 'hijau', 'Kebo,', 4.7, 14, '08.30–20.00'), br('Ridho Durian', 'Mangis Tengah', 'hijau', 'Ridho')])])
tb, T = tk('kilat2', 'terus', 6.4), l('kilat2')
s('kilat2').update(judul=None, pil=[], peta=peta((110.53, -7.655), 14, *[G(n, .3 + .3 * j, label=False) for j, (n, _) in enumerate(LAIN[5:10])], G('BOBY DUREN', tb + .9)), kamera3d=[dict(pemicu=.5, lon=110.530, lat=-7.654, jarak_km=8, miring=46, arah=195, off=-.2, ease='inOutSine'), dict(pemicu=round(tb - .3, 2), lon=110.530, lat=-7.654, jarak_km=7, miring=48, arah=170, off=-.2, ease='inOutSine'), dict(pemicu=round(tb + 1.1, 2), penanda='BOBY DUREN', jarak_km=4.6, miring=48, arah=150, off=-.2, ease='inOutCubic'), dict(pemicu=round(T - .4, 2), penanda='BOBY DUREN', jarak_km=3.8, miring=50, arah=135, off=-.2, ease='inOutSine')],
  popup=[dict(jenis='kilat', pemicu=.1, durasi=round(T - .4, 2), y=1000, tinggi_baris=88, judul='LERENG MERAPI & KOTA', warna='ungu', isi=[br('Bu Sunarni', 'Kanoman, Karangnongko', 'ungu', 'Sunarni,', 3.3, 190, 'Buka 24 jam', 'sunarni', [.5, .6]), br('Durian Rara', 'Jatisari, Logede', 'ungu', 'Rara,', 4.4, 37, '06.00–19.00'), br('Mbak Yani', 'Logede', 'ungu', 'Yani,', 4.3, 16, '06.30–23.21'),
    br('LK Durian', 'Kanoman', 'ungu', 'LK', 4.5, 8, '09.00–21.00'), br('Mas Wiji', 'Keputran, Kemalang', 'ungu', 'Wiji.', 4.5, 2, 'Buka 24 jam'), br('Boby Duren', 'Gumulan, Klaten Tengah', 'merah', 'Boby', 4.7, 78, '09.00–23.00')]), stiker('SIMPAN DULU!', T - 2.0, 1.6, x=872, y=300, fs=36, warna='kuning', rot=.07)])
# ---------------- bonus & penutup
ta, T = tk('bonus', 'airnya', 3.6), l('bonus'); PG = 'UMBUL PONGGOK'
s('bonus').update(judul='UMBUL PONGGOK', judul_pemicu=.2, pil=[pil('POLANHARJO · KLATEN', 'tosca', 'Umbul')], peta=peta(PIN[PG][0], 13, G(PG, .5)), kamera3d=[dict(pemicu=.6, penanda=PG, jarak_km=5, miring=46, arah=20, ease='inOutSine'), dict(pemicu=round(T - .8, 2), penanda=PG, jarak_km=3.2, miring=52, arah=70, ease='inOutSine')],
  foto=[dict(gambar=foto('ponggokatas'), pemicu=1.2, judul='UMBUL PONGGOK', kredit='MONGABAY INDONESIA', y=780, durasi=round(ta - 1.1, 2), sisi=1)],
  popup=[layar('ponggok', ta + .15, 2.1, PG, 'Foto: Anton Wisuda / Mongabay Indonesia', fokus=[.6, .55], geser=.3)], info=[info(ta + 2.35, T - .3, nama='Umbul Ponggok', lokasi='Ponggok, Polanharjo', nomor=8, warna='tosca', rating=4.5, ulasan=23400, foto=foto('ponggokatas'), kredit='MONGABAY', baris=[dict(ikon='jam', teks='Sen–Jum 08–16'), dict(ikon='jam', teks='Sab–Min 07–17')])])
tq, T = tk('penutup', 'tulis', 4.8), l('penutup')
s('penutup').update(judul='KAMU TIM MANA?', judul_y=300, judul_pemicu=.2, pil=[pil('TULIS DI KOMENTAR YA!', 'oranye', 'Tulis')], peta=peta(TENGAH, 13), kamera3d=[dict(pemicu=.4, lon=TENGAH[0], lat=TENGAH[1], jarak_km=15, miring=42, arah=-20 + IKK['arah'], ease='inOutSine'), dict(pemicu=round(tq + .6, 2), ease='inOutSine', **IKK), dict(pemicu=round(T + 2.8, 2), ease='inOutSine', **dict(IKK, jarak_km=IKK['jarak_km'] - 2, miring=IKK['miring'] + 3, arah=IKK['arah'] + 20))],
  popup=[tiga('penutup', tk('penutup', 'pasar', 1.4), tk('penutup', 'kampung', 2.4), tk('penutup', 'pinggir', 3.4), tq + .1, ('TIM PASAR', 'TIM KAMPUNG', 'PINGGIR JALAN')), dict(jenis='hujan', pemicu=round(tq + .6, 2), durasi=2.4, n=30)])
for a in S:
    for q in a.get('popup', []):
        for k in [k for k, v in q.items() if v is None]: q.pop(k)
INTRO = dict(adegan=NO['ikhtisar'], mundur=1.6, judul='BERBURU DURIAN!', teks='Mau berburu durian di Klaten?|Ini peta delapan belas|lapaknya, lengkap!', transisi='lingkaran', transisi_detik=.7, pusat=P7[4], warna='#ffd23f')
SB = dict(intro=INTRO, judul_video='18 Lapak Durian Klaten', kredit='Citra: Esri · Peta: © OpenStreetMap (OpenFreeMap) · Batas: BIG · Rating: Google Maps · Foto: sumber tertera',
  label_wilayah='KAB. KLATEN', kata_kunci=['durian', 'Klaten', 'Jatinom', 'Randulanang', 'Merapi', 'Prambanan', 'Jogonalan', 'Karangnongko', 'Rosyid', 'Dalmi', 'Kembang', 'Aris', 'Wahyu', 'Wur', 'Kenzo', 'lotre', 'anyep', 'legit', 'manis', 'pahit', 'cicipi', 'dicicipi', 'tunai', 'gratis', 'smoothie', 'Jack', 'Sogirah', 'Sehono', 'Kebo', 'Ridho', 'Sunarni', 'Rara', 'Yani', 'LK', 'Wiji', 'Boby', 'Ponggok'],
  jeda_antar_adegan=JEDA, peta=dict(mosaic=['mosaic_esri_z13.jpg', 'mosaic_esri_z15.jpg'], wilayah='data/kab.json', kamera=dict(lon=TENGAH[0], lat=TENGAH[1], zoom=12), penanda={k: dict(lonlat=v[0], warna=v[1], gumpal=.04) for k, v in PIN.items()}, rute=RUTE, model=[]),
  **{'3d': dict(acuan='jelajah_popup', bangunan_pusat=[110.5575, -7.6575], terjun_dari=1.5, pembuka_jauh=.12, pin_min=.005, pin_skala=.7, riak_skala=.25)}, adegan=S)
json.dump(SB, open('storyboard.json', 'w'), ensure_ascii=False, indent=1); print('adegan', len(S), 'durasi', round(sum(L), 1), 'kata terukur' if KATA else 'perkiraan')
