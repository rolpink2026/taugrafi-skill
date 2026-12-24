#!/bin/bash
# citra Karanganyar. Jalankan di folder proyek: SK=/path/ke/taugrafi-video-skill/alat bash unduh_citra.sh
export TILES=esri; mkdir -p rinci; u() { python3 "$SK/tiles.py" tiles "$@" | tail -1; }
u mosaic_esri_z14.jpg 14 110.650 -7.400 111.250 -7.840                  # dekat: seluruh kabupaten + Solo timur
u mosaic_esri_z12.jpg 12 110.02 -6.75 111.90 -8.50                      # jauh (kamera sampai 150 km)
t() { u rinci/$1.jpg 18 $2 $3 $4 $5; }                                   # tiap titik ±0,007 derajat
t imam 110.8673 -7.5426 110.8813 -7.5566; t barokah 110.9389 -7.5927 110.9529 -7.6067; t gemblong 110.9909 -7.6072 111.0049 -7.6212; t duri 110.9735 -7.6143 110.9875 -7.6283
t loso 110.9847 -7.6659 110.9987 -7.6799; t parno 110.9819 -7.6467 110.9959 -7.6607; t genengan 111.0010 -7.6535 111.0205 -7.6685; t javenir 111.0595 -7.6085 111.0735 -7.6225
t ndeso 111.0013 -7.5742 111.0153 -7.5882; t sentul 111.0277 -7.5850 111.0417 -7.5990; t tamansari 111.0468 -7.5561 111.0608 -7.5701; t yanto 111.0633 -7.5309 111.0773 -7.5449
t andri 111.0655 -7.5470 111.0800 -7.5610; t gempolan 111.0785 -7.5590 111.0940 -7.5760
u rinci/jalurA.jpg 15 110.820 -7.530 111.100 -7.690                     # jalur semua titik (kamera 4-8 km)
# mesin hanya memuat 12 petak rinci: titik yang berdekatan digabung di z17 (menggantikan duri, gemblong, loso, parno, yanto, andri)
u rinci/kota17.jpg 17 110.9735 -7.6072 111.0049 -7.6283; u rinci/parnoloso17.jpg 17 110.9810 -7.6460 110.9995 -7.6800; u rinci/andriyanto17.jpg 17 111.0625 -7.5305 111.0805 -7.5612
