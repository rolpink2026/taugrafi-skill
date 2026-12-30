"""Potong foto asli untuk kartu (sisi foto = lebar kartu - 32, tinggi kartu - 100) dan foto bundar penutup. python3 -I siap_foto.py"""
from PIL import Image, ImageFilter, ImageEnhance
A='asli/'; F='foto/'
def buka(n): return Image.open(A+n+'.img').convert('RGB')
def potong(im,rasio,fx=.5,fy=.5,z=1.0):
    W,H=im.size; w=min(W,H*rasio)/z; h=w/rasio; x=min(max(0,fx*W-w/2),W-w); y=min(max(0,fy*H-h/2),H-h); return im.crop((round(x),round(y),round(x+w),round(y+h)))
def simpan(im,w,h,out,cerah=1.0):
    s=w/im.width; im=im.resize((w,h),Image.LANCZOS)
    im=im.filter(ImageFilter.UnsharpMask(1.4 if s>1 else .8,70 if s>1 else 35,2))
    if cerah!=1: im=ImageEnhance.Brightness(im).enhance(cerah)
    im.save(F+out+'.jpg',quality=95); print(f'{out:12s} dari {round(w/s)} px -> {w}x{h}  melar {s:.2f}x')
def kartu(n,out,cw,ch,fx=.5,fy=.5,z=1.0,kotak=None,cerah=1.0):
    im=buka(n); im=im.crop(kotak) if kotak else im; w,h=round((cw-32)*1.12),round((ch-100)*1.12); simpan(potong(im,w/h,fx,fy,z),w,h,out,cerah)
kartu('majalengka_0_3','a_pohon',960,620,.36,.5,cerah=1.05)
kartu('majalengka_2_2','a_perwira',960,620,.52,.5,1.08,cerah=1.18)
kartu('dua/cianjur_2_2','a_leuwikoja',780,620,.5,.62)
kartu('polos_cian_a_0','a_cianjur',960,620)
kartu('subang_1_2','a_bunihayu',960,620,.5,.44)
kartu('polos_sub_a_3','a_gantung',960,620,.5,.5)
kartu('tasik_0_0','a_salopa',720,620,.5,.5,kotak=(60,2,560,411))
kartu('tasik_1_0','a_layung',960,620,.5,.55,cerah=1.12)
kartu('polos_ciamis_a_0','a_kalijaya',960,620)
kartu('polos_ciamis_b_0','a_festival',960,620,.5,.45,kotak=(250,190,1024,768))
kartu('polos_pang_a_3','a_bangunkarya',960,620)
kartu('polos_pang_b_0','a_fosil',660,620,.5,.55,kotak=(0,0,508,578))
kartu('dua/sukabumi_0_0','a_cikakak',960,620,.5,.55)
kartu('dua/sukabumi_1_0','a_belah',900,600,.55,.5)
kartu('dua/bogor_0_1','a_karacak',900,620,.52,.5)
kartu('dua/pangandaran_0_0','a_pikul',820,620,.38,.45,1.1,cerah=1.1)
simpan(buka('bogor_1_10'),1300,968,'a_cengal')
for n,out,fx,fy,z in (('tasik_1_0','g_layung',.62,.45,1.15),('polos_ciamis_a_3','g_ciamis',.42,.55,1.1),('majalengka_2_2','g_perwira',.55,.5,1.05),('bogor_1_12','g_cengal',.42,.5,1.1),('dua/sukabumi_1_0','g_sukabumi',.68,.5,1.0),('polos_cian_a_0','g_cianjur',.62,.6,1.2),('polos_sub_a_3','g_subang',.55,.5,1.1)): simpan(potong(buka(n),1,fx,fy,z),420,420,out,1.08)
simpan(potong(buka('tasik_0_0').crop((60,2,560,411)),1,.45,.6,1.05),420,420,'g_salopa',1.05)
simpan(potong(buka('polos_pang_a_0'),1,.42,.5,1.05),420,420,'g_pangandaran',1.08)
simpan(potong(buka('bogor_1_5'),1,.5,.5,1.5),420,420,'g_bogor',1.05)
