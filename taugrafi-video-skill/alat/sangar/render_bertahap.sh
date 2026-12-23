#!/bin/bash
# Render panjang per potongan: potongan yang sudah lengkap dilewati, jadi aman bila mesin restart di tengah jalan.
# Pakai: render_bertahap.sh <folder_proyek> keluar.mp4 [detik_per_potong=11] [workers=3]
# Hasil tanpa suara; suara dipasang intro_cuplikan.py, atau: audio3d.py lalu ffmpeg. Ulangi perintah yang sama untuk melanjutkan.
# Kalau adegan berubah, pakai folder potongan baru: BAGIAN=bagian2 render_bertahap.sh ...
P=$(cd "$1" && pwd) || exit 1; KELUAR=$2; [ -n "$KELUAR" ] || { sed -n 2,5p "$0"; exit 1; }; S=${3:-11}; W=${4:-3}; B=${BAGIAN:-bagian}; M=$(cd "$(dirname "$0")" && pwd)/render3d.mjs
cd "$P" && mkdir -p "$B" || exit 1
N=$(python3 -c "import json;d=json.load(open('proyek3d.json'));print(round(d['T']*d['FPS']))"); FPS=$(python3 -c "import json;print(json.load(open('proyek3d.json'))['FPS'])"); L=$((S*FPS)); : > "$B/daftar.txt"
n() { ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 "$1" 2>/dev/null; }
i=0; a=0
while [ $a -lt $N ]; do
  b=$((a+L)); [ $((N-b)) -lt $((L/4)) ] && b=$N; f=$(printf "b_%03d_%05d_%05d.mp4" $i $a $b); echo "file '$f'" >> "$B/daftar.txt"
  if [ "$(n "$B/$f")" != "$((b-a))" ]; then
    for coba in 1 2; do
      node "$M" . --render "$B/kerja.mp4" --workers "$W" --bisu --dari "$(python3 -c "print(round($a/$FPS,5))")" --sampai "$(python3 -c "print(round($b/$FPS,5))")" > "$B/log_$i.txt" 2>&1
      [ "$(n "$B/kerja.mp4")" = "$((b-a))" ] && { mv "$B/kerja.mp4" "$B/$f"; break; }
      [ $coba = 2 ] && { echo "gagal potongan $i, lihat $B/log_$i.txt"; exit 1; }
    done
  fi
  echo "$(date +%T) potongan $i lengkap ($b/$N frame)"; a=$b; i=$((i+1))
done
ffmpeg -v error -y -f concat -safe 0 -i "$B/daftar.txt" -c copy "$KELUAR" && [ "$(n "$KELUAR")" = "$N" ] && echo "selesai: $KELUAR ($N frame)"
