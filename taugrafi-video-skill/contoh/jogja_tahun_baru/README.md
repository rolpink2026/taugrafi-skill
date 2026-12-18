# Contoh: Malam Tahun Baru di Jogja (mesin 3D, ±61 dtk, gaya dramatis)

Naskah + fakta: `taugrafi-skill/contoh/11-daerah-malam-tahun-baru-jogja.md`. Semua adegan peta (tanpa kartu). Draf 10: `"mode": "siang"` atas permintaan user (sebelumnya `"neon"`), judul preset J,
pohon 3D perbukitan, polaroid ilustrasi AI `foto/p_*.jpg` (dibuat di Canva user, tidak di-commit; kredit "bukan foto asli").
Aset peta (mosaik z16/z13, batas kota, cache DEM/OSM) sama dengan `contoh/jogja_sumbu/`.

Suara laki-laki dramatis:
```bash
CARTESIA_API_KEY=... CARTESIA_VOICE=Andi CARTESIA_EMOSI=excited CARTESIA_SPEED=0.86 TTS_JEDA=0.5 TTS_JEDA_MAKS=0.7 PROJECT=$P python3 alat/tts.py
```
Fitur yang dipakai: gumpalan "keramaian" (`gumpal` kecil untuk bidikan dekat kota), garis sumbu emas 4 titik, model Tugu 3D,
kamera rendah menyusuri Malioboro, bidikan dari Bukit Bintang ke lampu kota, `kembang_api_pemicu` (ledakan cahaya + suara roket/dentuman).
