"""Foto asli -> h_* (selayar penuh 1296x2304), a_* (kartu), g_* (bulat), tim_* (kartu TIM). python3 -I siap_foto.py"""
from PIL import Image, ImageFilter, ImageEnhance
A='../rjateng/foto/'; F='foto/'
buka=lambda n: Image.open(A+n+'.jpg').convert('RGB')
def potong(im,r,fx=.5,fy=.5,z=1.0):
    W,H=im.size; w=min(W,H*r)/z; h=w/r; x=min(max(0,fx*W-w/2),W-w); y=min(max(0,fy*H-h/2),H-h); return im.crop((round(x),round(y),round(x+w),round(y+h)))
def simpan(im,w,h,out,terang=1.0,warna=1.0):
    s=w/im.width; im=im.resize((w,h),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.5 if s>1 else .8,65 if s>1 else 35,2))
    if terang!=1: im=ImageEnhance.Brightness(im).enhance(terang)
    if warna!=1: im=ImageEnhance.Color(im).enhance(warna)
    im.save(F+out+'.jpg',quality=95); print(f'{out:16s} {round(w/s)} px  x{s:.2f}')
def penuh(n,out,fx,fy=.5,z=1.0,**k): simpan(potong(buka(n),9/16,fx,fy,z),1296,2304,'h_'+out,**k)
def kartu(n,out,fx=.5,fy=.5,z=1.0,cw=960,ch=620,**k): w,h=round((cw-32)*1.12),round((ch-100)*1.12); simpan(potong(buka(n),w/h,fx,fy,z),w,h,'a_'+out,**k)
def bulat(n,out,fx=.5,fy=.5,z=1.0,**k): simpan(potong(buka(n),1,fx,fy,z),420,420,'g_'+out,**k)
def tim(n,out,fx=.5,fy=.5,z=1.0,**k): simpan(potong(buka(n),1216/1120,fx,fy,z),1216,1120,'tim_'+out,**k)
penuh('jepara_1','jepara',.52); kartu('jepara_4','jepara',.5,.5,1.0,terang=1.1); kartu('jepara_5','tarmin',.5,.5,terang=1.12); bulat('jepara_2','jepara',.42,.5,1.1)
penuh('temanggung_1','temanggung',.52); kartu('temanggung_2','temanggung',.42,.45); bulat('temanggung_4','temanggung',.52,.65,1.5)
penuh('banjarnegara_1','banjarnegara',.5,.5,terang=1.18,warna=1.15); kartu('banjarnegara_3','banjarnegara',.5,.5); bulat('banjarnegara_2','banjarnegara',.5,.55,1.3)
penuh('pekalongan_1','pekalongan',.50,.5); penuh('pekalongan_1','mingsri',.475,.80,1.85); kartu('pekalongan_2','pekalongan',.45,.6,1.15); kartu('pekalongan_3','kebun',.6,.5); bulat('pekalongan_1','pekalongan',.47,.78,3.2)
penuh('wonosobo_1','wonosobo',.5); kartu('wonosobo_2','wonosobo',.55,.7,1.1); bulat('wonosobo_2','wonosobo',.6,.8,1.9)
penuh('magelang_5','magelang',.5,.55,terang=1.15); kartu('magelang_1','magelang',.6,.45,1.05); kartu('magelang_3','pikul',.5,.5); bulat('magelang_1','magelang',.38,.6,2.4)
penuh('purbalingga_1','purbalingga',.57,.55,1.25); kartu('purbalingga_3','purbalingga',.45,.45); bulat('purbalingga_2','purbalingga',.25,.35,1.6)
penuh('rembang_2','rembang',.5,.5); kartu('rembang_5','rembang',.45,.6,1.1); kartu('rembang_3','tugu',.5,.5); bulat('rembang_3','rembang',.33,.42,1.1)
tim('jepara_5','petir',.5,.5,terang=1.12); tim('wonosobo_1','sepuas',.55,.62,1.05); tim('banjarnegara_3','lima',.47,.5)
penuh('klaten_3','klaten',.5,.60,1.19,terang=1.35,warna=1.15); kartu('klaten_4','klaten',.5,.5,1.0,860,600); bulat('klaten_2','klaten',.25,.72,1.9)
bulat('tegal_1','tegal',.3,.6,1.5); bulat('banyumas_1','banyumas',.5,.42,1.7); bulat('purworejo_2','purworejo',.45,.5); bulat('kabsemarang_1','kabsemarang',.45,.65,1.4); bulat('karanganyar_1','karanganyar',.48,.6,1.25); bulat('wonogiri_2','wonogiri',.62,.55,1.2)
bulat('pekalongan_2','rogoselo',.30,.66,1.7)
