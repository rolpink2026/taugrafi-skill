"""ALAT=<alat> python3 dengar.py (di folder proyek): transkripsi balik tiap kalimat final tanpa diberi tahu naskahnya. N = naskah, D = yang terdengar"""
import json,os,sys,subprocess,numpy as np
sys.path.insert(0,os.environ.get('ALAT') or sys.exit('isi ALAT=<folder taugrafi-video-skill/alat>'))
from tts import kalimat
from faster_whisper import WhisperModel
from concurrent.futures import ThreadPoolExecutor
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=2,num_workers=2)
V=json.load(open('scenes_vo.json')); L=[(f'vo/{i}_{k}_s{j}.wav',s) for i,(k,t) in enumerate(V) for j,s in enumerate(kalimat(t))]
def f(x):
    p=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',x[0],'-f','f32le','-ac','1','-ar','16000','-']),np.float32)
    g,_=m.transcribe(np.concatenate([np.zeros(4800,np.float32),p,np.zeros(8000,np.float32)]),language='id',beam_size=5); return x[1],' '.join(q.text.strip() for q in g)
with ThreadPoolExecutor(2) as e:
    for a,b in e.map(f,L): print('N',a,'\nD',b)
