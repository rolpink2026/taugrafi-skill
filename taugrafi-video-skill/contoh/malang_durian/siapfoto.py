"""Potong foto kiriman user untuk video Malang. Jalankan: kvenv/bin/python -I siapfoto.py"""
import cv2, numpy as np, os, subprocess
B='/tmp/claude-0/s/929158380875/scratchpad/'; D=B+'kiriman_malang/Malang/durian/'; O=B+'malang/foto/'
H,BK,K,K2='Happy Durian - Durian Coffee and Eatery','Happy Durian - Balaikota','Kamulyan Durian','KAMULYAN DURIAN 2'
f=lambda t,n:f'{D}{t}/{t} - Foto {n:02d}.jpg'
def v(t,n,d):
    o=f'{B}malang/lembar/fr_{n}_{str(d).replace(".","")}_{abs(hash(t))%999}.png'; subprocess.run(['ffmpeg','-v','error','-y','-ss',str(d),'-i',f'{D}{t}/{t} - Video {n:02d}.mp4','-frames:v','1',o],check=True); return o
#     nama        berkas       potong                    gamma jenuh
A=[('hapbelah',f(H,2),(300,790,936,1920),.95,1.08),('hapkolam',f(H,4),(330,560,1080,1500),.92,1.1),('hapkeranjang',v(H,3,5.4),(0,60,360,640),.97,1.1),('haptaman',f(H,3),(560,0,1280,1280),.9,1.08),
   ('balkeranjang',f(BK,4),(0,700,686,1920),.9,1.12),('baldaging',f(BK,3),(120,60,760,940),.95,1.1),('balrak',f(BK,1),(0,640,1000,1700),.95,1.08),
   ('kamrak',f(K,4),(130,0,1210,1920),.85,1.12),('kamrak2',f(K,5),(340,0,1420,1920),.95,1.08),('kamking',f(K,4),(60,560,860,1240),.85,1.12),
   ('kam2depan',f(K2,1),(360,0,1440,1920),.92,1.1),('kam2daging',f(K2,4),(0,150,1000,1920),.95,1.1),('kam2tangan',v(K2,1,2.0),(0,60,360,600),.95,1.1)]
for n,p,(x0,y0,x1,y1),g,j in A:
    im=cv2.imread(p,cv2.IMREAD_COLOR)
    if im is None: print('TIDAK ADA',p); continue
    q=im[y0:y1,x0:x1]; h,w=q.shape[:2]; q=(255*(q/255.)**g).astype('uint8'); z=cv2.cvtColor(q,cv2.COLOR_BGR2HSV).astype('float32'); z[...,1]=np.clip(z[...,1]*j,0,255); q=cv2.cvtColor(z.astype('uint8'),cv2.COLOR_HSV2BGR)
    if min(w,h)<600: q=cv2.resize(q,None,fx=1.9,fy=1.9,interpolation=cv2.INTER_LANCZOS4); q=cv2.addWeighted(q,1.4,cv2.GaussianBlur(q,(0,0),1.8),-.4,0)
    cv2.imwrite(f'{O}{n}.jpg',q,[cv2.IMWRITE_JPEG_QUALITY,93])
F=[x for x in sorted(os.listdir(O)) if x.endswith('.jpg')]; S=np.zeros((2*460,7*300,3),'uint8')
for i,x in enumerate(F):
    q=cv2.imread(O+x); k=min(294/q.shape[1],430/q.shape[0]); t=q.shape; q=cv2.resize(q,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); r,c=divmod(i,7); S[r*460+26:r*460+26+q.shape[0],c*300:c*300+q.shape[1]]=q; cv2.putText(S,f'{x[:-4]} {t[1]}x{t[0]}',(c*300+2,r*460+18),0,.55,(255,255,255),1)
cv2.imwrite(B+'malang/lembar/foto_jadi.jpg',S,[cv2.IMWRITE_JPEG_QUALITY,86]); print(len(F))
