"""Thumbnail: bumi dan rutenya (alas.py), kereta asli di Jogja dipotong tangan jadi stiker. Foto: Rizal Febri, Wikimedia Commons, CC BY-SA 4.0."""
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont
import numpy as np, sys
OUT=sys.argv[1]
P=[(67,442),(74,430),(100,405),(130,383),(165,360),(195,345),(230,325),(270,304),(320,275),(355,250),(385,231),(420,209),(452,194),(470,181),(500,167),(531,150),(535,134),(560,117),(597,97),(613,81),(631,71),(649,52),(700,48),(840,47),(855,57),(861,71),(882,77),(912,91),(938,108),(953,127),(966,162),(979,195),(989,240),(993,300),(996,400),(996,455),(992,560),(984,571),(968,577),(967,621),(914,624),(910,660),(870,662),(760,665),(671,664),(667,648),(640,634),(600,630),(560,628),(500,612),(440,596),(392,580),(330,566),(250,546),(218,536),(172,531),(130,531),(100,528),(70,522)]
im=Image.open('potong.png').convert('RGB'); S=4; m=Image.new('L',(im.width*S,im.height*S)); ImageDraw.Draw(m).polygon([(x*S,y*S) for x,y in P],fill=255); m=m.resize(im.size,Image.LANCZOS)
im=ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.08)).enhance(1.22)
k=float(sys.argv[2]) if len(sys.argv)>2 else .9; X=int(sys.argv[3]) if len(sys.argv)>3 else 120; Y=int(sys.argv[4]) if len(sys.argv)>4 else 880
w,h=int(im.width*k),int(im.height*k); im=im.resize((w,h),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,60,2)); m=m.resize((w,h),Image.LANCZOS)
A=Image.open('alas.jpg').convert('RGB'); tb=A.crop((1020,682,1080,752)).resize((60,90)); tm=Image.new('L',(60,90),0); ImageDraw.Draw(tm).rectangle([14,12,60,78],fill=255); A.paste(tb,(1020,742),tm.filter(ImageFilter.GaussianBlur(6)));      # ujung petak peta yang kosong di tepi kanan
kv=Image.new('L',A.size); kv.paste(m,(X,Y)); g=kv
for _ in range(6): g=g.filter(ImageFilter.MaxFilter(5))      # garis putih di sekelilingnya
g=g.filter(ImageFilter.GaussianBlur(1.2)); by=Image.new('L',A.size); by.paste(g,(0,14)); by=by.filter(ImageFilter.GaussianBlur(16)).point(lambda v:int(v*.75))
A.paste((2,10,28),(0,0),by); A.paste((255,255,255),(0,0),g); K=Image.new('RGB',A.size); K.paste(im,(X,Y)); A.paste(K,(0,0),kv)
a=np.asarray(A,float); y=np.arange(a.shape[0])[:,None,None]; q=np.clip((y-1735)/120,0,1); q=q*q*(3-2*q); a=a*(1-q)+np.array([6,18,44])*q; A=Image.fromarray(a.astype('uint8'))
d=ImageDraw.Draw(A); d.text((540,1790),'Foto kereta: Rizal Febri / Wikimedia Commons, CC BY-SA 4.0',font=ImageFont.truetype('../bangkok/fonts/Poppins-SemiBold.ttf',20),fill=(150,170,200),anchor='mm')
A.save(OUT,quality=94); A.resize((540,960)).save('kecil.jpg'); A.resize((180,320)).save('mini.jpg')
