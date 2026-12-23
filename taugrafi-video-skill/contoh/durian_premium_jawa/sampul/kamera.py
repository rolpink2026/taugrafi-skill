import json,sys
# python3 kamera.py lat lon jarak miring arah fov off jari dlat dlon ; satu bidikan diam pada t=3
A=dict(a.split('=') for a in sys.argv[1:]); f=lambda k,d: float(A.get(k,d))
d=json.load(open('../film/proyek3d.json')); a=d['adegan'][0]; P=d['peta']['penanda']['MONAS']; P['lonlat']=[f('dlon',106.8272),f('dlat',-6.1783)]
P['durian']=dict(jenis=A.get('jenis','musangking'),jari_m=f('jari',120),belah=.6,t=.6,daging=['#d9d2b4','#f8b708'],tapak=A.get('tapak','1')=='1',terlihat_km=9)
for q in a['kamera3d']: q.update(lon=f('lon',106.8272),lat=f('lat',-6.1775),jarak_km=f('jarak',.62),miring=f('miring',74),arah=f('arah',8),off=f('off',0),fov=f('fov',40))
d['adegan'][1]['kamera3d']=[dict(q,**{k:v for k,v in a['kamera3d'][0].items() if k not in('t','pemicu')}) for q in d['adegan'][1]['kamera3d']]
d['gaya'].update({k:float(A[k]) for k in ('terang','jenuh','hangat','kabut_bumi','awan_bumi','vinyet') if k in A}); json.dump(d,open('proyek3d.json','w'))
