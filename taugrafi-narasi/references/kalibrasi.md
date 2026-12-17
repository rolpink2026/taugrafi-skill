# Kalibrasi "Rasa" Tau Grafi (terukur)

Angka di dokumen ini diukur dari 6 naskah asli Tau Grafi. Dokumen ini dibuat setelah **uji buta**:
skill disuruh menarasikan ulang 6 topik tanpa melihat naskah aslinya. Struktur hasilnya sudah
benar, tetapi naskah keluar **terlalu panjang**, **terlalu padat angka** (2–5× lipat), dan
memuat fakta sampingan. Aturan di bawah menutup celah itu. Periksa setiap naskah dengan
`produksi/cek_naskah.py`.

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

### Beat inti dulu, beat tambahan hanya kalau bahannya kuat
Uji Jakarta–Surabaya membuktikan: Tau Grafi **tidak selalu memakai 10 beat**. Untuk rute 780 km
yang sudah terkenal, mereka hanya memakai **beat inti**: Hook, Jalur 1, Jalur 2, Titik berhenti,
Aman nggak?, Habis berapa?, dan Penutup (±190 kata). Panjang naskah ditentukan oleh
**banyaknya bahan menarik**, bukan oleh jarak.

Tambahkan beat berikut **hanya kalau** ada bahan yang benar-benar khas:
- **Persiapan** (+15–20 kata): kalau ada risiko khusus (tanjakan panjang, musim hujan ekstrem, jalur sepi SPBU).
- **Sorotan** (+25–45): pemandangan atau tempat yang membuat orang ingin lewat (sabana Baluran).
- **Penyeberangan** (+25–60): wajib kalau ada feri.
- **Tiba + spot** (+17–22): kalau tujuannya tempat wisata (pantai, pulau), bukan kota besar.

Hasil uji tanpa aturan ini: 269 kata, sedangkan aslinya 194, karena persiapan, sorotan sejarah
(Daendels 1808), dan spot kota ikut dimasukkan.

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

## 5. Hal yang bukan gaya Tau Grafi
- **Peringatan musim di video daerah** ("bawa jas hujan ya"). Musim hanya disebut kalau
  menentukan **kapan** objeknya bisa dinikmati (panen, festival).
- **Menyebut sumber di VO** ("menurut Kementerian PU"). Sumber cukup ada di dosir.
- **Promo di VO dengan tanggal rinci.** Kalau harga promo dipakai, tulis "lagi ada promo libur
  akhir tahun", dan tanggalnya taruh di dosir atau di layar.
- **Kalimat pembuka beat yang terlalu formal** ("Rahasianya terletak pada…"). Pakai bahasa
  ngobrol: "Rahasianya di biji."
