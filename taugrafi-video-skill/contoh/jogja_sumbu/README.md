# Contoh: Rahasia Tugu Jogja & Sumbu Filosofi (mesin 3D, 54 dtk)

Naskah + tabel fakta: `taugrafi-skill/contoh/09-daerah-sumbu-filosofi-jogja.md`.

| File | Isi |
|---|---|
| `scenes_vo.json` | teks VO per adegan → `alat/tts.py` (Cartesia, suara "Safira - Digital Host", sonic-3) |
| `ucapan.json` | kamus ucapan khusus suara ("De Witte Paal" → "De Witte Pal") |
| `ilustrasi.json` | 3 kartu ilustrasi rekonstruksi 3D → `node alat/sangar/render3d.mjs <proyek> --ilustrasi ilustrasi.json` |
| `storyboard.json` | storyboard mesin 3D: pin, garis sumbu emas, perpanjangan imajiner putus-putus, garis merah "meleset", model Tugu + hologram Golong Gilig, kamera per adegan, gempa, suasana |

Aset yang dibuat ulang (tidak disimpan di repo):
```bash
P=/path/proyek && mkdir -p $P/{data,kartu,tiles} && PROJECT=$P bash alat/fonts.sh   # font → $P/fonts
curl -A "taugrafi-skill/1.0" "https://nominatim.openstreetmap.org/search?format=jsonv2&limit=1&polygon_geojson=1&q=Kota%20Yogyakarta"   # simpan .geojson → $P/data/kota.json
cd $P && TILES=esri python3 alat/tiles.py tiles mosaic_esri_z16.jpg 16 110.300 -7.735 110.430 -7.870   # kota (6400×6656)
TILES=esri python3 alat/tiles.py tiles mosaic_esri_z13.jpg 13 110.18 -7.43 110.60 -8.13                    # Merapi–pantai
CARTESIA_API_KEY=... PROJECT=$P python3 alat/tts.py
# foto: "KITLV 3627 - Kassian Céphas - Parade of the ceremonial troops of the Sultan of Yogyakarta on the alun-alun
#        to mark Garebeg - Around 1910" (Wikimedia Commons, CC BY 4.0) → $P/kartu/k2_garebeg1910.jpg
node alat/sangar/render3d.mjs $P --ilustrasi ilustrasi.json
PROJECT=$P python3 alat/sangar/siapkan3d.py $P/storyboard.json
node alat/sangar/render3d.mjs $P --still 3.6,34.2,41.8 && python3 alat/sangar/audio3d.py $P
node alat/sangar/render3d.mjs $P --render jogja.mp4 --workers 3
```
Catatan: API Wikimedia sering membatasi IP server cloud (HTTP 429). Jangan diakali; unduh dari komputer sendiri,
atau pakai kartu ilustrasi 3D.

**Gaya acuan `sumbu_filosofi`** (`"acuan": "sumbu_filosofi"` di blok `"3d"`): video ini dijadikan gaya bernama kedua
skill, bisa dipilih untuk video sejarah lain. Lihat `references/mesin-3d.md`.
