"""stiker bergaris putih hanya di benda utamanya; cipratan air tetap tanpa garis. python3 -I stiker_cipratan.py masuk.png keluar.png"""
import sys,cv2,numpy as np
im=cv2.imread(sys.argv[1],cv2.IMREAD_UNCHANGED); a=im[...,3]; m=(a>110).astype('uint8')
k=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
o=cv2.morphologyEx(m,cv2.MORPH_OPEN,k(26)); n,l,s,_=cv2.connectedComponentsWithStats(o); i=1+np.argmax(s[1:,4]); utama=(l==i).astype('uint8')
utama=cv2.dilate(utama,k(14))&m; T=34; g=cv2.dilate(utama,k(T)); g=cv2.GaussianBlur(g.astype('float32'),(0,0),7); g=np.clip((g-.5)*6+.5,0,1); g=cv2.GaussianBlur(g,(0,0),1.2)
f=a.astype('float32')/255; rgb=im[...,:3].astype('float32'); h=cv2.cvtColor(rgb.astype('uint8'),cv2.COLOR_BGR2HSV).astype('float32'); h[...,1]=np.clip(h[...,1]*1.12,0,255); rgb=cv2.cvtColor(h.astype('uint8'),cv2.COLOR_HSV2BGR).astype('float32')
A=f+g*(1-f); C=(rgb*f[...,None]+255*(g*(1-f))[...,None])/np.maximum(A,1e-4)[...,None]; out=np.dstack([np.clip(C,0,255),A*255]).astype('uint8')
ys,xs=np.where(out[...,3]>8); out=out[ys.min():ys.max()+1,xs.min():xs.max()+1]; cv2.imwrite(sys.argv[2],out); print(out.shape)
b=np.full(out.shape[:2]+(3,),(150,30,70),'float32'); q=out[...,3:]/255.; cv2.imwrite(sys.argv[2].replace('.png','_lihat.jpg').replace('foto/','lembar/'),cv2.resize(b*(1-q)+out[...,:3]*q,None,fx=.45,fy=.45,interpolation=cv2.INTER_AREA))
