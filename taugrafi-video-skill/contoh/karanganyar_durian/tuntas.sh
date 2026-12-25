#!/bin/bash
# tuntas.sh <folder> <nama_keluaran>: render bertahap -> efek -> suara -> tanda air -> periksa -> lembar -> versi ringan. Aman diulang.
A=${KERJA:-$PWD}; P=$A/$1; K=$2; S=${SK:?isi SK=/path/taugrafi-video-skill/alat}; D=$(cd "$(dirname "$0")" && pwd); cd "$P" || exit 1; mkdir -p qa
BAGIAN=${BAGIAN:-bagian1} bash "$S/sangar/render_bertahap.sh" . utama1.mp4 11 3 || { echo GAGAL; exit 1; }
python3 - <<'Q'
import json; S=json.load(open('sfx3d.json')); M=json.load(open('storyboard.json'))['3d']['mendarat_t']
for s in S:
    if s['j']=='menukik' and s['t']<.1: s['t']=round(M-1.5,2)
json.dump(S,open('sfx3d.json','w')); print('efek',len(S))
Q
python3 "$D/kecilkan.py"; python3 "$S/sangar/audio3d.py" . | tail -1
ffmpeg -v error -y -i utama1.mp4 -i audio3d.wav -map 0:v -map 1:a -vf "$(python3 "$S/tanda_air.py" --saring --proyek proyek3d.json)" -c:v libx264 -preset medium -crf 20 -maxrate 20M -bufsize 40M -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart $K.mp4 || { echo GAGAL; exit 1; }
bash "$D/periksa.sh" "$K.mp4"; T=$(python3 -c "import json;print(json.load(open('proyek3d.json'))['T'])"); H=$(python3 -c "print($T/2)")
python3 "$D/lembar.py" "$K.mp4" qa/akhir_a.jpg 0.3 $H 48 12; python3 "$D/lembar.py" "$K.mp4" qa/akhir_b.jpg $H $(python3 -c "print($T-.2)") 48 12; echo "SEMUA_TAMAT $1 $(date +%T)"
ffmpeg -v error -y -i $K.mp4 -vf scale=720:1280 -c:v libx264 -preset fast -crf 24 -maxrate 4M -bufsize 8M -pix_fmt yuv420p -c:a copy -movflags +faststart ${K}_ringan.mp4; echo "RINGAN_TAMAT $1"
