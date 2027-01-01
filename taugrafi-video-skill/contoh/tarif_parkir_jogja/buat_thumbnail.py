"""Thumbnail "Peta Berawan" tarif parkir: judul di atas, 106 jalan menyala + pin bernama, harga besar, subtitle. python3 buat_thumbnail.py <proyek> <salinan>, lalu render3d.mjs <salinan> --still 16.9"""
import json, sys
P, Q = sys.argv[1:3]; D = json.load(open(P + '/proyek3d.json')); a = D['adegan'][2]; T = 16.9; t0 = a['t0']
S = dict(next(p for p in a['popup'] if p['jenis'] == 'stiker'))
def st(teks, fs, y, warna, rot=-.03): q = {k: v for k, v in S.items() if k not in ('masuk', 'jatuh', 'geser')}; q.update(teks=teks, fs=fs, x=540, y=y, warna=warna, rot=rot, t=t0, durasi=60); return q
a['popup'] = [st('PARKIR JOGJA|NAIK!', '134|222', 412, 'krem|merah'), st('MOTOR Rp2.000|MOBIL Rp5.000', '134|134', 1322, 'kuning|oranye')]
a['judul'] = None; a['pil'] = []; SUB = [('106 jalan,', 0), ('mulai 1 Januari', 1), ('2027', 0)]; K = []
for w, h in SUB: K.append([w, T - .05 if h else (T - .6 if not K else T + .5), T + .4 if h else (T - .3 if not K else T + .9)])
a['kata'] = K; a['sub'] = [K]; KAM = dict(lon=110.376, lat=-7.797, jarak_km=19, miring=44, arah=6, off=.035)
pin = json.load(open(P + '/proyek3d.json')); xz = a['kamera3d'][0]; a['kamera3d'] = [dict(t=t0, ease='lin', **KAM), dict(t=a['t1'], ease='lin', **KAM)]
for g in a['gumpalan']: g.pop('label', None); g['t'] = t0 + .1
D['gaya']['guncang'] = 0; json.dump(D, open(Q + '/proyek3d.json', 'w')); print('ok', xz)
