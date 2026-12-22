"""Siapkan foto untuk `layar` (selayar penuh): python3 siapfoto.py asal.jpg fokus_x fokus_y hasil.jpg
Mencetak lebar potongan tegaknya; di bawah 600 px = cari foto lain."""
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
    a=sys.argv; print('lebar potong tegak',siap(a[1],float(a[2]),float(a[3]),a[4]),'px')
