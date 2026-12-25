"""Penyusun storyboard.json Durian impor: enam varietas (asal) + penjualnya di Indonesia. Jalankan: python3 buat_sb.py"""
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
F = 400 / 1.7
URUT = ['monthong', 'musangking', 'blackthorn', 'tekka', 'masmuar', 'udangmerah']
S1 = dict(monthong=[102.12, 12.61], musangking=[102.07, 5.55], blackthorn=[100.494, 5.223], tekka=[101.50, 2.82], masmuar=[102.60, 2.06], udangmerah=[100.235, 5.35])      # asal varietas
JK = dict(monthong=560, musangking=470, blackthorn=230, tekka=360, masmuar=420, udangmerah=200)                                                                     # jarak kamera tiap daerah (km)
NM = dict(monthong=('MONTHONG', 'emas'), musangking=('MUSANG KING', 'oranye'), blackthorn=('BLACK THORN', 'ungu'), tekka=('TEKKA', 'pink'), masmuar=('MASMUAR', 'hijau'), udangmerah=('UDANG MERAH', 'merah'))
AS = dict(monthong='Thailand', musangking='Kelantan', blackthorn='Penang daratan', tekka='Selangor', masmuar='Johor', udangmerah='Penang pulau')
KU = URUT; LB = {k: f'{i + 1} · {NM[k][0]}' for i, k in enumerate(KU)}
TOKO = {'MEDAN': [98.70, 3.61], 'PALEMBANG': [104.79, -3.02], 'LAMPUNG': [105.27, -5.42], 'JAKARTA': [106.78, -6.12], 'SERPONG': [106.67, -6.32], 'BANDUNG': [107.64, -6.93], 'SURABAYA': [112.66, -7.26]}
WT = {**{k: 'tosca' for k in ('MEDAN', 'PALEMBANG', 'LAMPUNG')}, **{k: 'biru' for k in ('JAKARTA', 'SERPONG', 'BANDUNG', 'SURABAYA')}}
PIN = {**{LB[k]: (S1[k], NM[k][1]) for k in KU}, **{k: (p, WT[k]) for k, p in TOKO.items()}}
NUSA = (106.3, 3.4); ASAL = (101.7, 7.6); TUTUP = (102.5, 6.0); JAWA = (109.7, -7.1); SMTR = (101.9, -.9); BEKU = (104.6, -2.4)
JL = LURUS = {b: jarang([S1[a], S1[b]], 300) for a, b in zip(URUT, URUT[1:])}
S = [dict(vo=vo, wav=f'vo/{i}_{k}.wav', kartu=None, radar=False) for i, (k, vo) in enumerate(VO)]; L = [dur(i, k) + JEDA for i, (k, _) in enumerate(VO)]
s = lambda k: S[NO[k]]; l = lambda k: L[NO[k]]
foto = lambda n: f'foto/{n}'
T0 = [.5]; [T0.append(T0[-1] + x) for x in L]
KAM = []; DP, MP, OP = 400, 30, -.03; ARAH = {'v': 0}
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
# ================ 0. pembuka: harga di Malaysia lawan di sini
def P2(n, x, y, w, r=0): return dict(gambar=foto(n + '_stiker.png'), x=x, y=y, lebar=w, rot=r)
w1, w2, w3, w4 = tk('buka', 'empat', 2.0), tk('buka', 'sini,', 3.8), tk('buka', 'setengah', 4.6), tk('buka', 'emang', 5.6); T = l('buka')
JP = {k: round(.72 + .13 * i, 2) for i, k in enumerate(KU)}; JT = {k: round(w2 - .35 + .11 * i, 2) for i, k in enumerate(TOKO)}
s('buka').update(judul=None, radar=False, wilayah_pemicu=.75, label_wilayah_pemicu=99, pil=[pil('HARGA DI SANA, AKHIR DES 2025', 'hijau', round(w1 - .3, 2)), pil('MUSANG KING IMPOR · 2026', 'merah', round(w3 - .2, 2))], peta=peta(NUSA, 6, *[G(LB[k], JP[k], label=False) for k in KU], *[G(k, JT[k], label=False) for k in TOKO]),
  popup=[dict(jenis='poster', pemicu=-1.25, durasi=round(T + .75, 2), kecil=1.7, y=640, y_kecil=318, skala_kecil=.47, lencana='6 JENIS + BELINYA DI MANA', sinar_warna=['#d8f7b0', '#2f9e44', '#0b3d1c', 'rgba(4,40,16,0.45)'], baris=[dict(teks='DURIAN', warna='krem', fs=262), dict(teks='IMPOR', warna='oranye', fs=300), dict(teks='WORTH IT?', warna='merah', fs=190)],
      gambar_isi=[dict(gambar=foto('bintang_stiker.png'), x=0, y=770, lebar=640, rot=-.02)]),
    stiker('MALAYSIA|40 RIBUAN/KG', w1 - .35, w2 - w1 - .1, x=540, y=800, fs='48|60', warna='krem|hijau', rot=-.05), stiker('DI SINI BISA|500 RIBU/KG!', w3 - .3, w4 - w3 - .1, x=540, y=1010, fs='48|66', warna='krem|merah', rot=.05), stiker('EMANG|SEENAK ITU?', w4 - .1, T - w4 - .15, x=540, y=900, fs='62|70', warna='krem|kuning', rot=-.04)])
# ================ 1. ajakan
c1, c2, c3 = tk('ajak', 'ini', 1.0), tk('ajak', 'layak', 2.2), tk('ajak', 'belinya', 3.6); T = l('ajak'); MEND = round(tt('ajak', T) - .1, 2)
s('ajak').update(judul=None, pil=[], peta=peta(ASAL, 6), popup=[dict(jenis='belah', gambar=foto('bintang_stiker.png'), pemicu=0.0, masuk='lingkaran', iris=round(min(3.7, T - 1.75), 2), sudut=-14, tengah=.52, zoom=1.0, serpihan=['emas', 'krem'], poster=dict(sinar_warna=['#e4ffb8', '#58a52c', '#123f12', 'rgba(8,50,8,0.42)'], y=960, teks_y=-640, baris=[], gambar_isi=[dict(gambar=foto('bintang_stiker.png'), x=0, y=60, lebar=860, rot=-.02, tunda=.05)])),
    stiker('IKUTIN YUK!', .1, c1 + .3, x=540, y=330, fs=78, warna='kuning', rot=-.05), stiker('6 DURIAN IMPOR|LAYAK DICOBA', c1 + .55, min(3.7, T - 1.75) - c1 - .7, x=540, y=320, fs='58|66', warna='krem|oranye', rot=.03)])
# ================ enam varietas
def var(k, judul, benda_, kart, stk, pl, xb=540, lb=640, yb=790, ket=()):
    T = l(k); t0 = max(TB(k) if k != 'monthong' else .9, .5); a = AS[k]
    s(k).update(judul=judul, judul_pemicu=round(max(.3, t0 - .5), 2), pil=[pil(p, w, round(t, 2)) for p, w, t in pl], peta=peta(S1[k], 10, G(LB[k], max(.2, t0 - .4), label=False)),
      popup=[benda(benda_, t0 + .15, T - .55, x=xb, y=yb, lebar=lb, ketuk=[v - t0 - .15 for v in ket])] + stk, info=[kart])
def kartu2(k, t, nama, lokasi, baris, cepat=1.7): return kartu(k, t, l(k) - .5, nama, lokasi, baris, cepat=cepat)
v1, v2, v3 = tk('monthong', 'artinya', 3.0), tk('monthong', 'dagingnya', 4.6), tk('monthong', 'yang', 6.8)
var('monthong', 'MONTHONG', 'bantal', kartu2('monthong', v2, 'Monthong', 'Asal: Thailand', [('pohon', 'Tebal, baunya kalem'), ('uang', 'Beku ±Rp190 rb/450 g · 2026')]), [stiker('= BANTAL|EMAS!', v1 - .1, v2 - v1 - .1, x=790, y=600, fs='44|58', warna='krem|kuning', rot=.07), stiker('BUAT PEMULA', v2 + .3, v3 - v2 - .6, x=780, y=600, fs=44, warna='hijau', rot=-.05)], [('THAILAND', '#a86400', .9)], xb=500, ket=(v1,))
v1, v2 = tk('musangking', 'manis,', 3.2), tk('musangking', 'cek', 5.2)
var('musangking', 'MUSANG KING', 'bintang', kartu2('musangking', v1 - .2, 'Musang King · D197', 'Asal: Kelantan, Malaysia', [('pohon', 'Manis-pahit, lengket'), ('uang', 'Rp250–500 ribu/kg · 2026')]), [stiker('MANIS + PAHIT', v1 - .05, v2 - v1 - .15, x=540, y=565, fs=52, warna='oranye', rot=-.04), stiker('CARI|BINTANGNYA!', v2 - .05, l('musangking') - v2 - .5, x=780, y=590, fs='42|50', warna='krem|kuning', rot=.06)], [('KELANTAN, MALAYSIA', 'oranye', .9)], xb=480, ket=(v2,))
v1, v2, v3 = tk('blackthorn', 'penang,', 3.0), tk('blackthorn', 'bulat', 3.6), tk('blackthorn', 'juara,', 5.6)
var('blackthorn', 'BLACK THORN', 'boling', kartu2('blackthorn', v2 + .1, 'Black Thorn · D200', 'Asal: Penang, Malaysia', [('pohon', 'Manis banget'), ('uang', 'Rp270–490 ribu/kg · 2026')]), [stiker('BULAT KAYAK|BOLA BOLING', v2 - .1, v3 - v2 - .45, x=540, y=570, fs='42|50', warna='krem|ungu', rot=-.04), stiker('JUARA!|JURINYA NGGAK LIHAT', v3 - .1, l('blackthorn') - v3 - .55, x=540, y=575, fs='62|34', warna='kuning|krem', rot=.03)], [('PENANG, MALAYSIA', 'ungu', .9)], ket=(v2 + .3, v3))
v1, v2 = tk('tekka', 'nama', 2.0), tk('tekka', 'pahitnya', 3.8)
var('tekka', 'TEKKA', 'ratu', kartu2('tekka', v1 + .1, 'Tekka · D160', 'Asal: Selangor, Malaysia', [('pohon', 'Pahit, creamy'), ('keranjang', 'Ada di Duree, PIK')]), [stiker('MUSANG|QUEEN!', v1 - .05, v2 - v1 - .1, x=800, y=600, fs='42|58', warna='krem|pink', rot=.07), stiker('LEBIH|PAHIT!', v2 - .05, l('tekka') - v2 - .5, x=800, y=600, fs='42|60', warna='krem|merah', rot=-.06)], [('SELANGOR, MALAYSIA', 'pink', .9)], xb=470, lb=590, ket=(v1,))
v1, v2, v3 = tk('masmuar', 'konon', 4.0), tk('masmuar', 'tupai!', 5.0), tk('masmuar', 'rantingnya', 5.8)
var('masmuar', 'MASMUAR', 'tupai', kartu2('masmuar', v3 - .1, 'Masmuar / IOI · D168', 'Asal: Muar, Johor, Malaysia', [('pohon', 'Manis, pahit tipis'), ('uang', 'Rp190–350 ribu/kg · 2026')]), [stiker('RAMAH|DOMPET', min(1.6, v1 - 1.55), max(1.2, v1 - 1.95), x=800, y=590, fs='46|54', warna='krem|hijau', rot=.06), stiker('GARA-GARA|TUPAI!', v2 - .5, v3 - v2 + .3, x=800, y=590, fs='38|58', warna='krem|oranye', rot=-.05)], [('MUAR, JOHOR', 'hijau', .9)], xb=480, ket=(v2, v3))
v1, v2 = tk('udangmerah', 'dagingnya', 2.8), tk('udangmerah', 'di', 5.0)
var('udangmerah', 'UDANG MERAH', 'udang', kartu2('udangmerah', v1 - .1, 'Udang Merah · D175', 'Asal: Pulau Penang, Malaysia', [('pohon', 'Lembut banget'), ('uang', 'Rp350–480 ribu/kg · 2026')]), [stiker('KEMERAHAN!', v1 - .05, v2 - v1 - .15, x=540, y=570, fs=60, warna='merah', rot=-.04), stiker('MASIH JARANG', v2, l('udangmerah') - v2 - .55, x=540, y=570, fs=54, warna='kuning', rot=.04)], [('PULAU PENANG', 'merah', .9)], ket=(v1,))
# ================ awas ketuker
q1, q2, q3, q4 = tk('awas', 'belum', 3.0), tk('awas', 'banyak', 4.6), tk('awas', 'enak', 6.4), tk('awas', 'ini', 8.6); T = l('awas')
s('awas').update(judul='AWAS KETUKER!', judul_pemicu=.2, pil=[pil('SAMA-SAMA BERNAMA MUSANG KING', 'oranye', round(q1 - .6, 2)), pil('TANYA DULU SEBELUM BAYAR', 'merah', round(q4 - .4, 2))], peta=peta(BEKU, 6),
  popup=[benda('maskot_kaget_a', .35, q1 - .35, y=850, lebar=520, ketuk=(.9,)), benda('bintang', q1 - .15, T - .4, x=300, y=830, lebar=480, rot=-.06), benda('bintang2', q1 + .1, T - .4, x=790, y=830, lebar=480, rot=.06), stiker('MALAYSIA?', q1 + .2, T - q1 - .75, x=290, y=1130, fs=42, warna='merah', rot=-.05), stiker('LOKAL?', q2 - .1, T - q2 - .45, x=800, y=1130, fs=48, warna='hijau', rot=.05), stiker('LOKAL JUGA ENAK', q3 - .1, q4 - q3 - .3, x=540, y=560, fs=48, warna='kuning', rot=-.03)])
# ================ belinya di mana: dua papan
BJ = [('Trans Durian Festival', 'TSM Bandung · s.d. 31 Jan 2027', 'BANDUNG', 'yang ukuran BESAR', 'warung'), ('Good Durian', 'Pluit · PIK · Pondok Indah', 'JAKARTA', 'Musang King Pahang', 'bintang'), ('Duree', 'Pantai Indah Kapuk', 'JAKARTA', 'Musang King, Tekka', 'ratu'), ('Cicip Durian', 'Jl. Ciater Barat, Serpong', 'TANGSEL', 'minta yang IMPORT', 'tupai'), ('Warna Durian', 'Manukan Kulon, Tandes', 'SURABAYA', 'minta yang IMPORT', 'udang')]
BL = [('Durian Chun', 'Komplek Cemara Asri', 'MEDAN', 'tanya yang Malaysia', 'bintang'), ('Juragan Durian', 'Jakabaring', 'PALEMBANG', 'ada Puang Manee', 'warung'), ('Saburai Durian', 'Jl. Majapahit, Enggal', 'LAMPUNG', 'ada Udang Merah', 'udang'), ('Hypermart & Foodmart', 'toko online cabangnya', 'BANYAK KOTA', 'Monthong Thailand beku', 'beku')]
def papan(judul, isi, t, akhir, w, jeda=.24, y=960): return dict(jenis='kilat', pemicu=round(t, 2), durasi=round(akhir - t, 2), y=y, tinggi_baris=112, judul=judul, warna=w, isi=[dict(nama=a, lokasi=b_, kanan=c, kanan_kecil=d, warna='merah' if w == 'biru' else 'tosca', gambar=foto(g + '_stiker.png'), pemicu=round(t + .25 + jeda * i, 2)) for i, (a, b_, c, d, g) in enumerate(isi)])
T = l('jawa'); g1 = tk('jawa', 'bandung,', 2.2)
s('jawa').update(judul='BELINYA DI MANA?', judul_pemicu=.15, pil=[], peta=peta(JAWA, 7), popup=[papan('YANG IMPOR, DI JAWA', BJ, max(1.5, g1 - .4), T - .45, 'biru')])
T = l('luarjawa'); g1, g2 = tk('luarjawa', 'medan,', 1.4), tk('luarjawa', 'kotamu', 3.6)
s('luarjawa').update(judul='SCREENSHOT INI!', judul_pemicu=.15, pil=[], peta=peta(SMTR, 7), popup=[papan('YANG IMPOR, LUAR JAWA', BL, max(1.1, g1 - .3), T - .45, 'hijau')])
# ================ tips beku
y1, y2 = tk('beku', 'kulkas', 2.2), tk('beku', 'jangan', 3.2); T = l('beku')
s('beku').update(judul='BELI YANG BEKU?', judul_pemicu=.15, pil=[pil('CAIRKAN DI KULKAS SEMALAMAN', 'biru', round(y1 - .6, 2))], peta=peta(BEKU, 6), popup=[benda('beku', .3, T - .4, y=850, lebar=600, ketuk=(y2 - .3,)), stiker('JANGAN|DIBEKUIN LAGI!', y2 - .1, T - y2 - .4, x=540, y=590, fs='44|52', warna='krem|merah', rot=-.05)])
# ================ penutup
KLP = [('monthong', 'MONTHONG', 'bantal', 307, 40), ('musangking', 'MUSANG KING', 'bintang', 351, -192), ('blackthorn', 'BLACK THORN', 'boling', -196, -396), ('tekka', 'TEKKA', 'ratu', -278, -79), ('masmuar', 'MASMUAR', 'tupai', 303, -153), ('udangmerah', 'UDANG MERAH', 'udang', -218, -147)]
def gel(t, akhir, jeda=.1): return [dict(jenis='gelembung', gambar=foto(g + '_stiker.png'), penanda=LB[k], pemicu=round(t + jeda * i, 2), durasi=round(akhir - t - jeda * i, 2), dx=dx, dy=dy, r=82, warna=NM[k][1], nama=n) for i, (k, n, g, dx, dy) in enumerate(KLP)]
z1, z2 = tk('penutup', 'tetap', 2.8), tk('penutup', 'tulis', 4.0); T = l('penutup')
s('penutup').update(judul='KAMU TIM MANA?', judul_y=300, judul_pemicu=.2, pil=[], peta=peta(TUTUP, 6), popup=gel(.5, T - .1) + [stiker('TIM LOKAL?', z1 - .1, z2 - z1 - .1, x=540, y=1395, fs=46, warna='hijau', rot=-.03), stiker('TULIS DI KOMENTAR!', z2, max(1.2, T - z2 - 1.9), x=540, y=1395, fs=42, warna='kuning', rot=.03)])
# ================ kamera
ASD = 2250
kunci(0, NUSA, 4900, 6, -8); kunci(tt('buka', 2.0), NUSA, 4650, 8, -3, 'inOutSine'); kunci(ujung('buka', -.05), NUSA, 4400, 12, 4, 'inOutSine'); kunci(tt('ajak', .45), NUSA, 4390, 12, 4.2, 'lin')
t_ = tt('ajak', min(3.7, l('ajak') - 1.75)); kunci(tt('ajak', .47), ASAL, 5200, 6, -30, 'lin'); kunci(t_ + .1, ASAL, 4200, 8, -20); kunci(t_ + 1.2, ASAL, ASD, 18, -4, 'inOutCubic'); kini = S1['monthong']
naik_turun = None
def turun_ke(p, q, t0, t1, d0, d1, m0, m1, a1, off0, off1):
    a0 = ARAH['v']; n = round((t1 - t0) / .12)
    for i in range(1, n + 1): w = i / n; h = hl(w); j = hl(w / .6) if d1 < d0 / 2 else hl((w - .3) / .7); kunci(t0 + (t1 - t0) * w, [lem(p[0], q[0], j), lem(p[1], q[1], j)], math.exp(lem(math.log(d0), math.log(d1), h)), lem(m0, m1, h), lem(a0, a1, h), off=lem(off0, off1, h))
turun_ke(ASAL, kini, t_ + 1.2, tt('monthong', 1.0), ASD, JK['monthong'], 18, MP, -8, 0, OP)
for sebelum, k in zip(URUT, URUT[1:]):
    a = ujung(sebelum, -BERANGKAT); d_, _ = tiba(k); km = panjang(LURUS[k]); arah0 = {'musangking': 6, 'blackthorn': -8, 'tekka': 7, 'masmuar': -6, 'udangmerah': 6}[k]
    kunci(a, kini, JK[sebelum], MP, ARAH['v'] + (10 if ARAH['v'] < 0 else -10), 'inOutSine', OP); terbang(LURUS[k], a, a + d_, JK[sebelum], JK[k], max(JK[sebelum], JK[k], km * 1.75 / d_ * 1.05), a1=arah0, turun=.6, putar=10); jalan(k, a, a + d_); kini = S1[k]
kunci(ujung('udangmerah', -1.0), kini, JK['udangmerah'], MP, ARAH['v'] - 9, 'inOutSine', OP)
turun_ke(kini, BEKU, ujung('udangmerah', -1.0), tt('awas', 1.3), JK['udangmerah'], 3300, MP, 14, 2, OP, 0); kunci(ujung('awas', -.6), BEKU, 3050, 18, 7, 'inOutSine')
turun_ke(BEKU, JAWA, ujung('awas', -.6), tt('jawa', 1.0), 3050, 2150, 18, 16, 0, 0, .02); kunci(ujung('jawa', -.5), JAWA, 2050, 20, 5, 'inOutSine', .02)
turun_ke(JAWA, SMTR, ujung('jawa', -.5), tt('luarjawa', 1.0), 2050, 2550, 20, 14, 0, .02, 0); kunci(ujung('luarjawa', -.5), SMTR, 2450, 18, -5, 'inOutSine')
turun_ke(SMTR, BEKU, ujung('luarjawa', -.5), tt('beku', .8), 2450, 3000, 18, 14, 0, 0, 0); kunci(ujung('beku', -.6), BEKU, 2900, 18, 5, 'inOutSine')
turun_ke(BEKU, TUTUP, ujung('beku', -.6), tt('penutup', .9), 2900, 3950, 18, 8, -1, 0, 0); kunci(ujung('penutup', 2.6), TUTUP, 3830, 11, 2, 'inOutSine')
for q in KAM:
    a = max(i for i in range(len(L)) if T0[i] <= q['t'] + 1e-6 or i == 0); t_ = q.pop('t'); S[a].setdefault('kamera3d', []).append(dict(pemicu=round(t_ - T0[a], 3), **q))
assert all(a.get('kamera3d') for a in S), [i for i, a in enumerate(S) if not a.get('kamera3d')]
for a in S:
    for q in a.get('popup', []) + a.get('info', []):
        for k in [k for k, v in q.items() if v is None]: q.pop(k)
        assert q.get('durasi', 1) > .3, (VO[S.index(a)][0], q.get('teks') or q.get('nama') or q.get('gambar_isi') or q.get('gambar'), q.get('durasi'))
# ================ daerah menyala
def nyala(a, t0, t1, kuat=1): return dict(adegan=NO[a], pemicu=round(t0, 2), durasi=round(t1 - t0, 2), kuat=kuat)
SBL = dict(zip(URUT, ['ajak'] + URUT)); awalA = min(3.7, l('ajak') - 1.75)
IA = [dict(nama=AS[k], warna=NM[k][1], asal=S1[k], nyala=[nyala('buka', JP[k], l('buka') + .4), nyala('ajak', awalA + .1, l('ajak') + (0 if k == 'monthong' else -.2))] + ([nyala('monthong', -.05, l(k) - .2)] if k == 'monthong' else [nyala(SBL[k], l(SBL[k]) - .9, ujung(k, -.2) - T0[NO[SBL[k]]])]) + [nyala('penutup', .3 + .1 * i, l('penutup') + 3)]) for i, k in enumerate(URUT)]
IA += [dict(nama='Jawa', warna='biru', asal=TOKO['BANDUNG'], nyala=[nyala('buka', w2 - .2, l('buka') + .4), nyala('awas', .8, l('awas')), nyala('jawa', .05, l('jawa') - .2), nyala('penutup', 1.2, l('penutup') + 3)]), dict(nama='Sumatra', warna='tosca', asal=TOKO['PALEMBANG'], nyala=[nyala('buka', w2 - .3, l('buka') + .4), nyala('awas', .8, l('awas')), nyala('luarjawa', .05, l('luarjawa') - .2), nyala('penutup', 1.2, l('penutup') + 3)])]
SB = dict(judul_video='Durian impor: worth it nggak?', kredit='Citra: Esri · Peta: Natural Earth, © OpenStreetMap · Harga: situs penjual & media · Gambar: 3D & AI', label_wilayah='',
  kata_kunci=['Musang', 'King', 'Malaysia', 'empat', 'puluh', 'setengah', 'juta', 'seenak', 'Ikutin', 'enam', 'impor', 'Monthong', 'Thailand', 'bantal', 'emas', 'beku', 'Kelantan', 'Manis', 'pahit', 'lengket', 'bintangnya', 'Black', 'Thorn', 'Penang', 'boling', 'juara', 'jurinya', 'Tekka', 'Queen', 'Masmuar', 'Johor', 'tupai', 'Udang', 'Merah', 'kemerahan', 'lembut', 'jarang', 'awas', 'ketuker', 'lokal', 'Bandung', 'Jakarta', 'Serpong', 'Surabaya', 'Medan', 'Palembang', 'Lampung', 'Hypermart', 'kulkas', 'semalaman', 'Jangan', 'tim', 'komentar'],
  jeda_antar_adegan=JEDA, peta=dict(mosaic=['mosaic_esri_z6.jpg', 'mosaic_esri_z8.jpg'], rinci=[f'rinci/{k}.jpg' for k in ('chanthaburi', 'semenanjung', 'jawa', 'medan', 'sumsel', 'penang')], jalan_putih=False, area=dict(berkas='data/area.geojson', jangkau=130, isi=IA), wilayah='data/wil.json', kamera=dict(lon=NUSA[0], lat=NUSA[1], zoom=6), penanda={k: dict(lonlat=v[0], warna=v[1], tanpa_label_sampai=round(ujung('masmuar' if 'UDANG' in k else 'ajak'), 2), gumpal=.004) for k, v in PIN.items()}, rute=RUTE, model=[]),
  **{'3d': dict(acuan='jelajah_popup', bangunan_pusat=ASAL, mendarat_t=MEND, terjun_dari=1.5, pembuka_jauh=.12, pin_min=.004, pin_maks=250, pin_skala=.7, riak_skala=.012, tilt_shift=0, blur_gerak=.2, riak_lebar=.0004, rona_wilayah=.62, kabut_rapat=.00005, kilat_transisi=.3, pohon=False, bangunan=False, terang=1.4, tirai=.12, tirai_jauh=True, redup=1.05, huruf='komik', kamera_min=.002, foto_hidup=True, subtitle_rapi=True, pin_sembunyi_dekat=0, osm_zoom=6, jenis_isi='kalender', peningkatan=['pin_min', 'pin_maks', 'riak_skala', 'riak_lebar', 'kabut_rapat', 'pin_sembunyi_dekat', 'osm_zoom', 'kamera_min', 'tirai'])}, adegan=S)
json.dump(SB, open('storyboard.json', 'w'), ensure_ascii=False, indent=1); print('adegan', len(S), 'durasi %.1f' % (T0[-1] + 1.5), 'mendarat', MEND, 'terbang', {k: round(tiba(k)[0], 1) for k in LURUS})
