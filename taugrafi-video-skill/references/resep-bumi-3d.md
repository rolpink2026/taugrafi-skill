# Resep gaya "Bumi 3D" (`bumi_3d`)

Gaya ke-10, disetujui user 23-12-2026 lewat video **14 Toko Durian Premium se-Jawa**. User cukup bilang **"pakai gaya Bumi 3D"**.
Turunan Jelajah Popup (popup foto, kartu info, rute kuning), tetapi petanya bumi utuh yang realistis: kamera turun mulus dari angkasa sampai atap rumah, kotanya 3D dari bangunan asli, dan benda raksasa mendarat di lokasinya.

**Cocok untuk:** daftar tempat yang tersebar di banyak kota, satu provinsi, satu pulau, atau lebih; juga satu kota yang ingin tampak realistis.
**Kurang cocok:** video yang harus jadi cepat. Render 2,5 menit butuh ±65 menit (draf dan final masing-masing sekali), berkasnya ±300 MB.

## Yang wajib ada

1. Blok `"3d": {"acuan": "bumi_3d"}` **dan** `"peta": {"bumi": {"zoom_umum": 16, "zoom_min": 5, "tinggi_awan_km": 3.2}}`. Tanpa `peta.bumi`, petanya kembali ke mesin lama.
2. Data kota dan ubin dari `siapkan_bumi.py` (langkah di bawah).
3. Penyusun adegan: salin `contoh/durian_premium_jawa/buat_storyboard.py`, ganti isi adegannya. Kamera, pin, dan perhitungan lama terbang sudah ada di situ.

## Langkah

| No | Kerjakan | Perintah / catatan |
|---|---|---|
| 1 | Titik kota | `titik.json`: `pusat`, `dem`, `dem_rinci`, dan tiap kota yang didarati (`nama`, `lon`, `lat`, `r_km`, `r_kota_m`) |
| 2 | Bangunan, pohon, jalan, relief | `python siapkan_bumi.py <proyek> data` (Python dengan overturemaps, rasterio, shapely, scipy, pillow, mapbox-vector-tile). ±5–10 detik per kota |
| 3 | Rute antarkota | `rute_<nama>.json` dari router.project-osrm.org (geometri penuh, titik toko ke titik toko) |
| 4 | Foto | cari sendiri menurut urutan di `resep-jelajah-popup.md`; potongan tegak ≥ 600 px; lalu `kedalaman.py foto` untuk efek 3D |
| 5 | Suara draf gratis, storyboard | `tts.py` → `buat_storyboard.py` → `siapkan3d.py`; ulangi sekali supaya waktu kata terukur terpakai |
| 6 | Ubin citra | `render3d.mjs <proyek> --ubin 5` → `siapkan_bumi.py <proyek> ubin`. **Ulangi setiap jalur kamera berubah**, kalau tidak ada bagian yang buram |
| 7 | Potret | detik penting tiap adegan, lihat ukuran penuh; perbaiki dulu semuanya |
| 8 | Render | `render_bertahap.sh <proyek> utama.mp4 11 3`: per potongan, bisa dilanjutkan bila mesin restart. Folder baru (`BAGIAN=...`) bila adegan berubah |
| 9 | Suara dan gabung | `audio3d.py <proyek>`, lalu ffmpeg `-crf 20 -maxrate 20M` |
| 10 | Final | sesudah user bilang oke: VO Citra (`VO_FINAL=1`), ukur ulang waktu kata, ulangi langkah 5–9 |

**Sampul:** buatkan sekalian saat final (user memintanya): `contoh/durian_premium_jawa/sampul/` (benda raksasa + landmark, judul dari hook).

## Ciri khas yang tidak boleh hilang

- **Benda raksasa mendarat** di lokasi (`penanda.durian`: jenis, `jari_m`, `belah`, `t`): jatuh, debu, gelombang kejut, zona cahaya warna toko, lalu terbelah memperlihatkan dagingnya. Untuk topik lain buat bendanya di `web/durian3d.js`.
- **Hook di landmark** (Monas: `peta.bumi.tengara`): masalahnya diperagakan benda raksasa (durian terbelah, ternyata ANYEP).
- **Gumpalan cahaya gaya popup** di bawah pin (`pin_lembut`): tepi menyala, titik pusat, riak, sorot ke atas. Ukurannya tetap di layar, menancap di lokasi, memudar pelan saat didekati.
- **Terbang nyaman**: `NYAMAN` 2,0 di penyusun adegan. Makin jauh jaraknya makin tinggi: naik tegak, geser di ketinggian, turun tegak. Bila terasa cepat, tambah waktunya, jangan rendahkan terbangnya. Tampilkan jaraknya ("SURABAYA KE SOLO · 252 KM").
- **Foto hidup** (disukai user): foto selayar bergerak 3D menurut kedalamannya. `kuat` 0,75–1, tanpa latar buram.
- **Tiga tempat satu kota**: mendarat di satu tempat, lalu naik sampai ketiga pin tampak di atas papan daftar; judul adegan mundur saat papan muncul.
- **Kartu kaca** masuk dari samping, `cepat` 1,8 supaya jam dan rating sempat terbaca (kartu tampil ≥ 1,8 detik).

## Perjalanan naik kendaraan (opsional, 1-1-2027, versi 2 menunggu penilaian user)

Contoh: `contoh/jogja_bangkok`. Versi 1 (kereta, kapal, dan bus 3D berjalan di peta) **ditolak user: "gak enak banget animasi visualnya"**. Tiga penilai menemukan sebab yang sama: kendaraannya seperti mainan dan gerbongnya menekuk zigzag, kamera naik-turun 32 kali tanpa singgah, kartu video kecil menghantam layar 15 kali, dan semuanya bergerak bersamaan. Yang dipakai sekarang:
- **Kendaraannya dari video atau foto asli**, lewat popup `liputan`: gambar besar di atas, satu panel tenang di bawah (nomor, nama, rute, harga, total). Kecepatan asli, potong langsung, tidak menghantam. Di belakang panelnya **peta yang diburamkan**, bukan warna gelap polos (user 1-1-2027: "bagian bawah kok hitam, blur yang belakangnya map aja"). Arahkan kamera ke tempat yang sedang dibahas (`pindah()`), dan pindahkan tepat saat gambarnya dipotong.
- **Petanya tenang**: titik cahaya + garis seperti Doro, kamera mengikuti di ketinggian hampir tetap (`ikuti()`). Pindah tempat hanya saat layarnya tertutup video (`lompat()`), jadi tidak ada zoom naik-turun.
- **Satu hal pada satu waktu**: peta atau video, tidak ditumpuk.
- `rute[].lengkung: true` wajib untuk garis ratusan kilometer. `awan_bumi` 0,16 supaya laut tidak tampak berbintik.
- `peta.kendaraan` dan popup `argo` masih ada di mesin, tetapi jangan dipakai tanpa diminta.

## Aturan dari koreksi user

- Tidak boleh ada yang buram: ubin lengkap, foto tanpa latar buram, bitrate 20 Mbps.
- Pin dan cahayanya tidak boleh hilang mendadak, terlalu kecil, atau tampak bergeser.
- Kamera tidak boleh membuat pusing; ukur dulu lajunya sebelum render (geser ≤ 1,4 layar/detik, zoom ≤ 3/detik, putar ≤ 45°/detik).
- Cuplikan pembuka hanya bila adegan aslinya mulai sesudah detik ±25.
- Titik yang hanya perkiraan diberi tulisan "titik perkiraan".

Masalah yang pernah terjadi (memori, laut bertambal, atap, awan) dan angka lengkapnya: `contoh/durian_premium_jawa/README.md`.
