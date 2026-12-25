# Contoh: Raja Durian Indonesia (Jawa Timur) + kalender panen 7 kabupaten

Varian **data/kalender** dari gaya Jelajah Menyala, untuk satu provinsi. Asal topik: reel taugrafi.id 24-12-2026 (yang dibaca cuma caption dan angkanya); naskah, gambar, dan sudutnya buatan sendiri. Status: draf 2 terkirim 25 Des 2026 (suara gTTS, 132,6 detik, 3.979 frame, −14,0 LUFS, puncak −1,6 dBFS). Menunggu persetujuan user; final memakai suara Siti dan **pembuka diganti** (bukan "Aku sudah petakan" lagi). Draf 1 ditarik karena tahun "3 dari 10" tidak tertulis, musim lato-lato salah, dan Madura tidak ikut garis batas.

- **Angka di layar wajib bersumber.** `fakta.json` → `tempat[].layar` = {tulisan di layar: tautan}. Dengan `3d.jenis_isi: "kalender"`, `cek_gaya.py` menolak tulisan berangka atau berbulan yang tidak ada di situ, dan harga tanpa tahun.
- **Jangan pakai hitung mundur juara kalau peringkat lengkapnya tidak ada.** Urutan kabupaten 2024/2025 tidak ketemu, jadi susunannya menurut **kalender panen**: lebih berguna dan tidak bisa dibantah.
- **Satu benda 3D per daerah di atas petanya**: popup `poster` dengan `sinar: false, kecil: 99, baris: []` (fungsi `benda()`). `ketuk` membuatnya tersentak. Bendanya dari `alat/diorama/benda` lewat `rakit_benda.py` (peci, lato-lato, durian merah dirakit dari benda lama) + dua gambar AI.
- **Skala provinsi** (R 195 km):
  - `peta.jalan_luas {dekat: 8, jauh: 7, jarak: 1800}`: jalan besar saja, tetap terlihat dari ratusan km. Tanpa ini alatnya mengunduh puluhan ribu petak jalan kampung.
  - `peta.area.jangkau: 32` (±0,16 × R): tanpa ini cahaya kabupaten bocor jadi lingkaran raksasa.
  - `osm_zoom 9`, `kabut_rapat` × 24,8/195, `pin_maks 60`, `pin_min .0145`, `jalan_putih_alfa .55`; semuanya didaftarkan di `3d.peningkatan`.
  - citra: z9 (jauh), z11 (provinsi), z13 per kabupaten di `rinci`.
  - kamera: provinsi 930 km, kabupaten 108 km (`F = 108/1.7` mengalikan semua jarak contoh lapak), miring 36.
- **Papan kalender**: baris `kilat` memakai `kanan` (harga, besar merah) dan `kanan_kecil` (satuan + tahun) sebagai pengganti bintang.
- **Pulau terpisah dalam satu batas**: mesin cuma menerima satu cincin, jadi Madura disambung koridor tipis di Suramadu (`data/batas.py`).
- **Papan kalender diurutkan menurut bulan mulai panen**, bukan nomor pin.
- **Benda hook ≤ 4 detik**: kalau kalimatnya lebih panjang, mulai bendanya sesudah tahun disebut (`pemicu 0.68`, `iris` dihitung dari pemicu).
- **Pembuka tebak-tebakan**: kamera mulai 4.700 km di atas Indonesia, lima pin "?" jatuh sebelum detik 2, "DI SUMATRA? BUKAN!", "DI KALIMANTAN? BUKAN JUGA!", lalu terbang ke Jawa Timur dan baru di situ batas + tujuh pinnya menyala. Butuh citra z8 yang tinggi (lintang 14 sampai -21), `pin_maks` 230, `kabut_rapat` 0,00007.
- **Suara final Siti** (`TTS_PROFIL=siti_ceria`, `emosi_siti.json`): direkam sekali, lalu jeda dan tempo dirapatkan dengan `rakit.py` + `tempo.json` (148 → 135 detik) tanpa rekam ulang.
