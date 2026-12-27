"""Potong, terangkan, dan pertajam foto kiriman user -> foto/ (python3 siapfoto.py di folder proyek, butuh opencv; foto user di kiriman/Madiun/<nama tempat>/).
Daftar A = isi video Madiun: nama, sumber, potongan (pecahan x0 y0 x1 y1), gamma (< 1 = lebih terang), kejenuhan, lebar akhir. Foto dulu; bingkai video (fr) hanya kalau tidak ada fotonya.
Klip kartu: alat/lembar.py --halus. Tiga kartu penutup: kartu_tim.py. Sesudahnya: python3 $ALAT/sangar/kedalaman.py foto (foto selayar bergerak 3D)."""
import cv2, numpy as np, subprocess, glob, sys, os
D='kiriman/Madiun/'; O='foto/'; os.makedirs(O,exist_ok=True)
def f(t,n): return glob.glob(glob.escape(D+t)+f'/*Foto {n:02d}.jpg')[0]
def v(t,n): return glob.glob(glob.escape(D+t)+f'/*Video {n:02d}.mp4')[0]
def fr(t,n,d):
    r=subprocess.run(['ffmpeg','-v','error','-ss',str(d),'-i',v(t,n),'-frames:v','1','-f','image2pipe','-c:v','png','-'],capture_output=True).stdout; return cv2.imdecode(np.frombuffer(r,np.uint8),cv2.IMREAD_COLOR)
KU,WI,EG,UP,PA,KL,GI,HA,PE=('KEBUN DURIAN KEMBANG KUNING','Pondok durian pak win','Kebun DURIAN Organik (Lereng Wilis) Segulung MADIUN','Durian upin ipin mas joko','Duren Pak Parmin','Omah Duren Mbah Kliwon','Central Durian pak gin mbatil','Omah Duren Pak Harwadi','Durian lokal asli petani')
#    nama        sumber           potong (x0 y0 x1 y1 pecahan) gamma jenuh lebar
A=[('winpapan',f(WI,3),(0,0,.75,1),.82,1.12,1080),('kundaging',f(KU,3),(0,0,1,1),.95,1.08,1250),('kungantung',fr(KU,1,.7),(0,.03,1,.80),.9,1.1,1000),('kunpohon',f(KU,6),(.05,.10,.95,.75),.75,1.15,1080),('kunkolam',fr(KU,2,3.6),(.10,.25,.75,1),.9,1.15,1000),
   ('winbuah',f(WI,5),(.06,0,.81,1),.92,1.1,1080),('winview',f(WI,1),(0,0,1,.80),.9,1.12,1500),('winteras',fr(WI,2,2.3),(.10,.20,.95,1),.88,1.1,1000),
   ('egarak',f(EG,4),(.10,.02,.85,1),.95,1.08,1080),('egabuka',f(EG,3),(0,.05,1,.92),.95,1.1,1080),('egapohon',f(EG,1),(.1,.2,.9,1),.8,1.1,1080),
   ('upbuah',f(UP,1),(.02,.10,.95,1),.9,1.12,1080),('uplantai',f(UP,2),(.10,.10,.95,.80),.92,1.1,1000),
   ('parbuah',f(PA,4),(.06,.04,.81,1),.9,1.12,1080),('partumpuk',f(PA,6),(.05,.18,1,.95),.85,1.12,1080),('parspanduk',f(PA,1),(0,.10,1,.98),.9,1.05,1300),
   ('klibuka',f(KL,3),(.02,.10,.90,.95),.8,1.15,1200),('klimbah',fr(KL,3,24.6),(0,.10,1,.90),.9,1.08,1000),('kliramai',f(KL,4),(0,.30,1,1),.85,1.08,1080),
   ('gingantung',f(GI,5),(.0,.05,.75,1),.85,1.12,1080),('gindaging',f(GI,3),(.05,.10,.95,.95),.95,1.08,1080),('ginlapak',f(GI,1),(.0,.18,.98,1),.88,1.08,1300)]
for n,q,(x0,y0,x1,y1),g,j,W in A:
    q=cv2.imread(q) if isinstance(q,str) else q; h,w=q.shape[:2]; q=q[int(y0*h):int(y1*h),int(x0*w):int(x1*w)]; q=(255*(q/255.)**g).astype('uint8'); z=cv2.cvtColor(q,cv2.COLOR_BGR2HSV).astype('float32'); z[...,1]=np.clip(z[...,1]*j,0,255); q=cv2.cvtColor(z.astype('uint8'),cv2.COLOR_HSV2BGR)
    k=W/q.shape[1]; q=cv2.resize(q,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_LANCZOS4)
    if k>1.05: q=cv2.addWeighted(q,1.35,cv2.GaussianBlur(q,(0,0),2.0),-.35,0)
    cv2.imwrite(f'{O}{n}.jpg',q,[cv2.IMWRITE_JPEG_QUALITY,93])
