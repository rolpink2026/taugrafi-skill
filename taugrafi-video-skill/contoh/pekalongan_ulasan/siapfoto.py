"""Foto kiriman user -> foto/ (python3 siapfoto.py di folder proyek). Sama caranya dengan contoh madiun_ulasan."""
import cv2, numpy as np, glob, os
D='asal/Pekalongan/'; os.makedirs('foto',exist_ok=True)
def f(t,n): return glob.glob(glob.escape(D+t)+f'/*Foto {n}.jpg')[0]
SU,KA,BA,WA,DA,SI='SULIS DUREN','DURIAN LOKAL DORO KEDAI DURIAN CRISTAL KASOGUNUNG DORO','Durian Lokal Baihaqi','Durian Lokal Wasro','OMAH DUREN DADE','Kebun durian sigarung'
#   nama        sumber                  potong (x0 y0 x1 y1)  gamma jenuh lebar
A=[('sulbuah',f(SU,'Pengunjung 2 01'),(.13,0,.83,.935),.95,1.1,1080),('suldaging',f(SU,'Pengunjung 2 02'),(.02,.30,1,.95),.92,1.08,1080),('sultips',f(SU,'Pemilik 03'),(.0,.10,1,.92),.9,1.08,1080),
   ('kasdepan',f(KA,'Pemilik 01'),(.02,0,.735,.945),.95,1.06,1080),('kasisi',f(KA,'Pengunjung 1 02'),(.05,.33,1,.95),.95,1.1,1000),
   ('baibaris',f(BA,'Pemilik 03'),(.12,0,.87,1),.85,1.12,1080),('baidaging',f(BA,'Pemilik 01'),(0,0,1,1),1.0,1.05,1080),('baitumpuk',f(BA,'[!P]* 02'),(.12,.0,.95,1),.9,1.1,1200),
   ('waspohon',f(WA,'Pengunjung 1 01'),(.25,0,1,1),.9,1.1,1080),('wasbuah',f(WA,'Pengunjung 1 01'),(.30,.36,.92,.82),.88,1.1,900),
   ('dadedepan',f(DA,'Pengunjung 3 01'),(.20,0,.95,1),.92,1.1,1080),('dadetumpuk',f(DA,'Pengunjung 2 02'),(.02,0,.98,1),.92,1.1,1200),
   ('sigduduk',f(SI,'Pemilik 04'),(.36,0,.782,1),.88,1.1,1080),('sigrumah',f(SI,'Pemilik 02'),(.0,0,1,1),.9,1.08,1400),('sigdaging',f(SI,'Pengunjung 2 02'),(.02,.05,1,.95),.95,1.1,1200)]
for n,p,(x0,y0,x1,y1),g,j,W in A:
    q=cv2.imread(p); h,w=q.shape[:2]; q=q[int(y0*h):int(y1*h),int(x0*w):int(x1*w)]; q=(255*(q/255.)**g).astype('uint8'); z=cv2.cvtColor(q,40).astype('float32'); z[...,1]=np.clip(z[...,1]*j,0,255); q=cv2.cvtColor(z.astype('uint8'),54)
    k=W/q.shape[1]; q=cv2.resize(q,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_LANCZOS4)
    if k>1.05: q=cv2.addWeighted(q,1.35,cv2.GaussianBlur(q,(0,0),2.0),-.35,0)
    cv2.imwrite(f'foto/{n}.jpg',q,[1,93])
# tiga kartu TIM 1216x1120, semuanya foto asli
def tim(n,p,cx,cy,lebar,g=.92,j=1.1):
    q=cv2.imread(p); h,w=q.shape[:2]; a=int(lebar*w); b=int(a*1120/1216)
    if b>h: b=h; a=int(b*1216/1120)
    x=int(min(max(cx*w-a/2,0),w-a)); y=int(min(max(cy*h-b/2,0),h-b)); q=q[y:y+b,x:x+a]; q=(255*(q/255.)**g).astype('uint8'); z=cv2.cvtColor(q,40).astype('float32'); z[...,1]=np.clip(z[...,1]*j,0,255); q=cv2.cvtColor(z.astype('uint8'),54)
    cv2.imwrite(f'foto/{n}.jpg',cv2.resize(q,(1216,1120),interpolation=cv2.INTER_AREA if a>1216 else cv2.INTER_LANCZOS4),[1,94]); print(n,a,b)
tim('tim_icip',f(SU,'Pengunjung 2 02'),.5,.62,.98); tim('tim_pohon',f(DA,'Pengunjung 2 02'),.5,.5,1); tim('tim_ngopi',f(SI,'Pemilik 02'),.5,.5,1)
