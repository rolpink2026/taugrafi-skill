#!/bin/bash
# citra Wonogiri. Jalankan di folder proyek: SK=/path/ke/taugrafi-video-skill/alat bash unduh_citra.sh
export TILES=esri; mkdir -p rinci; u() { python3 "$SK/tiles.py" tiles "$@" | tail -1; }
u mosaic_esri_z13.jpg 13 110.45 -7.33 111.60 -8.33                      # jauh (kamera sampai 86 km)
u mosaic_esri_z16.jpg 16 111.122 -7.722 111.288 -7.872                  # dekat: Slogohimo-Puhpelem
u rinci/koridor.jpg 14 110.775 -7.55 111.150 -7.905; u rinci/jalurA.jpg 15 110.785 -7.548 110.895 -7.742; u rinci/jalur3.jpg 16 110.850 -7.700 110.976 -7.762
u rinci/timur1.jpg 16 110.958 -7.735 111.072 -7.802; u rinci/timur2.jpg 16 111.055 -7.770 111.135 -7.825
t() { u rinci/$1.jpg 18 $2 $3 $4 $5; }                                   # tiap titik ±0,007 derajat (2.816 px), jangan lebih: memori
t orchard 110.9611 -7.7383 110.9751 -7.7533; t gunan 111.1616 -7.8053 111.1756 -7.8203; t sedayu 111.1802 -7.8011 111.1942 -7.8161
t dimdim 111.1938 -7.8166 111.2078 -7.8316; t pogog 111.2464 -7.7631 111.2604 -7.7781; t girimanik 111.1752 -7.7339 111.1892 -7.7489
# rinci/orchard19.jpg = 7x7 petak z18 di sekitar kebun diperbesar 2x + dipertajam (z19 Esri di sini kosong: "Map data not yet available")
