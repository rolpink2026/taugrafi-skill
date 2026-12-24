#!/bin/bash
V=$1; mkdir -p qa      # jalankan di folder proyek
ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,nb_frames,duration -of compact $V
(ffmpeg -hide_banner -nostats -i $V -vn -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2) &
(ffmpeg -hide_banner -nostats -i $V -an -vf "scale=180:-1,blackdetect=d=0.1:pix_th=0.06,freezedetect=n=0.001:d=0.7" -f null - 2>&1 | grep -E "black_start|freeze_|rror" | head; echo "gambar diperiksa") & wait
rm -f qa/i_*.jpg; for t in 0.05 0.6 1.4 2.2 3.0 3.8 4.6 5.3 5.6 5.9 6.3 6.9; do ffmpeg -v error -ss $t -i $V -frames:v 1 -vf scale=240:-1 -y qa/i_$(printf %05.2f $t).jpg; done
ffmpeg -v error -pattern_type glob -i 'qa/i_*.jpg' -vf tile=6x2 -frames:v 1 -y qa/intro.jpg
