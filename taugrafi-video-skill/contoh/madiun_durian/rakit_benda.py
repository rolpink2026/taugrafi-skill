"""Rakit benda baru dari koleksi: pohon durian berpenangkal petir (Semarang), durian kusam bersertifikat dan lori tebu berisi durian (Madiun)."""
import sys,cv2,numpy as np,math
from PIL import Image,ImageDraw,ImageFilter,ImageFont
B='/home/user/taugrafi-skill/taugrafi-video-skill/alat/diorama/benda/'; S='/tmp/claude-0/s/929158380875/scratchpad/'
def garis(im,out,T=16,skala=1.35):
    im=im.convert('RGBA'); im=im.crop(im.getbbox()); w,h=im.size; im=im.resize((round(w*skala),round(h*skala)),Image.LANCZOS); C=Image.new('RGBA',(im.width+2*T+20,im.height+2*T+20)); C.paste(im,(T+10,T+10),im); a=np.array(C.getchannel('A')); m=(a>110).astype('uint8')*255
    g=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*T+1,2*T+1))).astype('float32')/255; g=np.clip((cv2.GaussianBlur(g,(0,0),4)-.5)*6+.5,0,1); f=a/255.; A=f+g*(1-f); R=np.array(C)[...,:3].astype('float32'); R=(R*f[...,None]+255*(g*(1-f))[...,None])/np.maximum(A,1e-3)[...,None]
    Image.fromarray(np.dstack([np.clip(R,0,255),A*255]).astype('uint8')).save(out); print(out.split('/')[-1],C.size)
def potong(n): q=Image.open(B+n+'.png').convert('RGBA'); return q.crop(q.getbbox())
k=3
# ---- pohon + penangkal petir + kilat
p=potong('pohon'); W,H=900,1300; T=Image.new('RGBA',(W*k,H*k)); d=ImageDraw.Draw(T); X,Y=400,312      # ujung tombak
def tabung(x0,y0,x1,y1,w,c):
    for i in range(w*k): u=i/(w*k); s=.55+.6*math.exp(-((u-.32)/.2)**2); q=tuple(min(255,int(v*s)) for v in c)+(255,); d.line([(x0*k+i-w*k/2,y0*k),(x1*k+i-w*k/2,y1*k)],fill=q)
tabung(X,Y+70,X,Y+330,16,(196,204,214))
d.polygon([((X-9)*k,(Y+74)*k),((X+9)*k,(Y+74)*k),(X*k,(Y-14)*k)],fill=(255,190,70,255)); d.polygon([((X-9)*k,(Y+74)*k),((X-1)*k,(Y+74)*k),(X*k,(Y-14)*k)],fill=(255,226,140,255))
for a in (-1,1): d.line([(X*k,(Y+96)*k),((X+a*38)*k,(Y+58)*k),((X+a*38)*k,(Y+22)*k)],fill=(214,140,40,255),width=9*k,joint='curve')
for r,c in ((21,(180,110,20,255)),(17,(255,190,60,255))): d.ellipse(((X-r)*k,(Y+100-r)*k,(X+r)*k,(Y+100+r)*k),fill=c)
d.ellipse(((X-11)*k,(Y+88)*k,(X-1)*k,(Y+98)*k),fill=(255,244,200,255))
Z=[(X+150,6),(X+18,176),(X+92,176),(X+4,Y-6),(X+226,122),(X+142,122),(X+262,6)]      # kilat menyambar ujung tombak
d.polygon([(x*k,y*k) for x,y in Z],fill=(255,206,24,255)); d.polygon([(x*k,y*k) for x,y in ((X+162,22),(X+50,160),(X+116,160),(X+34,Y-44),(X+186,136),(X+118,136),(X+206,22))],fill=(255,242,140,255)); d.line([(x*k,y*k) for x,y in Z+[Z[0]]],fill=(238,132,0,255),width=8*k,joint='curve')
T=T.resize((W,H),Image.LANCZOS); q=p.resize((760,round(760*p.height/p.width)),Image.LANCZOS); T2=Image.new('RGBA',(W,H+140)); T2.alpha_composite(T,(0,0)); T2.alpha_composite(q,(X-380+6,Y+205)); garis(T2,S+'semarang/foto/petir_stiker.png',skala=1.0)
# ---- durian kusam (kawuk) + medali sertifikat
q=np.array(potong('durian_satu')); hsv=cv2.cvtColor(q[...,:3],cv2.COLOR_RGB2HSV).astype('float32'); hsv[...,1]*=.42; hsv[...,2]=np.clip(hsv[...,2]*.86+14,0,255); hsv[...,0]=np.clip(hsv[...,0]-6,0,179); r=cv2.cvtColor(hsv.astype('uint8'),cv2.COLOR_HSV2RGB); D=Image.fromarray(np.dstack([r,q[...,3]])); D=D.resize((620,round(620*D.height/D.width)),Image.LANCZOS)
M=Image.new('RGBA',(340*k,460*k)); d=ImageDraw.Draw(M); cx,cy=170,170
for a,c in ((-1,(196,24,40,255)),(1,(232,48,62,255))): d.polygon([((cx+a*8)*k,(cy+60)*k),((cx+a*92)*k,(cy+40)*k),((cx+a*122)*k,440*k),((cx+a*72)*k,404*k),((cx+a*34)*k,448*k)],fill=c)
P=[(cx+(150 if i%2==0 else 132)*math.cos(math.pi*i/20),cy+(150 if i%2==0 else 132)*math.sin(math.pi*i/20)) for i in range(40)]; d.polygon([(x*k,y*k) for x,y in P],fill=(236,164,20,255))
for r_,c in ((122,(255,206,60,255)),(108,(214,140,10,255)),(102,(255,248,226,255))): d.ellipse(((cx-r_)*k,(cy-r_)*k,(cx+r_)*k,(cy+r_)*k),fill=c)
d.line([((cx-52)*k,(cy+2)*k),((cx-14)*k,(cy+42)*k),((cx+58)*k,(cy-44)*k)],fill=(28,150,70,255),width=26*k,joint='curve')
for x,y in ((cx-52,cy+2),(cx+58,cy-44)): d.ellipse(((x-13)*k,(y-13)*k,(x+13)*k,(y+13)*k),fill=(28,150,70,255))
M=M.resize((340,460),Image.LANCZOS).rotate(-8,expand=True,resample=Image.BICUBIC); C=Image.new('RGBA',(900,900)); C.alpha_composite(D,(30,20)); sh=Image.new('RGBA',M.size,(0,0,0,0)); sh.putalpha(M.getchannel('A').point(lambda v:int(v*.4)).filter(ImageFilter.GaussianBlur(8))); C.alpha_composite(sh,(462,392)); C.alpha_composite(M,(450,378)); garis(C,S+'madiun/foto/kawuk_stiker.png',skala=1.0)
# ---- lori tebu berisi durian
u=potong('durian_satu'); W,H=1000,800; L=Image.new('RGBA',(W*k,H*k)); d=ImageDraw.Draw(L)
def kotak(x0,y0,x1,y1,c,r=8): d.rounded_rectangle((x0*k,y0*k,x1*k,y1*k),r*k,fill=c)
for x in range(20,980,86): kotak(x,742,x+52,770,(120,78,44,255),4); kotak(x,742,x+52,750,(160,108,64,255),4)
kotak(0,722,1000,740,(120,126,136,255),5); kotak(0,722,1000,728,(206,212,220,255),3)
kotak(110,600,890,650,(150,40,30,255)); kotak(110,600,890,616,(214,74,54,255)); 
for x in (250,750):
    for r_,c in ((58,(44,48,56,255)),(46,(104,112,124,255)),(34,(62,68,78,255)),(12,(190,196,204,255))): d.ellipse(((x-r_)*k,(666-r_)*k,(x+r_)*k,(666+r_)*k),fill=c)
kotak(70,618,112,634,(70,74,82,255)); kotak(888,618,930,634,(70,74,82,255))
L=L.resize((W,H),Image.LANCZOS); import random; random.seed(4); O=Image.new('RGBA',(W,H))
for y,n,x0,x1 in ((250,2,400,600),(330,4,290,710),(415,5,215,785),(500,6,185,815)):
    for i in range(n): s=random.uniform(.92,1.08)*190; a=random.uniform(-70,70); t=u.resize((round(s*.8),round(s*.8*u.height/u.width)),Image.LANCZOS).rotate(a,expand=True,resample=Image.BICUBIC); x=x0+(x1-x0)*i/max(1,n-1); O.alpha_composite(t,(int(x-t.width/2),int(y-t.height/2)+random.randint(-8,8)))
O.alpha_composite(L); G=Image.new('RGBA',(W*k,H*k)); d=ImageDraw.Draw(G)
for x in (128,316,500,684,872):
    for i in range(20*k): v=.6+.6*math.exp(-((i/(20*k)-.3)/.22)**2); d.line([((x-10)*k+i,330*k if x in (128,872) else 420*k),((x-10)*k+i,606*k)],fill=tuple(min(255,int(c*v)) for c in (206,60,44))+(255,))
for y in (440,520): kotak(118,y,882,y+16,(176,48,36,255),5); kotak(118,y,882,y+5,(240,110,86,255),3)
O.alpha_composite(G.resize((W,H),Image.LANCZOS)); garis(O,S+'madiun/foto/lori_stiker.png',skala=1.0)
A=Image.new('RGB',(1500,620),'#2b5f8a')
for i,f in enumerate(('semarang/foto/petir','madiun/foto/kawuk','madiun/foto/lori')): t=Image.open(S+f+'_stiker.png'); t.thumbnail((480,600)); A.paste(t,(i*500+8,8),t)
A.save(S+'madiun/qa/benda.jpg',quality=90)
