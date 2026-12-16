#!/usr/bin/env bash
# Render video penuh paralel lalu gabung dengan audio.
# Pakai:  PROJECT=/path/proyek bash render_all.sh /path/render_lsa.py hasil.mp4 [jumlah_proses=4]
set -euo pipefail
SCN="$1"; OUT="$2"; NP="${3:-4}"; HERE="$(cd "$(dirname "$0")" && pwd)"
export PYTHONPATH="$HERE:$(dirname "$SCN"):${PYTHONPATH:-}"
cd "$PROJECT"; mkdir -p seg; rm -f seg/*
N=$(python3 -c "import render_base as R; print(int(R.TOTAL*R.FPS))"); Q=$(( (N+NP-1)/NP ))
for ((w=0; w<NP; w++)); do a=$((w*Q)); b=$(( (w+1)*Q < N ? (w+1)*Q : N )); python3 "$SCN" seg $a $b seg/s$w.mp4 & done; wait
for ((w=0; w<NP; w++)); do echo "file 's$w.mp4'"; done > seg/list.txt
python3 "$HERE/mix.py" "$SCN"
ffmpeg -v error -y -f concat -safe 0 -i seg/list.txt -i mix.m4a -map 0:v -map 1:a -c:v copy -c:a copy -shortest -movflags +faststart "$OUT"
ffmpeg -v error -y -i "$OUT" -c:v libx264 -preset medium -crf 25 -maxrate 4M -bufsize 8M -c:a copy -movflags +faststart "${OUT%.mp4}_ringan.mp4"
echo "Selesai: $OUT dan ${OUT%.mp4}_ringan.mp4"
