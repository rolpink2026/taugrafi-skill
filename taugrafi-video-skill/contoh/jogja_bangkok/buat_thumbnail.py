import json
D=json.load(open('../bangkok3/proyek3d.json')); a=D['adegan'][12]; T=94.5; t0=a['t0']
S=dict(next(p for p in a['popup'] if p['jenis']=='stiker'))
def st(teks,fs,y,warna,rot=-.03,x=540): q={k:v for k,v in S.items() if k not in ('masuk','jatuh','geser')}; q.update(teks=teks,fs=fs,x=x,y=y,warna=warna,rot=rot,t=t0-1,durasi=60); return q
for b in D['adegan']: b['popup']=[]; b['kata']=[]; b['sub']=[]
a['popup']=[st('JOGJA KE|BANGKOK','120|182',322,'krem|kuning'),st('CUMA 2 JUTAAN!','128',1588,'merah',-.02)]
a['kata']=[['Tanpa pesawat,',T-.6,T-.3],['lewat 4 negara',T-.05,T+.4]]; a['sub']=[a['kata']]
KAM=dict(lon=106.7,lat=-1.6,jarak_km=4800,miring=41,arah=5,off=-.158)
for b in D['adegan'][9:]: b['kamera3d']=[dict(t=b['t0'],ease='lin',**KAM),dict(t=b['t1'],ease='lin',**KAM)]
for b in D['adegan']: b['gumpalan']=[g for g in b.get('gumpalan') or [] if g['penanda'] in ('JOGJA','SINGAPURA','BANGKOK')]
D['gaya'].update(guncang=0,subtitle_y=1700); D['kredit']=''; json.dump(D,open('salin/proyek3d.json','w')); print('ok')
