"""rakit stiker gabungan: benda 3D sendiri + ikon Fluent Emoji 3D (Microsoft, MIT) + gambar AI (Canva)"""
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import numpy as np, sys, math
from scipy import ndimage as nd
B='/home/user/taugrafi-skill/taugrafi-video-skill/alat/diorama/benda/'; EM='/tmp/claude-0/s/929158380875/scratchpad/emoji3d/isi/package/assets/'
def buka(f): im=Image.open(f).convert('RGBA'); return im.crop(im.getchannel('A').point(lambda v:255 if v>25 else 0).getbbox())
def uk(im,w): return im.resize((w,round(im.height*w/im.width)),Image.LANCZOS)
def emo(k,w): im=buka(EM+k+'.webp'); im=uk(im,w); return im.filter(ImageFilter.UnsharpMask(2.2,90,2))
def garis(o,nama,r=22,isi=True):
    o=o.crop(o.getbbox()); p=Image.new('RGBA',(o.width+2*r+8,o.height+2*r+8)); p.paste(o,(r+4,r+4)); al=np.array(p)[...,3]>90; g=nd.distance_transform_edt(~al)<=r; g=nd.binary_fill_holes(g) if isi else g
    w=np.zeros((*al.shape,4),np.uint8); w[...,:3]=255; w[...,3]=g*255; b=Image.fromarray(w).filter(ImageFilter.GaussianBlur(1.2)); b.alpha_composite(p); b.save(f'foto/{nama}_stiker.png'); print(nama,b.size)
def kanvas(w=1100,h=1000): return Image.new('RGBA',(w,h))
# tupai memeluk ranting durian
d=uk(buka(B+'durian_satu.png'),560); k=kanvas(); k.alpha_composite(d,(90,120)); t=emo('1f43f-fe0f',470); k.alpha_composite(t,(520,430)); garis(k,'tupai')
# durian merah + udang
m=uk(buka('/tmp/claude-0/s/929158380875/scratchpad/jatim/foto/merah_stiker.png'),600); k=kanvas(); k.alpha_composite(m,(60,80)); u=emo('1f990',430).rotate(-12,Image.BICUBIC,True); k.alpha_composite(u,(560,420)); garis(k,'udang',14)
# durian beku dalam balok es
d=uk(buka(B+'durian_satu.png'),395); W,H=820,820; k=kanvas(W,H); ox,oy=95,190; s=560; dp=120      # muka depan kotak s x s, sisi atas dan kanan sedalam dp
dep=[(ox,oy),(ox+s,oy),(ox+s,oy+s),(ox,oy+s)]; atas=[(ox,oy),(ox+dp,oy-dp),(ox+s+dp,oy-dp),(ox+s,oy)]; kan=[(ox+s,oy),(ox+s+dp,oy-dp),(ox+s+dp,oy+s-dp),(ox+s,oy+s)]
def muka(pts,c0,c1,a):
    ms=Image.new('L',(W,H)); ImageDraw.Draw(ms).polygon(pts,fill=255); g=np.linspace(0,1,H)[:,None,None]*(np.array(c1)-np.array(c0))+np.array(c0); q=np.zeros((H,W,4),np.uint8); q[...,:3]=np.broadcast_to(g,(H,W,3)); q[...,3]=np.array(ms)*a; return Image.fromarray(q)
k.alpha_composite(muka(atas,(236,250,255),(196,232,250),.98)); k.alpha_composite(muka(kan,(120,190,232),(84,158,214),.98)); k.alpha_composite(muka(dep,(196,234,252),(134,200,238),.98))
e=Image.new('RGBA',(W,H)); e.alpha_composite(d,(ox+(s-d.width)//2,oy+(s-d.height)//2)); q=np.array(e).astype(float); q[...,:3]=q[...,:3]*.72+np.array([176,222,246])*.28; k.alpha_composite(Image.fromarray(q.astype(np.uint8)))
rg=np.random.default_rng(4); o=Image.new('RGBA',(W,H)); g=ImageDraw.Draw(o)
for x0,w0,a in ((ox+40,46,120),(ox+110,18,95),(ox+390,30,70)): g.polygon([(x0+130,oy+8),(x0+130+w0,oy+8),(x0+w0-60,oy+s-8),(x0-60,oy+s-8)],fill=(255,255,255,a))
ms=Image.new('L',(W,H)); ImageDraw.Draw(ms).polygon(dep,fill=255); o.putalpha(ImageChops.multiply(o.getchannel('A'),ms)); k.alpha_composite(o.filter(ImageFilter.GaussianBlur(3)))
g=ImageDraw.Draw(k)
for a,b in ((dep[0],dep[1]),(dep[1],dep[2]),(dep[2],dep[3]),(dep[3],dep[0]),(atas[0],atas[1]),(atas[1],atas[2]),(atas[2],atas[3]),(kan[1],kan[2]),(kan[2],kan[3])): g.line([a,b],fill=(255,255,255,235),width=9)
for x,y in dep+[atas[1],atas[2],kan[2]]: g.ellipse([x-9,y-9,x+9,y+9],fill=(255,255,255,255))
for _ in range(9):
    x,y=rg.uniform(ox+30,ox+s-30),rg.uniform(oy+30,oy+s-30); r=rg.uniform(13,27)
    if abs(x-ox-s/2)<170 and abs(y-oy-s/2)<190: continue
    for i in range(3): c,sn=math.cos(i*math.pi/3)*r,math.sin(i*math.pi/3)*r; g.line([(x-c,y-sn),(x+c,y+sn)],fill=(255,255,255,240),width=5)
garis(k,'beku')
