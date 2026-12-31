"""Penyusun storyboard.json Raja Durian Jawa Barat + kalender 12 bulan, 8 kampung (turunan contoh/raja_durian_jatim). Jalankan: python3 buat_sb.py"""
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
URUT = ['jepara', 'klaten', 'temanggung', 'banjarnegara', 'pekalongan', 'wonosobo', 'magelang', 'rembang']
S1 = json.load(open('titik.json'))
TJ = {**S1}
NM = dict(jepara=('JEPARA', 'merah'), klaten=('KLATEN', 'oranye'), temanggung=('TEMANGGUNG', 'hijau'), banjarnegara=('BANJARNEGARA', 'ungu'), pekalongan=('PEKALONGAN', 'emas'), wonosobo=('WONOSOBO', 'biru'), magelang=('MAGELANG', 'tosca'), rembang=('REMBANG', 'pink'))
KU = URUT; KU0 = ['pekalongan', 'banjarnegara', 'wonosobo', 'temanggung', 'magelang', 'klaten', 'jepara', 'rembang']      # urutan jatuh pin: barat ke timur
LB = {k: f'{i + 1} · {NM[k][0]}' for i, k in enumerate(KU)}; PIN = {LB[k]: (S1[k], NM[k][1]) for k in KU0}
EX = dict(tegal=([109.2536, -7.0416], 'biru', 'TEGAL · JAN', -146, -270), banyumas=([109.315, -7.58245], 'oranye', 'BANYUMAS · JAN', -165, 124), purbalingga=([109.51803, -7.32876], 'ungu', 'PURBALINGGA · NOV', 36, -381), purworejo=([110.0828, -7.7511], 'hijau', 'PURWOREJO · DES', -59, 118), kabsemarang=([110.3771, -7.3034], 'merah', 'SEMARANG · MAR', 45, -349), karanganyar=([111.0839, -7.5649], 'pink', 'KARANGANYAR · JAN', 125, -210), wonogiri=([111.25552, -7.77231], 'tosca', 'WONOGIRI · FEB', -12, 135))      # tujuh lagi: pin + foto bulat
TENGAH = (110.12, -7.20); IKK = dict(jarak_km=1080, miring=16, arah=0)
JL = {b: jarang(garis(f'osrm_{a}_{b}.json'), 500) for a, b in zip(URUT, URUT[1:])}; LURUS = {b: jarang([TJ[a], TJ[b]], 300) for a, b in zip(URUT, URUT[1:])}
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
BULAN = lambda teks, t, t2, w='kuning': stiker(teks, t, t2 - t, x=540, y=585, fs=84 if len(teks) < 9 else 62, warna=w, rot=-.04)      # bulan besar saat terbang ke daerah berikutnya
GK = [dict(zoom=[1.04, 1.26], geser=[.07, 0], kuat=1.5), dict(zoom=[1.28, 1.05], geser=[-.08, 0], kuat=1.5), dict(zoom=[1.05, 1.24], geser=[-.07, .03], kuat=1.5), dict(zoom=[1.26, 1.05], geser=[.08, 0], kuat=1.5)]; NK = [0]
PN = lambda k: LB[k] if k in LB else k.upper()
def gkartu(): NK[0] += 1; return GK[(NK[0] - 1) % 4]      # gerak foto di kartu, bergantian: masuk, keluar, geser kiri, geser kanan
def gel(k, n, t, sampai, nama, dx, dy, r=92): return dict(jenis='gelembung', gambar=foto(n + '.jpg'), penanda=PN(k), pemicu=round(t, 2), durasi=round(sampai - t, 2), dx=dx, dy=dy, r=r, warna=(NM[k] if k in NM else EX[k])[1], nama=nama)
def kf(n, t, judul, kr, w=960, h=620, x=540, y=800, rot=-.02, **k): return dict(gerak3d=gkartu(), gambar=foto(n + '.jpg'), masuk='impak', pemicu=round(t, 2), judul=judul, kredit='FOTO: ' + kr, x=x, y=y, w=w, h=h, rot=rot, **k)      # foto asli dari kampungnya
def susun(t, sampai, *isi): return dict(jenis='susun', pemicu=round(t, 2), durasi=round(sampai - t, 2), isi=list(isi))
def layar(n, t, sampai, pin, kr, **k): return dict(jenis='layar', gambar=foto(n + '.jpg'), pemicu=round(t, 2), durasi=round(sampai - t, 2), penanda=pin, kredit=kr, **k)
# ================ 0. pembuka gaya ngobrol, dari kalimat user (30-12-2026): "Tak kasih tau siapa juara durian Jateng?" -> bukan, bukan juga, hampir, "juaranya adalaaah"
b1, k1, j1, k2, ls = tk('ikhtisar', 'banyumas,', 2.2), tk('ikhtisar', 'bukan!', 3.96), tk('ikhtisar', 'jepara,', 4.63), tk('ikhtisar', 'bukan', 6.96, 1), tk('ikhtisar', 'lah,', 7.9)
m1, m2, hm, nh, a3 = tk('ikhtisar', 'temanggung?', 9.24), tk('ikhtisar', 'kabupaten', 10.0), tk('ikhtisar', 'hampir', 11.2), tk('ikhtisar', 'nih,', 12.82), tk('ikhtisar', 'kabupaten', 14.4, 1); T = l('ikhtisar')
KT_ = dict(banyumas=b1, jepara=j1, temanggung=m1, kabsemarang=m2); JPI = {**{k: round(t - .05, 2) for k, t in KT_.items()}, 'pekalongan': round(a3 - .05, 2)}
KD = [('banyumas', 'BANYUMAS', -175, 75, 98, k1 + .1, 'DI LUAR|10 BESAR'), ('jepara', 'JEPARA', 168, -117, 100, k2 + .1, 'NO. 5'), ('temanggung', 'TEMANGGUNG', -20, 188, 92, hm + .1, 'NO. 3'), ('kabsemarang', 'KAB. SEMARANG', 262, 20, 100, hm + .3, 'NO. 2')]
XY = dict(banyumas=(130, 1091), jepara=(880, 590), temanggung=(558, 1114), kabsemarang=(877, 929))
def kandidat():
    B = lambda teks, t, t2, fs, w, rot: stiker(teks, t, t2 - t, x=540, y=1363, fs=fs, warna=w, rot=rot)
    return [gel(k, 'g_' + k, KT_[k] + .12, nh + .1, nm, dx, dy, r) for k, nm, dx, dy, r, _, _ in KD] \
        + [stiker(tp, tq, nh + .1 - tq, x=XY[k][0], y=XY[k][1] + 45, fs='17|21' if '|' in tp else 34, warna='krem|merah' if '|' in tp else 'kuning', rot=-.06) for k, _, _, _, _, tq, tp in KD] \
        + [B('BANYUMAS?', b1, k1 - .14, 78, 'krem', -.03), B('BUKAN!', k1 - .12, max(k1 + .66, j1), 96, 'merah', .04), B('JEPARA?', max(k1 + .68, j1 + .02), k2 - .08, 78, 'krem', -.03), B('BUKAN JUGA!', k2 - .06, ls - .04, 78, 'merah', .04),
           B('LAH, TERUS SIAPA?', ls, m1 - .05, 56, 'kuning', -.03), B('TEMANGGUNG?', m1, m1 + .78, 62, 'krem', -.03), B('KAB. SEMARANG?', m1 + .8, hm - .05, 62, 'krem', .02), B('HAMPIR SIH!', hm, nh - .05, 78, 'kuning', -.03),
           stiker('JUARANYA|ADALAAAH…', nh, a3 - .12 - nh, x=540, y=1290, fs='58|78', warna='krem|kuning', rot=.02)]
s('ikhtisar').update(judul=None, radar=False, wilayah_pemicu=.9, label_wilayah_pemicu=99, pil=[], peta=peta(TENGAH, 9, *[G(PN(k), t_, label=False) for k, t_ in JPI.items()]),
  popup=[dict(jenis='poster', pemicu=-1.25, durasi=round(a3 + .8, 2), kecil=1.7, y=640, y_kecil=318, skala_kecil=.47, lencana='PRODUKSI TERBANYAK SETAHUN', sinar_warna=['#d9ffb0', '#3fa34d', '#0c3b1e', 'rgba(6,48,20,0.42)'], baris=[dict(teks='RAJA', warna='oranye', fs=300), dict(teks='DURIAN', warna='krem', fs=262), dict(teks='JAWA TENGAH', warna='merah', fs=146)],
      gambar_isi=[dict(gambar='foto/raja_stiker.png', x=0, y=770, lebar=462, rot=-.02)]), stiker('SIAPA|JUARANYA?', 1.1, b1 - 1.16, x=540, y=1320, fs='50|76', warna='krem|kuning', rot=-.04)] + kandidat()
      + [benda('raja', a3 + .12, T - .02, y=600, lebar=300, rot=0), gel('pekalongan', 'g_pekalongan', a3 + .25, T - .02, 'DURIAN MINGSRI', 272, 118, 134), gel('pekalongan', 'g_rogoselo', a3 + .4, T - .02, 'DURIAN ROGOSELO', -272, 118, 128), stiker('KABUPATEN|PEKALONGAN!', a3 - .08, T - a3 + .03, x=540, y=1330, fs='50|82', warna='krem|oranye', rot=-.03), stiker('NOMOR|1!', a3 + .5, T - a3 - .5, x=860, y=560, fs='46|92', warna='krem|kuning', rot=.08)])
# ================ hook: foto petani Rogoselo selayar penuh, lalu perbandingan dua foto bulat
h1, h2, h3 = tk('hook', 'empat', .8), tk('hook', 'hampir', 2.9), tk('hook', 'duanya!', 4.0); T = l('hook'); h2 = max(h2, 2.7); MEND = round(tt('hook', h2) + .75, 2)
s('hook').update(judul='RAJANYA PEKALONGAN', judul_pemicu=round(h2 + .7, 2), pil=[], peta=peta(TENGAH, 9),
  popup=[dict(jenis='belah', gambar='foto/h_pekalongan.jpg', pemicu=.1, masuk='lingkaran', iris=round(h2 - .35, 2), sudut=-14, tengah=.52, zoom=1.0, serpihan=['emas', 'krem'], poster=dict(sinar_warna=['#d9ffb0', '#3fa34d', '#0c3b1e', 'rgba(6,48,20,0.42)'], y=960, teks_y=-640, baris=[], gambar_isi=[dict(gambar='foto/h_pekalongan.jpg', x=0, y=0, lebar=1230, rot=0.0, tunda=-1.0)])),
         stiker('PANEN SETAHUN', .55, h2 - .95, x=540, y=860, fs=62, warna='krem', rot=-.04), stiker('40 RIBU TON+', h1 - .1, h2 - h1 - .4, x=540, y=1010, fs=82, warna='kuning', rot=-.03),
         gel('pekalongan', 'g_pekalongan', h2 + .62, T - .05, 'PEKALONGAN', -110, 215, 145), gel('kabsemarang', 'g_kabsemarang', h2 + .85, T - .05, 'KAB. SEMARANG', 150, 190, 84),
         stiker('HAMPIR|2X LIPAT!', h2 + .55, T - h2 - .65, x=560, y=560, fs='46|76', warna='krem|merah', rot=-.04)])
# ================ hampir tiap bulan: pin sisanya jatuh satu-satu, semua dapat foto bulat + bulan panen
q1 = tk('tanya', 'hampir', 2.0); T = l('tanya'); JP = {k: round(.3 + .3 * i, 2) for i, k in enumerate(URUT)}
LET = dict(jepara=(-72, -187, 'g_jepara', 'JEPARA · JAN'), klaten=(110, 55, 'g_klaten', 'KLATEN · FEB'), temanggung=(382, -30, 'g_temanggung', 'TEMANGGUNG · MAR'), banjarnegara=(-324, -124, 'g_banjarnegara', 'BANJARNEGARA · JUN'), pekalongan=(-158, -254, 'g_pekalongan', 'PEKALONGAN · AGU'), wonosobo=(-225, 110, 'g_wonosobo', 'WONOSOBO · SEP'), magelang=(-63, 100, 'g_magelang', 'MAGELANG · NOV'), rembang=(-13, -194, 'g_rembang', 'REMBANG · DES'))
s('tanya').update(judul=None, pil=[pil('DATA KEMENTERIAN KEHUTANAN', 'hijau', round(q1 + .4, 2))], peta=peta(TENGAH, 9, *[G(LB[k], JP[k], label=False) for k in URUT if k not in JPI]),
  popup=[gel(k, g_, JP[k] + .12, T - .95 + .03 * i, n, dx, dy, 84) for i, (k, (dx, dy, g_, n)) in enumerate(LET.items())] + [stiker('HAMPIR TIAP BULAN|ADA YANG PANEN!', q1 - .1, T - q1 - .15, x=540, y=275, fs='48|56', warna='krem|kuning', rot=-.03)])
# ================ 1. Jepara
w1, w2, w3, w4 = tk('jepara', 'kecapi,', 1.0), tk('jepara', 'pohon', 2.6), tk('jepara', 'disambar', 4.0), tk('jepara', 'eh,', 5.8); T = l('jepara')
s('jepara').update(judul='KECAPI, JEPARA', judul_y=222, judul_pemicu=round(max(1.2, w1 + .2), 2), pil=[pil('PANEN: NOVEMBER–FEBRUARI', 'merah', round(w1 + .9, 2))], peta=peta(S1['jepara'], 11, G(LB['jepara'], 1.5, label=False)),
  popup=[BULAN('JANUARI', .05, w1 + .15), layar('h_jepara', w2 + .12, w3 + .35, LB['jepara'], 'FOTO: LINDSAY GASIK/YEAR OF THE DURIAN', fokus=[.5, .5], kuat=1.1), susun(w3 + .25, T - .55, kf('a_jepara', w3 + .25, 'PEMILIK POHON TARMIN', 'FIKRI THOHARUDIN/RADAR KUDUS', warna='merah'), kf('a_tarmin', w4 - .1, 'DURIAN TARMIN', 'FIKRI THOHARUDIN/RADAR KUDUS', rot=.02, warna='merah')), stiker('PERNAH|DISAMBAR PETIR!', w3 + .5, w4 - w3 - .7, x=540, y=925, fs='34|54', warna='krem|kuning', rot=-.04), stiker('BERBUAH LAGI!', w4 + .45, T - w4 - 1.1, x=540, y=940, fs=58, warna='hijau', rot=.03)],
  info=[kartu('jepara', w3 + .45, T - .45, 'Durian Tarmin', 'Kecapi, Kec. Tahunan', [('kalender', 'Nov–Feb'), ('uang', 'Rp50 ribuan · 2026')], cepat=2.2)])
# ================ 2. Klaten
w1, w2, w3, w4 = tk('klaten', 'randulanang,', 1.0), tk('klaten', 'festivalnya,', 2.8), tk('klaten', 'disebar', 4.8), tk('klaten', 'direbutin', 6.0); T = l('klaten')
s('klaten').update(judul='RANDULANANG, KLATEN', judul_pemicu=round(max(.9, w1), 2), pil=[pil('PANEN: DESEMBER–MARET', 'oranye', round(w1 + .4, 2))], peta=peta(S1['klaten'], 11, G(LB['klaten'], TB('klaten') - .3, label=False)),
  popup=[layar('h_klaten', w2 - .1, w3 - .1, LB['klaten'], 'FOTO: KECAMATAN JATINOM · FESTIVAL 2025', fokus=[.5, .5], kuat=1.0), stiker('FESTIVAL DURIAN!', w2, w3 - w2 - .3, x=540, y=1130, fs=58, warna='kuning', rot=-.03), susun(w3 - .2, T - .5, kf('a_klaten', w3 - .2, 'GUNUNGAN DURIAN KUPAS', 'RADAR SOLO, 2024', w=860, h=600, rot=.018, warna='oranye')), stiker('DIREBUTIN!', w4 - .05, T - w4 - .65, x=540, y=940, fs=66, warna='merah', rot=-.04)],
  info=[kartu('klaten', w3, T - .45, 'Durian Randulanang', 'Kec. Jatinom, Klaten', [('kalender', 'Des–Mar'), ('uang', 'Rp60–100 ribu/buah · 2026')], cepat=2.4)])
# ================ 3. Temanggung
w1, w2, w3, w4 = tk('temanggung', 'ngropoh,', .9), tk('temanggung', 'pohon', 2.6), tk('temanggung', 'mbah', 4.0), tk('temanggung', 'sebelum', 5.0); T = l('temanggung')
s('temanggung').update(judul='NGROPOH, TEMANGGUNG', judul_y=222, judul_pemicu=round(max(.9, w1), 2), pil=[pil('PANEN: FEBRUARI–APRIL', 'hijau', round(w1 + .4, 2))], peta=peta(S1['temanggung'], 11, G(LB['temanggung'], TB('temanggung') - .3, label=False)),
  popup=[layar('h_temanggung', w2 - .08, w4 + .15, LB['temanggung'], 'FOTO: EKO SUSANTO/DETIKJATENG', fokus=[.5, .5], kuat=1.2), stiker('MBAH DUREN', w3 - .05, w4 - w3 - .05, x=540, y=560, fs=78, warna='kuning', rot=-.04), susun(w4 + .05, T - .5, kf('a_temanggung', w4 + .05, 'DOA SEBELUM PANEN, 2023', 'EKO SUSANTO/DETIKJATENG', rot=-.018, warna='hijau'))],
  info=[kartu('temanggung', w4 + .2, T - .45, 'Durian Ngropoh', 'Kec. Kranggan, Temanggung', [('kalender', 'Feb–Apr'), ('uang', '±Rp40 ribu/kg · 2026')], cepat=2.8)])
# ================ 4. Banjarnegara
w1, w2, w3, w4 = tk('banjarnegara', 'gembongan', 1.9), tk('banjarnegara', 'masih', 3.6), tk('banjarnegara', 'satu', 5.0), tk('banjarnegara', 'lima', 6.0); T = l('banjarnegara')
s('banjarnegara').update(judul='GEMBONGAN, BANJARNEGARA', judul_pemicu=round(max(.9, w1 - .2), 2), pil=[pil('PANEN SUSULAN: JUNI–JULI', 'ungu', round(w1 + .3, 2))], peta=peta(S1['banjarnegara'], 11, G(LB['banjarnegara'], TB('banjarnegara') - .3, label=False)),
  popup=[BULAN('JUNI', .05, w1 - .25), layar('h_banjarnegara', w1 + .65, w3 - .05, LB['banjarnegara'], 'FOTO: HENI PURWONO/EDUKATOR', fokus=[.5, .5], kuat=1.2), stiker('MASIH ADA!', w2, w3 - w2 - .3, x=540, y=1120, fs=66, warna='hijau', rot=-.04), susun(w3 - .15, T - .5, kf('a_banjarnegara', w3 - .15, 'DAFTAR JENISNYA DITEMPEL', 'UJE HARTONO/DETIKJATENG', rot=.018, warna='ungu')), stiker('1 POHON,|15 JENIS!', w4 - .1, T - w4 - .6, x=790, y=900, fs='40|60', warna='krem|kuning', rot=.05)],
  info=[kartu('banjarnegara', w3 + .05, T - .45, 'Durian Gembongan', 'Kec. Sigaluh, Banjarnegara', [('kalender', 'Jun–Jul, Nov–Mar'), ('uang', 'mulai Rp30 ribu · 2026')], cepat=2.6)])
# ================ 5. Pekalongan, juaranya
w1, w2, w3, w4, w5 = tk('pekalongan', 'juara.', 1.9), tk('pekalongan', 'rogoselo,', 2.8), tk('pekalongan', 'mingsri.', 4.9), tk('pekalongan', 'kata', 5.6), tk('pekalongan', 'lima!', 7.7); T = l('pekalongan')
s('pekalongan').update(judul='ROGOSELO, PEKALONGAN', judul_pemicu=round(max(.9, w2 - .1), 2), pil=[pil('MULAI AGUSTUS, PUNCAK JAN–FEB', '#a86400', round(w2 + .4, 2))], peta=peta(S1['pekalongan'], 11, G(LB['pekalongan'], TB('pekalongan') - .3, label=False)),
  popup=[BULAN('AGUSTUS', .05, w1 - .5), benda('raja', max(TB('pekalongan') + 1.0, w1 + .05), w2 + .75, y=800, lebar=400), stiker('INI DIA|JUARANYA!', w1 + .15, w2 - w1 + .17, x=540, y=1260, fs='40|58', warna='krem|kuning', rot=-.03), layar('h_mingsri', w2 + .7, w4 + .15, LB['pekalongan'], 'FOTO: YUSUF BASTIAR/KOMPAS.COM', fokus=[.5, .5], kuat=1.2), stiker('DURIAN MINGSRI', w3 - .3, w4 - w3 + .25, x=540, y=1130, fs=60, warna='kuning', rot=-.03), susun(w4 + .05, T - .5, kf('a_kebun', w4 + .05, 'KEBUN ROGOSELO, 2024', 'ROBBY BERNARDI/DETIKJATENG', rot=-.018, warna='emas')), stiker('CUMA 5 POHON!', w5 - .55, T - w5 - .0, x=540, y=940, fs=62, warna='merah', rot=.03)],
  info=[kartu('pekalongan', w4 + .2, T - .45, 'Durian Mingsri', 'Rogoselo, Kec. Doro', [('kalender', 'Agu, Jan–Feb'), ('uang', 'Rp30–150 ribu/buah · 2026')], cepat=2.6)])
# ================ 6. Wonosobo
w1, w2, w3, w4, w5 = tk('wonosobo', 'wilayu,', 1.1), tk('wonosobo', 'warganya', 2.6), tk('wonosobo', 'masjid.', 4.6), tk('wonosobo', 'bayar', 5.2), tk('wonosobo', 'sepuasnya', 6.7); T = l('wonosobo')
s('wonosobo').update(judul='WILAYU, WONOSOBO', judul_pemicu=round(max(.9, w1), 2), pil=[pil('PANEN: SEPTEMBER–OKTOBER', 'biru', round(w1 + .4, 2)), pil('PESTA DURIAN, OKTOBER 2026', 'biru', round(w4 + .3, 2))], peta=peta(S1['wonosobo'], 11, G(LB['wonosobo'], TB('wonosobo') - .3, label=False)),
  popup=[susun(w2 - .3, w4 + .1, kf('a_wonosobo', w2 - .3, 'HASIL PATUNGAN WARGA', 'FAJAR ARI WIBOWO/JOGLO JATENG', rot=.018, warna='biru')), layar('h_wonosobo', w4 - .15, T - .45, LB['wonosobo'], 'FOTO: LINTAS TOPIK', fokus=[.5, .5], kuat=1.1), stiker('RP100 RIBU,|MAKAN SEPUASNYA!', w5 - .3, T - w5 - .25, x=540, y=1090, fs='44|58', warna='krem|kuning', rot=-.03)],
  info=[kartu('wonosobo', w2 - .1, w4 + .05, 'Durian Wilayu', 'Kec. Selomerto, Wonosobo', [('kalender', 'Sep–Okt'), ('uang', 'Rp100 ribu sepuasnya · 2026')], cepat=2.4)])
# ================ 7. Magelang
w1, w2, w3, w4 = tk('magelang', 'suran,', 1.0), tk('magelang', 'duriannya', 2.5), tk('magelang', 'diikat', 4.3), tk('magelang', 'dikerek', 6.0); T = l('magelang')
s('magelang').update(judul='SURAN, MAGELANG', judul_pemicu=round(max(.9, w1), 2), pil=[pil('PANEN: OKTOBER–NOVEMBER', '#0b7f79', round(w1 + .4, 2))], peta=peta(S1['magelang'], 11, G(LB['magelang'], TB('magelang') - .3, label=False)),
  popup=[layar('h_magelang', w2 - .08, w3 - .1, LB['magelang'], 'FOTO: RIFQY FAIZA RAHMAN/TELUSURI', fokus=[.5, .55], kuat=1.3), stiker('NGGAK DITUNGGU JATUH', w2 + .2, w3 - w2 - .4, x=540, y=1130, fs=46, warna='krem', rot=-.03), susun(w3 - .2, T - .5, kf('a_magelang', w3 - .2, 'DIIKAT DULU DI POHONNYA', 'RIFQY FAIZA RAHMAN/TELUSURI', rot=.018, warna='tosca')), stiker('DIKEREK TURUN!', w4 - .1, T - w4 - .6, x=540, y=940, fs=58, warna='kuning', rot=-.04)],
  info=[kartu('magelang', w3, T - .45, 'Durian Suran', 'Surojoyo, Kec. Candimulyo', [('kalender', 'Okt–Nov'), ('uang', 'mulai Rp25 ribu · 2026')], cepat=2.4)])
# ================ 8. Rembang
w1, w2, w3, w4 = tk('rembang', 'criwik,', 1.0), tk('rembang', 'saking', 2.4), tk('rembang', 'tugu', 4.3), tk('rembang', 'mulai', 6.6); T = l('rembang')
s('rembang').update(judul='CRIWIK, REMBANG', judul_pemicu=round(max(1.1, w1 + .1), 2), pil=[pil('PANEN: NOVEMBER–FEBRUARI', 'pink', round(max(1.4, w1 + .5), 2))], peta=peta(S1['rembang'], 11, G(LB['rembang'], TB('rembang') - .3, label=False)),
  popup=[BULAN('DESEMBER', .05, w1), layar('h_tugu', w2 + .1, w4 - .15, LB['rembang'], 'FOTO: PEMKAB REMBANG', fokus=[.5, .5], kuat=1.2), stiker('TUGU DURIAN|RAKSASA!', w3 - .05, w4 - w3 - .35, x=540, y=1130, fs='46|70', warna='krem|kuning', rot=-.03), susun(w4 - .25, T - .5, kf('a_rembang', w4 - .25, 'PANEN CRIWIK, DESEMBER 2026', 'MEMANGGIL.CO', rot=.018, warna='pink')), stiker('MULAI|15 RIBU!', w4 + .15, T - w4 - .75, x=780, y=900, fs='36|56', warna='krem|kuning', rot=.05)],
  info=[kartu('rembang', w4 - .05, T - .45, 'Durian Criwik', 'Kec. Pancur, Rembang', [('kalender', 'Nov–Feb'), ('uang', 'Rp15–120 ribu/buah · 2026')], cepat=3.0)])
# ================ tujuh lagi, lalu kalender 12 bulan
v1 = tk('kalender', 'tujuh', 1.4); v2 = tk('kalender', 'screenshot', 15.0); v3 = tk('kalender', 'lengkapnya', 13.8); T = l('kalender'); BK = json.load(open('batas_kal.json')); SBT = dict(tegal='lembasari,', banyumas='alasmalang,', purbalingga='bantarbarang,', purworejo='hulosobo,', kabsemarang='brongkol,', karanganyar='gempolan,', wonogiri='pogog,'); EXT = {k: tk('kalender', SBT[k], 2.4 + 1.6 * i) for i, k in enumerate(EX)}
s('kalender').update(judul=None, pil=[], peta=peta(TENGAH, 9, *[G(k.upper(), EXT[k] - .05, label=False) for k in EX if k not in JPI]), popup=[gel(k, 'g_' + k, EXT[k] + .12, v3 - .1 + .02 * i, v[2], v[3], v[4], 88) for i, (k, v) in enumerate(EX.items())]
  + [stiker('MASIH KURANG?', .1, v1 - .45, x=540, y=250, fs=60, warna='krem', rot=-.03), stiker('TUJUH LAGI!', v1 - .1, v3 - v1 - .1, x=540, y=250, fs=76, warna='kuning', rot=-.03)]
  + [dict(benda('kal15', v3 - .05, T - .45, y=868, lebar=930, rot=0))] + [stiker('SCREENSHOT DULU!', v2 - .05, T - v2 - .5, x=540, y=205, fs=48, warna='merah', rot=-.03)])
s('kalender')['popup'][len(EX) + 2]['gambar_isi'][0]['baris_muncul'] = dict(batas=[round(b, 5) for b in BK], t=[round(.3 + .095 * i, 2) for i in range(15)])
# ================ penutup: kartu TIM maju bergantian (permintaan user 30-12-2026, seperti Madiun), lalu peta lengkap
z1, z2, z3, z4, z5 = tk('penutup', 'disambar', .6), tk('penutup', 'makan', 1.9), tk('penutup', 'sepohon', 3.6), tk('penutup', 'tulis', 4.9), tk('penutup', 'simpan', 6.1); T = l('penutup')
s('penutup').update(judul='KAMU TIM MANA?', judul_y=300, judul_pemicu=.2, pil=[], peta=peta(TENGAH, 9),
  popup=[dict(jenis='kipas', pemicu=.1, durasi=round(z4 + .1, 2), y=880, catatan='FOTO: RADAR KUDUS · LINTAS TOPIK · DETIKJATENG', isi=[dict(gambar=foto(g_ + '.jpg'), judul=j, sub=u, warna=w, fokus=[.5, .5], pemicu=round(p, 2), cap=c) for g_, j, u, w, p, c in (('tim_petir', 'TIM DISAMBAR PETIR', 'Durian Tarmin, Jepara', 'merah', z1, 'CETAR!'), ('tim_sepuas', 'TIM MAKAN SEPUASNYA', 'Wilayu, Wonosobo', 'biru', z2, 'KENYANG!'), ('tim_lima', 'TIM SEPOHON 15 JENIS', 'Gembongan, Banjarnegara', 'ungu', z3, 'LENGKAP!'))])]
    + [gel(k, g_, z4 + .15 + .07 * i, T + .1, n.split(' ·')[0], dx, dy, 80) for i, (k, (dx, dy, g_, n)) in enumerate(LET.items())]
    + [stiker('TULIS DI KOMENTAR!', z4, z5 - z4 - .1, x=540, y=1385, fs=42, warna='kuning', rot=-.03), stiker('SIMPAN DULU!', z5, max(.9, T - z5 - .1), x=540, y=1385, fs=46, warna='merah', rot=.03)])
EKOR = 3.5
# ================ kamera
def ikk(t, dd=0, dm=0, da=0, e='inOutSine'): kunci(t, TENGAH, IKK['jarak_km'] + dd, IKK['miring'] + dm, da, e)
def naik_turun(p, q, t0, t1, d0, d1, m0, m1, a1, off0, off1):
    a0 = ARAH['v']; n = round((t1 - t0) / .12)
    for i in range(n + 1): w = i / n; h = hl(w); j = hl(w / .6) if d1 < d0 / 3 else hl((w - .4) / .6); kunci(t0 + (t1 - t0) * w, [lem(p[0], q[0], j), lem(p[1], q[1], j)], math.exp(lem(math.log(d0), math.log(d1), h)), lem(m0, m1, h), lem(a0, a1, h), off=lem(off0, off1, h))
kunci(0, TENGAH, 3200, 6, -10); kunci(tt('ikhtisar', 1.9), TENGAH, IKK['jarak_km'] + 40, 12, -1, 'inOutSine'); kunci(tt('ikhtisar', nh), TENGAH, IKK['jarak_km'], IKK['miring'], 1, 'inOutSine'); kunci(tt('ikhtisar', a3 - .55), TENGAH, IKK['jarak_km'] - 110, IKK['miring'], 2, 'inOutSine')
kunci(tt('ikhtisar', a3 + .3), S1['pekalongan'], 360, 26, -4, 'inOutCubic'); kunci(ujung('ikhtisar', .12), S1['pekalongan'], 325, 28, 0, 'inOutSine')
kunci(tt('hook', .25), TENGAH, 2950, 6, -34, 'lin'); kunci(MEND - .9, TENGAH, 2700, 8, -28); kunci(MEND, TENGAH, IKK['jarak_km'] + 10, 18, -3, 'inOutCubic'); ikk(ujung('hook', 0), dd=-20, dm=6, da=4); ikk(ujung('tanya', -1.0), dd=-50, dm=9, da=8); kini = TJ['jepara']
naik_turun(TENGAH, kini, ujung('tanya', -1.0), tt('jepara', 1.8), IKK['jarak_km'] - 50, DP, IKK['miring'] + 9, MP, -8, 0, OP)
for k in URUT:      # cincin memancar saat rute tiba, seperti Wonogiri (permintaan user 31-12-2026)
    for q in s(k)['peta']['gumpalan']:
        if q['penanda'] == LB[k]: q['denyut'] = dict(mulai=round(1.35 if k == 'jepara' else TB(k) - .05, 2), sampai=round(l(k) - .7, 2), r_km=14.5, bidang_km=2.6)
A_ = dict(klaten=8, temanggung=-8, banjarnegara=8, pekalongan=-8, wonosobo=8, magelang=-8, rembang=10)
for sebelum, k in zip(URUT, URUT[1:]):
    a = ujung(sebelum, -BERANGKAT); d_, pk = tiba(k); putar(a, kini, (14 if ARAH['v'] < 0 else -14)); terbang(LURUS[k], a, a + d_, DP, DP, pk, a1=A_[k], turun=.6, putar=10); jalan(k, a, a + d_); kini = TJ[k]
putar(ujung('rembang', -1.0), kini, 12); naik_turun(kini, TENGAH, ujung('rembang', -1.0), tt('kalender', 1.7), DP, IKK['jarak_km'] - 20, MP, IKK['miring'] + 6, -4, OP, 0); ikk(ujung('kalender', 0), dm=4, da=2); ikk(ujung('penutup', EKOR), dd=-30, dm=6, da=7)
for q in KAM:
    a = max(i for i in range(len(L)) if T0[i] <= q['t'] + 1e-6 or i == 0); t_ = q.pop('t'); S[a].setdefault('kamera3d', []).append(dict(pemicu=round(t_ - T0[a], 3), **q))
assert all(a.get('kamera3d') for a in S), [i for i, a in enumerate(S) if not a.get('kamera3d')]
for a in S:
    for q in a.get('popup', []) + a.get('info', []):
        for k in [k for k, v in q.items() if v is None]: q.pop(k)
        if len(KATA) < len(VO): q['durasi'] = max(.5, q.get('durasi', 1))      # putaran pertama: waktu kata belum diukur
        assert q.get('durasi', 1) > .3, (VO[S.index(a)][0], q.get('teks') or q.get('nama') or q.get('gambar_isi') or q.get('gambar'), q.get('durasi'))
# ================ kabupaten menyala
def nyala(a, t0, t1, kuat=1): return dict(adegan=NO[a], pemicu=round(t0, 2), durasi=round(t1 - t0, 2), kuat=kuat)
SBL = dict(zip(URUT, ['tanya'] + URUT)); Rp = 200
AREA = dict(berkas='data/kab_semua.geojson', jangkau=31, isi=[dict(nama=NM[k][0].title(), warna=NM[k][1], asal=S1[k], nyala=[nyala('ikhtisar', .55 + .2 * KU0.index(k), 1.0 + .2 * KU0.index(k), .9)] + ([nyala('ikhtisar', KT_[k] - .1, nh)] if k in KT_ else []) + ([nyala('ikhtisar', a3 - .15, l('ikhtisar') + .3), nyala('hook', h2 + .3, l('hook') + .3)] if k == 'pekalongan' else []) + [nyala('tanya', JP[k], ujung('tanya', .3 if k == 'jepara' else -.4) - T0[NO['tanya']]), nyala(SBL[k], l(SBL[k]) - .9, ujung(k, -.2) - T0[NO[SBL[k]]]), nyala('kalender', .3 + .1 * i, ujung('penutup', EKOR + 1) - T0[NO['kalender']])]) for i, k in enumerate(URUT)])
k_ = 24.8 / Rp
SB = dict(judul_video='Raja Durian Jawa Tengah', kredit='Citra: Esri · Peta: © OpenStreetMap, BPS/OCHA · Data: Distanbun Jateng 2024, Kemenhut · Foto: tertulis', label_wilayah='JAWA TENGAH',
  kata_kunci=['juara', 'durian', 'Banyumas', 'Bawor', 'Sepuluh', 'Jepara', 'Petruk', 'lima', 'Temanggung', 'tiga', 'Semarang', 'dua', 'Pekalongan', 'empat', 'puluh', 'ribu', 'ton', 'kali', 'lipat', 'bulan', 'Januari', 'Kecapi', 'Tarmin', 'petir', 'berbuah', 'Februari', 'Randulanang', 'Klaten', 'disebar', 'direbutin', 'apem', 'Maret', 'Ngropoh', 'Mbah', 'Duren', 'berdoa', 'Juni', 'Gembongan', 'Banjarnegara', 'satu', 'pohon', 'belas', 'jenis', 'Agustus', 'Rogoselo', 'Mingsri', 'September', 'Wilayu', 'Wonosobo', 'patungan', 'masjid', 'seratus', 'sepuasnya', 'November', 'Suran', 'Magelang', 'diikat', 'dikerek', 'tali', 'Desember', 'Criwik', 'Rembang', 'tugu', 'raksasa', 'tujuh', 'Screenshot', 'komentar', 'simpan'],
  jeda_antar_adegan=JEDA, ekor=EKOR, peta=dict(mosaic=['mosaic_esri_z8.jpg', 'mosaic_esri_z10.jpg'], rinci=[f'rinci/{k}.jpg' for k in URUT], jalan_putih=True, jalan_luas=dict(dekat=8, jauh=7, jarak=1900), area=AREA, wilayah='data/prov.json', kamera=dict(lon=TENGAH[0], lat=TENGAH[1], zoom=9), penanda={k: dict(lonlat=v[0], warna=v[1], tanpa_label_sampai=round(ujung('tanya'), 2), gumpal=round(.022 * k_ * 3.2, 4)) for k, v in PIN.items()} | {k.upper(): dict(lonlat=v[0], warna=v[1], tanpa_label=True, gumpal=round(.022 * k_ * 3.2, 4)) for k, v in EX.items()}, rute=RUTE, model=[]),
  **{'3d': dict(acuan='jelajah_popup', cta_durasi=round(EKOR - .1, 2), bangunan_pusat=TENGAH, mendarat_t=MEND, terjun_dari=1.5, pembuka_jauh=.12, pin_min=.0145, pin_maks=120, pin_skala=.7, riak_skala=.03, tilt_shift=0, blur_gerak=.2, riak_lebar=.0022, rona_wilayah=.62, kabut_rapat=.00014, kilat_transisi=.3, pohon=False, bangunan=False, terang=1.4, tirai=1, tirai_jauh=True, redup=1.05, huruf='komik', kamera_min=.012, foto_hidup=True, subtitle_rapi=True, logo_akun=True, pin_sembunyi_dekat=0, osm_zoom=9, jalan_putih_alfa=.55, jenis_isi='kalender', pembuka_tebakan=True, peningkatan=['pin_min', 'pin_maks', 'riak_skala', 'riak_lebar', 'kabut_rapat', 'pin_sembunyi_dekat', 'osm_zoom', 'kamera_min', 'jalan_putih_alfa'])}, adegan=S)
json.dump(SB, open('storyboard.json', 'w'), ensure_ascii=False, indent=1); print('adegan', len(S), 'durasi %.1f' % (T0[-1] + EKOR), 'mendarat', MEND, 'terbang', {k: tuple(round(x, 1) for x in tiba(k)) for k in LURUS})
