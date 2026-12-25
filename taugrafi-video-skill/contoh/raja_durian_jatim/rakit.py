"""rakit ulang suara dari potongan per kalimat (tidak merekam ulang): jeda di dalam kalimat > MAKS dirapatkan jadi SISA, lalu tempo per adegan.
python3 rakit.py [--tulis]   (tanpa --tulis cuma menghitung)"""
import json,re,subprocess,sys,wave,os
import numpy as np
_a=sys.argv; sys.argv=sys.argv[:1]
os.environ.setdefault('PROJECT',os.getcwd()); sys.path.insert(0,os.environ.get('SK','../../../alat')); import tts as T; sys.argv=_a
MAKS,SISA,AMBANG=.20,.15,-36.0; EKOR={'penutup':1.5,'ikhtisar':.55}; JD={'?':.36,'.':.28,'!':.28}; TEMPO=json.load(open('tempo.json')) if os.path.exists('tempo.json') else {}
K=lambda t:[x.strip() for x in re.findall(r"[^.?!]+[.?!]*",t) if x.strip()]
def baca(f):
    w=wave.open(f); sr=w.getframerate(); return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768,sr
def rapat(x,sr):
    h=int(.01*sr); n=len(x)//h; e=np.array([np.sqrt((x[i*h:(i+1)*h]**2).mean()+1e-12) for i in range(n)]); ref=np.percentile(e,95); diam=20*np.log10(e/ref)<AMBANG+6
    out=[];i=0;last=0;f=int(.008*sr);cut=0
    while i<n:
        if diam[i]:
            j=i
            while j<n and diam[j]: j+=1
            d=(j-i)*.01
            if d>MAKS and i>0 and j<n:
                a=i*h+int(SISA/2*sr); b=j*h-int(SISA/2*sr); out.append((last,a)); last=b; cut+=(b-a)/sr
            i=j
        else: i+=1
    out.append((last,len(x))); y=x[out[0][0]:out[0][1]].copy()
    for a,b in out[1:]:
        s=x[a:b].copy(); r=np.linspace(0,1,f); y[-f:]=y[-f:]*(1-r)+s[:f]*r; y=np.concatenate([y,s[f:]])
    return y,cut
S=json.load(open('scenes_vo.json')); D=json.load(open('draf_durasi.json')); tot=0; td=0; POT={}
for i,(k,t) in enumerate(S):
    ks=K(t); P=[];c=0
    for j,s in enumerate(ks):
        x,sr=baca(f'vo/{i}_{k}_s{j}.wav'); y,q=rapat(x,sr); c+=q; P.append(y)
        if j<len(ks)-1: P.append(np.zeros(int(JD[s[-1]]*sr),np.float32))
    f=TEMPO.get(k,TEMPO.get('*',1.0)); c0=0; POT[k]=[]
    for q_ in P: POT[k].append([round(c0/sr/f,3),round((c0+len(q_))/sr/f,3)]); c0+=len(q_)
    POT[k]=POT[k][::2]
    y=np.concatenate(P); f=TEMPO.get(k,TEMPO.get('*',1.0)); d=len(y)/sr/f; tot+=d; td+=D[k]
    print(f"{k:10s} asli {sum(len(baca(f'vo/{i}_{k}_s{j}.wav')[0]) for j in range(len(ks)))/sr:5.2f}  jeda dibuang {c:4.2f}  hasil {d:5.2f}  draf {D[k]:5.2f}  tempo {f:.2f}  {len(t.split())/d:.2f} kata/dtk")
    if '--tulis' in sys.argv:
        w=wave.open('vo/_t.wav','w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes()); w.close()
        o=f'vo/{i}_{k}.wav'; subprocess.run(['ffmpeg','-v','error','-y','-i','vo/_t.wav','-af',f'atempo={f}','-ac','1','-ar',str(sr),'-sample_fmt','s16',o],check=True); T.normalkan(o,-16.0,sr)
        if k in EKOR: subprocess.run(['ffmpeg','-v','error','-y','-i',o,'-af',f'apad=pad_dur={EKOR[k]}','-sample_fmt','s16','vo/_t.wav'],check=True); os.replace('vo/_t.wav',o)
os.path.exists('vo/_t.wav') and os.remove('vo/_t.wav')
print(f'jumlah {tot:.1f}  draf {td:.1f}')
json.dump(POT,open('vo/_potong.json','w'))
