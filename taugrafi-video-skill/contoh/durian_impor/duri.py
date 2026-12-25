from PIL import Image, ImageDraw, ImageFilter
import numpy as np, math
from scipy import ndimage as nd
im=Image.open('tinjau/duri.png').convert('RGBA'); S=im.width/480; a=np.array(im); lab,n=nd.label(a[...,3]>40); uk=nd.sum(np.ones_like(lab),lab,range(1,n+1)); b=np.argsort(uk)[::-1][:2]+1
o=[np.where((lab==k)[...,None],a,0).astype(np.uint8) for k in b]; o=sorted(o,key=lambda q:np.where(q[...,3])[1].mean()); D,K=Image.fromarray(o[0]),Image.fromarray(o[1])
cx,cy=172*S,384*S; Z=2; L=Image.new('RGBA',(im.width*Z,im.height*Z)); g=ImageDraw.Draw(L)
def lengan(sudut,panjang,lebar,bengkok):      # satu garis bintang: tebal di pusat, runcing di ujung, sedikit bergelombang
    P=[]; 
    for i in range(41):
        u=i/40; r=panjang*u; t=math.radians(sudut)+bengkok*math.sin(math.pi*u); P.append((cx+r*math.cos(t)*S,cy+r*math.sin(t)*S,(lebar*(1-u)**.75+1.2)*S*(1+.10*math.sin(u*17+sudut))))
    return P
rg=np.random.default_rng(3)
def cat(P,geser,warna,k):
    for x,y,r in P: q=r*k; g.ellipse([(x+geser[0]*S-q)*Z,(y+geser[1]*S-q)*Z,(x+geser[0]*S+q)*Z,(y+geser[1]*S+q)*Z],fill=warna)
A=[lengan(38,47,5.4,.10),lengan(157,50,5.4,-.10),lengan(-131,57,5.6,.05),lengan(-33,57,5.6,-.05),lengan(91,41,5.4,.04)]
for P in A: cat(P,(1.0,1.8),(48,36,14,150),1.12)
for P in A: cat(P,(0,0),(122,88,52,255),1)
for P in A: cat(P,(-.7,-.9),(168,130,84,255),.62)
for P in A: cat(P,(-1.2,-1.5),(206,172,124,235),.26)
g.ellipse([(cx-7.5*S)*Z,(cy-7*S)*Z,(cx+7.5*S)*Z,(cy+7*S)*Z],fill=(110,78,46,255)); g.ellipse([(cx-5*S)*Z,(cy-5.4*S)*Z,(cx+4*S)*Z,(cy+2.6*S)*Z],fill=(176,138,92,255))
L=L.resize(im.size,Image.LANCZOS).filter(ImageFilter.GaussianBlur(.8)); m=np.array(L).astype(float); m[...,:3]*=(1+.10*nd.gaussian_filter(rg.standard_normal(m.shape[:2]),1.6)[...,None]*2.2); L=Image.fromarray(np.clip(m,0,255).astype(np.uint8)); L.putalpha(Image.fromarray(np.minimum(np.array(L)[...,3],np.array(D)[...,3])))
D.alpha_composite(L); W=Image.new('RGBA',im.size); W.alpha_composite(D); k=Image.new('RGBA',im.size); k.paste(K,(round(-34*S),round(26*S)),K); W.alpha_composite(k); W=W.crop(W.getbbox()); W.thumbnail((960,960),Image.LANCZOS)
def garis(o,r=20):
    p=Image.new('RGBA',(o.width+2*r+8,o.height+2*r+8)); p.paste(o,(r+4,r+4),o); al=np.array(p)[...,3]>90; q=nd.binary_fill_holes(nd.distance_transform_edt(~al)<=r); w=np.full((*al.shape,4),255,np.uint8); w[...,3]=q*255; w=Image.fromarray(w).filter(ImageFilter.GaussianBlur(1.2)); w.alpha_composite(p); return w
garis(W).save('foto/bintang_stiker.png'); print(garis(W).size); from PIL import ImageOps; ImageOps.mirror(garis(W)).save('foto/bintang2_stiker.png')
