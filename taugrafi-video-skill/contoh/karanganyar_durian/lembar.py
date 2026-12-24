"""lembar kontak dari video: python3 lembar.py video.mp4 keluar.jpg t0 t1 jumlah [kolom]"""
import subprocess,sys
from PIL import Image,ImageDraw
from concurrent.futures import ThreadPoolExecutor
v,o,a,b,n=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),int(sys.argv[5]); k=int(sys.argv[6]) if len(sys.argv)>6 else 12; W,H=196,349
T=[a+(b-a)*i/(n-1) for i in range(n)]
def f(t): return subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.3f}','-i',v,'-frames:v','1','-vf',f'scale={W-4}:{H-4}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
with ThreadPoolExecutor(3) as e: R=list(e.map(f,T))
S=Image.new('RGB',(k*W,-(-n//k)*(H+14)),'#111'); d=ImageDraw.Draw(S)
for i,(t,r) in enumerate(zip(T,R)):
    x,y=i%k*W,i//k*(H+14)
    if len(r)==(W-4)*(H-4)*3: S.paste(Image.frombytes('RGB',(W-4,H-4),r),(x,y+13))
    d.text((x+2,y+1),f'{t:.1f}',fill='#fff')
S.save(o,quality=88); print(S.size)
