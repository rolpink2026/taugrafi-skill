import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter,binary_erosion,binary_fill_holes
W,H=1080,1920; r=lambda f: np.asarray(Image.open(f).convert('RGB'),np.float32)/255; c1,e1,e2=r('c1.jpg'),r('e1.jpg'),r('e2.jpg'); m=np.asarray(Image.open('topeng0.png'))>127; Y,X=np.mgrid[:H,:W].astype(np.float32); e2=e2.copy(); t=(np.hypot((X-814)/15,(Y-597)/12)<1); e2[t]=[.60,.42,.25]
el=lambda cx,cy,a,b: ((X-cx)/a)**2+((Y-cy)/b)**2<1; m&=(Y<1075)|el(277,928,262,272)|el(822,933,266,268); m=binary_fill_holes(m); M=gaussian_filter(m.astype(np.float32),.9)[...,None]
lum=lambda a: (a*[.299,.587,.114]).sum(-1,keepdims=True)
def sat(a,s): l=lum(a); return np.clip(l+(a-l)*s,0,1)
def ramp(st): y=Y[:,0]/H; return np.stack([np.interp(y,[p for p,_ in st],[int(c[k:k+2],16)/255 for _,c in st]) for k in (1,3,5)],-1)[:,None,:]
scr=lambda a,b: 1-(1-a)*(1-np.clip(b,0,1))
# latar: langit senja + kota dingin
langit=np.clip((670-Y)/70,0,1)[...,None]; gunung=lum(e1)<.52; L=langit*(1-gaussian_filter((gunung[...,0]&(Y>520)).astype(np.float32),1.5))[...,None]
senja=ramp([(0,'#0b1440'),(.13,'#24307e'),(.23,'#7a3f8f'),(.295,'#e8653f'),(.345,'#ffb347'),(.40,'#ffd98a'),(1,'#ffd98a')])*np.ones((H,W,1)); aw=lum(e1); senja=np.clip(senja*(.86+.5*(gaussian_filter(aw[...,0],3)[...,None]-.6)),0,1)
kota=sat(e1,1.05)*ramp([(0,'#ffb27a'),(.36,'#ffb27a'),(.44,'#b08aa6'),(.56,'#8a86c0'),(1,'#4a5596')]); kabut=np.exp(-((Y-690)/75)**2)[...,None]*.55; kota=kota*(1-kabut)+np.array([1,.66,.36])*kabut
bg=senja*L+kota*(1-L); bg=scr(bg,np.clip(c1-e2,0,1)*np.array([1.25,1.0,.45]))
d=np.hypot((X-540)/1.0,(Y-880)/1.05); bg=scr(bg,(np.exp(-(d/430)**2)*.36)[...,None]*np.array([1,.72,.28]))
a=np.arctan2(Y-900,X-540); g=np.random.default_rng(5); ray=sum(np.clip(np.cos(a*k+p),0,1)**3*w for k,p,w in ((9,.4,.5),(14,2.1,.35),(23,4.0,.25))); bg=scr(bg,(ray*np.clip(1-d/1000,0,1)**1.3*np.clip((1250-Y)/300,0,1)*.40)[...,None]*np.array([1,.80,.45]))
# durian
f=e2.copy(); l=lum(f); kiri=(X<548)[...,None]; dag=(np.clip((f.max(-1)-f.min(-1))*3.2-.55,0,1)*(f[...,0]>f[...,2]+.22))[...,None]
f=np.clip((f-.5)*1.14+.485,0,1); f=np.where(kiri,sat(f,1.42)*np.array([1.03,.97,.80]),sat(f,.80)*np.array([.93,.94,.98])); f=np.clip(f*(.985-.10*np.clip((Y-1000)/200,0,1)[...,None]),0,1)
tepi=np.clip(gaussian_filter(m.astype(np.float32),1)-gaussian_filter(binary_erosion(m,iterations=7).astype(np.float32),5),0,1)[...,None]; f=scr(f,tepi*np.array([1,.86,.42])*.55)
pendar=np.clip(gaussian_filter(m.astype(np.float32),20)*1.5-.05,0,1)[...,None]*(1-M); bg=scr(bg,pendar*np.array([1,.80,.30])*.80*np.clip((1050-Y)/70,0,1)[...,None])
n=np.clip((e1.min(-1)-.62)*7,0,1)*((X>500)&(X<576)&(Y>758)&(Y<1050)&(np.abs(X-538)<np.interp(Y,[758,775,990,1030,1050],[14,16,20,34,48])))+np.clip((e1[...,0]-e1[...,2]-.18)*6,0,1)*((np.abs(X-538)<13)&(Y>712)&(Y<770)); n=gaussian_filter(n.astype(np.float32),.8)[...,None]; pj=np.clip(gaussian_filter(n[...,0],9)*2.2,0,1)[...,None]
bg=bg*(1-pj*.30); bg=bg*(1-n)+np.clip(sat(e1,1.3)*np.array([1.12,1.04,.92]),0,1)*n      # Monas tetap tegas di celah
o=bg*(1-M)+f*M; o=o*(1-np.clip((Y-1240)/520,0,1)[...,None]*.80)
Image.fromarray((np.clip(o,0,1)*255).astype(np.uint8)).save('plat.png')
