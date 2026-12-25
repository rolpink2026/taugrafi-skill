#!/bin/bash
# citra durian impor. SK=/path/ke/taugrafi-video-skill/alat bash unduh_citra.sh   (batas: naciscdn.org ne_10m_admin_1_states_provinces.zip -> data/ne/ne.zip, lalu data/batas.py)
export TILES=esri; mkdir -p rinci; u() { python3 "$SK/tiles.py" tiles "$@" | tail -1; }
u mosaic_esri_z6.jpg 6 72 34 140 -34                  # jauh: Asia Tenggara
u mosaic_esri_z8.jpg 8 95 16.5 115.5 -10              # dekat: Thailand sampai Jawa
u rinci/semenanjung.jpg 10 99.6 6.9 104.5 1.2; u rinci/chanthaburi.jpg 10 100.7 14.1 103.6 11.3; u rinci/jawa.jpg 10 105.6 -5.6 113.4 -8.4
u rinci/medan.jpg 10 97.6 4.9 99.9 2.4; u rinci/sumsel.jpg 10 103.4 -2.1 106.4 -6.2; u rinci/penang.jpg 12 100.12 5.62 100.72 5.02
