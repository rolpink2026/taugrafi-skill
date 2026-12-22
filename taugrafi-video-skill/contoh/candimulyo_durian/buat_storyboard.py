"""Penyusun storyboard.json Durian Candimulyo. Jalankan di folder proyek: python3 buat_storyboard.py
Jalan pertama memakai waktu perkiraan; sesudah siapkan3d.py, jalankan lagi supaya semua waktu mengikuti ucapan (dibaca dari proyek3d.json)."""
import json, wave, os
VO = json.load(open('scenes_vo.json')); JEDA = 0.5
def dur(i, k):
    w = wave.open(f'vo/{i}_{k}.wav'); return w.getnframes() / w.getframerate()
KATA = {}
if os.path.exists('proyek3d.json'): KATA = {str(a['i']): [[w, round(x - a['t0'], 3)] for w, x, y in a['kata']] for a in json.load(open('proyek3d.json'))['adegan']}
def tk(i, kata, bawaan, n=0):      # detik kata di dalam adegan (dari whisper), atau perkiraan
    c = [t for w, t in KATA.get(str(i), []) if w.lower().strip('.,?!') == kata.lower()]
    return round(c[n], 2) if len(c) > n else bawaan
g = json.load(open('osrm_blabak.json'))['routes'][0]['geometry']['coordinates']
def jarang(L, n):
    k = max(1, len(L) // n); R = L[::k]; return R + ([L[-1]] if R[-1] != L[-1] else [])
A, B, C = jarang(g[:674], 330), g[673:690], jarang(g[689:], 220)
import math
def di(L, u):                       # titik pada pecahan jarak u
    s = [0]; [s.append(s[-1] + math.dist(L[i], L[i + 1])) for i in range(len(L) - 1)]; t = u * s[-1]
    i = max(0, next((k for k, x in enumerate(s) if x >= t), len(L) - 1)); return [round(L[i][0], 5), round(L[i][1], 5)]
ios = lambda k: -(math.cos(math.pi * k) - 1) / 2
FR = 'Foto: '
PIN = {
 'TUGU JOGJA': ([110.3671, -7.7829], 'merah'), 'MUNTILAN': (di(A, 25.5 / 31.3), 'biru'), 'BLABAK': ([110.252883, -7.553218], 'biru'),
 '1 · MANTENAN': ([110.2984, -7.4869], 'emas'), '2 · MAS HARI': ([110.26856, -7.49231], 'merah'), '3 · PAK MAHMUDI': ([110.26694, -7.49139], 'hijau'),
 '4 · PAK SADEK': ([110.26806, -7.51], 'ungu'), '5 · LEMBAH PINUS': ([110.31989, -7.46419], 'tosca'),
 'PUSAT DURIAN': ([110.2991, -7.4874], 'oranye'), 'BU SRI': ([110.29742, -7.48741], 'pink'), 'PAK TOHIRIN': ([110.30077, -7.48601], 'emas')}
PIN['BATEH'] = ([110.29695, -7.50834], 'biru')
LIMA = ['1 · MANTENAN', '2 · MAS HARI', '3 · PAK MAHMUDI', '4 · PAK SADEK', '5 · LEMBAH PINUS']
TENGAH = (110.2885, -7.4945); IKH = (110.2960, -7.4770)
def orbit(pin, L, a0, a1, d0=4.6, d1=2.1, m0=44, m1=56, **k):
    e = dict(penanda=pin) if isinstance(pin, str) else dict(lon=pin[0], lat=pin[1])
    return [dict(pemicu=0.5, jarak_km=d0, miring=m0, arah=a0, ease='inOutSine', **e, **k), dict(pemicu=round(L * .45, 2), jarak_km=round((d0 + 2 * d1) / 3, 2), miring=round((m0 + 2 * m1) / 3), arah=round((a0 + a1) / 2), ease='inOutSine', **e, **k),
            dict(pemicu=round(L - 1.0, 2), jarak_km=d1, miring=m1, arah=a1, ease='inOutSine', **e, **k)]
KILAT = lambda b: [b('Durian Bu Sri', 'Mantenan', 'emas', 'Bu Sri', 4.5, 61, None, 'busri'), b('Durian Mbah Bun', 'Mantenan', 'emas', 'Mbah Bun', 4.4, 86), b('Gubuk Durian', 'Mantenan', 'emas', 'Gubuk', 4.5, 27, '08.00–22.00'),
  b('Galeri Kampung Durian', 'Mantenan', 'emas', 'Galeri', 4.9, 11, '09.00–17.00'), b('Pak Sutar', 'Bateh', 'biru', 'Pak Sutar', 5.0, 12, 'Buka 24 jam'), b('Heri Durian', 'Bergola, Bateh', 'biru', 'Heri', 4.9, 11, 'Buka 24 jam'),
  b('Rumah Durian Bateh', 'Beningan, Bateh', 'biru', 'Rumah', 5.0, 5, '06.00–20.00'), b('Kebun Durian Premium', 'Tampirkulon', 'tosca', 'Simpan', 5.0, 6, '09.00–16.00')]
S = []
for i, (k, vo) in enumerate(VO):
    S.append(dict(vo=vo, wav=f'vo/{i}_{k}.wav', kartu=None, radar=False)); S[-1]['_L'] = dur(i, k) + JEDA
L = [s.pop('_L') for s in S]
foto = lambda n: f'foto/{n}.jpg'
def layar(n, t, d, pin=None, kr=None, **k): return dict(jenis='layar', gambar=foto(n), pemicu=t, durasi=round(d, 2), penanda=pin, kredit=FR + kr if kr else None, **k)
def info(t, sampai, **k): return dict(pemicu=t, durasi=round(sampai - t, 2), y=940, **k)

# 0 hook: foto durian terbelah, lalu terjun ke Mantenan
S[0].update(radar=True, wilayah_pemicu=0.9, label_wilayah_pemicu=2.0, judul='DURIAN CANDIMULYO', judul_pemicu=0.0, pil=[],
  peta=dict(lon=110.2984, lat=-7.4869, zoom=15, gumpalan=[]), popup=[dict(jenis='belah', gambar=foto('pohon'), pemicu=-.5, iris=1.0, sudut=-24, tengah=.5, fokus=[.14, .6], zoom=1.0)])
# 1 duel seratus ribu
td = tk(1, 'di', 5.5)
S[1].update(judul='SERATUS RIBU?', judul_pemicu=round(td + .1, 2), pil=[dict(teks='KEC. CANDIMULYO · KAB. MAGELANG', warna='oranye', pemicu=round(td + .3, 2))], peta=dict(lon=110.2984, lat=-7.4869, zoom=14, gumpalan=[]),
  kamera3d=[dict(pemicu=0.3, lon=110.2984, lat=-7.4869, jarak_km=3.4, miring=52, arah=20, ease='inOutSine'), dict(pemicu=round(td - .3, 2), lon=110.2984, lat=-7.4869, jarak_km=3.0, miring=54, arah=70, ease='inOutSine'),
            dict(pemicu=round(L[1] - .6, 2), lon=TENGAH[0], lat=TENGAH[1], jarak_km=13, miring=38, arah=20, ease='inOutSine')],
  popup=[dict(jenis='duel', pemicu=0.15, durasi=round(td - .35, 2), judul='RP100 RIBU', y=900,
     kiri=dict(gambar=foto('daging'), judul='1 BESAR', sub='Rp60–100 ribu', warna='oranye', fokus=[.42, .5], pemicu='Satu', sampai='empat'), kanan=dict(gambar=foto('tumpuk'), judul='4 KECIL', sub='@ Rp20–25 ribu', warna='hijau', fokus=[.42, .62], pemicu='empat')),
   dict(jenis='hujan', pemicu=round(td + .1, 2), durasi=2.0, n=26)])
# 2 rute
t0, tb, tk_, tl, tc = tk(2, 'jogja', .4), tk(2, 'blabak', 4.6), tk(2, 'kanan', 5.7), tk(2, 'kiri', 8.0), tk(2, 'kira-kira', 10.0)
R = [dict(titik=A, warna='#fff06a', terang=4.0, lebar=10, naik=.25, adegan=2, pemicu=t0, durasi=round(tb - t0, 2)),
     dict(titik=B, warna='#fff06a', terang=4.0, lebar=10, naik=.25, adegan=2, pemicu=round(tk_ - .5, 2), durasi=1.0),
     dict(titik=C, warna='#fff06a', terang=4.0, lebar=10, naik=.25, adegan=2, pemicu=round(tl - .2, 2), durasi=round(tc + .5 - tl, 2))]
kam = []
for u in (0, .14, .28, .42, .56, .70, .84, .95):
    p = di(A, ios(u)); kam.append(dict(pemicu=round(t0 + u * (tb - t0), 2), lon=p[0], lat=p[1], jarak_km=[6.5, 7.5, 8.5, 8.5, 8, 6.5, 4.5, 3.0][len(kam)], miring=52, arah=-14 + 14 * u, ease='lin'))
kam += [dict(pemicu=round(tb + .15, 2), lon=110.2536, lat=-7.5519, jarak_km=1.9, miring=46, arah=4, ease='outCubic'), dict(pemicu=round(tl + .05, 2), lon=110.2546, lat=-7.5510, jarak_km=1.8, miring=46, arah=10, ease='inOutSine')]
dc = tc + .5 - tl
for u in (.3, .5, .7, .85, 1):
    p = di(C, ios(u)); kam.append(dict(pemicu=round(tl - .2 + u * dc, 2), lon=p[0], lat=p[1], jarak_km=[3.2, 4.6, 5.0, 4.6, 4.2][len(kam) - 10], miring=50, arah=14, ease='lin'))
kam.append(dict(pemicu=round(L[2] - .1, 2), lon=IKH[0], lat=IKH[1], jarak_km=26, miring=26, arah=42, ease='inOutSine'))
S[2].update(judul='LEWAT MANA?', judul_pemicu=.2, pil=[dict(teks='JL. MAGELANG · LURUS TERUS', warna='biru', pemicu='lurus'), dict(teks='LAMPU MERAH BLABAK · BELOK KANAN', warna='merah', pemicu=round(tb - .1, 2)), dict(teks='±500 M LAGI · BELOK KIRI', warna='biru', pemicu='setengah'), dict(teks='±42 KM · ±1 JAM DARI TUGU JOGJA', warna='emas', pemicu=round(tc, 2))],
  peta=dict(lon=110.28, lat=-7.6, zoom=12, gumpalan=[dict(penanda='TUGU JOGJA', pemicu=t0), dict(penanda='MUNTILAN', pemicu='Muntilan.'), dict(penanda='BLABAK', pemicu=round(tb - .3, 2))]), kamera3d=kam,
  popup=[dict(jenis='stiker', teks='KANAN!', pemicu=round(tk_ - .05, 2), durasi=1.25, x=800, y=880, warna='merah', rot=.08), dict(jenis='stiker', teks='KIRI!', pemicu=round(tl - .6, 2), durasi=1.2, x=300, y=760, warna='biru', rot=-.1)])
# 3 ikhtisar lima titik + gelembung foto
IK = [('gapura', 215, 10, 'emas'), ('gantung', -290, -330, 'merah'), ('mahmudi', -290, 30, 'hijau'), ('sadek', 215, 10, 'ungu'), ('pinus', 215, 30, 'tosca')]
S[3].update(judul='5 TITIK PILIHAN', judul_y=300, judul_pemicu=.1, pil=[], peta=dict(lon=TENGAH[0], lat=TENGAH[1], zoom=13, gumpalan=[dict(penanda=p, pemicu=round(.1 + .32 * j, 2), **({'label': False} if j in (1, 2) else {})) for j, p in enumerate(LIMA)]),
  kamera3d=[dict(pemicu=.3, lon=IKH[0], lat=IKH[1], jarak_km=24.5, miring=26, arah=42, ease='inOutSine'), dict(pemicu=round(L[3] - .3, 2), lon=IKH[0], lat=IKH[1], jarak_km=24, miring=27, arah=47, ease='inOutSine')],
  popup=[dict(jenis='gelembung', gambar=foto(f), penanda=LIMA[j], pemicu=round(.62 + .32 * j, 2), durasi=round(L[3] - .15 - (.62 + .32 * j), 2), dx=dx, dy=dy, r=94, warna=w, nomor=j + 1, nama=LIMA[j] if j in (1, 2) else None, fokus=[.6, .4] if f == 'mahmudi' else None) for j, (f, dx, dy, w) in enumerate(IK)])
# 4 Kampung Durian Mantenan
tl4 = tk(4, 'jadi', 6.0)
S[4].update(judul='KAMPUNG DURIAN', judul_pemicu=.2, pil=[dict(teks='DUSUN MANTENAN · DESA GIYANTI', warna='emas', pemicu='Kampung')], peta=dict(lon=110.2984, lat=-7.4869, zoom=15, gumpalan=[dict(penanda='1 · MANTENAN', pemicu=.3)]), kamera3d=orbit('1 · MANTENAN', L[4], -20, 45),
  popup=[layar('gapura', .95, 2.2, '1 · MANTENAN', 'Berita Magelang', utuh=True), layar('teras', round(tl4, 2), L[4] - tl4 - .1, '1 · MANTENAN', 'Berita Magelang', fokus=[.42, .6], geser=-.25)],
  info=[info(3.0, tl4 + .2, nama='Kampung Durian Mantenan', lokasi='Desa Giyanti, Candimulyo', nomor=1, warna='emas', foto=foto('giyarto'), kredit='RADAR MAGELANG', cap='±90%', cap_y=-34, baris=[dict(ikon='pohon', teks='Petani durian'), dict(ikon='keranjang', teks='Pedagang durian')])])
# 5 Pusat Durian
S[5].update(judul='PUSAT DURIAN', judul_pemicu=.2, pil=[dict(teks='ULASAN TERBANYAK · 774', warna='oranye', pemicu='ulasannya')], peta=dict(lon=110.2991, lat=-7.4874, zoom=15, gumpalan=[dict(penanda='PUSAT DURIAN', pemicu=.4)]), kamera3d=orbit('PUSAT DURIAN', L[5], 0, 60, 3.0, 1.7),
  foto=[dict(gambar=foto('pusat'), pemicu=.7, judul='PUSAT DURIAN', kredit='RUMAH SOLAR JOGJA / YOUTUBE', y=760, durasi=2.4, sisi=1)],
  info=[info(3.25, L[5] - .35, nama='Pusat Durian Candimulyo', lokasi='Mantenan, Giyanti', nomor=1, warna='oranye', rating=4.4, ulasan=774, foto=foto('pusat'), cap='TUNAI!', cap_y=-34, baris=[dict(ikon='jam', teks='08.00–19.00'), dict(ikon='uang', teks='Tunai saja')])])
# 6 Pak Tohirin & Bu Narti
S[6].update(judul='PAK TOHIRIN & BU NARTI', judul_pemicu=.2, pil=[dict(teks='WARUNG DI TERAS RUMAH · MANTENAN', warna='emas', pemicu='warung')], peta=dict(lon=110.30077, lat=-7.48601, zoom=15, gumpalan=[dict(penanda='PAK TOHIRIN', pemicu=.4)]), kamera3d=orbit('PAK TOHIRIN', L[6], 150, 215, 3.0, 1.7),
  popup=[layar('tohirin', .95, 2.6, 'PAK TOHIRIN', 'Radar Jogja', fokus=[.42, .6], geser=.3), dict(jenis='stiker', teks='25+ TAHUN!', pemicu='dua', durasi=2.0, x=900, y=880, fs=38, warna='merah', rot=.08)],
  info=[info(3.6, L[6] - .35, nama='Durian Pak Tohirin', lokasi='Mantenan, Giyanti', nomor=1, warna='emas', rating=4.5, ulasan=19, foto=foto('narti'), kredit='DETIKJATENG', baris=[dict(ikon='cek', teks='Jual 25 tahun lebih'), dict(ikon='uang', teks='Harga ikut ukuran')])])
# 7 Mas Hari
S[7].update(judul='DURIAN MAS HARI', judul_pemicu=.2, pil=[dict(teks='DESA SUROJOYO', warna='merah', pemicu='Surojoyo,')], peta=dict(lon=110.26856, lat=-7.49231, zoom=15, gumpalan=[dict(penanda='2 · MAS HARI', pemicu=.6), dict(penanda='BU SRI', pemicu=.35, label=False)]), kamera3d=orbit('2 · MAS HARI', L[7], -30, 40),
  foto=[dict(gambar=foto('gantung'), pemicu=.9, judul='LAPAK CANDIMULYO', kredit='KOMPAS.ID · FOTO SUASANA', y=760, durasi=2.3, sisi=-1)],
  info=[info(3.35, L[7] - .35, nama='Durian Mas Hari', lokasi='Surojoyo, Candimulyo', nomor=2, warna='merah', rating=4.9, ulasan=101, foto=foto('gantung'), kredit='FOTO SUASANA', cap='HAMPIR 5!', baris=[dict(ikon='jam', teks='06.34–00.34'), dict(ikon='cek', teks='100+ ulasan')])])
# 8 Pak Mahmudi: panjat & dikerek
tp, tt, ti = tk(8, 'pohon', 3.0), tk(8, 'terus', 5.4), tk(8, 'diikat', 7.5)
S[8].update(judul='KEBUN PAK MAHMUDI', judul_pemicu=round(tp + .1, 2), pil=[dict(teks='DUSUN SURAN · SUROJOYO', warna='hijau', pemicu='kebun')], peta=dict(lon=110.26694, lat=-7.49139, zoom=15, gumpalan=[dict(penanda='3 · PAK MAHMUDI', pemicu=.35)]), kamera3d=orbit('3 · PAK MAHMUDI', L[8], 30, 100, 4.0, 2.1),
  popup=[layar('mahmudi', .8, tp - .8 + .2, '3 · PAK MAHMUDI', 'TelusuRI', fokus=[.52, .5], geser=.1), layar('panjat', round(tp + .15, 2), tt - tp, '3 · PAK MAHMUDI', 'TelusuRI', fokus=[.6, .45], zoom=1.02), dict(jenis='stiker', teks='30 METER!', pemicu='tiga', durasi=1.5, x=285, y=1040, fs=60, warna='hijau'),
         layar('pikul', round(ti + .95, 2), L[8] - ti - 1.05, '3 · PAK MAHMUDI', 'TelusuRI', fokus=[.62, .5], geser=.4)],
  info=[info(round(tt + .05, 2), ti + 1.07, nama='Mahmudi Durian', lokasi='Suran, Surojoyo', nomor=3, warna='hijau', rating=4.4, ulasan=74, foto=foto('suran'), kredit='TELUSURI', baris=[dict(ikon='jam', teks='Buka 24 jam'), dict(ikon='uang', teks='Tunai saja')])])
# 9 Pak Sadek
S[9].update(judul='DURIAN PAK SADEK', judul_pemicu=.2, pil=[dict(teks='MASUK TVRI JOGJA · JULI 2025', warna='ungu', pemicu='Pak')], peta=dict(lon=110.26806, lat=-7.51, zoom=15, gumpalan=[dict(penanda='4 · PAK SADEK', pemicu=.6)]), kamera3d=orbit('4 · PAK SADEK', L[9], 200, 265),
  foto=[dict(gambar=foto('sadek'), pemicu=.9, judul='KETAN & MENTEGA', kredit='TVRI YOGYAKARTA', y=760, durasi=2.3, sisi=1)],
  info=[info(3.35, L[9] - .35, nama='Durian Pak Sadek', lokasi='Bogelan, Tegalsari', nomor=4, warna='ungu', rating=4.8, ulasan=18, foto=foto('sadek'), kredit='TVRI YOGYAKARTA', baris=[dict(ikon='jam', teks='09.00–22.00'), dict(ikon='uang', teks='Rp85–100 rb (2025)')])])
# 10 jenis: kipas kartu
S[10].update(judul='BEDANYA APA?', judul_pemicu=.1, pil=[], peta=dict(lon=110.2711, lat=-7.51, zoom=14, gumpalan=[]), kamera3d=[dict(pemicu=.5, lon=110.275, lat=-7.505, jarak_km=5.5, miring=46, arah=280, ease='inOutSine'), dict(pemicu=round(L[10] - 1, 2), lon=110.285, lat=-7.495, jarak_km=6.5, miring=46, arah=360, ease='inOutSine')],
  popup=[dict(jenis='kipas', pemicu=.35, durasi=round(L[10] - .8, 2), y=930, catatan='FOTO CONTOH · CIRI TIAP LAPAK BISA BEDA', isi=[dict(gambar=foto('daging2'), judul='KETAN', sub='lengket · legit · sedikit pahit', warna='emas', fokus=[.55, .5], pemicu='Ketan', cap='LEGIT!'),
     dict(gambar=foto('terbelah'), judul='MENTEGA', sub='tebal · kuning sampai oranye', warna='oranye', fokus=[.68, .66], pemicu='Mentega', cap='TEBAL!'), dict(gambar=foto('daging'), judul='CANDY', sub='lonjong · manis kayak permen', warna='pink', fokus=[.45, .5], pemicu='Candy,', cap='MANIS!')])])
# 11 mesin lotre
S[11].update(judul='AWAS ANYEP!', judul_pemicu=.1, pil=[], peta=dict(lon=TENGAH[0], lat=TENGAH[1], zoom=14, gumpalan=[]), kamera3d=[dict(pemicu=.5, lon=110.285, lat=-7.495, jarak_km=6.5, miring=46, arah=20, ease='inOutSine'), dict(pemicu=round(L[11] - 1, 2), lon=110.292, lat=-7.489, jarak_km=5.0, miring=50, arah=80, ease='inOutSine')],
  popup=[dict(jenis='lotre', pemicu=.4, durasi=round(L[11] - .8, 2), y=900, judul='DURIAN LOTRE', sub='1 pohon, rasanya bisa beda', hasil=['MANIS', 'MANIS', 'ANYEP'], henti=['pohon', 'manis,', 'anyep.'])])
# 12 tips anti zonk
S[12].update(judul='BIAR NGGAK ZONK', judul_pemicu=.1, pil=[], peta=dict(lon=110.2984, lat=-7.4869, zoom=14, gumpalan=[]), kamera3d=[dict(pemicu=.5, lon=110.2984, lat=-7.4869, jarak_km=5.0, miring=50, arah=110, ease='inOutSine'), dict(pemicu=round(L[12] - 1, 2), lon=110.302, lat=-7.482, jarak_km=4.0, miring=52, arah=170, ease='inOutSine')],
  popup=[dict(jenis='cek', pemicu=.3, durasi=round(L[12] - .75, 2), y=935, tinggi_foto=250, judul='TIPS ANTI ZONK', gambar=foto('narti'), fokus=[.42, .26], warna='hijau', isi=[dict(teks='Minta dicicipi dulu', pemicu='dicicipi'), dict(teks='Sepakati: anyep boleh tukar', pemicu='ditukar.'), dict(teks='Datang hari biasa', pemicu='biasa,'), dict(teks='Bawa uang tunai', pemicu='antre.')])])
# 13 daftar kilat: papan 8 lapak lain
tm, tbt, ts = tk(13, 'di', 2.3), tk(13, 'di', 7.0, 1), tk(13, 'simpan', 12.0)
def baris(nama, lokasi, warna, pemicu, rating, ulasan, jam=None, f=None, fk=None):
    q = dict(nama=nama, lokasi=lokasi, warna=warna, pemicu=pemicu, rating=rating, ulasan=ulasan)
    if jam: q['jam'] = jam
    if f: q['gambar'] = foto(f)
    if fk: q['fokus'] = fk
    return q
S[13].update(judul=None, pil=[], peta=dict(lon=110.30, lat=-7.492, zoom=14, gumpalan=[dict(penanda='BATEH', pemicu=round(tbt - .1, 2))]),
  kamera3d=[dict(pemicu=.5, penanda='1 · MANTENAN', jarak_km=4.2, miring=46, arah=175, off=-.2, ease='inOutSine'), dict(pemicu=round(tbt - .5, 2), penanda='1 · MANTENAN', jarak_km=3.4, miring=50, arah=205, off=-.2, ease='inOutSine'),
            dict(pemicu=round(tbt + .7, 2), penanda='BATEH', jarak_km=3.8, miring=48, arah=195, off=-.2, ease='inOutCubic'), dict(pemicu=round(L[13] - .6, 2), penanda='BATEH', jarak_km=4.6, miring=46, arah=170, off=-.2, ease='inOutSine')],
  popup=[layar('lapaksri', .1, tm - .1, '1 · MANTENAN', 'Rumah Solar Jogja / YouTube', utuh=True),
         dict(jenis='kilat', pemicu=round(tm - .35, 2), durasi=round(L[13] - .3 - (tm - .35), 2), y=1015, tinggi_baris=78, judul='DAFTAR KILAT', warna='merah', isi=KILAT(baris)),
         dict(jenis='stiker', teks='SIMPAN DULU!', pemicu=round(ts, 2), durasi=round(L[13] - ts - .55, 2), x=838, y=452, fs=42, warna='kuning', rot=.07)])
# 14 Lembah Pinus
S[14].update(judul='LEMBAH PINUS', judul_pemicu=.2, pil=[dict(teks='DESA SURODADI · CANDIMULYO', warna='tosca', pemicu='Lembah')], peta=dict(lon=110.31989, lat=-7.46419, zoom=15, gumpalan=[dict(penanda='5 · LEMBAH PINUS', pemicu=.3)]), kamera3d=orbit('5 · LEMBAH PINUS', L[14], 160, 215, 4.0, 2.2),
  popup=[layar('pinus', .9, 2.3, '5 · LEMBAH PINUS', 'Situs Desa Surodadi', fokus=[.4, .5], geser=.3)],
  info=[info(3.15, L[14] - .3, nama='Lembah Pinus Magelang', lokasi='Tepus Wetan, Surodadi', nomor=5, warna='tosca', rating=4.7, ulasan=206, foto=foto('pinus2'), kredit='KOMPASIANA', cap='±RP3 RIBU', cap_y=-34, baris=[dict(ikon='jam', teks='08.00–17.00'), dict(ikon='uang', teks='Tiket ±Rp3 ribu')])])
# 15 penutup
tq = tk(15, 'tulis', 6.6)
S[15].update(judul='KAMU TIM MANA?', judul_y=300, judul_pemicu=.2, pil=[dict(teks='TULIS DI KOMENTAR YA!', warna='oranye', pemicu='Tulis')], peta=dict(lon=TENGAH[0], lat=TENGAH[1], zoom=13, gumpalan=[dict(penanda=p, pemicu=.3) for p in LIMA]),
  kamera3d=[dict(pemicu=.4, lon=110.30, lat=-7.482, jarak_km=9, miring=42, arah=-40, ease='inOutSine'), dict(pemicu=round(tq - .3, 2), lon=IKH[0], lat=IKH[1], jarak_km=24, miring=27, arah=38, ease='inOutSine'), dict(pemicu=round(L[15] + 2.8, 2), lon=IKH[0], lat=IKH[1], jarak_km=22, miring=30, arah=58, ease='inOutSine')],
  popup=[dict(jenis='duel', pemicu=.35, durasi=round(tq - .5, 2), y=930, kiri=dict(gambar=foto('daging'), judul='TIM SATU', sub='besar, dicicipi dulu', warna='oranye', fokus=[.42, .5], pemicu='satu', sampai='empat'), kanan=dict(gambar=foto('tumpuk'), judul='TIM EMPAT', sub='kecil, untung-untungan', warna='hijau', fokus=[.42, .62], pemicu='empat')),
         dict(jenis='hujan', pemicu=round(tq + .3, 2), durasi=2.2, n=30)])
for s in S:
    for q in s.get('popup', []):
        for k in [k for k, v in q.items() if v is None]: q.pop(k)
INTRO = dict(adegan=3, mundur=1.6, judul='MUSIM DURIAN!', teks='Lagi musim durian!|Ini lima titik pilihan|di Candimulyo, Magelang.', transisi='lingkaran', transisi_detik=.7, pusat='1 · MANTENAN', warna='#ffd23f')
SB = dict(intro=INTRO, judul_video='Durian Candimulyo, Magelang', kredit='Citra: Esri · Peta: © OpenStreetMap (OpenFreeMap) · Batas: BIG · Rating: Google Maps · Foto: sumber tertera',
  label_wilayah='KEC. CANDIMULYO', kata_kunci=['durian', 'Candimulyo', 'Mantenan', 'Muntilan', 'Blabak', 'Surojoyo', 'Mahmudi', 'Tohirin', 'Narti', 'Sadek', 'Tegalsari', 'Surodadi', 'anyep', 'dikerek', 'ketan', 'mentega', 'Candy', 'Bateh', 'Sutar', 'Heri', 'Gubuk', 'Galeri', 'legit', 'ngadem', 'zonk', 'dicicipi'],
  jeda_antar_adegan=JEDA, peta=dict(mosaic=['mosaic_esri_z13.jpg', 'mosaic_esri_z15.jpg'], wilayah='data/kec.json', kamera=dict(lon=TENGAH[0], lat=TENGAH[1], zoom=13),
    penanda={k: dict(lonlat=v[0], warna=v[1], gumpal=.10 if k in ('PUSAT DURIAN', 'BU SRI', 'PAK TOHIRIN', '1 · MANTENAN') else .16) for k, v in PIN.items()}, rute=R, model=[]),
  **{'3d': dict(acuan='jelajah_popup', bangunan_pusat=[110.2984, -7.4869])}, adegan=S)
json.dump(SB, open('storyboard.json', 'w'), ensure_ascii=False, indent=1); print('adegan', len(S), 'durasi', round(sum(L), 1), 'kata terukur' if KATA else 'perkiraan')
