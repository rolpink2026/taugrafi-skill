"""ALAT=<folder taugrafi-video-skill/alat> python3 rakit_citra.py 1.07   (di folder proyek): susun suara final dari potongan per kalimat tanpa merekam ulang: satu tempo untuk semua adegan.
Sama dengan milik Semarang, ditambah SISA (sunyi di ujung adegan supaya kartu dan komentarnya sempat dibaca) dan tidak butuh vo_gratis/."""
import json, os, sys, subprocess
sys.path.insert(0, os.environ.get('ALAT') or sys.exit('isi ALAT=<folder taugrafi-video-skill/alat>')); T_ = float(sys.argv.pop(1)) if len(sys.argv) > 1 else 1.05
import tts as T
SISA = dict(papan=.4, kuning=.5, ega=.3, upin=.3, jawaban=.4, hook=.3)      # nama adegan video ini; ganti sesuai scenes_vo.json
J = {'?': .58, '.': .45, '!': .45}; V = json.load(open('scenes_vo.json')); P = {}; tot = 0
for i, (k, t) in enumerate(V):
    K = T.kalimat(t); inp, fl, c = [], '', 0; P[k] = []
    for j, s in enumerate(K):
        f = f'vo/{i}_{k}_s{j}.wav'; d = T.dur(f) / T_; jd = J.get(s[-1], .35) if j < len(K) - 1 else SISA.get(k, 0); inp += ['-i', f]; fl += f'[{j}]atempo={T_},apad=pad_dur={jd}[a{j}];'; P[k].append([round(c, 3), round(c + d, 3)]); c += d + jd
    fl += ''.join(f'[a{j}]' for j in range(len(K))) + f'concat=n={len(K)}:v=0:a=1[o]'; o = f'vo/{i}_{k}.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *inp, '-filter_complex', fl, '-map', '[o]', '-ac', '1', '-ar', '44100', '-sample_fmt', 's16', o], check=True); T.normalkan(o, -16.0, 44100); d = T.dur(o); tot += d; print(f'{k:10s} {d:5.2f} dtk  {len(t.split()) / d:.2f} kata/dtk')
json.dump(P, open('vo/_potong.json', 'w')); print('jumlah', round(tot, 1))
