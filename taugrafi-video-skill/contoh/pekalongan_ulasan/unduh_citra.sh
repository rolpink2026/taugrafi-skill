#!/bin/bash
# citra satelit Pekalongan. Di folder proyek: SK=<folder taugrafi-video-skill/alat> bash unduh_citra.sh   (kiri atas, kanan bawah)
export TILES=esri; mkdir -p rinci; u() { python3 "$SK/tiles.py" tiles "$@" | tail -1; }
u mosaic_esri_z14.jpg 14 109.44 -6.78 109.90 -7.28 &
u mosaic_esri_z12.jpg 12 108.74 -6.15 110.58 -7.90 &
u rinci/doro16.jpg 16 109.60 -6.99 109.73 -7.095 &
u rinci/kota.jpg 17 109.655 -6.880 109.685 -6.900 & wait
u rinci/sulis.jpg 17 109.6515 -6.899 109.6725 -6.920 &
u rinci/doro.jpg 17 109.675 -7.028 109.702 -7.062 &
u rinci/lolong.jpg 17 109.6305 -7.055 109.6515 -7.086 & wait
