"""Penyusun storyboard.json 7 Titik Durian Wonogiri (gaya Jelajah Popup). Jalankan: python3 buat_sb.py"""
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
A = jarang(garis('osrm_solo_orchard.json'), 900); JL = {k: jarang(garis(f'osrm_{k}.json'), n) for k, n in (('ida', 120), ('nung', 520), ('bolo', 420), ('gibran', 900), ('dimdim', 300), ('pogog', 520))}
S1 = dict(orchard=[110.9682517, -7.7451929], ida=[110.9625197, -7.7495118], nung=[111.0099419, -7.7705511], bolo=[111.0116846, -7.8151206], gibran=[111.1719486, -7.8059461], dimdim=[111.200816, -7.824146], pogog=[111.255515, -7.772306])
UT = [('1 · ORCHARD', S1['orchard'], 'ungu'), ('2 · IDA PUGUH', S1['ida'], 'ungu'), ('3 · NUNG DURIAN', S1['nung'], 'oranye'), ('4 · BOLO DUREN', S1['bolo'], 'oranye'), ('5 · GIBRAN DURIAN', S1['gibran'], 'tosca'), ('6 · DIM DIM DURIAN', S1['dimdim'], 'tosca'), ('7 · DUSUN POGOG', S1['pogog'], 'emas')]
PIN = {n: (p, w) for n, p, w in UT}; PIN.update({'SOLO': ([110.8286, -7.5718], 'merah'), 'SUKOHARJO': ([110.8386, -7.6826], 'biru')})
KEBUN = [110.96835, -7.74455]; P = [n for n, _, _ in UT]; PG = S1['pogog']; TENGAH = (111.142, -7.792); IKK = dict(lon=111.142, lat=-7.792, jarak_km=92, miring=26, arah=84); KABT = (111.037, -7.955)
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
OBJEK = {'orchpohon': 'pohon berbuah', 'orchdaging': 'daging', 'idakebun': 'keunikan', 'idadaging': 'daging', 'nungdaging': 'daging', 'bololapak': 'lapak', 'gibranpohon': 'pohon berbuah', 'dimlebar': 'buah', 'pogogikat': 'orang + durian'}   # isi tiap foto selayar, wajib (references/selera-user.md)
def layar(n, t, d, pin=None, kr=None, **k): return dict(jenis='layar', gambar=foto(n), objek=OBJEK.get(n), pemicu=round(t, 2), durasi=round(d, 2), penanda=pin, kredit=kr, **k)
def info(t, sampai, **k): return dict(pemicu=round(t, 2), durasi=round(sampai - t, 2), y=940, cap_y=-34, **k)
def stiker(teks, t, d, fs=50, **k): return dict(jenis='stiker', teks=teks, pemicu=round(t, 2), durasi=round(d, 2), fs='|'.join(str(round(float(f) * 1.75)) for f in str(fs).split('|')), **k)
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
# ---------------- detik 0: poster + peta menyala (bagian yang dipilih user jadi intro, dipindah, tidak diulang)
ti, tk1, tk2, tu = tk('ikhtisar', 'tujuh', 1.4), tk('ikhtisar', 'kebunnya', 3.6), tk('ikhtisar', 'lapaknya', 4.7), tk('ikhtisar', 'unik', 5.9)
JP = [tk1 - .15, tk1 + .15, tk2 - .15, tk2 + .1, tk2 + .35, tk2 + .6, tu - .35]          # saat tiap pin jatuh: kebun, lapak, lalu yang paling unik
GB = {P[0]: ('orchpohon', -130, -215), P[1]: ('idakebun', 245, -215), P[2]: ('nungdaging', -225, -350), P[3]: ('bololapak', 230, -285), P[4]: ('gibranpohon', -255, 40), P[5]: ('dimjumbo', 262, 120), P[6]: ('pogogpohon', 245, 62)}; FK = {P[0]: [.55, .55], P[1]: [.5, .55], P[2]: [.5, .42], P[3]: [.5, .5], P[4]: [.5, .36], P[5]: [.28, .5], P[6]: [.28, .45]}
s('ikhtisar').update(judul=None, radar=False, wilayah_pemicu=1.25, label_wilayah_pemicu=99, pil=[], peta=peta(TENGAH, 11, *[G(p, JP[j], label=False) for j, p in enumerate(P)]),
  popup=[dict(jenis='poster', pemicu=-1.25, durasi=round(l('ikhtisar') + .98, 2), kecil=2.45, y=640, y_kecil=318, skala_kecil=.47, lencana='PETA LENGKAP', baris=[dict(teks='7 TITIK', warna='oranye', fs=262), dict(teks='DURIAN', warna='krem', fs=262), dict(teks='DI WONOGIRI!', warna='biru', fs=158)],
      gambar_isi=[dict(gambar='foto/durian_halus.png', x=10, y=590, lebar=690, rot=-.04)])] + [dict(jenis='gelembung', gambar=foto(GB[p][0]), penanda=p, pemicu=round(JP[j] + .3, 2), durasi=round(l('ikhtisar') - .1 - (JP[j] + .3), 2), dx=GB[p][1], dy=GB[p][2], r=78, warna=PIN[p][1], nomor=j + 1, nama=p[4:], **({'fokus': FK[p]} if p in FK else {})) for j, p in enumerate(P)]
      + [stiker('PALING|UNIK!', tu + .15, l('ikhtisar') - tu - .35, penanda=P[6], x=-300, y=60, fs='46|46', warna='krem|merah', rot=-.06, panah=[120, -40, -34, 6])])
# ---------------- hook: mi ayam bakso / durian, terbelah saat "Tapi"
tb, td, th = tk('hook', 'tapi', 2.7), tk('hook', 'dusun', 3.5), tk('hook', 'hampir', 4.9); MEND = round(T0[NO['hook']] + tb + 1.15, 2)
s('hook').update(judul='DUSUN DURIAN?!', judul_pemicu=round(td + .35, 2), pil=[], peta=peta(PG, 15),
  popup=[dict(jenis='belah', gambar='foto/bakso_stiker.png', pemicu=0.0, masuk='lingkaran', iris=round(tb - .08, 2), sudut=-14, tengah=.55, zoom=1.0,
              poster=dict(sinar_warna=['#ffcf4a', '#f2651f', '#8f1410', 'rgba(120,14,8,0.42)'], y=960, teks_y=-590, baris=[dict(teks='MI AYAM', warna='krem', fs=225, tunda=round(tk('hook', 'mi', 1.4) - .12, 2)), dict(teks='BAKSO!', warna='oranye', fs=285, tunda=round(tk('hook', 'bakso', 1.96) - .1, 2))],
                          gambar_isi=[dict(gambar='foto/bakso_stiker.png', x=0, y=95, lebar=920, rot=0.0, tunda=.05)], uap=[0, -210, 110])),
         stiker('HAMPIR SEMUA|NANAM DURIAN!', th - .1, l('hook') - th - .1, x=540, y=1090, fs='50|56', warna='krem|oranye', rot=-.04), dict(jenis='hujan', pemicu=round(th - .2, 2), durasi=1.9, n=20, belakang=True)])
# ---------------- rute dari Solo
tso = tk('rute', 'solo', 5.4); RS = (round(max(tso + .35, 5.3), 2), l('rute') + 2.1); DULU, NAIK = .87, .10; ts = tk('rute', 'sukoharjo', 7.0)
RUTE.append(dict(titik=A, warna='#fff06a', terang=4.0, lebar=10, naik=.06, kepala_naik=.06, adegan=NO['rute'], pemicu=round(RS[0] + (RS[1] - RS[0]) * NAIK, 2), durasi=round((RS[1] - RS[0]) * (DULU - NAIK), 2)))
s('rute').update(judul='LEWAT MANA?', judul_pemicu=round(tso - .5, 2), popup=[stiker('DI MANA?', .15, 1.4, x=540, y=760, fs=78, warna='biru'), stiker('SABAR...', tk('rute', 'sabar', 1.6), 1.7, x=540, y=900, fs=64, warna='krem', rot=.04)], pil=[pil('LEWAT SUKOHARJO', 'biru', round(ts, 2)), pil('±33 KM KE TITIK PERTAMA', 'emas', round(ts + 1.6, 2))], peta=peta((110.86, -7.66), 12, G('SOLO', tso - .3), G('SUKOHARJO', ts)))
GM = lambda n: f'Foto: Google Maps · {n}'
hidup = lambda n, t, d, pin, kr, **k: layar(n, t, d, pin, kr, **{'fokus': [.5, .5], **k})     # foto selayar bergerak 3D (foto/<n>.dalam.png)
# ---------------- 1. Orchard: dilihat dari satelit
o1, o2, o3, o4, o5 = tk('orchard', 'dari', 5.0), tk('orchard', 'isinya', 8.0), tk('orchard', 'black', 10.0), tk('orchard', 'bawor', 11.6), tk('orchard', 'bukanya', 12.6); T = l('orchard')
s('orchard').update(judul='KEBUN DURIAN ORCHARD', judul_pemicu=1.2, pil=[pil('SETRO · WONOHARJO', 'ungu', 1.0), pil('KELIHATAN DARI SATELIT', 'hijau', round(o1 + .2, 2)), pil('MUSANG KING · BLACK THORN · BAWOR', 'oranye', round(o2 + .5, 2))], peta=peta(S1['orchard'], 15, G(P[0], o2 + .3)),
  popup=[stiker('POHONNYA RAPI!', o1 + 1.3, o2 - o1 - 1.6, x=800, y=620, fs=36, warna='hijau', rot=.07), hidup('orchpohon', o2 - .1, o3 - o2 + .35, P[0], GM('Orchard Blumbang Farm'), fokus=[.55, .5]), hidup('orchdaging', o3 + .1, o5 - o3 + .1, P[0], GM('Orchard Blumbang Farm'))],
  info=[info(o5 + .1, T - .8, cepat=1.7, nomor=1, warna='ungu', nama='Kebun Durian Orchard', lokasi='Blumbang, Wonoharjo, Kec. Wonogiri', rating=4.6, ulasan=26, foto=foto('orchsaung'), kredit='GOOGLE MAPS', cap='BUKA TIAP HARI', baris=[dict(ikon='jam', teks='10.00–16.00'), dict(ikon='pohon', teks='Makan di kebun')])])
# ---------------- 2. Ida Puguh
a1, a2, a3 = tk('ida', 'ida', 2.0), tk('ida', 'ulasannya', 3.4), tk('ida', 'katanya', 6.4); T = l('ida')
s('ida').update(judul='KEBUN IDA PUGUH', judul_pemicu=.3, pil=[pil('SETRO · WONOHARJO', 'ungu', .8)], peta=peta(S1['ida'], 15, G(P[1], TB('ida') - .3)),
  popup=[hidup('idakebun', 1.0, a2 - .75, P[1], GM('Ida Puguh'), fokus=[.5, .5]), hidup('idadaging', a3 - .1, T - a3 - .75, P[1], GM('Ida Puguh'))],
  info=[info(a2 + .15, a3 - .1, cepat=1.8, nomor=2, warna='ungu', nama='Kebun Durian Ida Puguh', lokasi='Setro, Wonoharjo, Kec. Wonogiri', rating=5.0, ulasan=8, foto=foto('idadaging2'), kredit='GOOGLE MAPS', baris=[dict(ikon='pohon', teks='Makan di kebun'), dict(ikon='jam', teks='Tanya jam dulu')])])
# ---------------- 3. Nung Durian
n1, n2, n3, n4, n5, n6 = tk('nung', 'nung', 2.4), tk('nung', 'sebulan', 4.6), tk('nung', 'ceritanya', 6.6), tk('nung', 'murah', 8.6), tk('nung', 'enak', 10.0), tk('nung', 'jujur', 11.4); T = l('nung')
s('nung').update(judul='NUNG DURIAN', judul_pemicu=round(n1 - .2, 2), pil=[pil('DESA KASIHAN · NGADIROJO', 'oranye', round(n1 + .5, 2))], peta=peta(S1['nung'], 15, G(P[2], TB('nung') - .3)),
  popup=[hidup('nungdaging', n2 - .15, n3 - n2 + .2, P[2], GM('Nung Durian')), stiker('MURAH!', n4 - .15, T - n4 + .3, x=235, y=745, fs=44, warna='hijau', rot=-.07), stiker('ENAK!', n5 - .15, T - n5 + .3, x=540, y=650, fs=46, warna='oranye', rot=.05), stiker('JUJUR!', n6 - .15, T - n6 + .3, x=845, y=745, fs=44, warna='biru', rot=.08)],
  info=[info(n3 + .2, T - .85, cepat=1.6, nomor=3, warna='oranye', nama='Nung Durian', lokasi='Trawas, Kasihan, Ngadirojo', rating=5.0, ulasan=11, foto=foto('nungbelah'), kredit='GOOGLE MAPS', baris=[dict(ikon='cek', teks='Bergaransi'), dict(ikon='jam', teks='Tanya jam dulu')])])
# ---------------- 4. Bolo Duren
c1, c2, c3, c4 = tk('bolo', 'bolo', 1.6), tk('bolo', 'kalau', 4.8), tk('bolo', 'difoto', 7.4), tk('bolo', 'diganti', 9.4); T = l('bolo')
s('bolo').update(judul='BOLO DUREN', judul_pemicu=round(max(.3, c1 - .2), 2), pil=[pil('JL. KEPYAR · NGADIROJO KIDUL', 'oranye', round(c1 + .5, 2))], peta=peta(S1['bolo'], 15, G(P[3], TB('bolo') - .3)),
  popup=[hidup('bololapak', max(TB('bolo') + .1, c1 + .5), c2 - max(TB('bolo') + .1, c1 + .5) + .25, P[3], GM('Bolo Duren')), stiker('MENTAH?', c3 - 1.2, 1.35, x=300, y=730, fs=52, warna='merah', rot=-.07), stiker('FOTO DULU!', c3 + .15, T - c3 - .95, x=700, y=705, fs=50, warna='hijau', rot=.06)],
  info=[info(c2 + .3, T - .8, cepat=1.5, nomor=4, warna='oranye', nama='Bolo Duren', lokasi='Rejosari, Ngadirojo Kidul', rating=4.6, ulasan=10, foto=foto('bolomeja'), kredit='GOOGLE MAPS', cap='BISA DIGANTI!', baris=[dict(ikon='jam', teks='09.00–20.00'), dict(ikon='parkir', teks='Parkir gratis')])])
# ---------------- 5. Gibran Durian, Desa Gunan
g1, g2, g4, g5 = tk('gibran', 'gibran', 5.0), tk('gibran', 'google', 7.0), tk('gibran', 'lucunya', 9.8), tk('gibran', 'dusun', 11.4); T = l('gibran')
s('gibran').update(judul='GIBRAN DURIAN', judul_pemicu=round(g1 - .2, 2), pil=[pil('KEBANYAKAN DI SISI TIMUR', 'hijau', .5), pil('DESA GUNAN · SLOGOHIMO', 'tosca', round(g1 - .6, 2))], peta=peta(S1['gibran'], 14, G(P[4], TB('gibran') - .3)),
  popup=[hidup('gibranpohon', max(TB('gibran') + .1, g1 + .2), g2 - max(TB('gibran') + .1, g1 + .2) + 1.5, P[4], GM('Gibran Durian'), fokus=[.5, .45]), stiker('ADA DUSUN DUREN!', g5 - .1, T - g5 - .15, x=540, y=760, fs=46, warna='kuning', rot=-.05)],
  info=[info(g2 + 1.5, g5 - .25, cepat=2.1, nomor=5, warna='tosca', nama='Gibran Durian', lokasi='Bulak Kulon, Gunan, Slogohimo', rating=5.0, ulasan=6, foto=foto('gibrandaging'), kredit='GOOGLE MAPS', cap='SAMPAI MALAM!', baris=[dict(ikon='jam', teks='09.00–23.00'), dict(ikon='jam', teks='Senin dari 11.00')])])
# ---------------- 4. Dim Dim
i1, i2, i3 = tk('dimdim', 'buahnya', 5.4), tk('dimdim', 'diganti.', 8.0), tk('dimdim', 'pedagang', 8.8); T = l('dimdim')
s('dimdim').update(judul='DIM DIM DURIAN', judul_pemicu=.3, pil=[pil('DESA SOCO · SLOGOHIMO', 'tosca', 'Dim'), pil('PEDAGANG NGEBEL IKUT KULAKAN', 'emas', round(i3 + .9, 2))], peta=peta(S1['dimdim'], 15, G(P[5], TB('dimdim') - .3)), foto=[dict(gambar=foto('dimjumbo'), pemicu=1.9, judul='DIM DIM DURIAN', kredit='JOGLOSEMAR NEWS', y=780, durasi=round(i1 - 2.0, 2), sisi=1)],
  popup=[layar('dimlebar', i1 + .05, i3 - i1 - .15, P[5], 'Foto: Portalika · Dim Dim, Januari 2024', utuh=True, latar='peta'), stiker('DIGANTI!', i2 - .45, i3 - i2 + .3, x=300, y=705, fs=58, warna='hijau', rot=-.04)],
  info=[info(i3 + .15, T - .85, cepat=1.4, nomor=6, warna='tosca', nama='Dim Dim Durian', lokasi='Desa Soco, Slogohimo', foto=foto('dimduduk'), kredit='KORAN MEDIA RAKYAT', cap='BERGARANSI!', baris=[dict(ikon='uang', teks='Rp25–100 rb/buah'), dict(ikon='kalender', teks='Harga Jan 2026'), dict(ikon='cek', teks='Makan di tempat'), dict(ikon='pin', teks='Titik perkiraan')])])
# ---------------- 5. Pogog, tiga adegan
p1, p2, p3 = tk('pogog', 'awalnya', 4.6), tk('pogog', 'sekarang,', 7.4), tk('pogog', 'hampir', 10.0); T = l('pogog'); pa = TB('pogog')
s('pogog').update(judul='DUSUN POGOG', judul_pemicu=round(max(.3, pa - 1.6), 2), pil=[pil('DESA TENGGER · PUHPELEM', 'emas', round(max(2.2, pa - .4), 2)), pil('DATA KELOMPOK TANI · 2023', 'emas', round(p2, 2))], peta=peta(PG, 15, G(P[6], pa - .3)), foto=[dict(gambar=foto('pogogpohon'), pemicu=round(max(pa + .1, p1 - .6), 2), judul='KEBUN DI POGOG', kredit='RADAR SOLO · 2022', y=800, durasi=round(p2 - max(pa + .1, p1 - .6) + .3, 2), sisi=-1)],
  popup=[stiker('AWALNYA 63 ORANG', tk('pogog', 'enam', 5.6), p2 - tk('pogog', 'enam', 5.6) + .1, x=800, y=1130, fs=34, warna='biru', rot=.05), stiker('HAMPIR SEMUA!', p3, T - p3 - .3, x=540, y=700, fs=52, warna='merah', rot=-.05), dict(jenis='hujan', pemicu=round(p3 + .1, 2), durasi=2.0, n=24, belakang=True)],
  info=[info(p2 + .5, T - .15, cepat=1.4, nomor=7, warna='emas', nama='Desa Wisata Durian Pogog', lokasi='Pogog, Tengger, Puhpelem', rating=4.3, ulasan=141, foto=foto('pogogdaging'), kredit='DETIKJATENG', baris=[dict(ikon='uang', teks='Rp50 ribu/kg'), dict(ikon='kalender', teks='Harga Des 2023')])])
j1, j2, j3, j4 = tk('jatuh', 'dipetik.', 3.4), tk('jatuh', 'jatuh', 5.6), tk('jatuh', 'ditimbang,', 7.2), tk('jatuh', 'kode', 9.4); T = l('jatuh')
s('jatuh').update(judul='APA UNIKNYA?', judul_pemicu=.1, foto=[dict(gambar=foto('pogogtali'), pemicu=round(j1 + .75, 2), judul='DIIKAT DI POHON', kredit='VIDEO GOOGLE MAPS · POGOG', y=830, durasi=round(j3 - j1 - 1.25, 2), sisi=-1)], pil=[pil('CUMA YANG JATUH SENDIRI', 'emas', round(j2 - .3, 2)), dict(teks='DITIMBANG, BARU DIJUAL', warna='oranye', pemicu=round(j3, 2), sampai=round(j4 - .3, 2))], peta=peta(PG, 15),
  popup=[stiker('NGGAK DIPETIK!', j1 - .75, 1.5, x=540, y=820, fs=64, warna='merah', rot=-.05), dict(jenis='hujan', pemicu=round(j2 - .5, 2), durasi=2.0, n=34, belakang=True), stiker('DITUNGGU JATUH!', j2 - .35, j3 - j2 + .1, x=815, y=640, fs=36, warna='hijau', rot=.06), layar('pogogikat', j3 - .15, T - j3 - .15, P[6], 'Foto: Radar Solo · Pogog, Desember 2023', utuh=True, latar='peta'), stiker('ADA KODENYA!', j4 - .2, T - j4 - .15, x=540, y=1290, fs=46, warna='biru', rot=.04)])
k1, k2, k3 = tk('rekor', 'sepuluh', 3.0), tk('rekor', 'tapi', 4.2), tk('rekor', 'pesan', 8.0); T = l('rekor')
s('rekor').update(judul='REKORNYA BERAPA?', judul_pemicu=.1, pil=[pil('REKOR 2019 · BIASANYA 3–4,5 KG', 'emas', .5), pil('DESA BIASA, BUKAN TEMPAT WISATA', 'hijau', round(k2 + .4, 2))], peta=peta(PG, 15),
  foto=[dict(gambar=foto('rekor10'), pemicu=.35, judul='REKOR 2019 DI POGOG', kredit='YOUTUBE WONOGIREN', y=830, durasi=round(k2 - .35, 2), sisi=-1), dict(gambar=foto('pogogdaging'), pemicu=round(k2 + .15, 2), judul='MONTONG POGOG', kredit='DETIKJATENG', y=820, durasi=round(T - k2 - .4, 2), sisi=1)],
  popup=[stiker('10|KILO!', k1 - .05, k2 - k1 + .15, x=880, y=930, fs='84|56', warna='merah', rot=.07), stiker('PESAN DULU!', k3 - .1, T - k3 - .2, x=260, y=1218, fs=42, warna='merah', rot=-.05)])
# ---------------- harga, tips, bonus, penutup
def tiga(ta, tb_, tc, t, T, sub, cap, judul=('LOKAL', 'MONTONG', 'MUSANG KING'), cat='FOTO CONTOH: KORAN MEDIA RAKYAT · YEAR OF THE DURIAN · JOHOR KAKI', gb=('lokal', 'mt', 'mk'), fks=([.45, .5], [.5, .5], [.5, .5])):
    return dict(jenis='kipas', pemicu=t, durasi=round(T, 2), y=930, catatan=cat, isi=[dict(gambar=foto(g), judul=j, sub=u, warna=w, fokus=f, pemicu=p, cap=c) for g, j, u, w, f, p, c in zip(gb, judul, sub, ('hijau', 'oranye', 'kuning'), fks, (ta, tb_, tc), cap)])
s('dompet').update(judul='HARGANYA GIMANA?', judul_pemicu=.1, pil=[], peta=peta(PG, 14), popup=[tiga(tk('dompet', 'lokal', 1.6), tk('dompet', 'montong', 4.4), tk('dompet', 'musang', 6.8), .3, l('dompet') - .75, ('per buah · Soco, Januari 2026', 'per kilo · Pogog 2023, Gunan 2025', 'per kilo · Gunan, Januari 2025'), ('MULAI Rp25 RB', 'Rp50–60 RB', '±Rp200 RB'))])
s('tips').update(judul='SEBELUM BERANGKAT', judul_pemicu=.1, pil=[], peta=peta(PG, 14),
  popup=[dict(jenis='cek', pemicu=.3, durasi=round(l('tips') - .7, 2), y=935, tinggi_foto=250, judul='BIAR NGGAK ZONK', gambar=foto('bolomeja'), fokus=[.5, .6], kredit=GM('Bolo Duren'), warna='hijau', isi=[dict(teks='Pastikan sudah buka', pemicu='hubungi'), dict(teks='Cek cuaca', pemicu='cuaca,'), dict(teks='Bawa uang tunai', pemicu='tunai,'), dict(teks='Sepakati harga di awal', pemicu='harganya')])])
tq, T = tk('penutup', 'tulis', 4.8), l('penutup'); tz = tk('penutup', 'habis', 8.4)
GE = {k: v[1:3] for k, v in GB.items()}      # pandangannya sama dengan peta pembuka
s('penutup').update(judul='KAMU TIM MANA?', judul_y=300, judul_pemicu=.2, pil=[dict(teks='TULIS DI KOMENTAR YA!', warna='oranye', pemicu=round(tq, 2), sampai=round(tq + 1.6, 2))], peta=peta(TENGAH, 12),
  popup=[tiga(tk('penutup', 'kebun', 1.4), tk('penutup', 'lapak', 2.4), tk('penutup', 'dusun', 3.6), .35, tq + .05, ('Orchard dan Ida Puguh', 'Nung, Bolo, Gibran, Dim Dim', 'semua ditunggu jatuh'), ('ADEM!', 'PRAKTIS!', '10 KILO!'), ('TIM KEBUN', 'TIM LAPAK', 'TIM POGOG'), 'FOTO: GOOGLE MAPS · YOUTUBE WONOGIREN', ('idakebun', 'bololapak', 'rekor10'), ([.5, .55], [.5, .5], [.5, .5]))] + [dict(jenis='gelembung', gambar=foto(GB[p][0]), penanda=p, pemicu=round(tq + 1.5 + .1 * j, 2), durasi=round(T - .2 - (tq + 1.5 + .1 * j), 2), dx=GE[p][0], dy=GE[p][1], r=78, warna=PIN[p][1], nomor=j + 1, nama=p[4:], **({'fokus': FK[p]} if p in FK else {})) for j, p in enumerate(P)] + [stiker('KARANGANYAR!', tk('penutup', 'giliran', 9.4), T - tk('penutup', 'giliran', 9.4) - .1, x=540, y=1735, fs=38, warna='merah', rot=-.03)])
# ================ kamera: satu jalur menerus untuk seluruh video
tt = lambda k, x=0: T0[NO[k]] + x
ujung = lambda k, x=0: T0[NO[k]] + l(k) + x
def ikk(t, dd=0, dm=0, da=None): kunci(t, (IKK['lon'], IKK['lat']), IKK['jarak_km'] + dd, IKK['miring'] + dm, rumpang(ARAH['v'], IKK['arah']) if da is None else ARAH['v'] + da, 'inOutSine')
kunci(0, KABT, 150, 22, 34); kunci(tt('ikhtisar', 1.1), KABT, 142, 22, 40, 'lin'); kunci(tt('ikhtisar', tk1 + .1), TENGAH, IKK['jarak_km'] + 6, IKK['miring'], IKK['arah'] - 6, 'inOutSine'); ikk(ujung('ikhtisar', -.05), da=6); ikk(tt('hook', .45), da=.3)
kunci(tt('hook', .47), PG, 15, 38, -58, 'lin', fov=58); kunci(MEND - 1.75, PG, 12, 40, -50, fov=58); kunci(MEND - .3, PG, 2.5, 50, -7, 'inCubic', fov=60); kunci(MEND, PG, DP, 52, 0, 'outCubic')
putar(ujung('hook', -.2), PG, 24, off=0); kunci(tt('rute', 1.6), PG, 11, 44, ARAH['v'] + 14, 'inOutSine', off=0); kunci(tt('rute', 3.1), (111.06, -7.75), 66, 30, ARAH['v'] + 36, 'inOutSine')
kunci(tt('rute', RS[0]), A[0], 30, 38, ARAH['v'] + 34, 'inOutSine'); terbang(A, tt('rute', RS[0]), tt('rute', RS[1]), 30, DP, 15.5, m0=40, off0=0, putar=36, dulu=DULU, naik=NAIK)
kini = S1['orchard']; OA = 0
def ke(k, sebelum, da0=None):                           # berputar di tempat, lalu susuri jalan ke titik berikutnya
    global kini
    dur_, pk = tiba(k); J_ = k in ('gibran', 'nung'); q0, q1 = (NAIK, DULU) if J_ else (0, 1); a = ujung(sebelum, -BERANGKAT); da = batasi(ARAH['v'], bidik(kini, S1[k]), 42) - ARAH['v']; da = math.copysign(max(24, abs(da)), da or 1)
    if da0 is None: putar(a, kini, da)
    terbang(JL[k], a, a + dur_, DP, DP, pk, turun=.6, dulu=q1, naik=q0, putar=72 if J_ else 45); jalan(k, a + dur_ * q0, a + dur_ * q1); kini = S1[k]
# kebun dari satelit: kamera turun menatap barisan pohon, lalu kembali ke bidikan biasa
putar(tt('orchard', o1 - .2), kini, 16, ease='lin'); kunci(tt('orchard', o1 + 1.2), KEBUN, .84, 16, ARAH['v'] + 10, 'inOutSine', off=0); kunci(tt('orchard', o2 - .7), KEBUN, .76, 14, ARAH['v'] + 12, 'lin', off=0)
kunci(tt('orchard', o2 + .3), kini, DP, MP, ARAH['v'] + 8, 'inOutSine', off=-.02); putar(ujung('orchard', -BERANGKAT), kini, 22, off=OP); ke('ida', 'orchard', 0)
ke('nung', 'ida'); ke('bolo', 'nung'); ke('gibran', 'bolo'); ke('dimdim', 'gibran'); ke('pogog', 'dimdim')
putar(ujung('pogog', -.2), kini, 32); putar(ujung('jatuh', -.2), kini, 32); putar(ujung('rekor', -.2), kini, 28); putar(ujung('dompet', -.2), kini, 28, d=2.0, off=0, ease='lin'); putar(ujung('tips', -.2), kini, 28, d=2.0, off=0, ease='lin')
GR = PG; PT = rumpang(ARAH['v'], IKK['arah']) - ARAH['v']; AKHIR = tt('penutup'); PT = PT if abs(PT) < 125 else math.copysign(60, PT); A0 = ARAH['v']; print('putaran penutup', round(PT))
kunci(tt('penutup', 1.5), GR, 15, 42, A0 + PT * .22, 'inOutSine'); kunci(tt('penutup', 3.7), TENGAH, 38, 38, A0 + PT * .72, 'inOutSine'); kunci(tt('penutup', tq + 1.0), TENGAH, IKK['jarak_km'], IKK['miring'], A0 + PT, 'inOutSine'); ikk(ujung('penutup', 2.8), dd=-3, dm=2, da=14)
for q in KAM:
    a = max(i for i in range(len(L)) if T0[i] <= q['t'] + 1e-6 or i == 0); t_ = q.pop('t'); S[a].setdefault('kamera3d', []).append(dict(pemicu=round(t_ - T0[a], 3), **q))
assert all(a.get('kamera3d') for a in S), [i for i, a in enumerate(S) if not a.get('kamera3d')]
for a in S:
    for q in a.get('popup', []):
        for k in [k for k, v in q.items() if v is None]: q.pop(k)
KEC = [('Wonogiri', 'ungu', S1['orchard']), ('Ngadirojo', 'oranye', S1['nung']), ('Slogohimo', 'tosca', S1['gibran']), ('Puhpelem', 'emas', PG)]
def nyala(a, t0, t1, kuat=1): return dict(adegan=a, pemicu=round(t0, 2), durasi=round(t1 - t0, 2), kuat=kuat)
BR = BERANGKAT; il = NO['ikhtisar']; pn = NO['penutup']; tak = tq + 1.0
NY = {'Wonogiri': [nyala(il, JP[0], l('ikhtisar')), nyala(NO['rute'], RS[0] + 1.6, l('rute') + l('orchard') + l('ida') - BR + .8)], 'Ngadirojo': [nyala(il, JP[2], l('ikhtisar')), nyala(NO['ida'], l('ida') - BR + .5, l('ida') + l('nung') + l('bolo') - BR + .9)],
      'Slogohimo': [nyala(il, JP[4], l('ikhtisar')), nyala(NO['bolo'], l('bolo') - BR + 1.4, l('bolo') + l('gibran') + l('dimdim') - BR + .9)], 'Puhpelem': [nyala(il, JP[6], l('ikhtisar')), nyala(NO['hook'], tb - .3, l('hook') + 1.6), nyala(NO['dimdim'], l('dimdim') - BR + .8, l('dimdim') + sum(l(k) for k in ('pogog', 'jatuh', 'rekor', 'dompet', 'tips')) + 1.6)]}
for i_, (k_, _, _) in enumerate(KEC): NY[k_].append(nyala(pn, tq + .5 + .22 * i_, l('penutup') + 3))
AREA = dict(berkas='data/kec.geojson', isi=[dict(nama=k, warna=w, asal=a, nyala=NY[k]) for k, w, a in KEC])
RINCI = [f'rinci/{n}.jpg' for n in ('dekat16', 'jalurA', 'jalur3', 'timur1', 'timur2', 'orchard', 'orchard19', 'nung', 'bolo', 'gibran', 'dimdim', 'pogog') if os.path.exists(f'rinci/{n}.jpg')]
SB = dict(judul_video='7 Titik Durian Wonogiri', kredit='Citra: Esri · Peta: © OpenStreetMap, BPS/OCHA · Google Maps 24 Des 2026 · Radar Solo · Ilustrasi AI', label_wilayah='KAB. WONOGIRI',
  kata_kunci=['durian', 'Wonogiri', 'mi', 'ayam', 'bakso', 'dusun', 'Solo', 'Sukoharjo', 'Wonoharjo', 'Orchard', 'Ida', 'Puguh', 'Nung', 'Bolo', 'Gibran', 'Ngadirojo', 'Kasihan', 'Thorn', 'Black', 'bintang', 'murah', 'enak', 'jujur', 'mentah', 'kebun', 'lapak', 'satelit', 'Musang', 'King', 'Ochee', 'Bawor', 'reservasi', 'timur', 'Gunan', 'montong', 'hitam', 'Duren', 'Sedayu', 'tujuh', 'kilo', 'Dim', 'Soco', 'diganti', 'Ngebel', 'Pogog', 'Puhpelem', 'jatuh', 'ditimbang', 'sepuluh', 'dicicipi', 'pesan', 'lokal', 'tunai', 'cuaca', 'Girimanik', 'Slogohimo', 'Karanganyar'],
  jeda_antar_adegan=JEDA, peta=dict(mosaic=['mosaic_esri_z12.jpg', 'mosaic_esri_z14.jpg'], rinci=RINCI, jalan_putih=True, area=AREA, wilayah='data/kab.json', kamera=dict(lon=TENGAH[0], lat=TENGAH[1], zoom=11), penanda={k: dict(lonlat=v[0], warna=v[1], gumpal=.008 if 'ORCHARD' in k or 'IDA' in k else .022) for k, v in PIN.items()}, rute=RUTE, model=[]),
  **{'3d': dict(acuan='jelajah_popup', waktu_lama=True, bangunan_pusat=PG, mendarat_t=MEND, terjun_dari=1.5, pembuka_jauh=.12, pin_min=.005, pin_skala=.7, riak_skala=.018, tilt_shift=0, blur_gerak=.2, riak_lebar=.0005, rona_wilayah=.62, kabut_rapat=.0018, kilat_transisi=.3, pohon=False, bangunan=False, terang=1.4, tirai=1, tirai_jauh=True, redup=1.05, huruf='komik', kamera_min=.012, foto_hidup=True, subtitle_rapi=True, pin_sembunyi_dekat=.035)}, adegan=S)
json.dump(SB, open('storyboard.json', 'w'), ensure_ascii=False, indent=1); print('adegan', len(S), 'durasi %.1f' % (T0[-1] + 1.5), 'mendarat', MEND, 'terbang', {k: tuple(round(x, 1) for x in tiba(k)) for k in JL})
