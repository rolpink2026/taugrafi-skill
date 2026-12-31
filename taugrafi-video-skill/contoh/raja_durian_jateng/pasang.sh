#!/bin/bash
# pasang.sh suara        -> audio3d.wav + ta.txt (saringan tanda air)
# pasang.sh sandi masuk.mp4 keluar.mp4 [-t detik]
export M=${ALAT:?isi ALAT=<folder taugrafi-video-skill/alat>}
if [ "$1" = suara ]; then
python3 - <<'E'
import json
S=json.load(open('sfx3d.json'))
for s in S:
    if s['t']<1.05: s['v']=round(s['v']*.4,3)       # kata pertama "Loh" jangan ketutup efek
json.dump(S,open('sfx3d.json','w'))
E
python3 kecilkan.py | tail -1; python3 $M/sangar/audio3d.py . | tail -1 | cut -c1-120
python3 - <<'E'
import json
from PIL import Image
D=json.load(open('proyek3d.json'))
for a in D['adegan']:
    for p in list(a.get('popup') or []):
        if p['jenis']=='poster' and p.get('sinar') is False:
            for q in p['gambar_isi']:
                i=Image.open(q['gambar']).size
                J=q.get('jalur') or [dict(t=0,x=q['x'],y=q['y'],s=1)]
                for k,j in enumerate(J):
                    w=q['lebar']*j.get('s',1); t=p['t']+j['t']; t2=p['t']+(J[k+1]['t'] if k+1<len(J) else p['durasi'])
                    a['popup'].append(dict(jenis='susun',t=round(t-.4,2),durasi=round(t2-t+.4,2),isi=[dict(t=round(t-.4,2),x=540+j['x'],y=p['y']+j['y'],w=w,h=w*i[1]/i[0])]))
json.dump(D,open('proyek_ta.json','w'))
E
python3 $M/tanda_air.py --saring --proyek proyek_ta.json > ta.txt; wc -c ta.txt
else shift; I=$1; O=$2; shift 2
ffmpeg -v error -y -i "$I" -i audio3d.wav -map 0:v -map 1:a -vf "$(cat ta.txt)" -c:v libx264 -preset fast -crf 20 -maxrate 7M -bufsize 14M -pix_fmt yuv420p -c:a aac -b:a 192k -shortest "$@" -movflags +faststart "$O" && echo jadi "$O"; fi
