#!/bin/bash
# render draf bertahap (2 pekerja, memori ±5 GB masing-masing), suara, gabung, periksa. Aman dijalankan ulang.
cd "$(dirname "$(readlink -f "$0")")" || exit 1; S=${SK:?isi SK=.../taugrafi-video-skill/alat}/sangar; K=${1:-durian_wonogiri_final.mp4}
BAGIAN=${BAGIAN:-bagian1} bash "$S/render_bertahap.sh" . utama1.mp4 11 3 || { echo GAGAL; exit 1; }
python3 - <<'P'
import json; S=json.load(open('sfx3d.json')); M=json.load(open('storyboard.json'))['3d']['mendarat_t']
for s in S:
    if s['j']=='menukik' and s['t']<.1: s['t']=round(M-1.5,2)      # desing terjun ikut waktu terjunnya, bukan saat foto masih tampil
json.dump(S,open('sfx3d.json','w')); print('efek',len(S))
P
python3 "$S/audio3d.py" . | tail -1; ffmpeg -v error -y -i utama1.mp4 -i audio3d.wav -map 0:v -map 1:a -vf "$(python3 "$S/../tanda_air.py" --saring --proyek proyek3d.json)" -c:v libx264 -preset medium -crf 20 -maxrate 20M -bufsize 40M -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart "$K"; [ -f periksa.sh ] && bash periksa.sh "$K"; echo SEMUA_TAMAT
