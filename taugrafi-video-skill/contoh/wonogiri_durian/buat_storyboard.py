"""Penyusun storyboard.json 5 Titik Durian Wonogiri (gaya Jelajah Popup). Jalankan: python3 buat_sb.py"""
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
A = jarang(garis('osrm_solo_orchard.json'), 900); JL = {k: jarang(garis(f'osrm_{k}.json'), n) for k, n in (('gunan', 900), ('sedayu', 260), ('dimdim', 260), ('pogog', 520))}
S1 = dict(orchard=[110.968106, -7.745824], gunan=[111.1686, -7.8128], sedayu=[111.1872, -7.8086], dimdim=[111.200816, -7.824146], pogog=[111.253438, -7.770568], girimanik=[111.18216, -7.7414])
UT = [('1 · ORCHARD FARM', S1['orchard'], 'ungu'), ('2 · DESA GUNAN', S1['gunan'], 'oranye'), ('3 · DESA SEDAYU', S1['sedayu'], 'hijau'), ('4 · DIM DIM DURIAN', S1['dimdim'], 'biru'), ('5 · DUSUN POGOG', S1['pogog'], 'emas')]
PIN = {n: (p, w) for n, p, w in UT}; PIN.update({'SOLO': ([110.8286, -7.5718], 'merah'), 'SUKOHARJO': ([110.8386, -7.6826], 'biru'), 'GIRIMANIK': (S1['girimanik'], 'tosca')})
KEBUN = [110.96835, -7.74455]; P = [n for n, _, _ in UT]; PG = S1['pogog']; TENGAH = (111.122, -7.790); IKK = dict(lon=111.122, lat=-7.790, jarak_km=86, miring=27, arah=84)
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
def tiba(k):                                            # lama terbang dan puncaknya: makin jauh makin tinggi, laju di layar maks ±1 layar/detik
    s_ = panjang(JL[k]); d = max(2.1, min(6.2, 1.75 + .21 * s_)); return d, max(2.1, s_ * 1.57 / d / .73 / .85)
TB = lambda k: tiba(k)[0] - BERANGKAT
# ---------------- pembuka: mi ayam bakso / durian, terbelah saat "Tapi"
tb, td, th = tk('hook', 'tapi', 2.9), tk('hook', 'dusun', 3.9), tk('hook', 'hampir', 5.2); MEND = round(T0[0] + tb + 1.15, 2)
s('hook').update(radar=True, wilayah_pemicu=round(tb + .9, 2), label_wilayah_pemicu=round(tb + 1.6, 2), judul='DURIAN WONOGIRI', judul_pemicu=round(tb + .7, 2), pil=[], peta=peta(PG, 15),
  popup=[dict(jenis='belah', gambar=foto('hook'), pemicu=-.5, iris=round(tb + .42, 2), sudut=-14, tengah=.5, zoom=1.0), stiker('MI AYAM BAKSO!', tk('hook', 'mi', 1.4) - .1, tb - tk('hook', 'mi', 1.4) - .1, x=300, y=185, fs=40, warna='merah', rot=-.05),
         stiker('DUSUN DURIAN?!', td + .5, l('hook') - td - .75, x=560, y=1060, fs=62, warna='hijau', rot=.06), dict(jenis='hujan', pemicu=round(th - .2, 2), durasi=1.9, n=20, belakang=True)])
# ---------------- peta 5 titik: barat di bawah layar, Pogog di ujung atas
ti = tk('ikhtisar', 'lima', 4.6); tu = tk('ikhtisar', 'dusun', 6.6)
GB = {P[0]: ('orchardsat', 330, -40), P[1]: ('gunan', -225, 250), P[2]: ('sedayu', -295, 60), P[3]: ('dimjumbo', 270, 130), P[4]: ('pogogpohon', 235, 0)}; FK = {P[1]: [.42, .26], P[2]: [.43, .55], P[3]: [.28, .5], P[4]: [.45, .4]}
s('ikhtisar').update(judul='5 TITIK DURIAN', judul_y=300, judul_pemicu=round(ti - .3, 2), pil=[], peta=peta(TENGAH, 11, *[G(p, ti - 1.0 + .34 * j, label=False) for j, p in enumerate(P)]),
  popup=[dict(jenis='gelembung', gambar=foto(GB[p][0]), penanda=p, pemicu=round(ti - .7 + .34 * j, 2), durasi=round(l('ikhtisar') - .15 - (ti - .7 + .34 * j), 2), dx=GB[p][1], dy=GB[p][2], r=92, warna=PIN[p][1], nomor=j + 1, nama=p[4:], **({'fokus': FK[p]} if p in FK else {})) for j, p in enumerate(P)] + [stiker('DI MANA?', .5, 2.0, x=540, y=880, fs=64, warna='oranye', rot=-.05), stiker('DUSUNNYA DI SINI!', tu, l('ikhtisar') - tu - .3, penanda=P[4], x=-265, y=15, fs=32, warna='merah', rot=-.06)])
# ---------------- rute dari Solo
RS = (1.35, l('rute') + 1.9); DULU, NAIK = .87, .10; ts = tk('rute', 'sukoharjo,', 2.6)
RUTE.append(dict(titik=A, warna='#fff06a', terang=4.0, lebar=10, naik=.06, kepala_naik=.06, adegan=NO['rute'], pemicu=round(RS[0] + (RS[1] - RS[0]) * NAIK, 2), durasi=round((RS[1] - RS[0]) * (DULU - NAIK), 2)))
s('rute').update(judul='LEWAT MANA?', judul_pemicu=.1, pil=[pil('LEWAT SUKOHARJO', 'biru', round(ts, 2)), pil('±33 KM KE TITIK PERTAMA', 'emas', round(ts + 1.6, 2))], peta=peta((110.86, -7.66), 12, G('SOLO', .3), G('SUKOHARJO', ts)))
# ---------------- 1. Orchard Farm: dilihat dari satelit
o1, o2, o3, o4, o5 = tk('orchard', 'dari', 5.0), tk('orchard', 'musang', 9.2), tk('orchard', 'ochee,', 10.4), tk('orchard', 'bawor,', 11.4), tk('orchard', 'tapi', 12.2); T = l('orchard')
bul = lambda n, t, dx, dy, nm, w: dict(jenis='gelembung', gambar=foto(n), penanda=P[0], pemicu=round(t, 2), durasi=round(o5 + .1 - t, 2), dx=dx, dy=dy, r=118, warna=w, nama=nm)
s('orchard').update(judul='KEBUN ORCHARD FARM', judul_pemicu=1.2, pil=[pil('WONOHARJO · KEC. WONOGIRI', 'ungu', 1.0), pil('KELIHATAN DARI SATELIT', 'hijau', round(o1 + .2, 2)), dict(teks='FOTO CONTOH: JOHOR KAKI · BLOG SARNO', warna='oranye', pemicu=round(o2 + .1, 2), sampai=round(o5 + .1, 2))], peta=peta(S1['orchard'], 15, G(P[0], o2 + .3)),
  popup=[stiker('POHONNYA RAPI!', o1 + 1.3, o2 - o1 - 1.9, x=800, y=620, fs=36, warna='hijau', rot=.07), bul('mk', o2, -320, 60, 'MUSANG KING', 'kuning'), bul('bt', o3, 320, 60, 'OCHEE', 'oranye'), bul('bw', o4, 0, 345, 'BAWOR', 'merah')],
  info=[info(o5 + .15, T - .75, cepat=2, nomor=1, warna='ungu', nama='Kebun Durian Orchard Farm', lokasi='Setro, Wonoharjo, Wonogiri', foto=foto('orchardsat'), kredit='CITRA: ESRI', cap='RESERVASI DULU!', baris=[dict(ikon='pohon', teks='Durian premium'), dict(ikon='kalender', teks='Panen Des 2026')])])
# ---------------- 2. Desa Gunan
g1, g2, g3 = tk('gunan', 'gunan,', 5.6), tk('gunan', 'musang', 7.4), tk('gunan', 'lucunya,', 10.6); T = l('gunan'); g5 = tk('gunan', 'dusun', 11.9)
s('gunan').update(judul='DESA GUNAN', judul_pemicu=round(g2 + 1.55, 2), pil=[pil('KEBANYAKAN DI SISI TIMUR', 'hijau', .5), pil('±36 KM DARI KOTA WONOGIRI', 'oranye', round(g1, 2))], peta=peta(S1['gunan'], 14, G(P[1], TB('gunan') - .3)),
  popup=[layar('gunan', g1 + .35, g2 - g1 + 1.15, P[1], 'Foto: Kabar Wonogiri · Gunan, Januari 2025', fokus=[.5, .5], geser=.15), stiker('ADA DUSUN DUREN!', g5, T - g5 - .2, x=540, y=760, fs=46, warna='kuning', rot=-.05)],
  info=[info(g2 + 1.75, g5 - .45, cepat=1.6, nomor=2, warna='oranye', nama='Durian Desa Gunan', lokasi='Gunan, Slogohimo', foto=foto('gunan2'), kredit='RADAR SOLO', cap='DITANAM WARGA!', baris=[dict(ikon='pohon', teks='Musang King'), dict(ikon='pohon', teks='Montong'), dict(ikon='pohon', teks='Duri Hitam'), dict(ikon='pin', teks='Titik perkiraan')])])
# ---------------- 3. Desa Sedayu: montong 7 kilo
e1, e2 = tk('sedayu', 'ada', 6.2), tk('sedayu', 'montong', 7.6); T = l('sedayu')
s('sedayu').update(judul='DESA SEDAYU', judul_pemicu=.3, pil=[pil('TITIK DESA, BUKAN LAPAK', 'hijau', round(tk('sedayu', 'lapaknya', 1.9), 2)), dict(teks='PANEN 20 FEBRUARI 2025', warna='emas', pemicu=round(tk('sedayu', 'tahun', 4.4), 2), sampai=round(e2 - .15, 2))], peta=peta(S1['sedayu'], 15, G(P[2], TB('sedayu') - .3)),
  popup=[layar('sedayu', e1 - 1.0, T - e1 + .75, P[2], 'Foto: Pemerintah Desa Sedayu', utuh=True, latar='peta'), stiker('7 KILO!', e2 + .1, T - e2 - .4, x=780, y=1230, fs=80, warna='merah', rot=.07)])
# ---------------- 4. Dim Dim
i1, i2, i3 = tk('dimdim', 'buahnya', 5.4), tk('dimdim', 'diganti.', 8.0), tk('dimdim', 'pedagang', 8.8); T = l('dimdim')
s('dimdim').update(judul='DIM DIM DURIAN', judul_pemicu=.3, pil=[pil('DESA SOCO · SLOGOHIMO', 'biru', 'Dim'), pil('PEDAGANG NGEBEL IKUT KULAKAN', 'emas', round(i3 + .9, 2))], peta=peta(S1['dimdim'], 15, G(P[3], TB('dimdim') - .3)), foto=[dict(gambar=foto('dimjumbo'), pemicu=1.9, judul='DIM DIM DURIAN', kredit='JOGLOSEMAR NEWS', y=780, durasi=round(i1 - 2.0, 2), sisi=1)],
  popup=[layar('dimlebar', i1 + .05, i3 - i1 - .15, P[3], 'Foto: Portalika · Dim Dim, Januari 2024', utuh=True, latar='peta'), stiker('DIGANTI!', i2 - .45, i3 - i2 + .3, x=300, y=705, fs=58, warna='hijau', rot=-.04)],
  info=[info(i3 + .15, T - .85, cepat=1.4, nomor=4, warna='biru', nama='Dim Dim Durian', lokasi='Desa Soco, Slogohimo', foto=foto('dimduduk'), kredit='KORAN MEDIA RAKYAT', cap='BERGARANSI!', baris=[dict(ikon='uang', teks='Rp25–100 rb/buah'), dict(ikon='kalender', teks='Harga Jan 2026'), dict(ikon='cek', teks='Makan di tempat'), dict(ikon='pin', teks='Titik perkiraan')])])
# ---------------- 5. Pogog, tiga adegan
p1, p2, p3 = tk('pogog', 'awalnya', 4.6), tk('pogog', 'sekarang,', 7.4), tk('pogog', 'hampir', 10.0); T = l('pogog'); pa = TB('pogog')
s('pogog').update(judul='DUSUN POGOG', judul_pemicu=round(max(.3, pa - 1.6), 2), pil=[pil('DESA TENGGER · PUHPELEM', 'emas', round(max(2.2, pa - .4), 2)), pil('DATA KELOMPOK TANI · 2023', 'emas', round(p2, 2))], peta=peta(PG, 15, G(P[4], pa - .3)), foto=[dict(gambar=foto('pogogpohon'), pemicu=round(max(pa + .1, p1 - .6), 2), judul='KEBUN DI POGOG', kredit='RADAR SOLO · 2022', y=800, durasi=round(p2 - max(pa + .1, p1 - .6) + .3, 2), sisi=-1)],
  popup=[stiker('AWALNYA 63 ORANG', tk('pogog', 'enam', 5.6), p2 - tk('pogog', 'enam', 5.6) + .1, x=800, y=1130, fs=34, warna='biru', rot=.05), stiker('HAMPIR SEMUA!', p3, T - p3 - .3, x=540, y=700, fs=52, warna='merah', rot=-.05), dict(jenis='hujan', pemicu=round(p3 + .1, 2), durasi=2.0, n=24, belakang=True)],
  info=[info(p2 + .5, T - .15, cepat=1.4, nomor=5, warna='emas', nama='Desa Wisata Durian Pogog', lokasi='Pogog, Tengger, Puhpelem', foto=foto('pogogdaging'), kredit='DETIKJATENG', baris=[dict(ikon='pohon', teks='150 keluarga'), dict(ikon='uang', teks='Rp50 ribu/kg'), dict(ikon='kalender', teks='Harga Des 2023'), dict(ikon='pohon', teks='Montong Pogog')])])
j1, j2, j3, j4 = tk('jatuh', 'dipetik.', 3.4), tk('jatuh', 'jatuh', 5.6), tk('jatuh', 'ditimbang,', 7.2), tk('jatuh', 'kode', 9.4); T = l('jatuh')
s('jatuh').update(judul='APA UNIKNYA?', judul_pemicu=.1, pil=[pil('CUMA YANG JATUH SENDIRI', 'emas', round(j2 - .3, 2)), dict(teks='DITIMBANG, BARU DIJUAL', warna='oranye', pemicu=round(j3, 2), sampai=round(j4 - .3, 2))], peta=peta(PG, 15),
  popup=[stiker('NGGAK DIPETIK!', j1 - .5, j2 - j1 + .1, x=540, y=820, fs=64, warna='merah', rot=-.05), dict(jenis='hujan', pemicu=round(j2 - .5, 2), durasi=2.0, n=34, belakang=True), layar('pogogikat', j3 - .15, T - j3 - .15, P[4], 'Foto: Radar Solo · Pogog, Desember 2023', utuh=True, latar='peta'), stiker('ADA KODENYA!', j4 - .2, T - j4 - .15, x=540, y=1290, fs=46, warna='biru', rot=.04)])
k1, k2, k3 = tk('rekor', 'sepuluh', 3.0), tk('rekor', 'boleh', 4.4), tk('rekor', 'pesan', 7.0); T = l('rekor')
s('rekor').update(judul='REKORNYA BERAPA?', judul_pemicu=.1, pil=[pil('REKOR 2019 · BIASANYA 3–4,5 KG', 'emas', .5), pil('BOLEH DICICIPI SEBELUM BAYAR', 'hijau', round(k2 + .2, 2))], peta=peta(PG, 15),
  foto=[dict(gambar=foto('rekor10'), pemicu=.35, judul='REKOR 2019 DI POGOG', kredit='YOUTUBE WONOGIREN', y=830, durasi=round(k2 - .35, 2), sisi=-1), dict(gambar=foto('pogogdaging'), pemicu=round(k2 + .15, 2), judul='MONTONG POGOG', kredit='DETIKJATENG', y=820, durasi=round(T - k2 - .4, 2), sisi=1)],
  popup=[stiker('10 KILO!', k1 - .05, k2 - k1, x=790, y=640, fs=70, warna='merah', rot=.07), stiker('PESAN DULU!', k3 - .1, T - k3 - .2, x=270, y=1140, fs=44, warna='merah', rot=-.06)])
# ---------------- harga, tips, bonus, penutup
def tiga(ta, tb_, tc, t, T, sub, cap, judul=('LOKAL', 'MONTONG', 'MUSANG KING'), cat='FOTO CONTOH: KORAN MEDIA RAKYAT · YEAR OF THE DURIAN · JOHOR KAKI'):
    return dict(jenis='kipas', pemicu=t, durasi=round(T, 2), y=930, catatan=cat, isi=[dict(gambar=foto(g), judul=j, sub=u, warna=w, fokus=f, pemicu=p, cap=c) for g, j, u, w, f, p, c in zip(('lokal', 'mt', 'mk'), judul, sub, ('hijau', 'oranye', 'kuning'), ([.45, .5], [.5, .5], [.5, .5]), (ta, tb_, tc), cap)])
s('dompet').update(judul='HARGANYA GIMANA?', judul_pemicu=.1, pil=[], peta=peta(PG, 14), popup=[tiga(tk('dompet', 'lokal', 1.6), tk('dompet', 'montong', 4.4), tk('dompet', 'musang', 6.8), .3, l('dompet') - .75, ('per buah · Soco, Januari 2026', 'per kilo · Pogog 2023, Gunan 2025', 'per kilo · Gunan, Januari 2025'), ('MULAI Rp25 RB', 'Rp50–60 RB', '±Rp200 RB'))])
s('tips').update(judul='SEBELUM BERANGKAT', judul_pemicu=.1, pil=[], peta=peta(PG, 14),
  popup=[dict(jenis='cek', pemicu=.3, durasi=round(l('tips') - .7, 2), y=935, tinggi_foto=250, judul='BIAR NGGAK ZONK', gambar=foto('gunanlebar'), fokus=[.62, .36], kredit='Foto: Radar Solo · Gunan, Januari 2025', warna='hijau', isi=[dict(teks='Pastikan sudah buka', pemicu='hubungi'), dict(teks='Cek cuaca', pemicu='cuaca,'), dict(teks='Bawa uang tunai', pemicu='tunai,'), dict(teks='Sepakati harga di awal', pemicu='harganya')])])
b1, T = tk('bonus', 'air', 3.4, 1), l('bonus'); GM = 'GIRIMANIK'
s('bonus').update(judul='AIR TERJUN GIRIMANIK', judul_pemicu=.4, pil=[pil('SETREN · SLOGOHIMO', 'tosca', 1.2)], peta=peta(S1['girimanik'], 14, G(GM, 1.9)), foto=[dict(gambar=foto('girimanik'), pemicu=2.3, judul='GIRIMANIK', kredit='SOLO-NIGHTS-SURAKARTA.BLOGSPOT', y=850, durasi=round(tk('bonus', 'tiga,', 6.0) - 2.3, 2), sisi=1)],
  info=[info(tk('bonus', 'tiga,', 6.0) + .35, T - .25, cepat=1.6, warna='tosca', nama='Air Terjun Girimanik', lokasi='Setren, Slogohimo', foto=foto('girilebar'), kredit='VISIT JAWA TENGAH', cap='70 METER!', baris=[dict(ikon='cek', teks='Ada 3 air terjun'), dict(ikon='pin', teks='Titik perkiraan'), dict(ikon='cek', teks='Licin saat hujan')])])
tq, T = tk('penutup', 'tulis', 4.8), l('penutup'); tz = tk('penutup', 'habis', 8.4)
GE = {P[0]: (130, 190), P[1]: (-410, 0), P[2]: (-250, -190), P[3]: (-215, 25), P[4]: (-20, -260)}
s('penutup').update(judul='KAMU TIM MANA?', judul_y=300, judul_pemicu=.2, pil=[pil('TULIS DI KOMENTAR YA!', 'oranye', 'Tulis'), pil('HABIS INI: KARANGANYAR!', 'emas', round(tz, 2))], peta=peta(TENGAH, 12),
  popup=[tiga(tk('penutup', 'lokal,', 1.4), tk('penutup', 'montong,', 2.6), tk('penutup', 'musang', 3.8), .35, tq + .05, ('favorit di Soco', 'andalan Pogog', 'incaran di Gunan'), ('MURAH!', 'TEBAL!', 'PREMIUM!'), ('TIM LOKAL', 'TIM MONTONG', 'TIM MUSANG KING'))] + [dict(jenis='gelembung', gambar=foto(GB[p][0]), penanda=p, pemicu=round(tq + .9 + .12 * j, 2), durasi=round(T - .2 - (tq + .9 + .12 * j), 2), dx=GE[p][0], dy=GE[p][1], r=88, warna=PIN[p][1], nomor=j + 1, nama=p[4:], **({'fokus': FK[p]} if p in FK else {})) for j, p in enumerate(P)])
# ================ kamera: satu jalur menerus untuk seluruh video
tt = lambda k, x=0: T0[NO[k]] + x
ujung = lambda k, x=0: T0[NO[k]] + l(k) + x
def ikk(t, dd=0, dm=0, da=None): kunci(t, (IKK['lon'], IKK['lat']), IKK['jarak_km'] + dd, IKK['miring'] + dm, rumpang(ARAH['v'], IKK['arah']) if da is None else ARAH['v'] + da, 'inOutSine')
kunci(0, PG, 15, 38, -58, fov=58); kunci(MEND - 1.75, PG, 12, 40, -50, fov=58); kunci(MEND - .3, PG, 2.5, 50, -7, 'inCubic', fov=60); kunci(MEND, PG, DP, 52, 0, 'outCubic')
putar(ujung('hook', -.2), PG, 24, off=0); kunci(tt('ikhtisar', 1.5), PG, 10, 44, ARAH['v'] + 14, 'inOutSine', off=0); kunci(tt('ikhtisar', 3.4), TENGAH, 82, 29, rumpang(ARAH['v'], IKK['arah'] - 8), 'inOutSine'); ikk(ujung('ikhtisar', -.75), da=6)
kunci(tt('rute', RS[0]), A[0], 27, 40, batasi(ARAH['v'], 170, 42), 'inOutSine'); terbang(A, tt('rute', RS[0]), tt('rute', RS[1]), 27, DP, 14.5, m0=40, off0=0, putar=36, dulu=DULU, naik=NAIK)
kini = S1['orchard']; OA = 0
def ke(k, sebelum, da0=None):                           # berputar di tempat, lalu susuri jalan ke titik berikutnya
    global kini
    dur_, pk = tiba(k); J_ = k == 'gunan'; q0, q1 = (NAIK, DULU) if J_ else (0, 1); a = ujung(sebelum, -BERANGKAT); da = batasi(ARAH['v'], bidik(kini, S1[k]), 42) - ARAH['v']; da = math.copysign(max(24, abs(da)), da or 1)
    if da0 is None: putar(a, kini, da)
    terbang(JL[k], a, a + dur_, DP, DP, pk, turun=.6, dulu=q1, naik=q0, putar=72 if J_ else 45); jalan(k, a + dur_ * q0, a + dur_ * q1); kini = S1[k]
# kebun dari satelit: kamera turun menatap barisan pohon, lalu kembali ke bidikan biasa
putar(tt('orchard', o1 - .2), kini, 16, ease='lin'); kunci(tt('orchard', o1 + 1.2), KEBUN, .84, 16, ARAH['v'] + 10, 'inOutSine', off=0); kunci(tt('orchard', o2 - .7), KEBUN, .76, 14, ARAH['v'] + 12, 'lin', off=0)
kunci(tt('orchard', o2 + .3), kini, DP, MP, ARAH['v'] + 8, 'inOutSine', off=-.02); putar(ujung('orchard', -BERANGKAT), kini, 22, off=OP); ke('gunan', 'orchard', 0)
ke('sedayu', 'gunan'); ke('dimdim', 'sedayu'); ke('pogog', 'dimdim')
putar(ujung('pogog', -.2), kini, 32); putar(ujung('jatuh', -.2), kini, 32); putar(ujung('rekor', -.2), kini, 28); putar(ujung('dompet', -.2), kini, 28, d=2.0, off=0, ease='lin'); putar(ujung('tips', -.9), kini, 30, d=2.0, off=0, ease='lin')
lurus = lambda p, q: [[p[0] + (q[0] - p[0]) * i / 60, p[1] + (q[1] - p[1]) * i / 60] for i in range(61)]
GR = S1['girimanik']; terbang(lurus(PG, GR), ujung('tips', -.9), tt('bonus', 2.4), 2.0, 2.0, 7.4, off0=0); putar(ujung('bonus', -.9), GR, 34, d=2.0)
PT = rumpang(ARAH['v'], IKK['arah']) - ARAH['v']; PT = PT if abs(PT) < 125 else math.copysign(60, PT); A0 = ARAH['v']; print('putaran penutup', round(PT))
kunci(tt('penutup', 1.5), GR, 15, 42, A0 + PT * .22, 'inOutSine'); kunci(tt('penutup', 3.7), TENGAH, 38, 38, A0 + PT * .72, 'inOutSine'); kunci(tt('penutup', tq + 1.0), TENGAH, IKK['jarak_km'], IKK['miring'], A0 + PT, 'inOutSine'); ikk(ujung('penutup', 2.8), dd=-3, dm=2, da=14)
for q in KAM:
    a = max(i for i in range(len(L)) if T0[i] <= q['t'] + 1e-6 or i == 0); t_ = q.pop('t'); S[a].setdefault('kamera3d', []).append(dict(pemicu=round(t_ - T0[a], 3), **q))
assert all(a.get('kamera3d') for a in S), [i for i, a in enumerate(S) if not a.get('kamera3d')]
for a in S:
    for q in a.get('popup', []):
        for k in [k for k, v in q.items() if v is None]: q.pop(k)
RINCI = [f'rinci/{n}.jpg' for n in ('koridor', 'jalurA', 'jalur3', 'timur1', 'timur2', 'orchard', 'orchard19', 'gunan', 'sedayu', 'dimdim', 'pogog', 'girimanik') if os.path.exists(f'rinci/{n}.jpg')]
SB = dict(judul_video='5 Titik Durian Wonogiri', kredit='Citra: Esri · Peta & batas: © OpenStreetMap · Foto: Pexels/Suryq, Radar Solo, sumber tertera', label_wilayah='KAB. WONOGIRI',
  kata_kunci=['durian', 'Wonogiri', 'mi', 'ayam', 'bakso', 'dusun', 'Solo', 'Sukoharjo', 'Wonoharjo', 'Orchard', 'Farm', 'satelit', 'Musang', 'King', 'Ochee', 'Bawor', 'reservasi', 'timur', 'Gunan', 'montong', 'hitam', 'Duren', 'Sedayu', 'tujuh', 'kilo', 'Dim', 'Soco', 'diganti', 'Ngebel', 'Pogog', 'Puhpelem', 'jatuh', 'ditimbang', 'sepuluh', 'dicicipi', 'pesan', 'lokal', 'tunai', 'cuaca', 'Girimanik', 'Slogohimo', 'Karanganyar'],
  jeda_antar_adegan=JEDA, peta=dict(mosaic=['mosaic_esri_z13.jpg', 'mosaic_esri_z16.jpg'], rinci=RINCI, jalan_putih=True, wilayah='data/kab.json', kamera=dict(lon=TENGAH[0], lat=TENGAH[1], zoom=11), penanda={k: dict(lonlat=v[0], warna=v[1], gumpal=.008 if 'ORCHARD' in k else .022) for k, v in PIN.items()}, rute=RUTE, model=[]),
  **{'3d': dict(acuan='jelajah_popup', bangunan_pusat=PG, mendarat_t=MEND, terjun_dari=1.5, pembuka_jauh=.12, pin_min=.005, pin_skala=.7, riak_skala=.018, tilt_shift=0, blur_gerak=.2, riak_lebar=.0005, rona_wilayah=.12, kilat_transisi=.3, pohon=False, bangunan=False, terang=1.4, tirai=.05, kamera_min=.012, foto_hidup=True, subtitle_rapi=True, pin_sembunyi_dekat=.035)}, adegan=S)
json.dump(SB, open('storyboard.json', 'w'), ensure_ascii=False, indent=1); print('adegan', len(S), 'durasi %.1f' % (T0[-1] + 1.5), 'mendarat', MEND, 'terbang', {k: tuple(round(x, 1) for x in tiba(k)) for k in JL})
