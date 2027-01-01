"""Thumbnail Jogja-Bangkok: bumi melengkung, rute menyala, kereta raksasa di depan, judul atas dan harga di bawah. python3 buat_thumbnail.py <salinan>, lalu render3d.mjs <salinan> --still 6.2"""
import json, sys, math
Q = sys.argv[1]; D = json.load(open('proyek3d.json')); a = D['adegan'][1]; T = 6.2; t0 = a['t0']; J = json.load(open('data/jalur.json'))
S = dict(next(p for p in a['popup'] if p['jenis'] == 'stiker'))
def st(teks, fs, y, warna, rot=-.03, x=540): q = {k: v for k, v in S.items() if k not in ('masuk', 'jatuh', 'geser')}; q.update(teks=teks, fs=fs, x=x, y=y, warna=warna, rot=rot, t=t0 - 1, durasi=60); return q
for b in D['adegan']: b['popup'] = []
a['popup'] = [st('JOGJA KE|BANGKOK', '126|190', 352, 'krem|kuning'), st('CUMA 2 JUTAAN!', '128', 1538, 'merah', -.02)]
SUB = [('Tanpa pesawat,', 0), ('lewat 4 negara', 1)]; K = []
for w, h in SUB: K.append([w, T - .05 if h else T - .6, T + .4 if h else T - .3])
for b in D['adegan']: b['kata'] = []; b['sub'] = []
a['kata'] = K; a['sub'] = [K]
KAM = dict(lon=105.6, lat=.2, jarak_km=4300, miring=45, arah=-3, off=-.15); xz = {k: v for k, v in a['kamera3d'][0].items()}
for b in D['adegan'][:3]: b['kamera3d'] = [dict(t=b['t0'], ease='lin', **KAM), dict(t=b['t1'], ease='lin', **KAM)]
P = J['bengawan']; n = len(P); N = 60      # kereta di Jawa, menuju Jakarta; tampak dari samping karena kameranya dari selatan
D['peta']['kendaraan'] = [dict(jenis='kereta', warna='ka', gerbong=4, t0=T - 2, t1=T + 2, muncul=T - 3, hilang=T + 9, ukuran=.115, titik=[[101.9 - .01 * i / N, -9.7 + .0012 * i / N] for i in range(N + 1)], ekor=[[120, -11.2], [110, -10.5]])]
D['gaya']['guncang'] = 0; D['gaya']['awan_bumi'] = .22
for b in D['adegan']:
    for g in b.get('gumpalan') or []:
        if g['penanda'] == 'KUALA LUMPUR': g['label'] = False      # labelnya menimpa SINGAPURA
D['gaya']['subtitle_y'] = 1652; D['kredit'] = ''; json.dump(D, open(Q + '/proyek3d.json', 'w')); print('ok')
