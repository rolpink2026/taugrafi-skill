"""Thumbnail "Peta Berawan" (contoh/festival_doro/buat_thumbnail.py) untuk 8 Titik Durian Pekalongan. python3 buat_thumbnail.py <proyek> <salinan>; node render3d.mjs <salinan> --still 109.0"""
import json, sys
P, Q = sys.argv[1:3]; D = json.load(open(P + '/proyek3d.json')); a = D['adegan'][-1]; T = 109.0; t0 = a['t0']
benda = lambda n, y, l, x=0: dict(jenis='poster', t=t0, durasi=60, kecil=99, sinar=False, y=960, baris=[], gambar_isi=[dict(gambar=f'foto/{n}_stiker.png', x=x, y=y - 960, lebar=l, rot=.02)])
st = next(p for p in a['popup'] if p['jenis'] == 'stiker')
def stiker(teks, fs, y, warna, rot=-.03): q = {k: v for k, v in st.items() if k not in ('penanda', 'panah')}; q.update(teks=teks, fs=fs, x=540, y=y, t=t0, durasi=60, warna=warna, rot=rot); return q
a['popup'] = [stiker('8 TITIK|DURIAN', '140|225', 375, 'oranye|krem', 0), benda('durian_utuh_belah', 1040, 330, -360), stiker('PEKALONGAN!', '190', 1350, 'biru')]
a['judul'] = None; a['pil'] = []; K = []
for w, h in [('Dari', 0), ('710 ulasan', 1), ('asli Google Maps', 0)]: K.append([w, T - .05 if h else (T - .6 if not K else T + .5), T + .4 if h else (T - .3 if not K else T + .9)])
a['kata'] = K; a['sub'] = [K]
NAMA = ('1 · SULIS DUREN', '2 · DURIAN CRISTAL', '8 · SIGARUNG')
for q in D['adegan']:
    for g in q.get('gumpalan') or []:
        g.pop('label', None)
        if g['penanda'] not in NAMA: g['label'] = False
KAM = dict(lon=109.655, lat=-6.985, jarak_km=76, miring=30, arah=4, off=0)
a['kamera3d'] = [dict(t=t0, ease='lin', **KAM), dict(t=a['t1'], ease='lin', **KAM)]
D['gaya']['guncang'] = 0; D['gaya']['nyata'] = True; json.dump(D, open(Q + '/proyek3d.json', 'w')); print('ok', list(D['gaya'])[:5])
