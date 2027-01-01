"""Potongan pendek reel rujukan (kendaraan dan tempat, tanpa orang close-up) -> lembar bingkai kartu 868x460. Dipotong di atas subtitle aslinya."""
import subprocess,json,math,sys
from concurrent.futures import ThreadPoolExecutor as T
K={'ka':(7.63,1.80,.53,1.6),'krl':(18.62,1.80,.44,1.9),'kelud1':(20.52,1.80,.53,1.15),'kelud2':(27.35,1.80,.562,1.3),'bus':(31.65,1.83,.50,1.9),'feri1':(37.82,1.80,.37,1.75),'feri2':(45.35,1.20,.36,1.5),'mrt1':(50.33,1.25,.50,1.6),'mrt2':(53.52,.92,.48,2.4),'berth':(59.16,1.80,.52,1.0),'tebrau1':(66.80,.90,.50,2.5),'ets1':(69.65,1.33,.50,1.9),'gerbang':(78.32,.92,.50,2.3),'thai':(81.30,1.78,.50,2.1),'jb':(67.78,1.75,.40,1.15),'wat':(5.05,1.42,.25,1.7)}
IW,IH=868,460; ch=round(720*IH/IW/2)*2
def satu(n):
    a,l,fy,k=K[n]; y=int(min(max(1280*fy-ch/2,0),1280*.712-ch)); N=int(l*k*30)
    vf=f'crop=720:{ch}:0:{y},scale={IW}:{IH}:flags=lanczos,setpts={k}*(PTS-STARTPTS)'+(',minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none' if k!=1 else ',fps=30')+',unsharp=5:5:0.5,eq=saturation=1.10:contrast=1.03'; kol=max(1,round(math.sqrt(N*IH/IW))); bar=math.ceil(N/kol)
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-threads','1','-ss',str(a),'-t',str(l+.1),'-i','../ref_bangkok/ref.mp4','-vf',vf+f',trim=end_frame={N},tile={kol}x{bar}','-frames:v','1','-q:v','3',f'foto/vid_{n}.jpg'],check=True)
    json.dump(dict(lembar=f'foto/vid_{n}.jpg',kolom=kol,baris=bar,n=N-3,fps=30),open(f'foto/vid_{n}.json','w')); return n,N,round(N/30,2)
for r in T(4).map(satu,sys.argv[1:] or K): print(*r,flush=True)
