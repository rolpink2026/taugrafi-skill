"""Suara draf gratis (gTTS) per kalimat: ganti satu kalimat = hanya kalimat itu yang dibuat lagi.  ALAT=<folder taugrafi-video-skill/alat> python3 suara_draf.py   (di folder proyek)
Membaca scenes_vo.json + ucapan.json, menulis vo/<n>_<adegan>.wav dan vo/_potong.json (dipakai ukur_kalimat.py)."""
import sys, json, subprocess, os
sys.path.insert(0, os.environ.get('ALAT') or sys.exit('isi ALAT=<folder taugrafi-video-skill/alat>')); import tts as T
from concurrent.futures import ThreadPoolExecutor
N = json.load(open('scenes_vo.json')); os.makedirs('vo', exist_ok=True)
SISA = dict(ikhtisar=0.2152, kalender=1.9, penutup=.5, jepara=.4, klaten=.4, temanggung=.5, banjarnegara=.4, pekalongan=.4, wonosobo=.4, magelang=.4, rembang=.6)
from gtts import gTTS
import hashlib
KM = json.load(open('ucapan.json')); C = 'vo_kalimat'; os.makedirs(C, exist_ok=True); J = {'?': .42, '.': .34, '!': .38}; P = {}
CEPAT = set(T.kalimat(N[0][1])); TP = 1.43      # pembuka sedikit lebih cepat, biar seperti orang ngobrol
def satu(s):
    f = f"{C}/{hashlib.sha1((s + (str(TP) if s in CEPAT else '')).encode()).hexdigest()[:12]}.wav"
    if not os.path.exists(f):
        gTTS(T.ucap(s, KM), lang='id').save(f + '.mp3'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f + '.mp3', '-ar', '44100', '-ac', '1', '-af', 'silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse,atempo=' + ('%s' % (TP if s in CEPAT else 1.36)), f], check=True)
    return f
semua = [s for _, t in N for s in T.kalimat(t)]
with ThreadPoolExecutor(4) as e: list(e.map(satu, semua))
for n, (k, t) in enumerate(N):
    K = T.kalimat(t); inp, fl, c, Q = [], '', 0, []
    for j, s in enumerate(K): f = satu(s); d = T.dur(f); jd = ({'?': .21, '!': .24}.get(s[-1], .2) if k == 'ikhtisar' else .17 if k == 'kalender' and 1 <= j <= 6 else J.get(s[-1], .3)) if j < len(K) - 1 else SISA.get(k, 0); inp += ['-i', f]; fl += f'[{j}]apad=pad_dur={jd}[a{j}];'; Q.append([round(c, 3), round(c + d, 3)]); c += d + jd
    o = f'vo/{n}_{k}.wav'; subprocess.run(['ffmpeg', '-v', 'error', '-y', *inp, '-filter_complex', fl + ''.join(f'[a{j}]' for j in range(len(K))) + f'concat=n={len(K)}:v=0:a=1[o]', '-map', '[o]', '-ac', '1', '-ar', '44100', '-sample_fmt', 's16', o], check=True); T.normalkan(o, -16.0, 44100); P[k] = Q
json.dump(P, open('vo/_potong.json', 'w')); L = {k: round(P[k][-1][1], 1) for k, _ in N}; print(L, 'jumlah', round(sum(L.values()) + .5 * len(N), 1), 'kata', sum(len(t.split()) for _, t in N))
