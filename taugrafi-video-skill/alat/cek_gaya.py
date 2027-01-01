#!/usr/bin/env python3
"""Pemeriksa gaya 11 "Jelajah Menyala" (13 "Jelajah Video" kalau "acuan": "jelajah_video", 14 "Jelajah Ulasan" kalau "jelajah_ulasan", 15 "jelajah_juara", 16 "jelajah_hajatan"): menolak video yang melenceng dari contoh Wonogiri atau angkanya tidak cocok dengan fakta.
  python3 cek_gaya.py <folder_proyek> [--deskripsi berkas.txt]     Wajib lolos (0 SALAH) sebelum render penuh.
Butuh: proyek3d.json, storyboard.json, scenes_vo.json, fakta.json (dari fakta_maps.py; tambahan riset sendiri wajib punya "sumber")."""
import glob, json, math, os, re, sys
try: sys.stdout.reconfigure(encoding='utf-8')
except Exception: pass
P = sys.argv[1]; J = lambda f: json.load(open(os.path.join(P, f), encoding='utf-8')); ada = lambda f: os.path.exists(os.path.join(P, f))
D, SB, VO = J('proyek3d.json'), J('storyboard.json'), J('scenes_vo.json'); G, PT, S = D['gaya'], D['peta'], D['adegan']; N = {'ok': 0}; SALAH, AWAS = [], []
def cek(b, t, awas=False):
    if b: N['ok'] += 1
    else: (AWAS if awas else SALAH).append(t)
tinggi = lambda q: sum(([float(x) for x in str(q.get('fs', 90)).split('|')] * q['teks'].count('|') + [float(str(q.get('fs', 90)).split('|')[-1])])[:q['teks'].count('|') + 1]) * .95      # tinggi stiker (px)
KAL = G.get('jenis_isi') == 'kalender'      # varian data/kalender (bukan daftar lapak): angka dibuktikan lewat fakta.json tempat[].layar = {tulisan di layar: sumber}
JJ = G.get('acuan') == 'jelajah_juara'      # gaya 15: patokannya Raja Durian Jateng; denyut pin PERSIS Wonogiri, penutup kartu TIM
JH = G.get('acuan') == 'jelajah_hajatan'      # gaya 16: patokannya Festival Durian Doro; peta hidup (nyata), denyut pin tetap persis Wonogiri
JV = G.get('acuan') == 'jelajah_video'      # gaya 13: patokannya Semarang, videonya wajib diputar dan ditutup kartu bukti
JU = G.get('acuan') == 'jelajah_ulasan'      # gaya 14: patokannya Madiun; komentar pengunjung distabilo, kartu bukti di depan, follow tidak diucapkan
AC = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sangar/gaya_acuan.json'), encoding='utf-8'))['gaya']['jelajah_video' if JV else 'jelajah_ulasan' if JU else 'jelajah_juara' if JJ else 'jelajah_hajatan' if JH else 'jelajah_menyala']
# 1. setelan mesin sama dengan contoh
for k, v in AC.items():
    if not k.startswith('_'): cek(G.get(k) == v or k == 'cta_durasi' and (JU or any(p['jenis'] == 'bukti' for p in S[-1].get('popup') or [])) and 2.8 <= G.get(k, 0) <= 3.8, f"setelan 3d.{k} = {G.get(k)}, standarnya {v}", awas=not JJ and k in (G.get('peningkatan') or []))
semua = ' '.join(t for _, t in VO); kata = len(semua.split()); popup = lambda a, *j: [p for p in a.get('popup') or [] if p['jenis'] in j]
kota = {k for k in PT['penanda'] if not re.match(r'\d+ · ', k)}; TT = [k for k in PT['penanda'] if k not in kota]; n = len(TT)
# 2. pembuka
a0 = S[0]; ps = popup(a0, 'poster'); cek(ps, 'adegan 0 tidak punya poster pembuka')
if ps:
    p = ps[0]; m = re.match(r'(\d+) TITIK', p['baris'][0]['teks']); cek(p['t'] <= -.7, 'poster belum terisi di frame pertama (pemicu harus -1,25)'); cek(KAL or m and int(m[1]) == n, f"poster menulis \"{p['baris'][0]['teks']}\", padahal pin tempat ada {n}"); cek(p.get('lencana'), 'poster tanpa lencana'); cek(len(p['baris']) == 3, 'poster harus 3 baris')
# pembuka harus beda tiap video, dan tidak menahan info ("pembuka_lama": true di blok 3d hanya untuk video sebelum 25-12-2026)
if not G.get('pembuka_lama'):
    kunci = lambda t: ' '.join(re.sub(r'[^a-z0-9 ]', '', t.lower()).split()[:3]); buka = VO[0][1]
    cek(not re.match(r'(aku|kita) (sudah|udah) (aku )?petakan', buka, re.I), 'pembuka "Aku sudah petakan …" sudah dipakai berkali-kali: buat kalimat lain (bank pembuka di gaya-bahasa.md)')
    for f, t in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../contoh/pembuka_terpakai.json'), encoding='utf-8')).items(): cek(t.startswith(buka) or kunci(t) != kunci(buka), f'tiga kata pertama sama dengan pembuka {f}: "{t[:60]}"')      # tambahkan pembuka video yang sudah jadi ke berkas itu
    tiga = lambda t: (lambda w: {tuple(w[i:i + 3]) for i in range(len(w) - 2)})(re.findall('[a-z]+', t.lower()))
    for f, t in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../contoh/pembuka_terpakai.json'), encoding='utf-8')).items(): sm = tiga(t) & tiga(buka); cek(t.startswith(buka) or len(sm) < 3, f'kerangka pembuka kembar dengan {f} ({len(sm)} potongan kalimat sama, mis. "{" ".join(sorted(sm)[0]) if sm else ""}"): ganti cerita dan geraknya, bukan cuma nama daerahnya')
    for k, t in VO[:3]: m = re.search(r'titik terakhir|(di|sampai) (paling )?(akhir|ujung) video|tonton (sampai|terus|dulu)|jangan (di-?)?skip|sampai (habis|selesai)', t, re.I); cek(not m, f'adegan {k} menahan info ("{m and m[0]}"): user minta ajakan biasa, mis. "ikutin yuk", dan jawabannya jangan ditunda')
cek(a0.get('wilayah_t') is not None, 'batas kabupaten tidak digambar di pembuka')
TBK = KAL and G.get('pembuka_tebakan')      # pembuka tebak-tebakan (gaya 12, permintaan user 30-12-2026): pin baru jatuh saat namanya disebut
jatuh = {g['penanda'] for a in (S[:3] if TBK else S[:1]) for g in a.get('gumpalan') or []}
if TBK:
    TY = [(q['t'], q['teks'].replace('|', ' ')) for q in popup(a0, 'stiker')]; PJ = [g for g in a0.get('gumpalan') or []]; cek(4 <= len(PJ) <= 6, f'pembuka tebakan: {len(PJ) - 1} kandidat sebelum juaranya (3-5)')
    for g in PJ: nm = g['penanda'].split('· ')[-1]; cek(any(abs(t - g['t']) <= .3 and nm[:5] in re.sub('[^A-Z]', '', x) for t, x in TY), f'pin {nm} tidak jatuh bersamaan dengan tulisan namanya')
cek(jatuh >= set(TT), f"pin tidak jatuh di pembuka: {set(TT) - jatuh}"); cek(KAL or any(q.get('panah') for q in popup(a0, 'stiker')), 'tidak ada stiker berpanah di pembuka')
# 3. hook
hk = [q for a in S[1:3] for q in popup(a, 'belah')]; cek(hk and hk[0].get('poster') and hk[0].get('masuk') == 'lingkaran', 'hook harus belah + poster hidup, masuk lingkaran')
# 3b. pembuka cepat (permintaan user 24-12-2026: "pemirsa saya suka efek langsung pas pin nancap"). Contoh lama yang sudah final: "3d": {"waktu_lama": true}
cek(not G.get('waktu_lama') or 'wonogiri' in json.dumps(D.get('judul_video') or '').lower() + semua.lower()[:200], 'waktu_lama terpasang: itu hanya untuk Wonogiri dan mematikan pemeriksaan pin yang telat jatuh. Hapus dari blok 3d', awas=True)
if not G.get('waktu_lama'):
    if ps: q = ps[0]['t'] + ps[0].get('kecil', 1.6); cek(q <= 1.15, f"poster penuh sampai detik {q:.2f}, maksimal ±1 detik (kecil = 1,7)")
    JT = sorted(g['t'] for g in a0.get('gumpalan') or []); cek(JT and JT[0] <= (3.2 if TBK else 2), f"pin pertama baru menancap di detik {JT[0] if JT else '-'}, paling lambat detik 2")
    cek(TBK or len([x for x in JT if x <= 4]) >= min(n, 5), 'sebelum detik 4 pin yang menancap terlalu sedikit (minimal 5, beruntun)')
    if hk: q = hk[0].get('iris') or hk[0].get('durasi') or 99; cek(q <= 4, f"gambar benda hook tampil {q:.1f} detik, maksimal 4: pendekkan kalimatnya")
# 4. kecamatan menyala, warna pin = warna kecamatan
from shapely.geometry import shape, Point
AR = PT.get('area'); cek(AR, 'peta.area (kecamatan menyala) tidak ada')
if AR:
    KG = {f['properties']['nama']: shape(f['geometry']) for f in J(SB['peta']['area']['berkas'])['features']}; IS = {x['nama']: x for x in AR['isi']}
    for k in TT:
        o, l = PT['penanda'][k]['lonlat']; di = next((q for q in IS if q in KG and KG[q].contains(Point(o, l))), None) or next((q for q, g in KG.items() if g.contains(Point(o, l))), None); cek(di in IS, f'{k} ada di kecamatan {di}, tetapi kecamatan itu tidak menyala')
        if di in IS: cek(IS[di]['warna'] == PT['penanda'][k]['warna'], f"{k}: warna pin {PT['penanda'][k]['warna']} beda dengan warna kecamatan {di} ({IS[di]['warna']})")
    for x in AR['isi']: cek(any(y['t'] < a0['t1'] for y in x['nyala']), f"{x['nama']} tidak menyala di pembuka"); cek(any(y['t1'] >= S[-1]['t1'] - .1 for y in x['nyala']), f"{x['nama']} tidak menyala di penutup"); cek(len(x['nyala']) >= 3, f"{x['nama']} tidak menyala saat kamera ke sana")
# 5. angka kartu harus sama dengan fakta.json
FK = J('fakta.json')['tempat'] if ada('fakta.json') else None; cek(FK, 'fakta.json tidak ada: angka kartu tidak bisa dibuktikan')
kartu = [(a, f) for a in S for f in a.get('info') or []]; nomor = {f.get('nomor') for _, f in kartu}; papan = [q for a in S for p in popup(a, 'kilat') for q in p['isi']]; nomor |= {int(q['nama'].split(' ')[0]) for q in papan if re.match(r'\d+ · ', q['nama'])}
for k in TT: cek(int(k.split(' ')[0]) in nomor or 'DARSONO' in k and any(isinstance(q, dict) for a in S for q in a.get('foto') or []), f'{k} tidak punya kartu info', awas=True)
for a, f in kartu:
    cek(f['durasi'] >= 1.45, f"kartu {f['nama']} hanya {f['durasi']:.1f} detik (min 1,5)"); pin = next((PT['penanda'][k]['lonlat'] for k in TT if k.startswith(f"{f.get('nomor')} · ")), None)
    if not (FK and pin): continue
    d = lambda x: math.hypot((x['koordinat'][1] - pin[0]) * 110.3, (x['koordinat'][0] - pin[1]) * 110.6) * 1000 if x.get('koordinat') else 9e9; x = min(FK, key=d); cek(d(x) < 60, f"{f['nama']}: tidak ada fakta dalam 60 m dari pinnya (terdekat {x['nama']}, {d(x):.0f} m)")
    if d(x) >= 60: continue
    if f.get('rating') is not None: cek(f['rating'] == x['rating'] and f.get('ulasan') == x['ulasan'], f"{f['nama']}: kartu {f['rating']}/{f.get('ulasan')}, fakta {x['rating']}/{x['ulasan']}")
    else: cek(x['rating'] is None, f"{f['nama']}: faktanya punya rating {x['rating']}, tetapi kartunya kosong")
    for b in f.get('baris') or []:
        t = b['teks']; j = re.search(r'(\d\d\.\d\d)–(\d\d\.\d\d)', t)
        if j: cek(any(j[0] == v.replace('-', '–') for v in (x['jam'] or {}).values()), f"{f['nama']}: jam {j[0]} tidak ada di fakta")
        elif re.search(r'\d\d\.\d\d', t): cek(any(re.search(r'\d\d\.\d\d', t)[0] in v for v in (x['jam'] or {}).values()), f"{f['nama']}: jam \"{t}\" tidak ada di fakta")
        if '24 jam' in t: cek(any('24 jam' in v for v in (x['jam'] or {}).values()), f"{f['nama']}: 24 jam tidak ada di fakta")
    if x.get('perkiraan'): cek(any('perkiraan' in b['teks'].lower() for b in f.get('baris') or []), f"{f['nama']}: titiknya perkiraan, harus ditulis di kartu")
if KAL and FK:
    LY = {k: v for x in FK for k, v in (x.get('layar') or {}).items()}; cek(all(LY.values()), 'fakta.json: ada tulisan layar tanpa sumber')
    TL = [b['teks'] for _, f in kartu for b in f.get('baris') or []] + [t for q in papan for t in (q['nama'], q.get('kanan'), q.get('kanan_kecil')) if t] + [q['teks'] for a in S for q in a.get('pil') or []] + [p['teks'].replace('|', ' ') for a in S for p in popup(a, 'stiker')]
    for t in TL: cek(not re.search(r'\d|Jan|Feb|Mar|Apr|Jun|Nov|Des|PANEN', t) or t in LY, f'tulisan layar "{t}" belum ada sumbernya di fakta.json')
    for q in papan: cek('Rp' not in (q.get('kanan') or '') or re.search(r'20[12]\d', q.get('kanan_kecil') or ''), f"papan {q['nama']}: harga tanpa tahun")
for q in [] if KAL else papan:      # papan daftar (versi pendek): nomor = nomor pin, angka dan jam = fakta
    m = re.match(r'(\d+) · ', q['nama']); pin = next((PT['penanda'][k]['lonlat'] for k in TT if m and k.startswith(m[0])), None); cek(pin, f"papan daftar: \"{q['nama']}\" tidak punya nomor pin yang cocok")
    if not (FK and pin): continue
    d = lambda x: math.hypot((x['koordinat'][1] - pin[0]) * 110.3, (x['koordinat'][0] - pin[1]) * 110.6) * 1000 if x.get('koordinat') else 9e9; x = min(FK, key=d); J_ = (x['jam'] or {}).values()
    cek(d(x) < 60 and q.get('rating') == x['rating'] and q.get('ulasan') == x['ulasan'], f"papan daftar {q['nama']}: {q.get('rating')}/{q.get('ulasan')}, fakta {x['rating']}/{x['ulasan']}"); t = q.get('jam') or ''
    cek(not t or any(t == v.replace('-', '–') for v in J_) or '24 jam' in t and any('24 jam' in v for v in J_), f"papan daftar {q['nama']}: jam \"{t}\" tidak ada di fakta")
for a in S if papan else []:      # tiap papan (boleh lebih dari satu) harus sempat dibaca setelah lengkap
    for p in popup(a, 'kilat'): b = p['t'] + p['durasi'] - max(q['t'] for q in p['isi']); cek(b >= 3, f"papan daftar \"{p.get('judul')}\" lengkap cuma {b:.1f} detik (minimal 3, supaya sempat di-screenshot)")
for x in FK or []: cek(x.get('sumber'), f"fakta {x['nama']} tanpa sumber")
# 5b. tulisan kecil di kartu tidak boleh terpotong jadi "…" (ruangnya dihitung sama dengan mesin: hamparan.js info())
HF = next((f for f in (os.path.join(P, 'fonts/Poppins-SemiBold.ttf'),) if os.path.exists(f)), None); cek(HF, 'fonts/Poppins-SemiBold.ttf tidak ada di proyek: panjang tulisan kartu tidak bisa diukur', awas=True)
if HF:
    from PIL import ImageFont
    UK = ImageFont.truetype(HF, 230)
    for a, f in kartu:
        ruang = ((f.get('lebar') or 960) - 30 - (286 if f.get('foto') else 104 if f.get('nomor') is not None else 44) - 14) / 2 - 66
        for b in f.get('baris') or []: cek(UK.getlength(b['teks']) / 10 <= ruang, f"{f['nama']}: tulisan \"{b['teks']}\" terpotong di kartu ({UK.getlength(b['teks']) / 10:.0f} px, ruangnya {ruang:.0f} px)")
# 5c. dua stiker di tempat yang sama tidak boleh bertumpuk (stiker lama masih mengecil ±0,2 detik saat yang baru melompat masuk)
SK = sorted(((p['t'], p['t'] + p['durasi'], p['teks'], p.get('x', 540), p.get('y', 0), p) for a in S for p in popup(a, 'stiker')), key=lambda q: q[0])
for i, x in enumerate(SK):
    for y in SK[i + 1:]:
        if y[5].get('masuk') == 'jleb' and x[5].get('geser'): continue      # memang bersebelahan: yang pertama tersingkir saat yang kedua menghantam
        if abs(x[3] - y[3]) < 250 and abs(x[4] - y[4]) < 130: cek(y[0] >= x[1], f'stiker "{x[2]}" dan "{y[2]}" bertumpuk {x[1] - y[0]:.2f} detik di {y[0]:.1f}: akhiri yang pertama 0,2 detik sebelum yang kedua')
# 5d. stiker tidak boleh menutup pil (pil di tengah, y ±1300): di situ biasanya ada nama tempat atau tahun harganya
for a in S:
    for p in popup(a, 'stiker'):
        if p.get('penanda') or p.get('y', 0) + tinggi(p) / 2 <= 1265 or p.get('y', 0) - tinggi(p) / 2 >= 1338 or abs(p.get('x', 540) - 540) > 420: continue
        for i, q in enumerate(a.get('pil') or []):
            habis = a['pil'][i + 1]['t'] if i + 1 < len(a['pil']) else a['t0'] + q['sampai'] if q.get('sampai') is not None else a['t1']; tumpuk = min(habis, p['t'] + p['durasi']) - max(q['t'], p['t'])
            cek(tumpuk < .15, f'stiker "{p["teks"]}" menutup pil "{q["teks"]}" {tumpuk:.1f} detik: pindahkan stikernya ke y 1165 atau lebih atas')
# 6. harga wajib punya waktu
HG, TH = r'Rp\s?\d|\bRIBU\b(?!\s*TON)|RIBUAN|\bRB\b', r'20[12]\d|musim (ini|lalu)'
def bersih(v): return {k: bersih(x) for k, x in v.items() if k not in ('kredit', 'catatan', 'gambar', 'foto')} if isinstance(v, dict) else [bersih(x) for x in v] if isinstance(v, list) else v
for a in S:
    for f in a.get('info') or []:
        tx = json.dumps(bersih(f), ensure_ascii=False); cek(not re.search(HG, tx) or re.search(TH, tx, re.I), f"kartu {f['nama']}: ada harga tanpa bulan/tahun di kartu yang sama")
    tx = json.dumps(bersih([a.get('popup'), a.get('pil')]), ensure_ascii=False); cek(not re.search(HG, tx) or re.search(TH, tx + a['vo'], re.I), f"adegan {a['i']}: ada harga tanpa tahun/musim")
# 7. tulisan dan aturan umum
isi_teks = lambda v: [t for x in v.values() for t in isi_teks(x)] if isinstance(v, dict) else [t for x in v for t in isi_teks(x)] if isinstance(v, list) else [v] if isinstance(v, str) else []
# gaya 14 (user 26-12-2026, "khan itu data asli dari pelapaknya"): nomor usaha dari Google Maps boleh tampil di kartu dan papan tempatnya sendiri, tidak di tempat lain
SM = next((t for t in (J(f)['tempat'] for f in ('fakta_semua.json', 'ulasan_dipakai.json') if JU and ada(f)) if any(x.get('ulasan_teks') for x in t)), [])
def tanpa_telp(v): return {k: '' if JU and (k == 'teks' and v.get('ikon') == 'telp' or k == 'lokasi') else tanpa_telp(x) for k, x in v.items()} if isinstance(v, dict) else [tanpa_telp(x) for x in v] if isinstance(v, list) else v
angka = lambda t: re.sub(r'^62(?=8)', '0', re.sub(r'\D', '', str(t or ''))); lengkap = lambda x: {**next((y for y in SM if x.get('no') is not None and y.get('no') == x['no'] or y.get('nama') == x['nama']), {}), **{k: v for k, v in x.items() if v is not None}}
def tempat_pin(nomor):      # fakta milik pin bernomor itu (terdekat, < 60 m)
    pin = next((PT['penanda'][k]['lonlat'] for k in TT if k.startswith(f'{nomor} · ')), None); C = [x for x in FK or [] if x.get('koordinat')]
    if not (pin and C): return None
    jr = lambda x: math.hypot((x['koordinat'][1] - pin[0]) * 110300, (x['koordinat'][0] - pin[1]) * 110600); x = min(C, key=jr); return lengkap(x) if jr(x) < 60 else None
if JU:
    for nm, no, B_ in [(f['nama'], f.get('nomor'), [b['teks'] for b in f.get('baris') or [] if b.get('ikon') == 'telp'] + [f.get('lokasi') or '']) for _, f in kartu] + [(q['nama'], q['nama'].split(' ')[0], [q.get('lokasi') or '']) for q in papan]:
        for t in B_:
            for m in re.findall(r'\+?\(?\d[\d\s().–-]{7,}\d', t): cek(angka(m) == angka((tempat_pin(no) or {}).get('telepon')), f'{nm}: nomor {m} bukan nomor tempat itu di data (telepon di fakta.json atau fakta_semua.json)')
    LAYAR = isi_teks([SB.get('adegan'), S]); cek(not any('NOMOR DARI DATA' in t for t in LAYAR), 'masih ada tulisan contoh "NOMOR DARI DATA" di layar')
    NO_ = {angka(x.get('telepon')) for x in SM + (FK or [])} - {''}; cek(not any(n in re.sub(r'\D', '', t) for t in isi_teks([tanpa_telp(SB.get('adegan')), tanpa_telp(S)]) + [semua] for n in NO_), 'nomor telepon usaha muncul di luar kartu dan papan')
ds = open(sys.argv[sys.argv.index('--deskripsi') + 1], encoding='utf-8').read() if '--deskripsi' in sys.argv else ''
cek(not re.search(r'(?<![\d.,:])(\+?62[\s.-]?8\d{1,2}|08\d{2}|\(0\d{2,3}\)|0\d{2,3}(?=[\s-]))[\s.-]?\d{3,4}[\s.-]?\d{3,5}(?!\d)', ' '.join(isi_teks([tanpa_telp(SB.get('adegan')), tanpa_telp(S), D['kredit']])) + ' ' + semua), 'ada nomor telepon di video'); cek(len(D['kredit']) <= 109, 'kredit lebih dari 109 huruf'); cek('Esri' in D['kredit'] and 'OpenStreetMap' in D['kredit'], 'kredit peta kurang'); cek('AI' in D['kredit'] or not hk, 'gambar AI belum disebut di kredit', awas=True)
cek(len(PT.get('rinci') or []) <= 12, 'petak rinci lebih dari 12'); KT_, AD_, DT_ = ((230, 360), (12, 17), (105, 150)) if JU else ((220, 330), (11, 15), (105, 134)) if papan and not JV else ((300, 400), (13, 17), (130, 165)) if JV else ((330 if n <= 7 else 380, 450), (14, 19), (150, 200))      # ada papan daftar = versi pendek ±2 menit
for v, (lo, hi), t in ((kata, KT_, 'naskah {} kata'), (len(S), AD_, '{} adegan'), (round(D['T']), DT_, 'panjang {} detik')): cek(lo <= v <= hi, t.format(v) + f' ({lo}-{hi})', awas=True)
for a in S:
    for q in popup(a, 'stiker'): cek(q['durasi'] >= .75, f"adegan {a['i']}: stiker {q['teks']} hanya {q['durasi']:.1f} detik"); cek(q['teks'].upper() == re.sub(r'Rp(?=\d)', 'RP', q['teks']), f"stiker {q['teks']} harus huruf besar")
    for q in [x for p in popup(a, 'susun') for x in p['isi']]: g = q.get('gambar') or q['video']['lembar']; cek(ada(g), f'{g} tidak ada'); cek(q.get('kredit'), f'kartu foto/video {g} tanpa kredit')
    for q in popup(a, 'layar'): cek(ada(q['gambar']), f"{q['gambar']} tidak ada"); cek(q.get('kredit'), f"foto {q['gambar']} tanpa kredit")
from PIL import Image
for a in S:
    for q in popup(a, 'layar'):
        if ada(q['gambar']) and not q.get('utuh'): w, h = Image.open(os.path.join(P, q['gambar'])).size; cek(min(w, h * 9 / 16) >= 600, f"{q['gambar']} terlalu kecil untuk selayar ({min(w, h * 9 / 16):.0f} px, min 600)")
# 7b. patokan = Wonogiri dan Karanganyar saja (permintaan user 26-12-2026: aturan gaya yang ditambahkan sesudahnya dibuang karena membuat video kaku)
for a, f in kartu:      # keterbacaan: kartu tidak menimpa foto
    for q in [q for b in S for q in popup(b, 'layar')]: tt = min(q['t'] + q.get('durasi', 2.6), f['t'] + (f.get('durasi') or 4.6)) - max(q['t'], f['t']); cek(tt <= .3, f"kartu {f['nama']} menimpa foto {q['gambar']} ({tt:.1f} detik): munculkan bergantian")
    for q in [q for b in S for q in popup(b, 'susun')]:
        if f.get('y') and all(i.get('masuk') != 'penuh' and (i.get('y') or 860) + (i.get('h') or 680) / 2 + (i.get('w') or 520) * abs(i.get('rot') or 0) / 2 <= f['y'] for i in q['isi']): continue      # foto di atas, kartu info di bawahnya: tidak bertumpuk
        tt = min(q['t'] + q.get('durasi', 4), f['t'] + (f.get('durasi') or 4.6)) - max(q['t'], f['t']); cek(tt <= .3, f"kartu {f['nama']} menimpa kartu foto/video ({tt:.1f} detik): munculkan bergantian")
    for q in a.get('foto') or []:
        if isinstance(q, dict) and q.get('t') is not None: tt = min(q['t'] + (q.get('durasi') or 3.2) + .45, f['t'] + (f.get('durasi') or 4.6)) - max(q['t'], f['t']); cek(tt <= .7, f"kartu {f['nama']} menimpa polaroid {q['gambar']} ({tt:.1f} detik): munculkan bergantian")
RU = sorted((r for r in PT.get('rute') or [] if r.get('titik')), key=lambda r: r.get('t', 0)); lompat = [(math.hypot((b['titik'][0][0] - a['titik'][-1][0]) * 110.3, (b['titik'][0][1] - a['titik'][-1][1]) * 110.6), b.get('t', 0)) for a, b in zip(RU, RU[1:])]
foto_ = sum(len(popup(a, 'layar')) + sum(len(q['isi']) for q in popup(a, 'susun')) + sum(isinstance(q, dict) for q in a.get('foto') or []) for a in S); dk = sorted(f['durasi'] for _, f in kartu); benda = [a['i'] for a in S[2:] if any(q['jenis'] == 'poster' or q.get('poster') and q is not (hk or [None])[0] for q in popup(a, 'poster', 'belah'))]; kal_ = [k for _, t in VO for k in re.split(r'(?<=[.!?])\s+', t) if k]
if not KAL and kartu:      # dua hal yang bikin user kecewa di Malang, Madiun, dan Semarang draf 1; di dua patokan tidak pernah terjadi
    for km, t in lompat: cek(km <= 3, f'garis rute terputus {km:.0f} km di detik {t:.0f}: urutkan tempatnya mengikuti jalan dan sambungkan semua ruas')
    UJ = [t for r in RU for t in (r['titik'][0], r['titik'][-1])]; lewat = [f['nama'] for _, f in kartu for k in TT if k.startswith(f"{f.get('nomor')} · ") and min([math.hypot((u[0] - PT['penanda'][k]['lonlat'][0]) * 110.3, (u[1] - PT['penanda'][k]['lonlat'][1]) * 110.6) for u in UJ] or [99]) > .5]; cek(not lewat, f'garis rute tidak sampai ke: {", ".join(lewat)}', awas=True)
    cek(not benda, f'benda 3D di tengah video (adegan {benda}): benda cuma di poster dan hook, di tempat jualan pakai foto aslinya')
    TABEL = [('momen foto per tempat', foto_ / len(kartu), 2.0, 1.1, 2.0, 1), ('kartu berfoto (%)', 100 * sum(bool(f.get('foto')) for _, f in kartu) / len(kartu), 100, 86, 100, 0), ('lama kartu, nilai tengah (detik)', dk[len(dk) // 2], 3.2, 3.3, 2.7, 1),
             ('potongan video diputar', sum(bool(q.get('video')) for a in S for p in popup(a, 'susun') for q in p['isi']), 0, 0, 8, 0), ('durian runtuh (kali)', sum(len(popup(a, 'hujan')) for a in S), 3, 0, 3, 0), ('kata per kalimat', kata / max(1, len(kal_)), 9.4, 8.4, 8.0, 1), ('panjang (detik)', D['T'], 171, 122, 152, 0)]
# 7c. stiker tidak menimpa judul adegan (kejadian 25-12-2026: draf Semarang; semua video yang disetujui bersih)
for a in S:
    if not a.get('judul') or a.get('judul_t') is None: continue
    jy = a.get('judul_y') or 400
    for q in popup(a, 'stiker'):
        if q.get('penanda'): continue
        h = tinggi(q); tt = min(a['t1'], D['T'] - 3, q['t'] + q['durasi']) - max(a['judul_t'], q['t'])
        if q['y'] - h / 2 < jy + 42 and q['y'] + h / 2 > jy - 55: cek(tt <= .12, f"adegan {a['i']}: stiker \"{q['teks']}\" menimpa judul \"{a['judul']}\" {tt:.1f} detik: selesaikan stikernya sebelum judul muncul, atau taruh di y 560")
# 8. penutup
if JV: jv = sum(any(q.get('video') for p in popup(a, 'susun') for q in p['isi']) for a in S); cek(jv >= len(kartu) / 2, f'gaya Jelajah Video: video lapak baru diputar di {jv} dari {len(kartu)} tempat (minimal separuh; tidak ada videonya = pakai jelajah_menyala)'); cek(popup(S[-1], 'bukti'), 'gaya Jelajah Video: adegan terakhir belum memakai kartu bukti')
if JU:      # gaya 14
    ulas = lambda T_: [u for x in T_ for u in x.get('ulasan_teks') or [] if isinstance(u, dict) and u.get('teks')]; UT = ulas(SM); KU_ = [(a, p) for a in S for p in popup(a, 'ulasan')]; sudah = {}
    cek(UT, 'teks ulasan tidak ada: buat fakta_semua.json dengan fakta_maps.py --ulasan (atau ulasan_dipakai.json), kalau tidak komentar tidak bisa dibuktikan')
    for a, p in KU_:
        tk = p.get('teks') or ''; t = re.sub(r'^… | …$', '', tk); ST = p.get('isi') or []; dr = p.get('durasi') or 4; F_ = [f for f in a.get('info') or []]; tp = tempat_pin(F_[0].get('nomor')) if F_ else None; asal = ulas([tp]) if tp else UT      # di adegan yang berkartu: harus ulasan tempat itu sendiri
        sama = [u for u in asal if t and t in u['teks'] and u.get('bintang') == p.get('bintang') and u.get('waktu') == p.get('waktu')]; lain = any(t in u['teks'] for u in UT) if t else False
        cek(sama, f"adegan {a['i']}: komentar \"{t[:50]}\" " + (f"bukan ulasan {F_[0]['nama']}, atau bintang/umurnya beda dengan data" if lain and F_ else 'bukan potongan persis dari ulasan di data (bintang dan waktunya juga harus sama)'))
        cek(len(t.split()) >= 3, f"adegan {a['i']}: komentar terlalu pendek (minimal 3 kata)"); cek(not sama or any((u['teks'].startswith(t) or tk.startswith('… ')) and (u['teks'].endswith(t) or tk.endswith(' …')) for u in sama), f"adegan {a['i']}: komentar dipotong tanpa tanda \"…\": penonton mengira itu lengkap")
        cek(ST and all((q.get('teks') or '\0') in tk for q in ST), f"adegan {a['i']}: komentar tanpa stabilo yang cocok"); cek(all(p['t'] <= q.get('t', p['t']) < p['t'] + dr for q in ST), f"adegan {a['i']}: stabilo menyala di luar waktu komentarnya"); cek(dr >= 1.8, f"adegan {a['i']}: komentar hanya {dr:.1f} detik (min 1,8)"); nd = next((u.get('nama') for u in sama if u.get('nama')), None); cek((p.get('nama') or None) == nd, f"adegan {a['i']}: " + (f'nama pengulas di data "{nd}", di layar "{p.get("nama") or "Pengunjung"}"' if nd else f'nama "{p.get("nama")}" tidak ada di data: jangan mengarang nama'))
        cek(sudah.setdefault(t, a['i']) == a['i'], f"adegan {a['i']}: komentar yang sama sudah dipakai di adegan {sudah.get(t)}")
        if HF:      # letak: komentar tidak menutup kartu yang tampil bersamaan (ukuran sama dengan mesin: popup.js ulasan(), hamparan.js info())
            fs = p.get('fs') or 38; lebar = (p.get('w') or 960) - 72; n_, x_ = 1, 0
            for k in tk.split(' '):
                m = UK.getlength(k) * fs / 230
                if x_ and x_ + m > lebar: n_ += 1; x_ = 0
                x_ += m + UK.getlength(' ') * fs / 230
            hk_ = lambda f: max(272 if f.get('foto') else 0, 112 + (78 if f.get('rating') is not None else 0) + -(-len(f.get('baris') or []) // 2) * 62 + 20); h2 = (132 + n_ * round(fs * 1.38) + 48) / 2; y_ = p.get('y') or 1080
            for q, qy, qh, nm in [(f, (f.get('y') or 1000) + hk_(f) / 2, hk_(f) / 2, 'kartu ' + f['nama']) for f in F_] + [(q, k.get('y') or 860, (k.get('h') or 680) / 2, 'kartu video/foto') for q in popup(a, 'susun') for k in q['isi']]:
                tt = min(q['t'] + (q.get('durasi') or 4), p['t'] + dr) - max(q['t'], p['t']); tp_ = min(y_ + h2, qy + qh) - max(y_ - h2, qy - qh); cek(tt <= .3 or tp_ <= 40, f"adegan {a['i']}: komentar menutup {nm} {tp_:.0f} px selama {tt:.1f} detik: atur y")
    cek(not UT or any(u.get('nama') for u in UT), 'nama pengulas tidak ada di data: komentarnya bertulis "Pengunjung". User ingin nama aslinya, minta datanya', awas=True)
    ad_ = {a['i'] for a, _ in KU_}; tk_ = {a['i'] for a, _ in kartu}; cek(len(ad_ & tk_) >= .7 * len(tk_), f'komentar pengunjung baru ada di {len(ad_ & tk_)} dari {len(tk_)} tempat (minimal 70%)'); cek(any((p.get('bintang') or 5) <= 3 for _, p in KU_), 'semua komentar isinya pujian: selipkan satu yang mengeluh (bintang 1-3) di bagian tips, supaya kelihatan jujur', awas=True)
    awal = min((a['i'] for a, _ in kartu), default=99); BD = [(a, p) for a in S for p in popup(a, 'bukti')]; cek(len(BD) == 1 and 2 <= BD[0][0]['i'] < awal, 'kartu bukti "ratingnya asli" harus satu saja dan di depan: sesudah hook, sebelum tempat pertama'); ucap_ = semua + ' ' + ' '.join(a.get('vo') or '' for a in S)
    cek(not re.search(r'\b(di)?follow\b|subscribe|\bikuti (akun|kami|aku)\b|(pencet|klik|tekan) (tombol )?ikuti', ucap_, re.I), 'ajakan follow jangan diucapkan: cukup kartunya (ekor 3,1 detik, cta_durasi 3,0)'); cek(D['T'] - max((w[2] for w in S[-1]['kata']), default=S[-1]['t0']) >= 2.5, 'sesudah kata terakhir harus ada minimal 2,5 detik untuk kartu follow')
    for a in S:
        for p in popup(a, 'susun'):
            for q in p['isi']:
                v = q.get('video')
                if not v: continue
                if any(not v.get(k) for k in ('lembar', 'kolom', 'baris', 'n', 'fps')): cek(False, f"adegan {a['i']}: isi \"video\" tidak lengkap, salin utuh dari vid_*.json"); continue
                if not ada(v['lembar']): continue      # sudah dilaporkan di bagian 7
                w, h = Image.open(os.path.join(P, v['lembar'])).size; js = os.path.splitext(v['lembar'])[0] + '.json'; cek(v['fps'] >= 24, f"{v['lembar']}: {v['fps']} gambar/detik, patah-patah (pakai lembar.py --halus)")
                cek(w == v['kolom'] * ((q.get('w') or 520) - 32) and h == v['baris'] * ((q.get('h') or 680) - 100) and v['n'] <= v['kolom'] * v['baris'] and (not ada(js) or all(J(js).get(k) == v[k] for k in ('kolom', 'baris', 'n', 'fps'))), f"{v['lembar']}: ukuran lembar tidak cocok dengan kartu, atau storyboard masih memakai vid_*.json lama (gambarnya akan bergeser): susun ulang storyboard")
                cek(v['n'] / v['fps'] >= (p.get('durasi') or 4) - (q['t'] - p['t']), f"{v['lembar']}: klip {v['n'] / v['fps']:.1f} detik, kartunya {p.get('durasi') or 4:.1f} detik (videonya akan mundur)")
BK = popup(S[-1], 'bukti') if not JU else [p for _, p in BD]; z = S[-2] if BK and not JU else S[-1]      # ending dengan kartu bukti sumber: penutup TIM = adegan sebelumnya
if BK:
    cek(BK[0].get('angka') == (jml := sum(q.get('ulasan') or 0 for q in {q['nama']: q for a in S for q in (a.get('info') or []) + [r for p in popup(a, 'kilat') for r in p['isi']] if q.get('rating') is not None}.values())), f"kartu bukti {BK[0].get('angka')} ulasan, padahal jumlah di kartu dan papan {jml}")
    cek(G.get('logo_akun'), 'kartu follow masih bertulis LSA: isi 3d.logo_akun true')
cek(KAL or popup(z, 'kipas') and len(popup(z, 'kipas')[0]['isi']) == 3, 'penutup tanpa tiga kartu TIM'); cek(len(popup(z, 'gelembung')) >= 5, 'peta penutup tanpa gelembung foto'); ar = lambda K: K[-1]['arah'] % 360; b = abs((ar(z['kamera3d']) - ar(a0['kamera3d']) + 180) % 360 - 180); cek(b <= 25, f'arah peta penutup beda {b:.0f} derajat dari pembuka')
if ada('selesai.sh'): cek('tanda_air' in open(os.path.join(P, 'selesai.sh'), encoding='utf-8').read(), 'tanda air belum dipasang di selesai.sh')
if ds:
    for x in FK or []:
        if x.get('dipakai') is False: continue
    cek(all(re.search(rf'\b{i}\. ', ds) for i in range(1, n + 1)), 'deskripsi tidak memuat semua titik'); cek(re.search(r'\d+ \w+ 20\d\d', ds), 'deskripsi tanpa tanggal data')
    for a, f in kartu:
        if f.get('rating'): cek(f"{f['rating']:.1f}".replace('.', ',') in ds, f"rating {f['nama']} tidak ada di deskripsi")
if JJ:      # user 31-12-2026: "mode gaya apapun harus persis sama samplenya"
    for a in S:
        for q in a.get('gumpalan') or []:
            d = q.get('denyut')
            if not d: continue
            nm = q['penanda']; t0 = a['t0'] + d['mulai']; km = min([k['jarak_km'] for k in a.get('kamera3d') or [] if k.get('jarak_km') and t0 - .5 <= k['t'] <= t0 + 2] or [0]); tutup = [p['t'] for p in popup(a, 'layar', 'susun') if p['t'] > t0]
            cek(d.get('tempo', 2.6) == 2.6 and d.get('kuat', .45) == .45, f'{nm}: denyut diubah; Wonogiri = satu cincin tiap 2,6 detik, kuat 0,45'); cek(not km or abs(d['r_km'] / km - .129) < .012, f"{nm}: cincin {d['r_km']} km pada kamera {km} km; Wonogiri = 0,129 x jarak kamera"); cek(not tutup or min(tutup) - t0 >= 1.4, f'{nm}: foto menutup cincin sebelum selesai melebar (perlu 1,4 detik)')
    ber = [a for a in S if any(q.get('denyut') for q in a.get('gumpalan') or [])]; cek(len(ber) >= 6, f'pin berdenyut cuma di {len(ber)} tempat'); cek(all(popup(a, 'layar') for a in ber), 'ada kampung tanpa foto selayar penuh'); cek(any(len(p['isi']) == 3 for a in S[-2:] for p in popup(a, 'kipas')), 'penutup tanpa tiga kartu TIM yang maju bergantian')
if KAL: print('GAYA 15 Jelajah Juara' if JJ else 'GAYA 16 Jelajah Hajatan' if JH else 'GAYA 12 Jelajah Fakta (jenis_isi kalender): rute, benda 3D, dan foto lapak TIDAK diperiksa. Untuk daftar tempat, hapus jenis_isi.')
if not KAL and kartu: print('PATOKAN'.ljust(34) + 'video ini'.rjust(10) + 'Wonogiri'.rjust(10) + 'Karanganyar'.rjust(13) + 'Semarang'.rjust(10)); [print(t.ljust(34) + ''.join(f'{v:.{d}f}'.rjust(w) for v, w in ((x, 10), (w_, 10), (k_, 13), (s_, 10)))) for t, x, w_, k_, s_, d in TABEL]; print('(pembanding, bukan syarat; Karanganyar = versi pendek, Semarang = gaya 13 Jelajah Video)')
print(f"LOLOS {N['ok']} pemeriksaan"); [print('AWAS  ', t) for t in AWAS]; [print('SALAH ', t) for t in SALAH]; print('HASIL:', 'BOLEH RENDER' if not SALAH else f'{len(SALAH)} SALAH, BETULKAN DULU'); sys.exit(1 if SALAH else 0)
