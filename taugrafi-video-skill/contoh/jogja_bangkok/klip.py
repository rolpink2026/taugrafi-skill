"""Potongan reel rujukan, kecepatan asli, 71% bagian atas layar (subtitle aslinya terpotong) -> lembar bingkai 720x904"""
import subprocess,json,math,sys
from concurrent.futures import ThreadPoolExecutor as T
K={'papan':(6.58,.90),'ka':(7.60,1.80),'plat':(10.43,.88),'peron':(11.40,.88),'krl1':(13.34,1.70),'krl2':(18.62,1.78),'kelud1':(20.52,1.78),'kelud2':(27.34,1.78),'ets':(69.65,1.30),'thai':(81.32,1.74),'wat':(5.04,1.44),'hall':(12.38,.88),'cerobong':(22.42,.90),'halte':(29.28,1.28),'bus':(31.68,1.78),'busdalam':(33.60,.85),'feri':(37.82,1.78),'ferikursi':(41.56,1.16),'pelabuhan':(45.30,1.22),'mrt':(50.34,1.22),'mrtperon':(55.50,1.72),'wdl':(53.53,.88),'berth':(59.18,1.74),'tebrau':(66.82,.86),'tebraukursi':(62.96,.88),'etskursi':(71.10,1.22),'ets2':(74.44,.88),'pbperon':(77.44,.82),'gerbang':(78.34,.88),'rel':(91.72,.86),'bkkperon':(92.70,.80),'bangsue':(93.64,.82),'wat2':(94.60,1.60),'wastafel':(86.97,.84)}
def satu(n):
    a,l=K[n]; N=round(l*30); kol=max(1,round(math.sqrt(N*904/720))); bar=math.ceil(N/kol)
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-threads','1','-ss',str(a),'-t',str(l+.1),'-i','../ref_bangkok/ref.mp4','-vf',f'crop=720:904:0:0,fps=30,hqdn3d=1:1:2:2,unsharp=5:5:0.7,eq=saturation=1.10:contrast=1.04,trim=end_frame={N},tile={kol}x{bar}','-frames:v','1','-q:v','3',f'foto/vid_{n}.jpg'],check=True)
    json.dump(dict(lembar=f'foto/vid_{n}.jpg',kolom=kol,baris=bar,n=N,fps=30),open(f'foto/vid_{n}.json','w')); return n,N
print(list(T(4).map(satu,sys.argv[1:] or K)))
