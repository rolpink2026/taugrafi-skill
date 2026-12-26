#!/bin/bash
# susun ulang storyboard memakai waktu kata terukur, lalu siapkan proyek
# ALAT=<folder taugrafi-video-skill/alat> bash ulang.sh   (dijalankan di folder proyek)
python3 - <<'P'
import json,hashlib,os
d=json.load(open('proyek3d.json')); K={}; C={}
for a in d['adegan']:
    K[str(a['i'])]=[[w,round(x-a['t0'],3)] for w,x,y in a['kata']]
    if os.path.getmtime(a['wav'])>os.path.getmtime('proyek3d.json'): print('rekaman baru, waktu katanya tidak disimpan:',a['wav']); continue      # kalau disimpan, subtitle ikut suara lama
    C[hashlib.sha1(open(a['wav'],'rb').read()+a['vo'].encode()).hexdigest()]=[[w,round(x-a['t0'],3),round(y-a['t0'],3)] for w,x,y in a['kata']]
json.dump(K,open('kata.json','w'),ensure_ascii=False); json.dump(C,open('vo/_kata_simpan.json','w'),ensure_ascii=False)
P
python3 buat_storyboard.py && python3 ${ALAT:?isi ALAT}/sangar/siapkan3d.py storyboard.json > siapkan.log 2>&1; grep -E "peringatan|siap:|Error" siapkan.log
