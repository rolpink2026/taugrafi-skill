"""Tiga kartu TIM di penutup dari foto asli kiriman user (python3 kartu_tim.py di folder proyek, butuh opencv).
Urutan pilihan (user 27-12-2026): 1. foto asli yang tajam  2. foto asli lokasinya + objek yang cocok (stiker yang sudah ada)  3. foto/video asli apa adanya.
Di Madiun cuma kolam yang memakai cara 2, karena gambarnya hanya ada di video 360p: dilembutkan jadi latar, durian renang yang tajam ditaruh di kolamnya."""
import numpy as np, cv2, glob, os
from PIL import Image, ImageFilter
D='kiriman/Madiun/'; W,H=1216,1120
def f(t,n): return cv2.imread(glob.glob(glob.escape(D+t)+f'/*Foto {n:02d}.jpg')[0])
def olah(q,x0,y0,w,g,j):      # potongan seukuran kartu, terang dan warna
    h=w*H/W; y0=int(y0); q=q[y0:int(y0+h),int(x0):int(x0+w)]; q=(255*(q/255.)**g).astype('uint8'); z=cv2.cvtColor(q,40).astype('float32'); z[...,1]=np.clip(z[...,1]*j,0,255); q=cv2.cvtColor(z.astype('uint8'),54); return cv2.resize(q,(W,H),interpolation=cv2.INTER_AREA if w>W else cv2.INTER_LANCZOS4)
pil=lambda q: Image.fromarray(q[...,::-1].copy()).convert('RGBA')
def tempel(b,s,tinggi,cx,bawah,bayang,rot=0):
    s=s.crop(s.getchannel('A').getbbox()); s=s.resize((int(tinggi*s.width/s.height),tinggi),Image.LANCZOS)
    if rot: s=s.rotate(rot,expand=True,resample=Image.BICUBIC)
    o=(int(cx-s.width/2),int(bawah-s.height)); m=np.zeros((H,W),'float32'); cv2.ellipse(m,(int(cx+bayang[0]),int(bawah-bayang[1])),(int(s.width*bayang[2]),int(s.width*bayang[3])),0,0,360,1,-1); m=cv2.GaussianBlur(m,(0,0),22)*bayang[4]; g=Image.new('RGBA',b.size,bayang[5]+(0,)); g.putalpha(Image.fromarray((m*255).clip(0,255).astype('uint8'))); b.alpha_composite(g); m=Image.new('RGBA',b.size,(0,0,0,0)); m.paste(s,o,s); b.alpha_composite(m); return b
S=lambda p: Image.open(p).convert('RGBA')
# 1. kolam Kembang Kuning (dari videonya, dihaluskan supaya jadi latar) + durian renang
v=glob.glob(D+'KEBUN DURIAN KEMBANG KUNING/*Video 02.mp4')[0]; c=cv2.VideoCapture(v); c.set(1,int(13.4*30)); ok,q=c.read(); q=cv2.fastNlMeansDenoisingColored(q,None,5,5,5,15); k=olah(q,336,72,302,.80,1.15); k=cv2.GaussianBlur(k,(0,0),2.6); b=pil(k)
b=tempel(b,S(os.path.join(os.environ.get('ALAT', 'alat'), 'stiker/durian_renang.png')),600,640,1085,(0,60,.50,.14,.5,(0,70,110))); b.convert('RGB').save('foto/tim_renang.jpg',quality=94)
# 2. tumpukan durian Upin Ipin: foto asli
q=f('Durian upin ipin mas joko',2); h,w=q.shape[:2]; b=pil(olah(q,w*.09,h*.135,w*.88,.88,1.12)); b.convert('RGB').save('foto/tim_musang.jpg',quality=94)
# 3. pembeli makan durian di Mbah Kliwon: foto asli
q=f('Omah Duren Mbah Kliwon',4); h,w=q.shape[:2]; b=pil(olah(q,w*.02,h*.47,w*.80,.82,1.12)); b.convert('RGB').save('foto/tim_bonus.jpg',quality=94)
