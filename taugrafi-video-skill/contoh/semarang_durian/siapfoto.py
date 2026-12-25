"""Potong foto kiriman user untuk video Semarang (nomor telepon di spanduk dipotong). kvenv/bin/python -I siapfoto.py"""
import cv2, numpy as np
B='/tmp/claude-0/s/929158380875/scratchpad/semarang/'; D=B+'kiriman/'; O=B+'foto/'; f=lambda t,n:f'{D}{t}/{t} - Foto {n:02d}.jpg'
P,R,G,K,U,A_='Pasar Durian Official','Kampung Durian Pak RT','Grebek Duren','Raja Durian Pak Sarkoni','SURGA DURIAN, Gunungpati SEMARANG','Kebun Durian Gardenida'
#    nama          berkas   potong                gamma jenuh
A=[('pemdaging',f(P,1),(115,0,765,1156),.88,1.12),('rtpiramida',f(R,2),(0,0,1080,1920),.88,1.12),('gredaging',f(G,5),(130,0,1210,1920),.95,1.08),('sargantung',f(K,6),(270,55,890,1157),.92,1.08),
   ('surtumpuk',f(U,2),(0,0,1072,1906),.92,1.22),('garbesar',f(A_,5),(0,0,900,1600),.86,1.06),('gardaging',f(A_,3),(430,380,1680,1310),.95,1.1),('garpohon',f(A_,6),(110,0,1190,1920),.95,1.15)]
for n,p,(x0,y0,x1,y1),g,j in A:
    q=cv2.imread(p)[y0:y1,x0:x1]; q=(255*(q/255.)**g).astype('uint8'); z=cv2.cvtColor(q,cv2.COLOR_BGR2HSV).astype('float32'); z[...,1]=np.clip(z[...,1]*j,0,255); q=cv2.cvtColor(z.astype('uint8'),cv2.COLOR_HSV2BGR)
    if min(q.shape[:2])<900: k=1080/q.shape[1]; q=cv2.resize(q,None,fx=k,fy=k,interpolation=cv2.INTER_LANCZOS4); q=cv2.addWeighted(q,1.35,cv2.GaussianBlur(q,(0,0),1.8),-.35,0)
    cv2.imwrite(f'{O}{n}.jpg',q,[cv2.IMWRITE_JPEG_QUALITY,93]); print(n,q.shape[1],q.shape[0])
