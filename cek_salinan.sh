#!/usr/bin/env bash
# Pastikan berkas yang dipakai kedua skill sama. --salin: routes.py disalin dari taugrafi-skill, perbarui.py dari taugrafi-video-skill.
cd "$(dirname "$0")"; beda=0
periksa() { [ "$3" = "--salin" ] && cp "$1" "$2"; if cmp -s "$1" "$2"; then echo "$(basename "$1") sama"; else echo "$(basename "$1") BEDA: jalankan bash cek_salinan.sh --salin"; beda=1; fi; }
periksa taugrafi-skill/alat/routes.py taugrafi-video-skill/alat/routes.py "${1:-}"
periksa taugrafi-video-skill/alat/perbarui.py taugrafi-skill/alat/perbarui.py "${1:-}"
exit $beda
