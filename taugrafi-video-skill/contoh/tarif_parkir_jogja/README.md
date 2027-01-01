# Tarif parkir baru Kota Jogja (1 Januari 2027)

Bukti bahwa kota 3D bisa dipakai dari jarak **600 meter** (pilihan user 1-1-2027: "pakai yang 600 meter saja … buktikan kamu bisa"). Gaya 16 "Jelajah Hajatan" + kota 3D + jalan menyala + papan nama jalan. **Draf disetujui user 1-1-2027, final suara Citra** (`rakit_citra.py` 1.09).

- Bahan utama: tulisan user (daftar jalan kawasan II dan III). Sama persis dengan detikJogja 31-12-2026 yang mengutip Dishub: 18 + 10 + 29 + 12 + 4 + 33 = **106 jalan**. Sumber tiap angka ada di `fakta.json`.
- Tambahan riset: Malioboro dan sekitarnya (kawasan I) tetap tarif progresif; tidak diberi karcis = berhak tidak bayar (Kabid Perparkiran Dishub, detikJogja 5-12-2023).
- Jl. Argo Lobang dan Jl. Andong tidak ada di data peta: hanya masuk daftar, garisnya tidak menyala.
- Foto: detikJogja, Kompas.com, Wikimedia Commons (kredit di kartunya), tidak disimpan di repo. Nomor telepon dan pelat di foto Jalan Mataram diburamkan. Gambar motor buatan AI.

## Cara membuat
1. `overturemaps download --bbox=110.335,-7.845,110.412,-7.752 -f geojson --type=segment -o segmen.geojson`, lalu `python3 susun_jalan.py` → `data/jalan.json` (garis tiap jalan, dipotong di batas kota).
2. `python3 daftar_gambar.py` → papan daftar lengkap (`foto/daftar.png`), `python3 buat_fakta.py` → `fakta.json`.
3. `suara_draf.py` → `buat_sb.py` → `siapkan3d.py` → `siapkan_kota.py` → `ukur_kalimat.py --pakai …` → `ulang.sh`.
4. Sesudah render: `saring_bunyi.py` sebelum `audio3d.py`, karena tiap garis jalan membawa bunyinya sendiri.

## Yang bisa dipakai lagi
- **Jalan menyala**: `nyalakan()`. Dilihat dari atas garisnya tebal; saat kamera dekat ditipiskan (`lebar` 3–4, `halo: false`) supaya mobil dan motornya tidak tertutup.
- **Papan nama jalan**: popup `papan`. `papan_jalan()` mencari sendiri titik yang tidak tertutup foto, kartu, pin, dan papan lain selama kamera bergerak.
- **Arah kamera** (`SUDUT`) dipilih dengan menghitung dulu jalan mana yang kelihatan (`bidik.py`), baru jalannya disebut di naskah.
