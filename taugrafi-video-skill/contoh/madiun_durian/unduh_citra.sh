#!/bin/bash
# citra Madiun. Jalankan di folder proyek: SK=/path/ke/taugrafi-video-skill/alat bash unduh_citra.sh
export TILES=esri; mkdir -p rinci; u() { python3 "$SK/tiles.py" tiles "$@" | tail -1; }
u mosaic_esri_z14.jpg 14 111.42 -7.38 111.88 -7.85
u mosaic_esri_z12.jpg 12 110.75 -6.80 112.55 -8.45
t() { u rinci/$1.jpg 17 $2 $3 $4 $5; }                                   # tiap desa
t alun 111.5068 -7.6192 111.5268 -7.6392; t pagotan 111.5272 -7.6949 111.5472 -7.7149; t segulung 111.5880 -7.7290 111.6120 -7.7530; t tileng 111.6025 -7.7612 111.6225 -7.7812; t suluk 111.5787 -7.7733 111.5987 -7.7933; t bodag 111.6283 -7.7196 111.6483 -7.7396; t kuning 111.6358 -7.7116 111.6558 -7.7316
u rinci/dagangan16.jpg 16 111.520 -7.690 111.665 -7.800
