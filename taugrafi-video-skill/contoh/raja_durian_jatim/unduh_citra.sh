#!/bin/bash
# citra Jawa Timur. SK=/path/ke/taugrafi-video-skill/alat bash unduh_citra.sh
export TILES=esri; u() { python3 "$SK/tiles.py" tiles "$@" | tail -1; }
u mosaic_esri_z11.jpg 11 110.75 -6.55 114.75 -8.90                      # dekat: seluruh provinsi
u mosaic_esri_z9.jpg 9 106.5 -3.5 119.0 -12.0                           # jauh
