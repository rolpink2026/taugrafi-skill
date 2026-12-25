#!/bin/bash
# citra Malang. Jalankan di folder proyek: SK=/path/ke/taugrafi-video-skill/alat bash unduh_citra.sh
export TILES=esri; mkdir -p rinci; u() { python3 "$SK/tiles.py" tiles "$@" | tail -1; }
u mosaic_esri_z14.jpg 14 112.270 -7.740 112.870 -8.200                  # dekat: Kasembon sampai Jabung, Karangploso sampai Bululawang
u mosaic_esri_z12.jpg 12 111.65 -7.10 113.60 -9.00                      # jauh
t() { u rinci/$1.jpg 18 $2 $3 $4 $5; }                                   # tiap titik ±0,007 derajat
t balaikota 112.6288 -7.9705 112.6440 -7.9865; t masbur 112.6028 -7.9415 112.6168 -7.9555; t kamulyan 112.6018 -7.9227 112.6158 -7.9367; t kamulyan2 112.6142 -7.8991 112.6282 -7.9131
t happy 112.6109 -8.0579 112.6249 -8.0719
u rinci/jalurA.jpg 16 112.585 -7.890 112.670 -8.080                     # jalur lima titik
u rinci/og.jpg 18 112.6563 -8.1236 112.6703 -8.1376
u rinci/kota16.jpg 16 112.593 -7.895 112.650 -7.990
u rinci/selatan16.jpg 16 112.605 -8.055 112.676 -8.142
