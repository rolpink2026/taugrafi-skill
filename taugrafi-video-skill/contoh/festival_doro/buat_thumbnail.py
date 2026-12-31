"""Thumbnail "Peta Berawan": logo/judul di atas, peta berawan + jalur menyala + pin bernama, tulisan besar, subtitle bebas.
ALAT=<folder alat> python3 buat_thumbnail.py <folder_proyek> <folder_salinan>, lalu: node $ALAT/sangar/render3d.mjs <folder_salinan> --still 108.0
Folder salinan berisi symlink ke semua berkas proyek kecuali proyek3d.json. Dasarnya adegan penutup (indeks -1) dengan popup benda + stiker. Yang diganti per video: LOGO, JUDUL, SUB, KAM, BUANG."""
import json, sys
P, Q = sys.argv[1:3]; D=json.load(open(P+'/proyek3d.json')); a=D['adegan'][-1]; T=108.0; t0=a['t0']      # T = detik potret, di dalam adegan penutup
LOGO=dict(y=462,lebar=770); JUDUL='5.000 DURIAN|GRATIS!'; FS='138|218'; Y=1290; SUB=[('Selasa,',0),('5 Januari 2027,',1),('jam 9 pagi',0)]; KAM=dict(lon=108.44,lat=-6.74,jarak_km=850,miring=45,arah=353,off=0)
p=a['popup'][0]; p.update(t=t0,durasi=60); p['gambar_isi'][0].update(x=0,y=LOGO['y']-960,lebar=LOGO['lebar'])
s=dict(a['popup'][1]); s.update(teks=JUDUL,fs=FS,y=Y,t=t0,durasi=60,warna='krem|merah',rot=-.03); a['popup']=[p,s]
a['judul']=None; a['pil']=[]
K=[]; w0=T-.5
for w,h in SUB: K.append([w, T-.05 if h else (T-.6 if not K else T+.5), T+.4 if h else (T-.3 if not K else T+.9)])
a['kata']=K; a['sub']=[K]
a['kamera3d']=[dict(t=t0,ease='lin',**KAM),dict(t=a['t1'],ease='lin',**KAM)]
BUANG=('BREBES','PEMALANG','EXIT PEKALONGAN','KEDUNGWUNI','SUMEDANG')
for q in D['adegan']: q['gumpalan']=[g for g in q.get('gumpalan') or [] if g['penanda'] not in BUANG]
for g in a['gumpalan']: g.pop('label',None)
a['gumpalan'].append(dict(penanda='TEGAL',t=t0+.1))
D['gaya']['guncang']=0; json.dump(D,open(Q+'/proyek3d.json','w')); print('ok')
