#!/bin/bash
# citra Jawa Timur. SK=/path/ke/taugrafi-video-skill/alat bash unduh_citra.sh
export TILES=esri; u() { python3 "$SK/tiles.py" tiles "$@" | tail -1; }
u mosaic_esri_z11.jpg 11 110.75 -6.55 114.75 -8.90                      # dekat: seluruh provinsi
u mosaic_esri_z8.jpg 8 95.8 14 119.6 -21                            # jauh: seluruh Indonesia barat-tengah (pembuka mulai dari sini)
