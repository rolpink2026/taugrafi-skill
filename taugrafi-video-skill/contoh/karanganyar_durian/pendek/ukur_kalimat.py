"""ukur waktu kata per kalimat (bukan per adegan) lalu bandingkan dengan proyek3d.json; --pakai k1,k2 menulis hasilnya ke vo/_kata_simpan.json"""
import json,re,sys,subprocess,difflib,hashlib,numpy as np
from faster_whisper import WhisperModel
from concurrent.futures import ThreadPoolExecutor
S=json.load(open('scenes_vo.json')); POT=json.load(open('vo/_potong.json')); m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=2,num_workers=2)
N=lambda w:re.sub(r'[^0-9a-z]','',w.lower()); K=lambda t:[x.strip() for x in re.findall(r'[^.?!]+[.?!]*',t) if x.strip()]
hanya=sys.argv[sys.argv.index('--pakai')+1].split(',') if '--pakai' in sys.argv else [k for k,_ in S]
def satu(ik):
    i,(k,t)=ik; pcm=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',f'vo/{i}_{k}.wav','-f','f32le','-ac','1','-ar','16000','-']),np.float32); H=[]
    for (a,b),s in zip(POT[k],K(t)):
        a0=max(0,a-.05); x=pcm[int(a0*16000):int((b+.12)*16000)]; x=np.concatenate([np.zeros(4800,np.float32),x,np.zeros(8000,np.float32)]); a0-=.3
        g,_=m.transcribe(x,language='id',word_timestamps=True,beam_size=5,initial_prompt=s); R=[(w.word.strip(),w.start+a0,w.end+a0) for q in g for w in (q.words or [])]
        T=s.split(); tm=[None]*len(T)
        for z in difflib.SequenceMatcher(None,[N(w) for w in T],[N(r[0]) for r in R],autojunk=False).get_matching_blocks():
            for q in range(z.size): tm[z.a+q]=(R[z.b+q][1],R[z.b+q][2])
        n=len(T); u=0
        while u<n:
            if tm[u] is not None: u+=1; continue
            j=u
            while j<n and tm[j] is None: j+=1
            p=tm[u-1][1] if u else a; q=tm[j][0] if j<n else b; L=sum(len(T[c])+1 for c in range(u,j)); c0=0
            for c in range(u,j): y0=p+(q-p)*c0/L; c0+=len(T[c])+1; tm[c]=(y0,p+(q-p)*c0/L)
            u=j
        H+=[[w,round(max(a,min(b,p)),3),round(max(a+.06,min(b,q)),3)] for w,(p,q) in zip(T,tm)]
    return i,k,t,H
with ThreadPoolExecutor(2) as ex: R=list(ex.map(satu,[(i,s) for i,s in enumerate(S) if s[0] in hanya]))
D=json.load(open('proyek3d.json'))['adegan']; C=json.load(open('vo/_kata_simpan.json'))
for i,k,t,H in R:
    A=D[i]; B=[(w,x-A['t0']) for w,x,y in A['kata']]; J=[(w,round(x,2),round(p,2)) for (w,x),(_,p,_q) in zip(B,H) if abs(x-p)>.3]
    print(k,'beda >0,3 dtk:',J)
    if '--pakai' in sys.argv: C[hashlib.sha1(open(f'vo/{i}_{k}.wav','rb').read()+t.encode()).hexdigest()]=H; print('  dipakai',[(w,round(p,2)) for w,p,_ in H])
json.dump(C,open('vo/_kata_simpan.json','w'),ensure_ascii=False)
