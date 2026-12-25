#!/bin/bash
# citra Kota Semarang. Jalankan di folder proyek: SK=/path/ke/taugrafi-video-skill/alat bash unduh_citra.sh
export TILES=esri; mkdir -p rinci; u() { python3 "$SK/tiles.py" tiles "$@" | tail -1; }
u mosaic_esri_z15.jpg 15 110.250 -6.900 110.525 -7.135
u mosaic_esri_z12.jpg 12 109.75 -6.45 111.05 -7.65
t() { u rinci/$1.jpg 18 $2 $3 $4 $5; }                                   # tiap titik ±0,007 derajat
t pemuda 110.4149 -6.9646 110.4289 -6.9786; t yanto 110.4316 -6.9662 110.4456 -6.9802; t pakrt 110.4408 -6.9695 110.4548 -6.9835; t grebek 110.3944 -6.9860 110.4084 -7.0000
t sarkoni 110.3800 -7.0676 110.3940 -7.0816; t surga 110.3719 -7.0699 110.3859 -7.0839; t gardenida 110.3602 -7.0850 110.3742 -7.0990
u rinci/kota16.jpg 16 110.385 -6.955 110.465 -7.005; u rinci/gunungpati16.jpg 16 110.350 -7.055 110.405 -7.105
t tugumuda 110.4023 -6.9771 110.4163 -6.9911
t kholil 110.3186 -7.0858 110.3326 -7.0998
