# Kalibrasi "Rasa" Tau Grafi (terukur)

Angka di dokumen ini diukur dari 6 naskah asli Tau Grafi. Dokumen ini dibuat setelah **uji buta**:
skill disuruh menarasikan ulang 6 topik tanpa melihat naskah aslinya. Struktur hasilnya sudah
benar, tetapi naskah keluar **terlalu panjang**, **terlalu padat angka** (2–5× lipat), dan
memuat fakta sampingan. Aturan di bawah menutup celah itu. Periksa setiap naskah dengan
`alat/cek_naskah.py`.

## 1. Panjang: pakai anggaran, bukan rentang longgar

| Jenis | Contoh asli | Total kata | Durasi |
|---|---|---|---|
| **Rute ringkas** (rute terkenal, 1 pulau, tanpa feri; hanya beat inti) | Jakarta–Surabaya 194 | **180–200** | ±80 dtk |
| Rute 1 pulau, ≤ 400 km | Jogja–Pangandaran 247, Jogja–Karimunjawa 250 | **240–270** | ±100 dtk |
| Rute lintas pulau berantai (etape) | Surabaya–Labuan Bajo 256 | **250–280** | ±110 dtk |
| Rute epik > 1.000 km | Jakarta–Bali 409 | **380–420** | ±170 dtk |
| Daerah / keunikan | Durian 118, Domba 128 | **115–135** | ±55 dtk |

Anggaran kata per beat untuk **rute 1 pulau** (total ±255):

| Hook | Persiapan | Start + Jalur 1 | Jalur 2 | Berhenti | Sorotan / Penyeberangan | Tiba + spot | Aman? | Habis berapa? | Penutup |
|---|---|---|---|---|---|---|---|---|---|
| 24–30 | 14–19 | 40–60 | 28–33 | 27–28 | 0–25 (opsional) | 17–22 | 16–30 | 18–35 | 20–21 |

Untuk **daerah** (total ±125):

| Hook + nama | Kenapa unik / varian | Fakta sensorik / fisik | Fakta wow / prestasi | Di peta + kapan | Penutup |
|---|---|---|---|---|---|
| 26–30 | 13–20 | 13–15 | 15 | 27–44 | 9–15 |

Kalau naskah melewati anggaran, **potong fakta, jangan percepat bacaan**. Yang dipotong lebih dulu:
angka sampingan, tahun yang tidak penting, nama dusun ketiga, dan peringatan generik.

Untuk **daftar tempat gaya Jelajah Menyala** (bawaan): ±390 kata sampai 8 tempat (Wonogiri), ±270 kata kalau ada papan daftar (Karanganyar), 8–9 kata per kalimat.
Untuk **daftar lokasi gaya lama (Jenis C)**: **240–300 kata** (±100–130 dtk), angka 0,8–3,5 per 100 kata, total 2–10,
9–14 beat, maks ±35 kata dan 2 angka per beat titik. Teruji: Durian Kaligesing 280 kata/7 angka,
Tahun Baru Borobudur & Magelang 280 kata/4 angka. Struktur: `struktur-daftar.md`.

### Penentuan panjang otomatis (wajib ditulis alasannya)

**Langkah 1. Mulai dari beat inti** (±190 kata): Hook, Jalur 1, Jalur 2, Titik berhenti,
Aman nggak?, Habis berapa?, Penutup.

**Langkah 2. Uji setiap beat tambahan dengan syarat ini.** Tulis "lolos" atau "tidak", disertai bukti dari dosir:

| Beat tambahan | Lolos kalau… | Tidak lolos kalau… | + kata |
|---|---|---|---|
| **Persiapan** | Ada risiko khusus rute ini yang tidak cukup disebut di "Aman nggak?": tanjakan atau turunan panjang (pegunungan), ruas panjang tanpa SPBU/bengkel, cuaca ekstrem di jalur gunung/pesisir pada bulan tayang | Hanya tips umum (servis, cek ban, jas hujan). Pindahkan satu kalimat ke "Aman nggak?" | 15–20 |
| **Sorotan** | Ada ruas atau tempat **di rute** yang (a) sangat visual, (b) khas rute ini, (c) bisa jadi alasan orang memilih jalur itu, **dan (d) buktinya ✅** (≥ 2 sumber independen). Untuk rute **antar-kota besar**, tempat itu juga harus **ikon yang dikenal luas** (taman nasional, gunung, jembatan atau landmark terkenal, misalnya sabana Baluran) dan **muncul di hasil Google untuk kueri rute itu** | Hanya sejarah atau trivia, pemandangan biasa, tempat di luar rute, atau bukti cuma 1 sumber (🟡) | 25–45 |
| **Penyeberangan** | Ada feri atau kapal di rute | Tidak ada | 25–60 per kapal |
| **Tiba + spot** | Tujuan adalah **tempat wisata** (pantai, pulau, gunung, desa wisata) dan punya 2–3 spot bernama | Tujuan kota besar atau simpul transportasi (penonton sudah tahu isinya) | 17–22 |

**Langkah 3. Tentukan jenis panjang:**

| Hasil | Jenis | Kata |
|---|---|---|
| 0 beat tambahan, 1 pulau | **ringkas** | 180–205 |
| 1–2 beat tambahan, maksimal 1 penyeberangan | **rute1** | 240–270 |
| Penyeberangan ≥ 2 (estafet kapal) | **etape** | 250–280 |
| ≥ 3 beat tambahan **dan** jarak > 1.000 km | **epik** | 380–420 |

**Kalau ragu, pilih jenis yang lebih pendek.** Bahan yang tipis (misalnya ruas pantai yang
bagus tapi tidak terkenal) cukup jadi **pop-up di layar** saat pengendara lewat, tanpa beat VO sendiri.
Kecepatan cerita lebih penting daripada kelengkapan.

Jarak saja **tidak** menentukan panjang. Rute yang jauh tapi terkenal dan tanpa feri tetap ringkas.

**Langkah 4. Tulis bagian "## Keputusan panjang"** di keluaran: tabel uji 4 beat tambahan
(lolos/tidak + bukti), jenis yang dipilih, dan target kata. Jalankan `cek_naskah.py` dengan
`--jenis` itu.

## 2. Angka: sedikit, besar, di tempat yang tepat

| Ukuran | Rute | Daerah |
|---|---|---|
| Angka per 100 kata (seluruh naskah) | **2,5–6** (etape s.d. 7) | **0,5–3,5** |
| Angka total | 7–16 | 1–5 |
| Beat dengan angka terbanyak | "Habis berapa?" (4–7 angka) | Hook atau fakta wow (1 angka) |
| Beat lain | 0–2 angka (beat etape/penyeberangan s.d. 3) | 0–1 angka |

Aturan:
- **Satu kalimat, satu angka.** Jangan "tahun 2020 harganya 60 sampai 100 ribu per kilo, diameternya 15 cm".
- Angka yang layak masuk: **jarak per jalur, bensin, biaya, total** (rute); **satu angka wow**
  (harga, bobot, ketinggian, tahun asal-usul), **bulan musim** (daerah).
- Angka yang dibuang: persentase kondisi jalan, data populasi, tahun pengakuan resmi, tinggi
  pohon, angka statistik yang tidak bisa dibayangkan penonton.
- Kata pengganti angka: "ratusan", "berjam-jam", "pagi-pagi", "dua kali lipat", "super dingin".

### Kapan pakai "sekitar"
- **Hook**: angka bensin di hook boleh tanpa "sekitar" ("cuma modal bensin 50 ribu"), asal di
  "Habis berapa?" angka yang sama diulang dengan "sekitar".
- **Angka hitungan** (bensin, total): selalu "sekitar … ribuan/jutaan".
- **Angka resmi** (tarif perda, tahun, jarak OSRM): tanpa "sekitar".
- **Harga lama** (lebih dari 12 bulan, misalnya harga kontes ternak): boleh dipakai dengan kata
  lampau: "pernah laku 38 jutaan", bukan "harganya 38 juta".

## 3. Kalimat: deskriptif dan mengalir

(Untuk video rute gaya Tau Grafi. Daftar tempat Jelajah Menyala: 8–9 kata, saling menyambung.)
Tau Grafi rata-rata **12–15 kata per kalimat**, karena memakai rangkaian kota dengan koma dan
frasa deskriptif. Hasil uji yang terlalu pendek (8–11 kata) terasa seperti daftar poin.
- Setiap beat jalur, sorotan, dan tiba **wajib punya satu frasa yang bisa dibayangkan**:
  "aspalnya mulus, lebar, minim lampu merah, dan pemandangannya langsung laut serta perbukitan
  kapur", "jalan lurus membelah padang sabana", "tekstur pulen dengan aroma harum menyengat".
- Sambungkan kalimat dengan "lalu", "tapi", "dan", "sampai", "hingga", "biar".
- Hook **≤ 30 kata (≤ 12 detik)**, berisi 2–3 pertanyaan pendek.

## 4. Sudut yang dicari Tau Grafi (dan sering terlewat)

| Sudut | Contoh asli | Terlewat di uji |
|---|---|---|
| **Varian atau kerabat lokal** yang jarang diketahui | "varian incaran kolektor seperti Krantil dan Simas" | Durian |
| **Penanda arah di peta** (sungai, perbatasan, lereng) | "Sigaluh di selatan Sungai Serayu… hingga Kalibening di perbatasan utara menuju Pekalongan" | Durian |
| **Pengalaman di lokasi** | "makan langsung di kebun petani" | Durian |
| **Fenomena alam yang menjelaskan keunikan** | "suhu turun hingga titik beku dan memunculkan embun es" | Domba |
| **Detail fisik yang lucu atau visual** | "bulu wol lebat hingga menutupi wajah" | Domba |
| **Tingkatan kontes atau harga dari bawah ke atas** | "kelas bibit sampai kelas ekstrem… puluhan juta hingga ratusan juta" | Domba |
| **Spot di tujuan (2–3 nama)** | "Pantai Barat, Pantai Timur, Cagar Alam, Green Canyon" | Pangandaran |
| **Biaya tiket feri sebagai satu angka mudah** | "tiket feri motor sekitar 30 ribuan sekali jalan" | Jakarta–Bali |

Peran 1 (Pemandu Sudut) di `tim-riset.md` **wajib** mengisi kolom-kolom ini.

## 5. Validasi aturan panjang terhadap video asli
| Video | Beat tambahan lolos | Jenis | Kata asli |
|---|---|---|---|
| Jakarta–Surabaya | – (kota besar, tanpa feri; ruas pantai Rembang–Tuban bukan ikon dan hanya 1 sumber → pop-up saja) | ringkas | 194 |
| Jogja–Pangandaran | Persiapan, Tiba (pantai) | rute1 | 247 |
| Jogja–Karimunjawa | Penyeberangan, Tiba (pulau) | rute1 | 250 |
| Surabaya–Labuan Bajo | Penyeberangan ×4 | etape | 256 |
| Jakarta–Bali | Persiapan, Sorotan (Baluran), Penyeberangan, Tiba; >1.000 km | epik | 409 |

## 6. Hal yang bukan gaya Tau Grafi
- **Peringatan musim di video daerah** ("bawa jas hujan ya"). Musim hanya disebut kalau
  menentukan **kapan** objeknya bisa dinikmati (panen, festival).
- **Menyebut sumber di VO** ("menurut Kementerian PU"). Sumber cukup ada di dosir.
- **Promo di VO dengan tanggal rinci.** Kalau harga promo dipakai, tulis "lagi ada promo libur
  akhir tahun", dan tanggalnya taruh di dosir atau di layar.
- **Kalimat pembuka beat yang terlalu formal** ("Rahasianya terletak pada…"). Pakai bahasa
  ngobrol: "Rahasianya di biji."
