"""Foto tiap tempat untuk video Semarang gaya Wonogiri: foto + bingkai video kiriman user (nomor telepon dan cap kamera dipotong). kvenv/bin/python -I siapfoto.py"""
import cv2, numpy as np, subprocess
B='/tmp/claude-0/s/929158380875/scratchpad/'; D=B+'semarang/kiriman/'; O=B+'semarang_v4/foto/'
f=lambda t,n:f'{D}{t}/{t} - Foto {n:02d}.jpg'
def v(t,n,d):
    r=subprocess.run(['ffmpeg','-v','error','-ss',str(d),'-i',f'{D}{t}/{t} - Video {n:02d}.mp4','-frames:v','1','-f','image2pipe','-c:v','png','-'],capture_output=True).stdout; return cv2.imdecode(np.frombuffer(r,np.uint8),cv2.IMREAD_COLOR)
P,R,G,K,U,A_,M='Pasar Durian Official','Kampung Durian Pak RT','Grebek Duren','Raja Durian Pak Sarkoni','SURGA DURIAN, Gunungpati SEMARANG','Kebun Durian Gardenida','Durian Pak Muhibin pakintelan'
#    nama          sumber         potong (pecahan x0 y0 x1 y1)  gamma jenuh lebar_akhir
A=[('pemrak',v(P,1,1.4),(0,.24,1,.86),.9,1.1,1000),('rtrak',v(R,2,8.4),(0,.14,1,.80),.9,1.1,1000),('rtdawet',f(R,6),(.08,.10,1,.70),.8,1.1,1000),('grerak',v(G,1,5.6),(0,.02,1,.68),.95,1.06,1000),
   ('muhtumpuk',f(M,6),(0,0,1,1),.88,1.15,1080),('muhkuning',f(M,3),(.20,.05,.80,.86),.86,1.08,1300),('muhbuka',v(M,1,1.2),(0,.10,1,.70),.88,1.08,1000),
   ('sartumpuk',f(K,3),(.10,.36,.86,.90),.88,1.15,1300),('surmotor',v(U,1,3.7),(0,.05,1,.72),.9,1.1,1000),('surbuka',v(U,3,5.1),(0,.10,1,.80),.9,1.08,1000),
   ('garbungkus',f(A_,2),(0,.38,1,.98),.95,1.12,1000),('garrak',v(A_,3,3.5),(0,.10,1,.86),.9,1.1,1000)]
for n,q,(x0,y0,x1,y1),g,j,W in A:
    q=cv2.imread(q) if isinstance(q,str) else q; h,w=q.shape[:2]; q=q[int(y0*h):int(y1*h),int(x0*w):int(x1*w)]; q=(255*(q/255.)**g).astype('uint8'); z=cv2.cvtColor(q,cv2.COLOR_BGR2HSV).astype('float32'); z[...,1]=np.clip(z[...,1]*j,0,255); q=cv2.cvtColor(z.astype('uint8'),cv2.COLOR_HSV2BGR)
    if q.shape[1]<W: k=W/q.shape[1]; q=cv2.resize(q,None,fx=k,fy=k,interpolation=cv2.INTER_LANCZOS4); q=cv2.addWeighted(q,1.4,cv2.GaussianBlur(q,(0,0),2.0),-.4,0)
    cv2.imwrite(f'{O}{n}.jpg',q,[cv2.IMWRITE_JPEG_QUALITY,93]); print(n,q.shape[1],q.shape[0])
N=[a[0] for a in A]; L=np.zeros((2*400,7*300,3),'uint8')
for i,n in enumerate(N):
    q=cv2.imread(f'{O}{n}.jpg'); k=min(294/q.shape[1],370/q.shape[0]); q=cv2.resize(q,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); r,c=divmod(i,7); L[r*400+24:r*400+24+q.shape[0],c*300:c*300+q.shape[1]]=q; cv2.putText(L,n,(c*300+4,r*400+17),cv2.FONT_HERSHEY_SIMPLEX,.55,(255,255,255),1)
cv2.imwrite(B+'semarang_v4/qa/foto.jpg',L)

# potongan video (draf 3), masing-masing: lembar.py --video <berkas> foto/vid_<nama>.jpg --dari <a> --lama <b>
# pemes Pasar Durian 01 (4.6, 2.8) | rtpilih Pak RT 02 (16.6, 3.6) | gre Grebek 01 (2.9, 3.6) | sar Sarkoni 02 (4.0, 3.4)
# surmotor Surga 01 (1.45, 2.8) | surbuka Surga 03 (4.4, 2.2) | muh Muhibin 01 (0.2, 3.4) | gar Gardenida 02 (2.6, 3.2)
