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
URUT = ['majalengka', 'cianjur', 'subang', 'tasik', 'ciamis', 'pangandaran', 'sukabumi', 'bogor']
S1 = dict(majalengka=[108.3672, -6.7813], cianjur=[107.1651, -6.7828], subang=[107.6886, -6.6541], tasik=[108.2536, -7.4835], ciamis=[108.5342, -7.5582], pangandaran=[108.5114, -7.5900], sukabumi=[106.4990, -6.9574], bogor=[106.6338, -6.6143])
TJ = {**S1, 'ciamis': [108.46, -7.45], 'pangandaran': [108.52, -7.68]}      # tujuan kamera: dua kampung terakhir cuma 4 km terpisah, jadi kameranya diarahkan ke kabupatennya masing-masing
NM = dict(majalengka=('MAJALENGKA', 'ungu'), cianjur=('CIANJUR', 'biru'), subang=('SUBANG', 'hijau'), tasik=('TASIKMALAYA', 'emas'), ciamis=('CIAMIS', 'oranye'), pangandaran=('PANGANDARAN', 'tosca'), sukabumi=('SUKABUMI', 'pink'), bogor=('BOGOR', 'merah'))
KU = URUT; KU0 = ['bogor', 'sukabumi', 'cianjur', 'subang', 'majalengka', 'tasik', 'ciamis', 'pangandaran']      # urutan jatuh pin: barat ke timur
LB = {k: f'{i + 1} · {NM[k][0]}' for i, k in enumerate(KU)}; PIN = {LB[k]: (S1[k], NM[k][1]) for k in KU0}
EX = dict(rumpin=([106.6197, -6.4701], 'merah', 'RUMPIN, BOGOR', -45, -185), jonggol=([107.0448, -6.4723], 'merah', 'JONGGOL, BOGOR', 55, -190), buahdua=([107.9567, -6.7034], 'biru', 'BUAHDUA, SUMEDANG', 0, -265), kuyambut=([107.9024, -7.1686], 'ungu', 'KUYAMBUT, GARUT', -140, 205), benteng=([108.3496, -7.3401], 'oranye', 'BENTENG, CIAMIS', -30, 165), karyamukti=([108.5863, -7.4075], 'hijau', 'KARYAMUKTI, BANJAR', 60, -215))      # enam lagi: pin + bulatan bulan
TENGAH = (107.60, -6.92); IKK = dict(jarak_km=840, miring=16, arah=0)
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
def gkartu(): NK[0] += 1; return GK[(NK[0] - 1) % 4]      # gerak foto di kartu, bergantian: masuk, keluar, geser kiri, geser kanan
def gel(k, n, t, sampai, nama, dx, dy, r=92): return dict(jenis='gelembung', gambar=foto(n + '.jpg'), penanda=LB[k], pemicu=round(t, 2), durasi=round(sampai - t, 2), dx=dx, dy=dy, r=r, warna=NM[k][1], nama=nama)
def kf(n, t, judul, kr, w=960, h=620, x=540, y=800, rot=-.02, **k): return dict(gerak3d=gkartu(), gambar=foto(n + '.jpg'), masuk='impak', pemicu=round(t, 2), judul=judul, kredit='FOTO: ' + kr, x=x, y=y, w=w, h=h, rot=rot, **k)      # foto asli dari kampungnya
def susun(t, sampai, *isi): return dict(jenis='susun', pemicu=round(t, 2), durasi=round(sampai - t, 2), isi=list(isi))
def layar(n, t, sampai, pin, kr, **k): return dict(jenis='layar', gambar=foto(n + '.jpg'), pemicu=round(t, 2), durasi=round(sampai - t, 2), penanda=pin, kredit=kr, **k)
# ================ 0. poster + tebak-tebakan
a0 = 1.12; a3 = tk('ikhtisar', 'tasikmalaya!', 11.09); T = l('ikhtisar'); aj = tk('ikhtisar', 'juaranya,', 10.22)
# kandidat naik pelan-pelan: (kampung, foto, nama di foto, geser foto, tulisan jawaban, tempelan di foto); peringkat BPS Jabar 2025
KD = [('subang', 'g_subang', 'SUBANG', 40, -165, 92, '10 BESAR AJA|NGGAK MASUK!', 'DI LUAR|10 BESAR'), ('majalengka', 'g_perwira', 'MAJALENGKA', 85, -215, 108, 'NOMOR 5!', 'NO. 5'), ('bogor', 'g_cengal', 'BOGOR', -30, -215, 108, 'NOMOR 3!', 'NO. 3'), ('cianjur', 'g_cianjur', 'CIANJUR', -10, 215, 108, 'NOMOR 2!', 'NO. 2')]
KT_ = {k: tk('ikhtisar', k + '?', 2.45 + 2 * i) for i, (k, *_) in enumerate(KD)}; KJ = {k: tk('ikhtisar', 'sepuluh', 3.12) if i == 0 else tk('ikhtisar', 'nomor', 4 + 2 * i, i - 1) for i, (k, *_) in enumerate(KD)}; KS = [KT_[k] for k, *_ in KD[1:]] + [aj]
JPI = {**{k: round(t - .05, 2) for k, t in KT_.items()}, 'tasik': round(a3 - .05, 2)}; XY = dict(subang=(603, 650), majalengka=(900, 625), bogor=(150, 600), cianjur=(365, 1075))
def kandidat():
    R = []
    for (k, g_, nm, dx, dy, r, jw, tp), sd in zip(KD, KS):
        t, q = KT_[k], KJ[k]; R += [gel(k, g_, t + .12, aj - .05, nm, dx, dy, r), stiker(nm + '?', t, q - t - .06, x=540, y=1365, fs=78 if len(nm) < 9 else 66, warna='krem', rot=-.03), stiker(jw, q - .04, sd - q - .04, x=540, y=1362, fs='44|58' if '|' in jw else 84, warna='krem|merah' if '|' in jw else 'kuning', rot=.03), stiker(tp, q + .25, aj - q - .28, x=XY[k][0], y=XY[k][1] + 45, fs='17|21' if '|' in tp else 34, warna='krem|merah' if '|' in tp else 'kuning', rot=-.06)]
    return R
s('ikhtisar').update(judul=None, radar=False, wilayah_pemicu=.9, label_wilayah_pemicu=99, pil=[], peta=peta(TENGAH, 9, *[G(LB[k], t_, label=False) for k, t_ in JPI.items()]),
  popup=[dict(jenis='poster', pemicu=-1.25, durasi=round(a3 + .8, 2), kecil=1.7, y=640, y_kecil=318, skala_kecil=.47, lencana='PRODUKSI TERBANYAK · DATA BPS', sinar_warna=['#ffe9a8', '#e0912a', '#6d1f0c', 'rgba(80,16,4,0.42)'], baris=[dict(teks='RAJA', warna='oranye', fs=300), dict(teks='DURIAN', warna='krem', fs=262), dict(teks='JAWA BARAT', warna='merah', fs=165)],
      gambar_isi=[dict(gambar='foto/raja_stiker.png', x=0, y=770, lebar=520, rot=-.02)])]
      + [stiker('SIAPA|JUARANYA?', a0, KT_['subang'] - a0 - .3, x=540, y=1205, fs='54|78', warna='krem|kuning', rot=-.04)] + kandidat()
      + [gel('tasik', 'g_layung', a3 + .12, T - .1, 'SI LAYUNG', 255, 200, 150), gel('tasik', 'g_salopa', a3 + .34, T - .1, 'DURIAN SALOPA', -265, 205, 132), stiker('TASIK|MALAYA!', a3 - .1, T - a3 + .05, x=540, y=430, fs='104|118', warna='kuning|oranye', rot=-.04), stiker('NOMOR 1!', a3 + .45, T - a3 - .45, x=540, y=1385, fs=64, warna='kuning', rot=.03)])
# ================ hook: raja di singgasana + angka BPS, lalu dua kali Bogor
h1, h2, h3 = tk('hook', 'dua', .8, 0), tk('hook', 'dua', 3.2, 1), tk('hook', 'bogor!', 4.0); T = l('hook'); h2 = max(h2, 3.0); MEND = round(tt('hook', h2) + .75, 2)
s('hook').update(judul='RAJANYA TASIKMALAYA', judul_pemicu=round(h2 + .7, 2), pil=[], peta=peta(TENGAH, 9),
  popup=[dict(jenis='belah', gambar='foto/kebun_stiker.png', pemicu=.1, masuk='lingkaran', iris=round(h2 - .35, 2), sudut=-14, tengah=.52, zoom=1.0, serpihan=['emas', 'krem'], poster=dict(sinar_warna=['#ffe9a8', '#e0912a', '#6d1f0c', 'rgba(80,16,4,0.42)'], y=960, teks_y=-640, baris=[], gambar_isi=[dict(gambar='foto/kebun_stiker.png', x=0, y=-170, lebar=960, rot=-.02, tunda=.05), dict(gambar='foto/t_salopa.png', x=-262, y=245, lebar=500, rot=-.05, tunda=.55), dict(gambar='foto/t_layung.png', x=262, y=255, lebar=500, rot=.05, tunda=1.0)])),
         stiker('PANEN SETAHUN', .55, h2 - .95, x=540, y=250, fs=62, warna='krem', rot=-.04), stiker('23 RIBU TON+', h1 - .1, h2 - h1 - .4, x=540, y=390, fs=80, warna='kuning', rot=-.03),
         gel('tasik', 'g_layung', h2 + .62, T - .05, 'TASIKMALAYA', -210, 45, 150), gel('bogor', 'g_cengal', h2 + .85, T - .05, 'BOGOR', 40, 245, 84),
         stiker('2X LIPAT|BOGOR!', h2 + .55, T - h2 - .65, x=560, y=575, fs='58|80', warna='krem|merah', rot=-.04)])
# ================ tiap bulan ada yang panen: delapan pin jatuh satu-satu
q1, q2 = tk('tanya', 'tiap', 2.6), tk('tanya', 'kalendernya.', 4.3); T = l('tanya'); JP = {k: round(.3 + .3 * i, 2) for i, k in enumerate(URUT)}
LET = dict(majalengka=(60, -235, 'g_perwira', 'MAJALENGKA · JAN'), cianjur=(50, 255, 'g_cianjur', 'CIANJUR · DES'), subang=(0, -225, 'g_subang', 'SUBANG · NOV'), tasik=(-150, 50, 'g_layung', 'TASIK · FEB'), ciamis=(85, -215, 'g_ciamis', 'CIAMIS · APR'), pangandaran=(70, 25, 'g_pangandaran', 'PANGANDARAN · JUN'), sukabumi=(20, 165, 'g_sukabumi', 'SUKABUMI · AGU'), bogor=(-20, -245, 'g_bogor', 'BOGOR · SEP'))
s('tanya').update(judul=None, pil=[pil('DATA KEMENTERIAN KEHUTANAN', 'hijau', round(q1 + .4, 2))], peta=peta(TENGAH, 9, *[G(LB[k], JP[k], label=False) for k in URUT if k not in JPI]),
  popup=[gel(k, g_, JP[k] + .12, T - .95 + .03 * i, n, dx, dy, 84) for i, (k, (dx, dy, g_, n)) in enumerate(LET.items())] + [stiker('TIAP BULAN|ADA YANG PANEN!', q1 - .1, T - q1 - .15, x=540, y=275, fs='64|48', warna='kuning|krem', rot=-.03)])
# ================ 1. Majalengka
n1, n2, n3, n4 = tk('majalengka', 'sinapeul,', 1.0), tk('majalengka', 'pohon', 2.3), tk('majalengka', 'kata', 4.9), tk('majalengka', 'dua', 6.0); T = l('majalengka')
s('majalengka').update(judul='SINAPEUL, MAJALENGKA', judul_pemicu=round(max(1.2, n1 + .2), 2), pil=[pil('PANEN: NOVEMBER–MARET', 'ungu', round(n1 + .9, 2))], peta=peta(S1['majalengka'], 11, G(LB['majalengka'], 1.5, label=False)),
  popup=[BULAN('JANUARI', .05, n1 + .15), layar('h_perwira', n2 - .45, n2 + 1.65, LB['majalengka'], 'FOTO: NI LUH MADE PERTIWI/KOMPAS.COM', fokus=[.5, .5], kuat=1.2), susun(n2 + 1.55, T - .6, kf('a_pohon', n2 + 1.55, 'POHON INDUK PERWIRA', 'ININ NASTAIN/IDN TIMES', warna='ungu')), stiker('KATA PEMILIKNYA|200 TAHUN LEBIH!', n4 - .15, T - n4 - .5, x=540, y=930, fs='34|54', warna='krem|kuning', rot=-.04)],
  info=[kartu('majalengka', n2 + 1.75, T - .5, 'Durian Perwira', 'Sinapeul, Kec. Sindangwangi', [('kalender', 'Nov–Mar'), ('uang', 'Rp85 ribu/kg · 2026')], cepat=2.0)])
# ================ 2. Cianjur
p1, p2, p3, p4 = tk('cianjur', 'leuwikoja,', 1.4), tk('cianjur', 'roti', 3.2), tk('cianjur', 'kepeul,', 4.8), tk('cianjur', 'sekepalan', 5.7); T = l('cianjur'); p0 = max(TB('cianjur') - .1, p2 - .35)
s('cianjur').update(judul='LEUWIKOJA, CIANJUR', judul_pemicu=round(max(.9, p1), 2), pil=[pil('PANEN: DESEMBER–MARET', 'biru', round(p1 + .4, 2))], peta=peta(S1['cianjur'], 11, G(LB['cianjur'], TB('cianjur') - .3, label=False)),
  popup=[layar('h_leuwikoja', p2 - .95, p2 + .95, LB['cianjur'], 'FOTO: INFONEWS TV · LEUWIKOJA', fokus=[.5, .5], kuat=1.2), benda('roti', p2 - .15, p2 + .8, x=800, y=1060, lebar=320, rot=.05), stiker('SI ROTI', p2 - .08, .85, x=770, y=850, fs=60, warna='oranye', rot=.07), susun(p2 + .75, T - .5, kf('a_cianjur', p2 + .75, 'DURIAN CIANJUR', 'RISKI MAULANA/BERITASATU', rot=-.02, warna='biru')), benda('kepal', p3 - .1, T - .6, x=790, y=905, lebar=400, rot=.02, ketuk=(p4 - p3 + .1,)), stiker('SI KEPEUL', p3 + .05, T - p3 - .7, x=760, y=735, fs=50, warna='hijau', rot=.06)],
  info=[kartu('cianjur', p2 + .9, T - .45, 'Durian Leuwikoja', 'Kec. Mande, Cianjur', [('kalender', 'Des–Mar'), ('uang', 'Rp25–100 ribu · 2026')], cepat=2.2)])
# ================ 3. Subang
j1, j2, j3 = tk('subang', 'bunihayu,', 1.5), tk('subang', 'pinggir', 2.3), tk('subang', 'ramainya', 4.3); T = l('subang'); j0 = max(TB('subang') - .1, j2 - .3)
s('subang').update(judul='BUNIHAYU, SUBANG', judul_y=222, judul_pemicu=round(max(.9, j1 - .1), 2), pil=[pil('PANEN: SEPTEMBER–FEBRUARI', 'hijau', round(j1 + .4, 2))], peta=peta(S1['subang'], 11, G(LB['subang'], TB('subang') - .3, label=False)),
  popup=[layar('h_bunihayu', j2 - .4, j3 - .45, LB['subang'], 'FOTO: AHYA NURDIN/KOMPAS.COM', fokus=[.5, .5], kuat=1.2), stiker('SEPANJANG JALAN|ISINYA DURIAN!', j2 + .15, j3 - j2 - .75, x=540, y=1130, fs='46|60', warna='krem|kuning', rot=-.03), susun(j3 - .55, T - .5, kf('a_gantung', j3 - .55, 'LANGSUNG DARI KEBUNNYA', 'DWIKY MAULANA/DETIKJABAR · BUNIHAYU', rot=.02, warna='hijau'))],
  info=[kartu('subang', j3 - .35, T - .45, 'Lapak Bunihayu', 'Kec. Jalancagak, jalur Ciater', [('kalender', 'Sep–Feb'), ('uang', 'Rp70–135 ribu/kg · 2024')], cepat=2.8)])
# ================ 4. Tasikmalaya, juaranya
u1, u2, u3, u4 = tk('tasik', 'juaranya.', 2.0), tk('tasik', 'salopa,', 3.0), tk('tasik', 'layung,', 4.8), tk('tasik', 'senja.', 6.8); T = l('tasik'); u5 = tk('tasik', 'kuning', 5.4)
s('tasik').update(judul='SALOPA, TASIKMALAYA', judul_pemicu=round(max(.9, u2 - .2), 2), pil=[pil('PANEN: SEKITAR FEBRUARI–MARET', '#a86400', round(u2 + .3, 2))], peta=peta(S1['tasik'], 11, G(LB['tasik'], TB('tasik') - .3, label=False)),
  popup=[BULAN('FEBRUARI', .05, u1 - .35), susun(max(TB('tasik') - .4, u1 - .25), T - .6, kf('a_salopa', max(TB('tasik') - .4, u1 - .25), 'INI DIA JUARANYA!', 'SINDONEWS · DURIAN SALOPA', w=720, rot=-.03, x=480, warna='emas'), kf('a_layung', u3 - .1, 'DURIAN SI LAYUNG', 'DOK. ISTIMEWA/MERDEKA.COM', rot=.018, warna='emas')), benda('raja', u1 + .1, u3 - .3, x=870, y=850, lebar=300, rot=.04), benda('layung', u5 - .1, T - .7, x=850, y=900, lebar=300, rot=.05, ketuk=(.5,)), stiker('WARNA|SENJA!', u5 + .5, T - u5 - 1.2, x=830, y=640, fs='38|50', warna='krem|oranye', rot=.07)],
  info=[kartu('tasik', u3 + .1, T - .5, 'Durian Si Layung', 'Kec. Salopa, Tasikmalaya', [('kalender', 'Feb–Mar'), ('uang', 'mulai Rp15 ribu · 2024')], cepat=2.2)])
# ================ 5. Ciamis
c1, c2, c3, c4, c5, c6 = tk('ciamis', 'kalijaya,', 1.2), tk('ciamis', 'duriannya', 2.3), tk('ciamis', 'landak,', 4.2), tk('ciamis', 'susu,', 5.0), tk('ciamis', 'ucil.', 6.3), tk('ciamis', 'mulai', 7.0); T = l('ciamis'); c0 = max(TB('ciamis') - .1, c2 - .2)
s('ciamis').update(judul='KALIJAYA, CIAMIS', judul_pemicu=round(max(.9, c1 - .1), 2), pil=[pil('PANEN: FEBRUARI–MEI', 'oranye', round(c1 + .4, 2)), pil('2026: MUNDUR KE MEI–JUNI', 'oranye', round(c3 - .3, 2))], peta=peta(S1['ciamis'], 11, G(LB['ciamis'], TB('ciamis') - .3, label=False)),
  popup=[susun(c0, T - .6, kf('a_kalijaya', c0, 'DURIAN KALIJAYA', 'DADANG HERMANSYAH/DETIKJABAR', rot=-.018, warna='oranye'), kf('a_festival', c6 + .22, 'FESTIVAL KALIJAYA, 2018', 'DADANG HERMANSYAH/DETIKCOM', rot=.02, warna='oranye')), benda('landak', c3 - .15, c6 + .2, x=210, y=800, lebar=230, rot=-.03, ketuk=(.4,)), stiker('SI LANDAK', c3 - .1, c6 - c3 + .3, x=235, y=975, fs=36, warna='oranye', rot=-.04), stiker('SI SUSU', c4 - .1, c6 - c4 + .3, x=565, y=965, fs=36, warna='krem', rot=.03), stiker('SI UCIL', c5 - .1, c6 - c5 + .3, x=865, y=970, fs=36, warna='hijau', rot=-.03), stiker('MULAI|15 RIBU!', c6 + .5, T - c6 - 1.15, x=745, y=935, fs='34|52', warna='krem|kuning', rot=.05)],
  info=[kartu('ciamis', c0 + .7, T - .5, 'Durian Kalijaya', 'Kec. Banjaranyar, Ciamis', [('kalender', 'Feb–Mei'), ('uang', 'Rp15–150 ribu/buah · 2026')], cepat=2.0)])
# ================ 6. Pangandaran
g1, g2, g3, g4, g5 = tk('pangandaran', 'bangunkarya,', 1.5), tk('pangandaran', 'pernah', 2.9), tk('pangandaran', 'jatuh', 4.5), tk('pangandaran', 'eh,', 5.3), tk('pangandaran', 'fosil', 6.2); T = l('pangandaran')
s('pangandaran').update(judul='BANGUNKARYA, PANGANDARAN', judul_pemicu=round(max(.9, g1 - .1), 2), pil=[pil('PANEN: MEI–JULI, PUNCAKNYA JUNI', '#0b7f79', round(g1 + .5, 2))], peta=peta(S1['pangandaran'], 11, G(LB['pangandaran'], TB('pangandaran') - .3, label=False)),
  popup=[BULAN('JUNI', .05, g1 - .1), layar('h_fosil', g4 - .1, T - .45, LB['pangandaran'], 'FOTO: ISTIMEWA/DETIKJABAR', fokus=[.5, .5], kuat=1.2), susun(max(g2 - .1, TB('pangandaran')), g4 + .15, kf('a_bangunkarya', max(g2 - .1, TB('pangandaran')), 'FESTIVAL DURIAN BANGUNKARYA', 'ALDI NUR FADILAH/DETIKJABAR, 2023', rot=.018, warna='tosca')), stiker('GEDEBUK!', g3 - .05, g4 - g3 - .1, x=780, y=620, fs=56, warna='oranye', rot=.09), dict(jenis='hujan', pemicu=round(g3 - .5, 2), durasi=1.2, n=12, belakang=True), stiker('LHO, KOK|FOSIL LAUT?!', g5 - .1, T - g5 - .55, x=540, y=640, fs='58|78', warna='krem|merah', rot=-.03)],
  info=[kartu('pangandaran', g2 + .3, g4 + .1, 'Durian Bangunkarya', 'Kec. Langkaplancar, Pangandaran', [('kalender', 'Mei–Jul'), ('uang', 'Rp25–100 ribu · 2023')], cepat=2.0)])
# ================ 7. Sukabumi
r1, r2, r3, r4 = tk('sukabumi', 'cikakak,', 1.0), tk('sukabumi', 'jagoannya', 2.3), tk('sukabumi', 'dua', 4.3), tk('sukabumi', 'sejuta', 5.6); T = l('sukabumi'); r0 = max(TB('sukabumi') - .1, r2 - .1)
s('sukabumi').update(judul='CIKAKAK, SUKABUMI', judul_pemicu=round(max(1.1, r1 + .2), 2), pil=[pil('PANEN: AGUSTUS DAN DESEMBER', 'pink', round(max(1.4, r1 + .7), 2)), pil('HARGA SEBUTIR, DESEMBER 2026', 'pink', round(r3 - .1, 2))], peta=peta(S1['sukabumi'], 11, G(LB['sukabumi'], TB('sukabumi') - .3, label=False)),
  popup=[BULAN('AGUSTUS', .05, r1 + .1), layar('h_cikakak', r2 - .3, r3 - .15, LB['sukabumi'], 'FOTO: SUKABUMI TIMES', fokus=[.5, .5], kuat=1.2), stiker('SI GANDARIA', r2 + .45, r3 - r2 - .75, x=540, y=1130, fs=64, warna='kuning', rot=-.04), susun(r3 - .25, T - .55, kf('a_cikakak', r3 - .25, 'LAPAK DURIAN CIKAKAK', 'SUKABUMI TIMES, AGUSTUS 2026', rot=.018, warna='pink'), kf('a_belah', r4 - .15, 'DURIAN CIKAKAK', 'JURNAL SUKABUMI, AGUSTUS 2026', w=900, h=600, rot=-.02, warna='pink')), stiker('20 RIBU', r3 + .05, r4 - r3 - .25, x=760, y=940, fs=62, warna='hijau', rot=.05), stiker('SEJUTA?!', r4 + .1, T - r4 - .8, x=330, y=930, fs=70, warna='merah', rot=-.05)],
  info=[kartu('sukabumi', r3 - .05, T - .5, 'Durian Cikakak', 'Desa Sukamaju, Kec. Cikakak', [('kalender', 'Agu & Des'), ('uang', 'Rp20 ribu–1 juta · 2026')], cepat=2.0)])
# ================ 8. Bogor
b1, b2, b3, b4 = tk('bogor', 'cengal', 1.7), tk('bogor', 'katanya,', 3.6), tk('bogor', 'beda-beda,', 5.2), tk('bogor', 'permen', 6.4); T = l('bogor'); b0 = max(TB('bogor') - .1, b2 - .7)
s('bogor').update(judul='KAMPUNG CENGAL, BOGOR', judul_pemicu=round(max(1.1, b1 - .2), 2), pil=[pil('PANEN: AGU–SEP, LAGI JAN–FEB', 'merah', round(max(1.4, b1 + .3), 2))], peta=peta(S1['bogor'], 11, G(LB['bogor'], TB('bogor') - .3, label=False)),
  popup=[BULAN('SEPTEMBER', .05, b1 - .3), layar('h_cengal', b1 + .55, b2 + .5, LB['bogor'], 'FOTO: ANDI SETYO PAMBUDI/KOMPAS.COM', fokus=[.5, .5], kuat=1.2), susun(b2 + .4, b4 - .25, kf('a_karacak', b2 + .4, 'DURIAN CENGAL DI KARACAK', 'DOK. PRIBADI/REPUBLIKA', w=900, rot=-.018, warna='merah')), layar('a_cengal', b4 - .75, T - .5, LB['bogor'], 'FOTO: ANDI SETYO PAMBUDI/KOMPAS.COM', utuh=True, latar='peta', y_foto=850, rot=.015), stiker('RASA|PERMEN KARET?!', b4 - .05, T - b4 - .65, x=540, y=700, fs='46|64', warna='krem|pink', rot=-.03)],
  info=[kartu('bogor', b2 + .6, b4 - .5, 'Durian Cengal', 'Karacak, Kec. Leuwiliang', [('kalender', 'Agu–Sep'), ('uang', 'Rp50–150 ribu/buah · 2026')], cepat=2.4)])
# ================ kalender 12 bulan
v1 = tk('kalender', 'enam', 1.4); v2 = tk('kalender', 'screenshot', 12.0); v3 = tk('kalender', 'lengkapnya', 11.0); T = l('kalender'); BK = json.load(open('batas_kal.json')); EXT = {k: tk('kalender', k + ('' if k == 'rumpin' else ','), 2.4 + 1.3 * i) for i, k in enumerate(EX)}
s('kalender').update(judul=None, pil=[], peta=peta(TENGAH, 9, *[G(k.upper(), EXT[k] - .05, label=False) for k in EX]), popup=[dict(gel('bogor', 'x_' + k, EXT[k] + .12, v3 - .1 + .02 * i, v[2], v[3], v[4], 90), penanda=k.upper(), warna=v[1]) for i, (k, v) in enumerate(EX.items())]
  + [stiker('MASIH KURANG?', .1, v1 - .45, x=540, y=250, fs=60, warna='krem', rot=-.03), stiker('ENAM LAGI!', v1 - .1, v3 - v1 - .1, x=540, y=250, fs=76, warna='kuning', rot=-.03)]
  + [dict(benda('kal14', v3 - .05, T - .45, y=848, lebar=930, rot=0))] + [stiker('SCREENSHOT DULU!', v2 - .05, T - v2 - .5, x=540, y=205, fs=48, warna='merah', rot=-.03)])
s('kalender')['popup'][8]['gambar_isi'][0]['baris_muncul'] = dict(batas=[round(b, 5) for b in BK], t=[round(.3 + .1 * i, 2) for i in range(14)])      # papan muncul sekali, barisnya mengalir satu per satu
# ================ penutup
z1, z2, z3, z4, z5 = tk('penutup', 'layung,', .8), tk('penutup', 'ucil,', 1.7), tk('penutup', 'perwira?', 2.7), tk('penutup', 'tulis', 3.3), tk('penutup', 'simpan', 4.6); T = l('penutup')
KP = [('tasik', 'SI LAYUNG', 'g_layung', -40, 265, z1 - .2), ('ciamis', 'TIM UCIL', 'g_ciamis', 210, 215, z2 - .2), ('majalengka', 'PERWIRA', 'g_perwira', 60, -245, z3 - .2)]
LAIN = [('bogor', 'CENGAL', 'g_cengal', -40, -255, z4 + .2), ('sukabumi', 'CIKAKAK', 'g_sukabumi', -20, 240, z4 + .35), ('cianjur', 'CIANJUR', 'g_cianjur', 60, 265, z4 + .5), ('subang', 'BUNIHAYU', 'g_subang', 20, -265, z4 + .65)]
s('penutup').update(judul='KAMU TIM MANA?', judul_y=300, judul_pemicu=.2, pil=[], peta=peta(TENGAH, 9), popup=[dict(jenis='gelembung', gambar=foto(g_ + '.jpg'), penanda=LB[k], pemicu=round(t_, 2), durasi=round(T + .1 - t_, 2), dx=dx, dy=dy, r=96 if (k, n) in (('tasik', 'SI LAYUNG'), ('ciamis', 'TIM UCIL'), ('majalengka', 'PERWIRA')) else 70, warna=NM[k][1], nama=n) for k, n, g_, dx, dy, t_ in KP + LAIN]
  + [stiker('TULIS DI KOMENTAR!', z4, z5 - z4 - .2, x=540, y=1400, fs=42, warna='kuning', rot=-.03), stiker('SIMPAN DULU!', z5, max(1.0, T - z5 - .1), x=540, y=1400, fs=46, warna='merah', rot=.03)])
EKOR = 3.5
# ================ kamera
def ikk(t, dd=0, dm=0, da=0, e='inOutSine'): kunci(t, TENGAH, IKK['jarak_km'] + dd, IKK['miring'] + dm, da, e)
def naik_turun(p, q, t0, t1, d0, d1, m0, m1, a1, off0, off1):
    a0 = ARAH['v']; n = round((t1 - t0) / .12)
    for i in range(n + 1): w = i / n; h = hl(w); j = hl(w / .6) if d1 < d0 / 3 else hl((w - .4) / .6); kunci(t0 + (t1 - t0) * w, [lem(p[0], q[0], j), lem(p[1], q[1], j)], math.exp(lem(math.log(d0), math.log(d1), h)), lem(m0, m1, h), lem(a0, a1, h), off=lem(off0, off1, h))
kunci(0, TENGAH, 2500, 6, -10); kunci(tt('ikhtisar', 1.9), TENGAH, IKK['jarak_km'] + 40, 12, -1, 'inOutSine'); kunci(tt('ikhtisar', a3 - .55), TENGAH, IKK['jarak_km'], IKK['miring'], 2, 'inOutSine')
kunci(tt('ikhtisar', a3 + .3), S1['tasik'], 330, 26, -4, 'inOutCubic'); kunci(ujung('ikhtisar', .12), S1['tasik'], 300, 28, 0, 'inOutSine')
kunci(tt('hook', .25), TENGAH, 2300, 6, -34, 'lin'); kunci(MEND - .9, TENGAH, 2100, 8, -28); kunci(MEND, TENGAH, IKK['jarak_km'] + 10, 18, -3, 'inOutCubic'); ikk(ujung('hook', 0), dd=-20, dm=6, da=4); ikk(ujung('tanya', -1.0), dd=-50, dm=9, da=8); kini = TJ['majalengka']
naik_turun(TENGAH, kini, ujung('tanya', -1.0), tt('majalengka', 1.8), IKK['jarak_km'] - 50, DP, IKK['miring'] + 9, MP, -8, 0, OP)
A_ = dict(cianjur=8, subang=-10, tasik=8, ciamis=-8, pangandaran=8, sukabumi=-10, bogor=10)
for sebelum, k in zip(URUT, URUT[1:]):
    a = ujung(sebelum, -BERANGKAT); d_, pk = tiba(k); putar(a, kini, (14 if ARAH['v'] < 0 else -14)); terbang(LURUS[k], a, a + d_, DP, DP, pk, a1=A_[k], turun=.6, putar=10); jalan(k, a, a + d_); kini = TJ[k]
putar(ujung('bogor', -1.0), kini, 12); naik_turun(kini, TENGAH, ujung('bogor', -1.0), tt('kalender', 1.7), DP, IKK['jarak_km'] - 20, MP, IKK['miring'] + 6, -4, OP, 0); ikk(ujung('kalender', 0), dm=4, da=2); ikk(ujung('penutup', EKOR), dd=-30, dm=6, da=7)
for q in KAM:
    a = max(i for i in range(len(L)) if T0[i] <= q['t'] + 1e-6 or i == 0); t_ = q.pop('t'); S[a].setdefault('kamera3d', []).append(dict(pemicu=round(t_ - T0[a], 3), **q))
assert all(a.get('kamera3d') for a in S), [i for i, a in enumerate(S) if not a.get('kamera3d')]
for a in S:
    for q in a.get('popup', []) + a.get('info', []):
        for k in [k for k, v in q.items() if v is None]: q.pop(k)
        assert q.get('durasi', 1) > .3, (VO[S.index(a)][0], q.get('teks') or q.get('nama') or q.get('gambar_isi') or q.get('gambar'), q.get('durasi'))
# ================ kabupaten menyala
def nyala(a, t0, t1, kuat=1): return dict(adegan=NO[a], pemicu=round(t0, 2), durasi=round(t1 - t0, 2), kuat=kuat)
SBL = dict(zip(URUT, ['tanya'] + URUT)); Rp = 165
AREA = dict(berkas='data/kab_semua.geojson', jangkau=27, isi=[dict(nama=NM[k][0].title(), warna=NM[k][1], asal=S1[k], nyala=[nyala('ikhtisar', .55 + .2 * KU0.index(k), 1.0 + .2 * KU0.index(k), .9)] + ([nyala('ikhtisar', KT_[k] - .1, aj)] if k in KT_ else []) + ([nyala('ikhtisar', a3 - .15, l('ikhtisar') + .3), nyala('hook', h2 + .3, l('hook') + .3)] if k == 'tasik' else []) + [nyala('tanya', JP[k], ujung('tanya', .3 if k == 'majalengka' else -.4) - T0[NO['tanya']]), nyala(SBL[k], l(SBL[k]) - .9, ujung(k, -.2) - T0[NO[SBL[k]]]), nyala('kalender', .3 + .1 * i, ujung('penutup', EKOR + 1) - T0[NO['kalender']])]) for i, k in enumerate(URUT)])
k_ = 24.8 / Rp
SB = dict(judul_video='Raja Durian Jawa Barat', kredit='Citra: Esri · Peta: © OpenStreetMap, BPS/OCHA · Data: BPS, Kemenhut · Foto: tertulis; kebun: detikcom', label_wilayah='JAWA BARAT',
  kata_kunci=['Juara', 'durian', 'Bogor', 'Subang', 'Sepuluh', 'Tasikmalaya', 'puluh', 'tiga', 'ribu', 'ton', 'kali', 'lipat', 'bulan', 'kalendernya', 'Januari', 'Sinapeul', 'Majalengka', 'Perwira', 'ratus', 'Maret', 'Leuwikoja', 'Cianjur', 'Roti', 'Kepeul', 'sekepalan', 'Bunihayu', 'lapak', 'Februari', 'juaranya', 'Salopa', 'Layung', 'senja', 'Mei', 'Kalijaya', 'Ciamis', 'Landak', 'Susu', 'Ucil', 'lima', 'belas', 'Juni', 'Bangunkarya', 'Pangandaran', 'jatuh', 'fosil', 'laut', 'Agustus', 'Cikakak', 'Sukabumi', 'Gandaria', 'sejuta', 'September', 'Cengal', 'Leuwiliang', 'permen', 'karet', 'enam', 'Screenshot', 'komentar', 'simpan'],
  jeda_antar_adegan=JEDA, ekor=EKOR, peta=dict(mosaic=['mosaic_esri_z8.jpg', 'mosaic_esri_z10.jpg'], rinci=[f'rinci/{k}.jpg' for k in URUT if k != 'pangandaran'], jalan_putih=True, jalan_luas=dict(dekat=8, jauh=7, jarak=1500), area=AREA, wilayah='data/prov.json', kamera=dict(lon=TENGAH[0], lat=TENGAH[1], zoom=9), penanda={k: dict(lonlat=v[0], warna=v[1], tanpa_label_sampai=round(ujung('tanya'), 2), gumpal=round(.022 * k_ * 3.2, 4)) for k, v in PIN.items()} | {k.upper(): dict(lonlat=v[0], warna=v[1], tanpa_label=True, gumpal=round(.022 * k_ * 3.2, 4)) for k, v in EX.items()}, rute=RUTE, model=[]),
  **{'3d': dict(acuan='jelajah_popup', cta_durasi=round(EKOR - .1, 2), bangunan_pusat=TENGAH, mendarat_t=MEND, terjun_dari=1.5, pembuka_jauh=.12, pin_min=.0145, pin_maks=120, pin_skala=.7, riak_skala=.03, tilt_shift=0, blur_gerak=.2, riak_lebar=.0009, rona_wilayah=.62, kabut_rapat=.00014, kilat_transisi=.3, pohon=False, bangunan=False, terang=1.4, tirai=1, tirai_jauh=True, redup=1.05, huruf='komik', kamera_min=.012, foto_hidup=True, subtitle_rapi=True, logo_akun=True, pin_sembunyi_dekat=0, osm_zoom=9, jalan_putih_alfa=.55, jenis_isi='kalender', pembuka_tebakan=True, peningkatan=['pin_min', 'pin_maks', 'riak_skala', 'riak_lebar', 'kabut_rapat', 'pin_sembunyi_dekat', 'osm_zoom', 'kamera_min', 'jalan_putih_alfa'])}, adegan=S)
json.dump(SB, open('storyboard.json', 'w'), ensure_ascii=False, indent=1); print('adegan', len(S), 'durasi %.1f' % (T0[-1] + EKOR), 'mendarat', MEND, 'terbang', {k: tuple(round(x, 1) for x in tiba(k)) for k in LURUS})
