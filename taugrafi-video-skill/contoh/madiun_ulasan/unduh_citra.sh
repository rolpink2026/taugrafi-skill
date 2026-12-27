#!/bin/bash
# citra satelit Madiun. Di folder proyek: SK=<folder taugrafi-video-skill/alat> bash unduh_citra.sh   (kiri atas, kanan bawah)
export TILES=esri; mkdir -p rinci; u() { python3 "$SK/tiles.py" tiles "$@" | tail -1; }
u mosaic_esri_z14.jpg 14 111.4019 -7.3630 111.8843 -7.8629
u mosaic_esri_z12.jpg 12 110.7427 -6.7524 112.5874 -8.4936
u rinci/dagangan16.jpg 16 111.5172 -7.6897 111.6645 -7.8030
u rinci/alun.jpg 17 111.5062 -7.6189 111.5272 -7.6397
u rinci/kuning.jpg 17 111.6353 -7.7115 111.6563 -7.7323
u rinci/segulung.jpg 17 111.5859 -7.7278 111.6124 -7.7540
u rinci/suluk.jpg 17 111.5776 -7.7714 111.5986 -7.7949
u rinci/gin.jpg 17 111.5200 -7.7305 111.5409 -7.7540
