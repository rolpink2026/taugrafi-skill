#!/usr/bin/env python3
"""Intro cuplikan: ulang potongan paling seru di depan video, gambarnya sama, kalimat & judulnya kalimat pembuka.
Mesin tidak diubah; ini hanya menyusun dua proyek bantu dari proyek utama yang sudah lewat siapkan3d.py.

Pakai:  python3 buat_intro.py <proyek> <wav_intro> --dari 24 --sampai 29.9 --mulai 24.27 \
            --teks "Lagi musim durian!|Ini lima titik pilihan|di Candimulyo, Magelang." --judul "MUSIM DURIAN!"
Hasil:  <proyek>_intro/          -> node render3d.mjs <proyek>_intro --render intro.mp4 --dari 24 --sampai 29.9
        <proyek>_intro/gabung/   -> python3 audio3d.py . = audio utuh (intro + seluruh video)
Lalu sambung intro.mp4 + video utama dengan filter concat ffmpeg, audionya gabung/audio3d.wav.
Pilih --mulai supaya satu potong subtitle tidak melintasi pergantian adegan (skrip akan menolak kalau melintas).
"""
import argparse, copy, json, os, shutil, subprocess
import numpy as np

p = argparse.ArgumentParser(); p.add_argument('proyek'); p.add_argument('wav')
for k in ('dari', 'sampai', 'mulai'): p.add_argument('--' + k, type=float, required=True)
p.add_argument('--teks', required=True); p.add_argument('--judul', required=True)
a = p.parse_args(); P = os.path.abspath(a.proyek.rstrip('/')); I = P + '_intro'; G = a.sampai - a.dari

from faster_whisper import WhisperModel
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', a.wav, '-ar', '16000', '-ac', '1', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
W = [(float(w.start), float(w.end)) for s in WhisperModel('small', device='cpu', compute_type='int8', cpu_threads=3).transcribe(x, language='id', word_timestamps=True)[0] for w in s.words]
potong = [c.split() for c in a.teks.split('|')]; n = sum(map(len, potong))
if len(W) != n: raise SystemExit(f'jumlah kata terdengar {len(W)} != teks {n}; atur ulang --teks atau suaranya')
it = iter(W); sub = [[[k, *(round(a.mulai + v, 3) for v in next(it))] for k in c] for c in potong]

d = json.load(open(P + '/proyek3d.json')); utama = copy.deepcopy(d)
kena = [s for s in d['adegan'] if s['t0'] < a.sampai and s['t1'] > a.dari]
for s in kena: s['sub'] = [c for c in sub if s['t0'] <= c[0][1] < s['t1']]
for s in kena[:-1]:
    if any(c[-1][2] > s['t1'] + .05 for c in s['sub']): raise SystemExit(f"subtitle melintasi batas adegan {s['t1']}; geser --mulai")
kena[0]['judul'] = a.judul
os.makedirs(I + '/gabung/vo', exist_ok=True)
for f in os.listdir(P):
    if f in ('proyek3d.json', 'sfx3d.json', 'audio3d.wav', 'seg3d', 'pratinjau3d') or f.endswith(('.mp4', '.log')) or os.path.lexists(f'{I}/{f}'): continue
    os.symlink(f'{P}/{f}', f'{I}/{f}')
json.dump(d, open(I + '/proyek3d.json', 'w'), ensure_ascii=False)

utama['T'] += G
for s in utama['adegan']: s['t0'] += G; s['t1'] += G
utama['adegan'].insert(0, dict(i=-1, t0=a.mulai - a.dari, t1=G, kartu=None, wav='vo/intro.wav'))
for s in utama['adegan'][1:]: shutil.copy(f"{P}/{s['wav']}", I + '/gabung/vo/')
shutil.copy(a.wav, I + '/gabung/vo/intro.wav'); json.dump(utama, open(I + '/gabung/proyek3d.json', 'w'), ensure_ascii=False)
E = json.load(open(P + '/sfx3d.json'))
E = [dict(e, t=e['t'] - a.dari) for e in E if a.dari <= e['t'] < a.sampai - .05] + [dict(j='hantam', t=.02, v=.6)] + [dict(e, t=e['t'] + G) for e in E]
json.dump(sorted(E, key=lambda e: e['t']), open(I + '/gabung/sfx3d.json', 'w'))
print(f'siap: {I}  ({G:.1f} dtk, {round(G * d["FPS"])} frame)', sub)
