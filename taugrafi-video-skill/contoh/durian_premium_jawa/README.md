# Contoh: 14 Toko Durian Premium se-Jawa (gaya Bumi 3D)

Contoh resmi gaya **Bumi 3D** (`bumi_3d`, disetujui user 23-12-2026). Resep umum: `references/resep-bumi-3d.md`. VO final: Citra (`citra_cerita_teman`), 1.906 huruf, sekali buat; `kata.json` = waktu kata suara final.

Turunan Jelajah Popup (popup, foto selayar, kartu info, garis jalan putih, rute kuning) dengan peta yang diganti seluruhnya: bumi utuh dari 1.200 km sampai atap rumah tanpa ganti gambar, kota tiga dimensi dari denah bangunan asli, durian raksasa jatuh lalu terbelah di titik toko, dan foto yang bergerak menurut kedalamannya. Naskah: `taugrafi-skill/contoh/20-daftar-durian-premium-jawa.md`. Sumber foto: `sumber_foto.md`.

## Yang membuatnya berbeda

| Bagian | Cara |
|---|---|
| Peta | `peta.bumi` (`web/bumi.js`): ubin Esri z7–z19 dipilih menurut jarak kamera, antartingkat dilebur halus; relief, laut, lengkung bumi, awan |
| Kota | `siapkan_bumi.py … data`: denah Overture, tinggi Google Open Buildings 2.5D, atap dari citra, pohon, mobil, bayangan searah matahari pada citra |
| Durian raksasa | `penanda["NAMA"].durian = {jenis, jari_m, belah, t}`; jenis: musangking, blackthorn, bawor, montong, anyep |
| Tengara | `peta.bumi.tengara = [{jenis:"monas", lonlat, bersih_m}]`; bangunan OSM di tempat itu dibuang |
| Foto hidup | `gaya.foto_hidup` + `kedalaman.py <folder foto>` (Depth Anything V2 Small) → `<foto>.dalam.png`; popup `layar` memakai `kuat`, `gerak` |
| Kartu kaca | `gaya.kaca` |
| Kartu info singkat | `info[].cepat` (1,8): bintang, angka, dan jam muncul lebih cepat supaya sempat dibaca |
| Judul ganda | popup `{"jenis":"judul","teks","pemicu","durasi","y"}` |
| Kamera | `terbang()` di `buat_storyboard.py` memakai lintasan van Wijk & Nuij: makin jauh jaraknya makin tinggi terbangnya (252 km → ±300 km). `NYAMAN` 2,0 = batas laju di layar; bila terlalu cepat, waktu terbang (`JD`) dan ketinggian yang ditambah, bukan kecepatannya. Hasil: geser ≤ 1,4 layar/dtk, zoom ≤ 3/dtk, putar ≤ 43°/dtk. Selama terbang tampil jarak jalannya ("SURABAYA KE SOLO · 252 KM") |

## Membuat ulang

1. `titik.json` (kota yang didarati) → `python siapkan_bumi.py <proyek> data` (paket: overturemaps, rasterio, shapely, scipy, pillow, mapbox-vector-tile). ±5 detik per kota.
2. Rute antarkota: `rute_<nama>.json` dari router.project-osrm.org (urutan di `titik.json`, geometri penuh).
3. Foto ke `foto/` (potongan 9:16, lebar ≥ 600 px), lalu `kedalaman.py foto`.
4. Suara draf (`tts.py`), `buat_storyboard.py`, `siapkan3d.py storyboard.json`; ulangi sekali supaya waktu kata terukur dipakai.
5. `render3d.mjs <proyek> --ubin 6` → `siapkan_bumi.py <proyek> ubin` (±13 ribu ubin, ±10 menit). **Ulangi setiap kali jalur kamera berubah**; ubin yang belum ada diganti ubin induk yang lebih buram.
6. Potret dulu detik-detik penting, baru render (±2,8 dtk per frame per proses, 3 proses: ±70 menit untuk 137 detik), lalu `audio3d.py` dan gabung. Pakai `render_bertahap.sh <proyek> utama.mp4`: bila mesin restart, ulangi perintahnya dan potongan yang sudah jadi dilewati.

## Pelajaran

- Suara Citra: ucapan khusus "Thooyib" → "Toyib", "Duree" → "Duré", "Excellence" → "Ekselens", "Collector" → "Kolektor", "Bhineka" → "Bineka", "creamy" → "krimi". Kata pertama "Capek" sempat terpotong oleh pemotong sunyi: dengarkan ulang tiap awal baris, lalu potong ulang dari `_raw.wav` (tanpa kuota).
- Memori: 3 proses render memakai ±10 GB. Pernah mati kehabisan memori saat bidikan satu kota (ribuan ubin), jadi simpanan ubin dibatasi 420 di `bumi.js`; bila masih kurang, pakai 2 proses untuk potongan itu.
- `intro.mbps` 20 (±300 MB untuk 2,5 menit): kota penuh atap butuh bitrate lebih tinggi daripada peta datar (14).
- Tanpa cuplikan pembuka: ikhtisar 14 pin sudah muncul di detik 4, jadi mengulangnya di depan terasa dobel (keputusan pemesan).
- Laut: warna citra Esri beda-beda antartingkat zoom; `siapkan_bumi.py` menyeragamkannya di dalam batas laut OpenStreetMap.
- **Cahaya pin** (dua kali dikoreksi pemesan): pakai gumpalan gaya Jelajah Popup, yaitu bidang di tanah bertepi menyala, titik pusat, dan riak, dengan sorot di atasnya. Ukurannya tetap di layar pada semua ketinggian, menancap di lokasi (ikut lengkung bumi), dan memudar pelan saat didekati (`gaya.pin_lembut = {dekat: 2.6, jauh: 22}` km). Sorot ramping tanpa gumpalan ditolak: titiknya terlalu kecil dan tampak bergeser.
- Durian mendarat: gelombang kejut + zona cahaya warna toko di sekelilingnya.
- `judul_sampai` per adegan: judul dan pil selesai saat kamera berangkat ke toko berikutnya.
- **Periksa ulang dengan mata baru sebelum render penuh.** Pada draf ini dua pemeriksa terpisah (fakta dan gambar ukuran penuh) menemukan bubungan atap 40 m, peta yang meloncat 6% saat durian mendarat, dan klaim tanpa sumber; semuanya tidak terlihat di lembar kecil.
- Foto hidup tidak memakai latar buram (`buram` 0) dan `kuat` ≤ 1; lebih dari itu tepinya beriak dan fotonya dikira pecah.
- `gaya`: `subtitle_rapi`, `label_gelap`, `pin_jatuh` 6; kartu info `masuk: "samping"` supaya tidak melintasi subtitle.
- Kota di bawah durian ikut rata (`uGp` di `bumi.js`), jadi belahannya tidak terpotong atap.

- Kamera yang mendarat harus berakhir **di titik toko**, bukan di ujung rute OSRM (tepi jalan terdekat), kalau tidak duriannya melenceng dari tengah.
- Garis rute memudar begitu durian mendarat (`rute.hilang`), dan durian digambar sesudah garis.
- Awan hanya terlihat dari atas ±10 km; lebih rendah dari itu layar jadi putih.
- Label pin dimatikan bila judul adegannya sama dengan nama toko.
- Tiga toko satu kota: mendarat di satu toko, lalu naik sampai ketiga pin muat di atas papan daftar.

Titik perkiraan (jangan didekati sampai satu rumah): D-King (±750 m), Bawor Sarno (±400 m), Durian Bali Jogja dan Garasi Thooyib (±350 m).
