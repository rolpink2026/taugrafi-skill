#!/bin/bash
# Citra peta tajam 18 Lapak Durian Klaten. Jalankan di folder proyek: bash unduh_citra.sh <folder taugrafi-video-skill>
T="$1/alat/tiles.py"; export TILES=esri; mkdir -p tiles rinci
u() { python3 "$T" tiles "$@" | tail -1; }
u mosaic_esri_z14.jpg 14 110.20 -7.49 110.84 -7.96
u mosaic_esri_z16.jpg 16 110.5005 -7.606 110.6555 -7.7365
u rinci/jalur1.jpg 16 110.356 -7.760 110.436 -7.800
u rinci/jalur2.jpg 16 110.428 -7.735 110.512 -7.795
u rinci/jalur3.jpg 16 110.500 -7.700 110.560 -7.765
u rinci/randulanang.jpg 18 110.546 -7.6440 110.5695 -7.6680
u rinci/dalmi.jpg 18 110.5160 -7.6395 110.5370 -7.6595
u rinci/pasar.jpg 18 110.5100 -7.6555 110.5305 -7.6750
u rinci/aris.jpg 18 110.5540 -7.6180 110.5745 -7.6385
u rinci/rosyid.jpg 18 110.5375 -7.7140 110.5580 -7.7345
u rinci/kenzo.jpg 18 110.6250 -7.6770 110.6455 -7.6970
u rinci/boby.jpg 18 110.6030 -7.7070 110.6200 -7.7240
u rinci/ponggok.jpg 18 110.6275 -7.6055 110.6445 -7.6225
