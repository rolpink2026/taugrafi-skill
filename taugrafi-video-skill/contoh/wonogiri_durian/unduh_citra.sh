#!/bin/bash
# citra Wonogiri. Jalankan di folder proyek: SK=/path/ke/taugrafi-video-skill/alat bash unduh_citra.sh
export TILES=esri; mkdir -p rinci; u() { python3 "$SK/tiles.py" tiles "$@" | tail -1; }
u mosaic_esri_z12.jpg 12 110.02 -6.95 112.05 -8.72                      # jauh (kamera sampai 150 km)
u mosaic_esri_z14.jpg 14 110.700 -7.530 111.370 -8.190                  # dekat: seluruh kabupaten
u rinci/dekat16.jpg 16 111.122 -7.722 111.288 -7.872                    # Slogohimo-Puhpelem
u rinci/jalurA.jpg 15 110.785 -7.548 110.895 -7.742; u rinci/jalur3.jpg 16 110.850 -7.700 110.976 -7.762
u rinci/timur1.jpg 16 110.950 -7.735 111.078 -7.825; u rinci/timur2.jpg 16 111.062 -7.795 111.135 -7.845
t() { u rinci/$1.jpg 18 $2 $3 $4 $5; }                                   # tiap titik ±0,007 derajat (2.816 px), jangan lebih: memori
t orchard 110.9611 -7.7383 110.9751 -7.7533; t nung 111.0029 -7.7636 111.0169 -7.7775; t bolo 111.0047 -7.8081 111.0187 -7.8221; t gibran 111.1649 -7.7989 111.1789 -7.8129
t dimdim 111.1938 -7.8166 111.2078 -7.8316; t pogog 111.2464 -7.7631 111.2604 -7.7781
# rinci/orchard19.jpg = 7x7 petak z18 di sekitar kebun diperbesar 2x + dipertajam (z19 Esri di sini kosong: "Map data not yet available")
