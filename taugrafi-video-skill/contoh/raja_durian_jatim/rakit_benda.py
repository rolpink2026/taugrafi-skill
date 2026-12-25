"""Rakit stiker dari benda 3D buatan sendiri (alat/diorama/benda): peci Si Kasmin, lato-lato durian, durian merah, dan garis putih. python -I rakit_benda.py <folder benda> foto"""
import sys,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFilter
B,O=sys.argv[1]+'/',sys.argv[2]+'/'
def garis(im,out,T=16,skala=1.35):
    im=im.convert('RGBA'); im=im.crop(im.getbbox()); w,h=im.size; im=im.resize((round(w*skala),round(h*skala)),Image.LANCZOS); C=Image.new('RGBA',(im.width+2*T+20,im.height+2*T+20)); C.paste(im,(T+10,T+10),im); a=np.array(C.getchannel('A')); m=(a>110).astype('uint8')
    g=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*T+1,2*T+1))).astype('float32'); g=cv2.GaussianBlur(np.clip((cv2.GaussianBlur(g,(0,0),4)-.5)*6+.5,0,1),(0,0),1); f=a/255.; A=f+g*(1-f); R=np.array(C)[...,:3].astype('float32'); R=(R*f[...,None]+255*(g*(1-f))[...,None])/np.maximum(A,1e-4)[...,None]
    Image.fromarray(np.dstack([np.clip(R,0,255),A*255]).astype('uint8')).save(O+out+'_stiker.png'); print(out,C.size)
def peci(w):      # peci beludru hitam: badan tabung + tutup elips
    h=int(w*.52); k=4; I=Image.new('RGBA',(w*k,h*k)); d=ImageDraw.Draw(I); W,H=w*k,h*k; e=int(H*.34)
    d.ellipse((0,H-e,W-1,H-1),fill=(22,22,26,255)); d.polygon([(0,H-e//2),(int(W*.035),e//2),(int(W*.965),e//2),(W-1,H-e//2)],fill=(22,22,26,255)); G=Image.new('L',(W,1)); G.putdata([int(70*np.exp(-((x/W-.32)/.13)**2)+26*np.exp(-((x/W-.8)/.1)**2)) for x in range(W)]); G=G.resize((W,H)); L=Image.new('RGBA',(W,H),(150,150,170,255)); I2=I.copy(); I2.paste(L,(0,0),Image.composite(G,Image.new('L',(W,H)),I.getchannel('A'))); d=ImageDraw.Draw(I2)
    d.ellipse((int(W*.035),0,int(W*.965),e),fill=(44,44,52,255)); d.ellipse((int(W*.09),int(e*.13),int(W*.91),int(e*.8)),fill=(30,30,36,255)); return I2.resize((w,h),Image.LANCZOS)
m=Image.open(B+'maskot_biasa_b.png').convert('RGBA'); C=Image.new('RGBA',(m.width,m.height+70)); C.paste(m,(0,70),m); p=peci(250).rotate(4,expand=True,resample=Image.BICUBIC); C.alpha_composite(p,(178,32)); garis(C,'kasmin')
d=Image.open(B+'durian_satu.png').convert('RGBA'); d=d.crop(d.getbbox()); s=d.resize((250,round(250*d.height/d.width)),Image.LANCZOS); W,H=820,880; k=3; T=Image.new('RGBA',(W*k,H*k)); g=ImageDraw.Draw(T); px,py=410,90
for x,y in ((185,470),(635,470)):
    for w,c in ((13,(150,20,40,255)),(8,(255,70,90,255))): g.line([(px*k,py*k),(x*k,y*k)],fill=c,width=w*k)
for r,w,c in ((58,26,(170,110,0,255)),(58,20,(255,196,20,255)),(62,5,(255,240,170,255))): g.ellipse(((px-r)*k,(py-18-r)*k,(px+r)*k,(py-18+r)*k),outline=c,width=w*k)
T=T.resize((W,H),Image.LANCZOS)
for x,y,a in ((172,440,24),(648,440,-24)):
    q=s.rotate(a,expand=True,resample=Image.BICUBIC); T.alpha_composite(q,(int(x-q.width/2),int(y-30)))
garis(T,'latolato')
q=np.array(Image.open(B+'durian_bagus.png').convert('RGBA')); hsv=cv2.cvtColor(q[...,:3],cv2.COLOR_RGB2HSV).astype('float32'); h,sa,v=hsv[...,0],hsv[...,1],hsv[...,2]; M=((h>12)&(h<28)&(sa>135)&(v>120)).astype('uint8'); M=cv2.morphologyEx(M,cv2.MORPH_OPEN,np.ones((5,5),'uint8')); M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,np.ones((9,9),'uint8')); n,l,st,_=cv2.connectedComponentsWithStats(M); M=np.isin(l,[i for i in range(1,n) if st[i,4]>2500]).astype('float32'); M=cv2.GaussianBlur(M,(0,0),1.6)
hs=hsv.copy(); hs[...,0]=h*.2+3.2; hs[...,1]=np.clip(sa*.98,0,255); hs[...,2]=np.clip(v*.95,0,255); r=cv2.cvtColor(hs.astype('uint8'),cv2.COLOR_HSV2RGB).astype('float32'); q[...,:3]=(q[...,:3]*(1-M[...,None])+r*M[...,None]).astype('uint8'); garis(Image.fromarray(q),'merah',skala=1.5)
for n,o in (('pikap_durian','pikap'),('gunungan','gunungan'),('gunungan_ludes','ludes'),('ibu_ngomel_b','ibu'),('maskot_juara_b','juara'),('maskot_ngakak_b','ngakak'),('rebahan','rebahan'),('motor_keranjang','motor'),('durian_satu','satu')): garis(Image.open(B+n+'.png'),o)
N=['kasmin','latolato','merah','pikap','gunungan','ludes','ibu','juara','ngakak','rebahan','motor','raja']; S=Image.new('RGB',(6*330,2*370),'#2b5f8a')
for i,n in enumerate(N): a=Image.open(O+n+'_stiker.png'); a.thumbnail((315,355)); S.paste(a,(i%6*330+8,i//6*370+8),a)
S.save('lembar/stiker.jpg',quality=88)
