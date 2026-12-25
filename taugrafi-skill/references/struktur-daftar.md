# Struktur Jenis C — Panduan Daftar Lokasi

> **Bawaan daftar tempat sekarang gaya Jelajah Menyala** (patokan Wonogiri dan Karanganyar): susunannya di `taugrafi-video-skill/references/resep-jelajah-menyala.md`, contohnya `contoh/21` dan `contoh/22`. Isi berkas ini hanya untuk gaya lain (Jalur Kuliner, Rute Festival, Jelajah Popup) kalau namanya disebut user.

Dipelajari dari dua video final buatan skill ini:
- **Durian Kaligesing, Purworejo** (`contoh/14`, ±2 menit, 280 kata, 7 angka): 7 titik lapak di sepanjang satu jalan.
- **Tahun Baru 2027 Borobudur & Magelang** (`contoh/15`, ±1:50, 280 kata, 4 angka): 8 titik acara dalam satu kabupaten.
Turunan yang lebih pendek: Malam Tahun Baru Bandung (`contoh/13`, ±70 dtk, 7 adegan).

Pakai jenis ini kalau user memberi **daftar beberapa tempat** (lapak kuliner, spot acara, tempat wisata)
di satu kecamatan/kabupaten dan ingin penonton tahu **lewat mana, di mana saja titiknya, dan apa bedanya**.
Kalau hanya satu tempat/komoditas → Jenis B. Kalau inti ceritanya perjalanan asal → tujuan → Jenis A.

Target: **±100–130 detik, 240–300 kata, 9–14 beat, total angka 2–10** (lihat `kalibrasi.md`).
Gaya **Jelajah Popup** lebih panjang: 14–16 beat, 320–350 kata, ±2,5 menit (`cek_naskah.py --jenis popup`), dengan beat tambahan Pilihan, Jenis, dan Peringatan (`taugrafi-video-skill/references/resep-jelajah-popup.md`).
Durasi 2 menit hanya kalau user mengizinkan; kalau tidak, pangkas jumlah titik (pilih 5–6 terbaik).
Peringatan musim **boleh** (beat Tips), karena penonton benar-benar akan berangkat.

| # | Beat | Waktu | Isi wajib |
|---|---|---|---|
| 0 | **Intro cuplikan** (bawaan) | ±6 dtk | Bagian paling ditunggu diulang di depan, biasanya ikhtisar dengan pin berfoto berjatuhan. Satu atau dua kalimat, 9–12 kata: momen + jumlah + tempat ("Lagi musim durian! Ini lima titik pilihan di Candimulyo, Magelang."). Jangan membocorkan jawaban hook. Lalu lingkaran membesar masuk ke hook (`taugrafi-video-skill`, `intro_cuplikan.py`). |
| 1 | **Hook** | 0–12 dtk | Momen/musim + tempat + janji panduan: "Musim durian sudah tiba! Di [kecamatan], ada belasan lapak… Ini peta lengkapnya, dari [A] sampai [B]!" Boleh 1 angka besar yang terverifikasi (target kunjungan, jumlah lapak). Kalau hook panjang, pecah jadi 2 beat (Hook + Target) supaya layar tidak kosong |
| 2 | **Rute** | 8–12 dtk | Lewat mana dari kota asal: 2–3 nama jalan/kota berurutan + jarak total ("Dari Jogja, lewat Jalan Godean sampai Kenteng… Sekitar 28 kilometer, kamu sudah masuk Kaligesing.") |
| 3 | **Ikhtisar** | 3–5 dtk | Satu kalimat yang mengumumkan jumlah titik: "Ada delapan titik di sepanjang jalur ini, kita lihat satu per satu!" (layar: peta ikhtisar, pin bernomor jatuh berurutan) |
| 4…N | **Satu titik per beat** | 6–12 dtk/titik | Urut sesuai perjalanan. Nama tempat + desa/dusun + **satu pembeda** (jam buka, harga, garansi, acara khusus, rating). Maks 2 angka per beat; sisanya di kartu info layar |
| opsional | **Daftar kilat** | 12–15 dtk | Untuk 6–8 lapak yang tidak dapat beat sendiri: cukup sebut namanya, dikelompokkan per desa, maks 35 kata, tanpa angka di VO (rating dan jam di papan `kilat`). Taruh sesudah tips atau sebelum penutup. Lapak yang tutup atau diragukan jangan masuk |
| N+1 | **Tips** | 6–9 dtk | 2–3 tips praktis yang cocok bulan tayang: musim hujan, rem di jalan menanjak, uang tunai, datang lebih awal |
| N+2 | **Penutup** | 7–10 dtk | "Kamu tim [titik A], tim [titik B], atau tim [titik C]?" + "Tulis di komentar" (+ "simpan video ini" kalau panduan acara bertanggal) |

## Rumus kalimat
- **Hook:** `[Momen] sudah tiba! Di [wilayah], ada [jumlah] [X] di [jalur/kawasan]. Ini peta lengkapnya, dari [titik awal] sampai [titik akhir]!`
- **Rute:** `Dari [kota asal], lewat [jalan/kota 1] sampai [kota 2], lalu [kondisi jalur]. Sekitar [N] kilometer, kamu sudah masuk [wilayah].`
- **Ikhtisar:** `Ada [N] titik di sepanjang jalur ini, kita lihat satu per satu!`
- **Titik (pembuka bervariasi, jangan "Titik pertama… titik kedua…"):** `Dari arah [kota], gerbang pertamanya [desa].` / `Masuk ke [desa], salah satu sentra…` / `Mau [kebutuhan]? Geser ke [tempat] di [desa].` / `Bawa anak? [tempat] punya…` / `Besok paginya, kejar [momen] di [tempat].`
- **Pembeda yang jujur:** jam/acara/harga dari sumber; rating Google Maps hanya kalau user memberikannya (tulis "data user" di tabel fakta). Kata "viral/terkenal/paling" hanya kalau ada sumbernya.
- **Penutup:** `Kamu tim [A], tim [B], atau tim [C]? Tulis di komentar!`

## Tabel fakta & koreksi
Bahan daftar dari user sering memuat klaim tanpa sumber (harga pasar, "viral", jam buka lama, nama acara
yang keliru). Wajib cek lewat tim riset; tulis bagian **"Dikoreksi/dibuang dari bahan user"** di dosir.
Titik tanpa koordinat pasti: pin di dusun/desa dari alamatnya, nama lapak di pil/kartu (jangan berpura-pura tepat).

## Catatan visual (diserahkan ke skill video)
- Tempatnya tersebar di beberapa kota/provinsi, atau user minta paling realistis → **Bumi 3D** (`"acuan": "bumi_3d"`, `taugrafi-video-skill/references/resep-bumi-3d.md`): kelompokkan titik per kota menurut urutan jalan, 1–3 titik per kota, contoh naskah `contoh/20-daftar-durian-premium-jawa.md`.
- Gaya video: `"acuan": "jelajah_popup"` (satu kecamatan, paling ramai: popup foto + intro cuplikan; fotonya dicari sendiri, jangan minta ke user),
  `"jalur_kuliner"` (kecamatan, siang, kuliner, lebih kalem), atau `"rute_festival"` (acara se-kabupaten,
  suasana sore → malam → fajar). Lihat `taugrafi-video-skill/references/mesin-3d.md`.
- Tiap titik: pin utama bernomor di tengah, **polaroid + kartu info bergambar** (bintang rating, chip jam/harga,
  cap stempel). **Tidak boleh ada adegan tanpa gambar**, termasuk hook, tips, dan penutup.
- Kamera tiba di lokasi saat titik mulai dijelaskan, bukan sesudahnya.
