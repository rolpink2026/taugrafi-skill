#!/bin/bash
# ganti 60 frame pertama dengan render tanpa subtitle yang menimpa judul, lalu susun ulang file final
# Pakai (di folder proyek): AWAL=/dev/shm/awal BAGIAN=bagian bash sambung_awal.sh keluar.mp4   (AWAL berisi a.mp4, 60 frame)
export A=${AWAL:-/dev/shm/awal} B=${BAGIAN:-bagian}; F=${1:?isi nama berkas keluar}
[ "$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 $A/a.mp4)" = 60 ] || { echo "potongan awal belum 60 frame"; exit 1; }
ffmpeg -v error -y -i $A/a.mp4 -i $B/b_000_00000_00330.mp4 -filter_complex "[1:v]trim=start_frame=60,setpts=PTS-STARTPTS[b];[0:v][b]concat=n=2:v=1[v]" -map "[v]" -r 30 -c:v libx264 -preset fast -crf 13 -pix_fmt yuv420p $A/b0.mp4 || exit 1
python3 - <<'P'
import os; A,B=os.environ['A'],os.environ['B']
L=open(B+'/daftar.txt').read().split('\n'); L=[l for l in L if l]
o=["file '%s/b0.mp4'"%A]+["file '%s/%s'"%(os.path.abspath(B),l.split("'")[1]) for l in L[1:]]
open(A+'/daftar.txt','w').write('\n'.join(o)+'\n')
P
ffmpeg -v error -y -f concat -safe 0 -i $A/daftar.txt -i audio3d.wav -map 0:v -map 1:a -vf "$(cat ta.txt)" -c:v libx264 -preset fast -crf 21 -maxrate 6M -bufsize 12M -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart $F && echo jadi
ffprobe -v error -show_entries stream=codec_name,width,height,duration,nb_frames -of csv=p=0 $F; ls -la $F
