#!/usr/bin/env bash
# Pastikan routes.py di kedua skill sama. --salin: salin dari taugrafi-skill ke taugrafi-video-skill.
cd "$(dirname "$0")"
A=taugrafi-skill/alat/routes.py; B=taugrafi-video-skill/alat/routes.py
[ "${1:-}" = "--salin" ] && cp "$A" "$B"
if cmp -s "$A" "$B"; then echo "routes.py sama"; else echo "routes.py BEDA: jalankan bash cek_salinan.sh --salin"; exit 1; fi
