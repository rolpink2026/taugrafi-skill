# potong tegak 9:16 di sekitar fokus, perbesar halus (Lanczos bertahap) + pertajam ringan -> siap selayar penuh
import sys
from PIL import Image, ImageFilter
def siap(src,fx,fy,out,z=1.0):
    im=Image.open(src).convert('RGB'); W,H=im.size; cw=min(W,H*9/16)/z; ch=cw*16/9; x=min(max(0,fx*W-cw/2),W-cw); y=min(max(0,fy*H-ch/2),H-ch)
    c=im.crop((round(x),round(y),round(x+cw),round(y+ch))); s=1296/c.width
    if s>1: c=c.filter(ImageFilter.UnsharpMask(1.0,55,2))
    c=c.resize((1296,2304),Image.LANCZOS)
    if s>1: c=c.filter(ImageFilter.UnsharpMask(1.6,60,2))
    c.save(out,quality=95); return round(cw)
if __name__=='__main__':
    G='ganti/'; J='mentah/jatinom/'
    L=[(G+'festival/festival2025_gunungan_durian_tegak.jpg',.45,.5,'c1'),(J+'randulanang_lapak_pickup.jpg',.6,.5,'c2'),(J+'randulanang_petani_panjat.jpg',.55,.5,'c3'),(G+'lapak/1_candimulyo_tumpukan_beritamagelang2023.jpg',.34,.6,'c4'),(G+'ponggok/ponggok_ikan_kompas.jpg',.205,.5,'c5')]
    S=Image.new('RGB',(5*540,960))
    for i,(f,x,y,o) in enumerate(L): print(o,siap(f,x,y,G+o+'.jpg')); S.paste(Image.open(G+o+'.jpg').resize((540,960),Image.LANCZOS),(i*540,0))
    S.save(G+'layar.jpg',quality=92)
    T=Image.new('RGB',(5*500,700))
    for i,(_,_,_,o) in enumerate(L): T.paste(Image.open(G+o+'.jpg').resize((1080,1920),Image.LANCZOS).crop((290,900,790,1600)),(i*500,0))
    T.save(G+'persis.jpg',quality=93)
