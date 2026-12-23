#!/usr/bin/env bash
# Unduh font (Google Fonts, lisensi OFL) ke $PROJECT/fonts
set -euo pipefail; mkdir -p "$PROJECT/fonts"; cd "$PROJECT/fonts"
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Safari/537.36"
css=$(curl -s -A "$UA" "https://fonts.googleapis.com/css2?family=Playfair+Display:wght@800&family=Poppins:wght@600;800&display=swap")
urls=($(echo "$css" | grep -oE "https://fonts.gstatic.com[^)]+"))
curl -s -o PlayfairDisplay-ExtraBold.ttf "${urls[0]}"; curl -s -o Poppins-SemiBold.ttf "${urls[1]}"; curl -s -o Poppins-ExtraBold.ttf "${urls[2]}"
# tambahan untuk gaya Peta Diorama (judul, angka tebal, sampul)
satu() { curl -s -A "$UA" "https://fonts.googleapis.com/css2?family=$2&display=swap" | grep -oE "https://fonts.gstatic.com[^)]+" | head -1 | xargs curl -s -o "$1"; }
satu Poppins-Bold.ttf "Poppins:wght@700"; satu AbrilFatface-Regular.ttf "Abril+Fatface"; satu ArchivoBlack-Regular.ttf "Archivo+Black"
ls -la
