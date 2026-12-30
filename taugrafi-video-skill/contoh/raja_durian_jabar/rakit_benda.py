"""Rakit benda dari koleksi: pohon tua, deretan lapak, durian Si Layung (kuning kemerahan), durian meniup permen karet, bantal emas."""
import sys,numpy as np
from PIL import Image,ImageDraw,ImageFilter
B,K,O=sys.argv[1]+'/',sys.argv[2]+'/','foto/'
def garis(im,out,T=16,skala=1.35):
    im=im.convert('RGBA'); im=im.crop(im.getbbox()); im=im.resize((round(im.width*skala),round(im.height*skala)),Image.LANCZOS); C=Image.new('RGBA',(im.width+2*T+20,im.height+2*T+20)); C.paste(im,(T+10,T+10),im)
    m=C.getchannel('A').point(lambda v:255 if v>110 else 0); o=m
    for _ in range(T//4): o=o.filter(ImageFilter.MaxFilter(9))
    o=o.filter(ImageFilter.GaussianBlur(7)).point(lambda v:255 if v>112 else 0).filter(ImageFilter.GaussianBlur(1.5)); W=Image.new('RGBA',C.size,'white'); W.putalpha(o); W.alpha_composite(C); W.save(O+out+'_stiker.png'); print(out,W.size)
buka=lambda f:(lambda i:i.crop(i.getbbox()))(Image.open(f).convert('RGBA'))
garis(buka(B+'pohon.png'),'pohon')
# tiga lapak berjajar
w=buka(B+'warung.png'); C=Image.new('RGBA',(int(w.width*2.15),int(w.height*1.12)))
for x,y,s in ((0,0,.78),(1.32,0.0,.78),(.52,.16,.96)): q=w.resize((round(w.width*s),round(w.height*s)),Image.LANCZOS); C.alpha_composite(q,(int(x*w.width*.9),int(y*w.height)))
garis(C,'lapak',skala=1.1)
# Si Layung: daging kuning -> jingga kemerahan
q=buka(B+'durian_bagus.png'); h=np.array(q.convert('RGB').convert('HSV')).astype('float32'); a=q.getchannel('A'); H,S,V=h[...,0],h[...,1],h[...,2]; M=((H>17)&(H<40)&(S>135)&(V>120)).astype('uint8')*255; M=Image.fromarray(M).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9)).filter(ImageFilter.GaussianBlur(2))
r=h.copy(); r[...,0]=np.clip(H*.45+5,0,255); r[...,1]=np.clip(S*1.05,0,255); r[...,2]=np.clip(V*1.04,0,255); R=Image.fromarray(r.astype('uint8'),'HSV').convert('RGB').convert('RGBA'); R.putalpha(a); garis(Image.composite(R,q,M),'layung',skala=1.5)
# maskot meniup permen karet
m=buka(B+'maskot_biasa_b.png'); r=int(m.width*.21); k=3; I=Image.new('RGBA',(2*r*k,2*r*k)); d=ImageDraw.Draw(I); Y,X=np.mgrid[0:2*r*k,0:2*r*k]; X=(X/(r*k)-1); Y=(Y/(r*k)-1); D=X*X+Y*Y; L=np.clip(1-((X+.35)**2+(Y+.4)**2)/2.2,0,1); base=np.stack([255*np.ones_like(L),(95+110*L),(165+70*L)],-1); g=np.exp(-(((X+.38)/.2)**2+((Y+.42)/.13)**2)); base=base*(1-g[...,None]*.9)+255*g[...,None]*.9; al=(np.clip((1-D)*40,0,1)*238); I=Image.fromarray(np.dstack([np.clip(base,0,255),al]).astype('uint8'),'RGBA').resize((2*r,2*r),Image.LANCZOS)
print('maskot',m.size); P=float(sys.argv[3]) if len(sys.argv)>3 else .47; Q=float(sys.argv[4]) if len(sys.argv)>4 else .56; m.alpha_composite(I,(int(m.width*P-r),int(m.height*Q-r*.55))); garis(m,'permen')
garis(buka(K+'durian_bantal_emas.png'),'bantal',T=4,skala=1.0)
N=['pohon','lapak','layung','permen','bantal','raja','motor','gunungan']; S=Image.new('RGB',(8*300,330),'#2b5f8a')
for i,n in enumerate(N): a=Image.open(O+n+'_stiker.png'); a.thumbnail((285,315)); S.paste(a,(i*300+8,8),a)
S.save('lembar/stiker.jpg',quality=88)
