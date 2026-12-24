# Foto, kartu bintang, polaroid, layar terbelah, tiga kartu, daftar centang, pin jatuh

Bagian dari `../spek-jelajah-menyala.md`. Nilai dibaca langsung dari kode pada commit `aed494a` dan diperiksa ulang. Layar 1080x1920, (0,0) kiri atas, waktu dalam detik.
Berkas relatif dari `alat/`; `proyek:` = berkas di folder proyek Wonogiri (`contoh/wonogiri_durian/`, `buat_sb.py` di sini bernama `buat_storyboard.py`).


## 1. Umum
| Hal | Nilai | Sumber |
|---|---|---|
| Urutan lapisan, bawah ke atas | peta 3D > panel koordinat/kompas > label pin > layar digelapkan > foto bundar (gelembung) > foto selayar (layar) > belah > hujan durian > judul > pil > polaroid > kartu info > poster > kredit foto > kipas/cek > stiker > subtitle > kilat transisi > ajakan follow > kredit bawah | `sangar/web/hamparan.js` baris 155-179 |
| Peta digelapkan saat popup besar tampil | warna #05070d; kipas 45%, cek 35%; masuk 0.3 dtk, hilang 0.42 dtk. Judul dan pil tetap terang karena digambar sesudahnya | `sangar/web/popup.js` baris 77-78 |
| Kamus warna untuk kartu dan popup | oranye #f26b1d, hijau #16a34a, biru #1e6fe8, merah #e11d48, kuning #f5b400, ungu #8b3fd9, tosca #0fb5ae, emas #f7b733. Kartu 1-2 ungu, 3-4 oranye, 5-6 tosca, 7 emas | `sangar/web/util.js` baris 40-43 |
| Lapisan paling atas: tanda air | @lewatsiniajah dipasang ffmpeg saat gabung akhir, di atas semua lapisan termasuk foto dan kartu: Poppins SemiBold 36 px putih, garis hitam 45% 2 px, kepekatan 36%, mulai 2.2 dtk, pindah tempat tiap 7 dtk di 7 tempat, memudar 0.7 dtk | `tanda_air.py` baris 11, 18-23 |

## 2. Kartu info
| Hal | Nilai | Sumber |
|---|---|---|
| Kotak kartu | 960 x 272 px, x 60-1020, y 940-1212, sudut bulat 30 px, warna rgba(255,253,247,0.97) (krem hampir putih, bukan kaca buram) | `sangar/web/hamparan.js` baris 498-505 |
| Letak kartu di storyboard | y = 940 dan cap_y = -34 untuk semua kartu; pemicu dan durasi dalam detik adegan | `proyek:buat_sb.py` baris 53 |
| Bayangan kartu | rgba(0,0,0,0.5), kabur 40 px, turun 18 px | `sangar/web/hamparan.js` baris 504 |
| Garis aksen kiri | lebar 12 px, setinggi kartu, warna kartu | `sangar/web/hamparan.js` baris 512 |
| Foto di dalam kartu | 232 x 232 px, x 86-318, y 960-1192, sudut bulat 20 px, dipotong dari tengah; membesar 1.00 ke 1.08 dengan laju tetap selama durasi dibagi cepat, lalu diam di 1.08 (Orchard 1.37 dtk, Ida 1.76, Nung 3.03, Bolo 3.97, Gibran 1.20, Dim Dim 2.08, Pogog 3.24) | `sangar/web/hamparan.js` baris 514-519 |
| Kredit di bawah foto kartu | Poppins SemiBold 15 px, #f2f5f8, di pil tinggi 24 px sudut 12 px warna rgba(8,12,20,0.72), lebar = teks + 18 px, di tengah foto (x 202), y 1160-1184 (sisi bawah pil 8 px di atas tepi bawah foto) | `sangar/web/hamparan.js` baris 520-521 |
| Bulatan nomor di pojok kiri atas | jari-jari 34 px, pusat (94, 966), isi warna kartu, garis putih 5 px, angka putih Poppins ExtraBold 39 px, bayangan rgba(0,0,0,0.35) kabur 12. Meletup mulai 0.3 dtk, pegas 2.2 Hz redaman 0.45 | `sangar/web/hamparan.js` baris 529-532 |
| Nama tempat | Poppins ExtraBold 44 px, #1b1b1b, rata kiri x 346, garis dasar y 1004; bila lebih dari 644 px mengecil 2 px demi 2 px sampai 28 px (di video ini semua tetap 44 px) | `sangar/web/hamparan.js` baris 534-537 |
| Baris lokasi | Poppins SemiBold 25 px, #6a6a6a, x 346, garis dasar y 1040 | `sangar/web/hamparan.js` baris 538 |
| Angka rating berlari | Poppins ExtraBold 58 px, #1b1b1b, x 346, garis dasar y 1114; naik dari 0,0 ke nilai mulai 0.5 dtk selama 0.9 dtk (cepat lalu pelan), satu angka desimal memakai koma | `sangar/web/hamparan.js` baris 541-542 |
| Bintang: letak dan warna | 5 bintang jari-jari 25 px, pusat x 483, 541, 599, 657, 715 (jarak 58 px), y 1094; kosong #d9d4c7, terisi #ffc21f dengan garis #b77800 tebal 2.5 px; bintang terakhir terisi sesuai desimal (4,6 = 60%) | `sangar/web/hamparan.js` baris 543-551 |
| Bintang: gerak menancap | mulai 0.55 dtk, bergiliran tiap 0.17 dtk; jatuh dari 260 px di atas selama 0.22 dtk (makin cepat) sambil berputar 5.5 radian ke 0 dan mengecil 1.3x ke 1x; sesudah menancap skala tegak = 1 + 0.45 x e^(-10u) x sin(34u) (nyatanya memanjang sampai 1.30x lalu gepeng 0.88x, mereda), skala datar = 1/akar(skala tegak). Semua waktu dibagi cepat | `sangar/web/hamparan.js` baris 545-549 |
| Percikan tiap bintang menancap | 8 garis pendek 4 px + satu cincin 3 px, warna #ffb000, menyebar selama 0.58 dtk; cincin dari jari-jari 25 ke 55 px | `sangar/web/hamparan.js` baris 552-556 |
| Jumlah ulasan | tulisan "(26)", Poppins SemiBold 24 px, #6a6a6a, x 754, garis dasar y 1104; angka naik mulai 0.7 dtk selama 1.1 dtk | `sangar/web/hamparan.js` baris 559-560 |
| Panjang tulisan pil info di kartu (batas) | paling panjang 249 px pada kartu berfoto (sekitar 18 huruf; "Makan di tempat" muat, "Bisa makan di tempat" 259 px tidak) dan 340 px pada kartu tanpa foto bernomor; lebih dari itu mesin memotongnya jadi "…". Diperiksa otomatis bagian 5b | `cek_gaya.py`, `sangar/web/hamparan.js` baris 562-571 |
| Chip info: ukuran dan letak | 2 kolom, tiap chip 315 x 50 px, sudut 25 px, x 346 dan 675, jarak antar kolom 14 px, antar baris 62 px; y 1136 bila ada rating, y 1058 dan 1120 bila tanpa rating (kartu Dim Dim) | `sangar/web/hamparan.js` baris 565-567 |
| Chip info: rupa | isi warna kartu 14%, garis warna kartu 55% tebal 2.5 px; ikon warna kartu 30 px dari kiri; teks Poppins SemiBold 23 px #262626 mulai 54 px dari kiri. Ikon: jam, parkir, cek, pohon, kalender, uang, pin | `sangar/web/hamparan.js` baris 567-571 |
| Chip info: muncul | chip pertama 1.45 dtk, berikutnya tiap 0.2 dtk, membesar pegas 2.4 Hz redaman 0.5, paling besar 1.15x | `sangar/web/hamparan.js` baris 564-566 |
| Cap stempel: rupa | pusat (870, 900) di pojok kanan atas kartu, miring -0.18 radian (-10.3 derajat); Poppins ExtraBold 32 px #e0283c, kotak tinggi 64 px sudut 12 px, lebar = teks + 44 px, isi rgba(255,253,247,0.92), garis luar 6 px dan garis dalam 2.5 px #e0283c | `sangar/web/hamparan.js` baris 574-579 |
| Cap stempel: gerak menghantam | mulai 2.35 dtk; mengecil dari 2.6x ke 1x dalam 0.18 dtk; 12 titik merah memercik 0.54 dtk | `sangar/web/hamparan.js` baris 573-583 |
| Kartu bergetar saat dicap | mulai 0.16 dtk sesudah cap datang, selama 0.35 dtk (dibagi cepat); geser kiri-kanan = 8 x sin(pi x u) x e^(-2.5u) x sin(90t), nyatanya paling besar sekitar 3 px, mereda | `sangar/web/hamparan.js` baris 500-501 |
| Kilau menyapu kartu | mulai 0.45 dtk selama 0.7 dtk, kiri ke kanan, pita putih 240 px, paling terang 55% | `sangar/web/hamparan.js` baris 524-526 |
| Kartu masuk | naik 560 px dari bawah dengan pegas 1.6 Hz redaman 0.5, putaran 0.1 radian menjadi lurus, muncul dalam 0.15 dtk | `sangar/web/hamparan.js` baris 497-503 |
| Kartu keluar | 0.5 dtk, makin cepat, meluncur 1150 px ke kiri, berputar -0.12 radian sambil memudar | `sangar/web/hamparan.js` baris 497-503 |
| Pemercepat isi kartu (cepat) | semua waktu isi kartu dibagi angka ini, waktu keluar tidak: Orchard 1.7, Ida 1.8, Nung 1.6, Bolo 1.5, Gibran 2.1, Dim Dim 1.4, Pogog 1.4. Contoh cap Orchard: 2.35/1.7 = 1.38 dtk | `sangar/web/hamparan.js` baris 495 |
| Jadwal 7 kartu (detik video, lama tampil) | Orchard 37.98 (2.33), Ida 44.78 (3.17), Nung 58.05 (4.85), Bolo 68.73 (5.95), Gibran 82.51 (2.53), Dim Dim 95.95 (2.91), Pogog 107.87 (4.54). Cap hanya di Orchard "BUKA TIAP HARI", Bolo "BISA DIGANTI!", Gibran "SAMPAI MALAM!", Dim Dim "BERGARANSI!" | `proyek:buat_sb.py` baris 90, 95, 100, 105, 110, 115, 120 |
| Bunyi kartu info | kibas 0.8 saat masuk; dug 0.45 tiap bintang (0.75 dtk + 0.17 dtk per bintang); ding 0.7 di 1.45 dtk; pop 0.45 tiap chip; hantam 0.9 di 2.5 dtk untuk cap (semua dibagi cepat) | `sangar/web/main.js` baris 92-97 |
| Isi kartu 1 Orchard | foto orchsaung, kredit GOOGLE MAPS, lokasi "Blumbang, Wonoharjo, Kec. Wonogiri", rating 4,6, ulasan 26, chip: jam "10.00–16.00", pohon "Makan di kebun" | `proyek:buat_sb.py` baris 90 |
| Isi kartu 2 Ida Puguh | nama "Kebun Durian Ida Puguh", foto idadaging2, kredit GOOGLE MAPS, lokasi "Setro, Wonoharjo, Kec. Wonogiri", rating 5,0, ulasan 8, chip: pohon "Makan di kebun", jam "Tanya jam dulu", tanpa cap | `proyek:buat_sb.py` baris 95 |
| Isi kartu 3 Nung Durian | foto nungbelah, kredit GOOGLE MAPS, lokasi "Trawas, Kasihan, Ngadirojo", rating 5,0, ulasan 11, chip: cek "Bergaransi", jam "Tanya jam dulu", tanpa cap | `proyek:buat_sb.py` baris 100 |
| Isi kartu 4 Bolo Duren | foto bolomeja, kredit GOOGLE MAPS, lokasi "Rejosari, Ngadirojo Kidul", rating 4,6, ulasan 10, chip: jam "09.00–20.00", parkir "Parkir gratis" | `proyek:buat_sb.py` baris 105 |
| Isi kartu 5 Gibran Durian | foto gibrandaging, kredit GOOGLE MAPS, lokasi "Bulak Kulon, Gunan, Slogohimo", rating 5,0, ulasan 6, chip: jam "09.00–23.00", jam "Senin dari 11.00" | `proyek:buat_sb.py` baris 110 |
| Isi kartu 6 Dim Dim (tanpa rating) | nama "Dim Dim Durian", foto dimduduk, kredit KORAN MEDIA RAKYAT, lokasi "Desa Soco, Slogohimo", tanpa rating dan ulasan, 4 chip: uang "Rp25–100 rb/buah", kalender "Harga Jan 2026", cek "Makan di tempat", pin "Titik perkiraan" | `proyek:buat_sb.py` baris 115 |
| Isi kartu 7 Pogog | nama "Desa Wisata Durian Pogog", foto pogogdaging, kredit DETIKJATENG, lokasi "Pogog, Tengger, Puhpelem", rating 4,3, ulasan 141, chip: uang "Rp50 ribu/kg", kalender "Harga Des 2023", tanpa cap | `proyek:buat_sb.py` baris 120 |
| Rupa ikon chip | garis 3.5 px ujung bulat, warna kartu: jam = lingkaran jari-jari 14 px berjarum; parkir = kotak 28 x 28 px sudut 6 berhuruf P putih 22 px; cek = lingkaran penuh jari-jari 14 px dengan centang putih; pohon = segitiga 24 x 21 px + batang 6 x 9 px; kalender = kotak 28 x 26 px; uang = kotak 32 x 20 px + lingkaran 5 px; pin = kepala jari-jari 10 px | `sangar/web/hamparan.js` baris 43-54 |
| Batas panjang teks chip | paling lebar 249 px (lebar chip 315 - 66); lebih dari itu dipotong dan diberi tanda "…". Di video ini semua muat (terpanjang 216 px) | `sangar/web/hamparan.js` baris 570 |

## 3. Polaroid
| Hal | Nilai | Sumber |
|---|---|---|
| Bingkai dan foto | foto 560 x 437 px; bingkai 596 x 547 px warna #fbf8f1, tepi 18 px di kiri, kanan, atas dan 92 px di bawah untuk tulisan | `sangar/web/hamparan.js` baris 471-475 |
| Letak dan miring | pusat x 660 (sisi 1, miring -5 derajat) atau x 420 (sisi -1, miring +5 derajat); y per foto 780-830 | `sangar/web/hamparan.js` baris 471-472 |
| Bayangan dan gerak foto | bayangan rgba(0,0,0,0.55) kabur 30 px turun 14 px; foto membesar pelan 1.00 ke 1.06 | `sangar/web/hamparan.js` baris 474-480 |
| Selotip | 140 x 32 px, rgba(255,236,160,0.78), di tengah tepi atas (16 px di atas foto), miring -0.06 radian | `sangar/web/hamparan.js` baris 481 |
| Tulisan di bingkai | judul Poppins ExtraBold 40 px #1d1d1d, 44 px di bawah foto; kredit Poppins SemiBold 17 px #6b6b6b, 80 px di bawah foto; keduanya di tengah | `sangar/web/hamparan.js` baris 482-484 |
| Masuk dan keluar | masuk: jatuh dari 260 px di atas, putaran 0.5 radian, skala 0.85 ke 1, pegas 1.8 Hz redaman 0.48, muncul 0.12 dtk. Keluar: 0.45 dtk makin cepat, geser 900 px ke arah sisi, putar 0.6 radian, memudar | `sangar/web/hamparan.js` baris 470-473 |
| Lima polaroid di video ini | 89.30 dtk dimjumbo "DIM DIM DURIAN" sisi 1 y 780 (2.58 dtk); 103.53 pogogpohon "KEBUN DI POGOG" sisi -1 y 800 (4.14); 116.37 pogogtali "DIIKAT DI POHON" sisi -1 y 830 (2.73); 123.76 rekor10 "REKOR 2019 DI POGOG" sisi -1 y 830 (2.95); 126.86 pogogdaging "MONTONG POGOG" sisi 1 y 820 (6.56) | `proyek:buat_sb.py` baris 113, 118, 122, 126 |
| Bunyi polaroid | kibas 0.9 saat masuk, jepret 0.8 pada 0.35 dtk | `sangar/web/main.js` baris 91 |
| Potongan foto polaroid | perbandingan tinggi : lebar = 0.78, foto menutupi penuh kotak 560 x 437 px dan dipotong rata dari tengah | `sangar/web/hamparan.js` baris 471, 476-477 |
| Kredit di bingkai polaroid | dimjumbo "JOGLOSEMAR NEWS"; pogogpohon "RADAR SOLO · 2022"; pogogtali "VIDEO GOOGLE MAPS · POGOG"; rekor10 "YOUTUBE WONOGIREN"; pogogdaging "DETIKJATENG" | `proyek:buat_sb.py` baris 113, 118, 122, 126 |

## 4. Foto selayar hidup
| Hal | Nilai | Sumber |
|---|---|---|
| Dipakai 7 kali (detik video, lama) | orchpohon 33.92 (1.91), orchdaging 35.68 (2.40), idakebun 42.11 (2.77), idadaging 47.95 (2.50), nungdaging 55.26 (2.64), bololapak 66.10 (2.58), gibranpohon 80.59 (1.92). Fokus [0.5, 0.5], kecuali orchpohon [0.55, 0.5] dan gibranpohon [0.5, 0.45] | `proyek:buat_sb.py` baris 85, 89, 94, 99, 104, 109 |
| Peta kedalaman tiap foto | dibuat Depth Anything V2 Small, dinormalkan dari persentil 1 sampai 99 lalu dibatasi 0-1, diubah ke lebar 540 px (540 x 960), MaxFilter(5) = jendela 5 x 5 px (benda dekat melebar 2 px tiap sisi), lalu GaussianBlur radius 3 px, disimpan foto/<nama>.dalam.png (putih = dekat). Foto aslinya 1296 x 2304 px | `sangar/kedalaman.py` baris 5-11 |
| Masuk lingkaran dari pin | 0.5 dtk, pelan-cepat-pelan; jari-jari 26 ke 2250 px, pusat bergerak dari kepala pin ke (540, 960) | `sangar/web/popup.js` baris 125-128 |
| Keluar lingkaran kembali ke pin | 0.42 dtk terakhir dari durasi; jari-jari 2250 mengecil ke 0, pusat kembali ke pin. Bila pin tak terlihat, titiknya (540, 860) | `sangar/web/popup.js` baris 125-127 |
| Cincin tepi lingkaran | garis putih 14 px + garis emas #f7b733 6 px di 10 px lebih luar, bayangan rgba(0,0,0,0.5) kabur 24; hanya saat jari-jari di bawah 1500 px | `sangar/web/popup.js` baris 140 |
| Zoom dasar | 1.04 ke 1.16 selama durasi, laju tetap | `sangar/web/popup.js` baris 127 |
| Paralaks geser (gerak [1, 0.35], kuat 1) | kamera bergeser dari -1 ke +1: mendatar 0.060 x lebar, tegak 0.040 x 0.35 x tinggi, dikali kedalaman. Hasil di layar: benda paling dekat ±36 px mendatar dan ±15 px tegak, latar paling jauh ±29 px dan ±12 px ke arah sebaliknya | `sangar/web/fotohidup.js` baris 17-19 |
| Paralaks maju (benda depan menonjol) | kekuatan naik 0.05 ke 0.25; benda paling dekat membesar sekitar 1.03x di awal menjadi 1.16x di akhir dibanding bidang tengah | `sangar/web/fotohidup.js` baris 19 |
| Titik diam dan latar | kedalaman 0.45 tidak bergeser; titik foto dicari 7 putaran; latar tidak diburamkan (buram 0) karena penonton mengira foto pecah | `sangar/web/fotohidup.js` baris 11, 17, 19 |
| Bayangan gelap atas dan bawah | bawah: y 1056 ke 1920, hitam 0 ke 66%; atas: y 0 ke 614, hitam 50% ke 0 | `sangar/web/popup.js` baris 136-137 |
| Kilau menyapu foto | mulai 0.45 dtk selama 0.8 dtk, kiri ke kanan, pita 320 px sedikit miring, rgba(255,244,200,0.30) | `sangar/web/popup.js` baris 138 |
| Kredit foto | Poppins SemiBold 20 px #f2f5f8 di pil tinggi 36 px sudut 18 px rgba(8,12,20,0.62), y 300-336, menempel 36 px dari kanan, lebar = teks + 30 px, kepekatan 90%; muncul 0.5 dtk (0.3 dtk), hilang sebelum lingkaran keluar (0.2 dtk) | `sangar/web/popup.js` baris 141 |
| Bunyi foto selayar | whoosh 0.8 saat mulai, jepret 0.8 pada 0.35 dtk, kibas 0.7 pada 0.42 dtk sebelum selesai | `sangar/web/popup.js` baris 298 |
| Teks kredit foto selayar | pola "Foto: Google Maps · <nama tempat>": Orchard Blumbang Farm (orchpohon, orchdaging), Ida Puguh, Nung Durian, Bolo Duren, Gibran Durian. Foto utuh: "Foto: Portalika · Dim Dim, Januari 2024" dan "Foto: Radar Solo · Pogog, Desember 2023" | `proyek:buat_sb.py` baris 84, 89, 94, 99, 104, 109, 114, 123 |

## 5. Foto utuh di atas peta
| Hal | Nilai | Sumber |
|---|---|---|
| Kapan dipakai | untuk foto mendatar yang tidak boleh terpotong: dimlebar 92.03 dtk (3.67 dtk) dan pogogikat 119.45 dtk (3.66 dtk), dengan utuh=True dan latar='peta' | `proyek:buat_sb.py` baris 114, 123 |
| Ukuran dan letak | lebar 1010 px, tinggi ikut foto (maks 860), pusat (540, 860). dimlebar tinggi 466 px (y 627-1093), pogogikat 567 px (y 576-1144) | `sangar/web/popup.js` baris 131-132 |
| Bingkai dan bayangan | bingkai putih #fff tebal 14 px, sudut luar 30 px, sudut foto 20 px; bayangan rgba(0,0,0,0.6) kabur 50 px turun 22 px | `sangar/web/popup.js` baris 132-133 |
| Gerak | meletup mulai 0.12 dtk, pegas 2.0 Hz redaman 0.5, paling besar 1.06x; miring -0.02 radian, bergoyang ±0.012 radian; foto membesar 1.02 ke 1.11 | `sangar/web/popup.js` baris 131-133 |
| Latar peta | peta di belakang tetap tajam, tidak diburamkan; tanpa cincin putih-emas; lingkaran masuk/keluar, gelap atas-bawah, kilau, dan kredit sama dengan foto selayar | `sangar/web/popup.js` baris 130, 136-141 |

## 6. Foto bundar (gelembung)
| Hal | Nilai | Sumber |
|---|---|---|
| Rupa | foto jari-jari 78 px, piring putih 87 px, garis warna 6 px di jari-jari 83; bayangan rgba(0,0,0,0.5) kabur 28 turun 10; foto berdenyut 1.03 sampai 1.13x | `sangar/web/popup.js` baris 148-151 |
| Jarak foto dari pin (dx, dy px) | 1 Orchard (-130, -215), 2 Ida (245, -215), 3 Nung (-225, -350), 4 Bolo (230, -285), 5 Gibran (-255, 40), 6 Dim Dim (262, 120), 7 Pogog (245, 62). Sama di pembuka dan penutup | `proyek:buat_sb.py` baris 68, 135, 137 |
| Batas letak dan ayunan | x dijaga 104 sampai 976, y dijaga 330 sampai 1180, lalu naik-turun ±7 px terus-menerus | `sangar/web/popup.js` baris 148 |
| Garis penghubung ke pin | putih 7 px dari bawah foto (0.8 jari-jari) ke kepala pin, bayangan rgba(0,0,0,0.5) kabur 10 | `sangar/web/popup.js` baris 149 |
| Muncul dan hilang | meletup dengan pegas 2.1 Hz redaman 0.42 (puncak sekitar 1.23x), hilang mengecil 0.3 dtk; bunyi pop 0.8 | `sangar/web/popup.js` baris 147, 299 |
| Cincin denyut saat muncul | 0.55 dtk; jari-jari = jari-jari foto saat itu (78 px x pegas) + 20 + 80 x (1 - (1-u)^3): mulai sekitar 20 px, puncak sekitar 187 px di 0.3 dtk, akhir sekitar 174 px; tebal 9 ke 1 px, warna titik, kepekatan 100% ke 0 | `sangar/web/popup.js` baris 152 |
| Bulatan nomor | jari-jari 27 px di kiri atas foto (geser -56 px, -56 px), isi warna titik, garis putih 5 px, angka putih Poppins ExtraBold 32 px | `sangar/web/popup.js` baris 153 |
| Label nama di bawah foto | kotak putih tinggi 42 px sudut 12 px, 12 px di bawah foto, lebar = teks + 34 px; strip warna titik 8 px di kiri; Poppins ExtraBold 23 px #26221b; bayangan rgba(0,0,0,0.45) kabur 10 turun 4. Label pin kecil disembunyikan selama ini tampil | `sangar/web/popup.js` baris 74, 154 |
| Jadwal | pembuka: tiap foto muncul 0.3 dtk sesudah pinnya jatuh (3.97, 4.27, 5.03, 5.28, 5.53, 5.78, 6.23 dtk), hilang bersama 0.1 dtk sebelum adegan habis. Penutup: mulai 162.92 dtk, bergiliran tiap 0.1 dtk | `proyek:buat_sb.py` baris 67, 71, 137 |
| Berkas foto dan titik fokus tiap gelembung | 1 orchpohon [0.55, 0.55], 2 idakebun [0.5, 0.55], 3 nungdaging [0.5, 0.42], 4 bololapak [0.5, 0.5], 5 gibranpohon [0.5, 0.36], 6 dimjumbo [0.28, 0.5], 7 pogogpohon [0.28, 0.45]. Sama di pembuka dan penutup | `proyek:buat_sb.py` baris 68 |
| Hilang di penutup | semua gelembung penutup mulai mengecil bersama di 168.09 dtk (0.2 dtk sebelum adegan suara habis), jadi masih sempat terlihat bersama panel ajakan follow yang mulai 167.50 dtk | `proyek:buat_sb.py` baris 137 |

## 7. Belah (mi ayam bakso)
| Hal | Nilai | Sumber |
|---|---|---|
| Setelan | mulai 8.43 dtk, teriris 2.9 dtk kemudian (11.33 dtk, 0.08 dtk sebelum kata "Tapi"), selesai 1.0 dtk sesudah irisan; garis iris miring -14 derajat lewat (540, 1056) | `proyek:buat_sb.py` baris 76 |
| Masuk lingkaran | 0.45 dtk dari tengah layar (540, 960), jari-jari 0 ke 1120 px, pelan-cepat-pelan, tanpa garis tepi | `sangar/web/popup.js` baris 92 |
| Kilat pisau | mulai 0.10 dtk sebelum irisan, terlihat sekitar 0.25 dtk; bilah putih runcing dua ujung menyapu lintasan 2600 px (-1300 ke +1300 dari titik 540,1056) searah garis iris, ujung depan sampai dalam 0.16 dtk dan ekor menyusul 0.088 dtk kemudian, panjang bilah paling besar 1430 px, paling tebal sekitar 17 px, pendar #fff3b0 kabur 50, mode cahaya tambah (lighter) | `sangar/web/popup.js` baris 108-112 |
| Dua belahan terbuka | tiap belahan bergeser 7 px dalam 0.08 dtk (celah 14 px), lalu mulai 0.1 dtk sesudah irisan masing-masing meluncur 1500 px ke arah berlawanan, tegak lurus garis iris, selama 0.75 dtk makin cepat, sambil berputar 0.22 radian berlawanan arah; peta terlihat di baliknya | `sangar/web/popup.js` baris 93-98 |
| Getar dan hentak saat teriris | getar mendatar sekitar 14 px mereda dalam 0.28 dtk; gambar tersentak membesar 5% lalu mereda. Sebelumnya gambar membesar 1.5% per detik | `sangar/web/popup.js` baris 94-95 |
| Tepi irisan menyala | pita 34 px di tiap belahan: #fff6c8 ke #ffd23f (di 35%) ke tembus pandang | `sangar/web/popup.js` baris 103-105 |
| Serpihan | 46 segitiga ukuran 9-24 px warna #ffd23f, #fff1a8, #8a9a2c; terlempar 500-1400 px/dtk ke dua sisi garis iris, jatuh 1100 x detik kuadrat px, hilang sekitar 0.83 dtk | `sangar/web/popup.js` baris 114-117 |
| Latar poster | gradasi bundar #ffcf4a (tengah), #f2651f (45%), #8f1410 (tepi, jari-jari 1350); 18 sinar rgba(120,14,8,0.42) berputar 0.10 radian/dtk; titik halus rgba(190,255,240,0.13) di pinggir. Bagian bawah mulai y 1190 digelapkan sampai 62% | `sangar/web/komik.js` baris 57-59 |
| Gambar mangkuk | foto/bakso_stiker.png lebar 920 px (tinggi sekitar 855), pusat (540, 1055), muncul 0.05 dtk dengan pegas 2.4 Hz redaman 0.42 (maks 1.12x), naik-turun ±10 px, bergoyang ±0.03 radian | `proyek:buat_sb.py` baris 78 |
| Tulisan poster | Lilita One bergaris putih: "MI AYAM" krem fs 225, tampil sekitar 189 px, pusat y sekitar 233, muncul 1.60 dtk; "BAKSO!" oranye fs 285, tampil sekitar 231 px, pusat y sekitar 478, muncul 2.14 dtk (0.12 dan 0.10 dtk sebelum diucapkan). Tiap baris dikecilkan sampai lebar gambarnya paling besar 1040 px. Pegas 2.6 Hz redaman 0.4 (maks 1.2x), miring -0.035 radian, goyang ±0.008 | `proyek:buat_sb.py` baris 77 |
| Uap | 6 garis putih meliuk panjang 150 px, tebal 17 ke 11 px, jarak 110 px, mulai y 750 naik 230 px, kepekatan paling tinggi 62%, meliuk ±24 px, mulai terlihat 0.4 dtk | `sangar/web/komik.js` baris 66-68 |
| Bunyi | tiap baris tulisan: pop 1 dan dug 0.6; sabet 1 pada 0.12 dtk sebelum irisan; krek 1 pada 0.02 dtk sesudah irisan | `sangar/web/popup.js` baris 297 |

## 8. Kipas (tiga kartu)
| Hal | Nilai | Sumber |
|---|---|---|
| Rupa satu kartu | 640 x 760 px, sudut 34 px, #fffdf7, bayangan rgba(0,0,0,0.6) kabur 44 turun 20; foto 612 x 610 px sudut 24 px dengan tepi 14 px, zoom berdenyut 1.00-1.10 | `sangar/web/popup.js` baris 158-161, 223 |
| Pita warna dan tulisan kartu | pita 612 x 114 px sudut 22 px warna kartu (hijau, oranye, kuning); judul putih Poppins ExtraBold 62 px; baris kedua Poppins SemiBold 29 px, mengecil bila tidak muat | `sangar/web/popup.js` baris 162-163, 223 |
| Posisi berjajar | skala 0.52 (333 x 395 px), pusat x 240, 540, 840; y 741 untuk kiri dan kanan, 695 untuk tengah; miring -0.16, 0, +0.16 radian (9 derajat) | `sangar/web/popup.js` baris 222 |
| Posisi kartu yang disebut | maju ke pusat (540, 990) ukuran penuh, menutupi y 610-1370, miring -0.02 ±0.012 radian; pindah maju atau mundur 0.42 dtk pelan-cepat-pelan | `sangar/web/popup.js` baris 218, 222 |
| Masuk, keluar, redup | masuk dari 1200 px di bawah, bergiliran 0.12 dtk, pegas 1.8 Hz redaman 0.52; keluar 0.42 dtk jatuh 1300 px. Kartu yang tidak disebut digelapkan 30% rgba(6,9,16) | `sangar/web/popup.js` baris 217-224 |
| Cap harga di kartu | di kanan atas kartu (188, -330 dari pusat), miring +0.2 radian; Poppins ExtraBold 46 px #e0283c, kotak tinggi 84 px sudut 16 px isi #fffdf7 garis 8 px #e0283c, lebar = teks + 50 px. Menghantam 0.55 dtk sesudah kartu maju: 2.4x ke 1x dalam 0.18 dtk | `sangar/web/popup.js` baris 225 |
| Catatan sumber di bawah kartu | Poppins SemiBold 22 px #f2f5f8 di pil tinggi 44 px sudut 22 px rgba(8,12,20,0.72), pusat (540, 1422), muncul 0.8 dtk selama 0.4 dtk | `sangar/web/popup.js` baris 228 |
| Isi kipas harga | y 930, mulai 133.98 dtk selama 11.45 dtk. LOKAL maju 137.48 cap "MULAI Rp25 RB"; MONTONG 140.00 cap "Rp50–60 RB"; MUSANG KING 142.98 cap "±Rp200 RB" | `proyek:buat_sb.py` baris 129-131 |
| Isi kipas penutup | y 930, mulai 157.57 dtk selama 4.25 dtk. TIM KEBUN maju 158.50 cap "ADEM!"; TIM LAPAK 159.44 cap "PRAKTIS!"; TIM POGOG 160.50 cap "10 KILO!" | `proyek:buat_sb.py` baris 137 |
| Bunyi kipas | kibas 0.6 tiap kartu masuk, whoosh 0.6 tiap kartu maju, hantam 0.7 untuk cap pada 0.72 dtk | `sangar/web/popup.js` baris 302 |
| Isi kartu kipas harga | LOKAL: foto lokal, "per buah · Soco, Januari 2026", hijau, fokus [0.45, 0.5]; MONTONG: foto mt, "per kilo · Pogog 2023, Gunan 2025", oranye, fokus [0.5, 0.5]; MUSANG KING: foto mk, "per kilo · Gunan, Januari 2025", kuning, fokus [0.5, 0.5]. Catatan: "FOTO CONTOH: KORAN MEDIA RAKYAT · YEAR OF THE DURIAN · JOHOR KAKI" | `proyek:buat_sb.py` baris 129-131 |
| Isi kartu kipas penutup | TIM KEBUN: foto idakebun, "Orchard dan Ida Puguh", hijau, fokus [0.5, 0.55]; TIM LAPAK: foto bololapak, "Nung, Bolo, Gibran, Dim Dim", oranye; TIM POGOG: foto rekor10, "semua ditunggu jatuh", kuning. Catatan: "FOTO: GOOGLE MAPS · YOUTUBE WONOGIREN" | `proyek:buat_sb.py` baris 137 |
| Urutan tumpuk dan syarat cap | kartu yang paling maju digambar terakhir (paling depan); cap harga hanya tampil selama kartu itu maju lebih dari 60%, muncul memudar masuk 0.08 dtk | `sangar/web/popup.js` baris 219, 225 |

## 9. Cek (daftar centang)
| Hal | Nilai | Sumber |
|---|---|---|
| Kotak kartu | 880 x 902 px (4 baris), pusat (540, 935), y 484-1386, sudut 40 px, #fffdf7, miring -0.012 radian, bayangan rgba(0,0,0,0.55) kabur 46 turun 20 | `sangar/web/popup.js` baris 233-235 |
| Foto dan kepala kartu | foto selebar kartu tinggi 250 px, membesar 1.04 ke 1.12; di bawahnya pita hijau #16a34a tinggi 112 px berisi judul putih Poppins ExtraBold 58 px, pusat y sekitar 794 | `sangar/web/popup.js` baris 236-237 |
| Kotak centang | 68 x 68 px sudut 18 px, pusat x 194, y 925, 1047, 1169, 1291 (jarak 122 px); belum: isi #ece7da garis #cfc8b6 5 px; sudah: isi dan garis hijau #16a34a, ukuran = 1 + 0.35 x e^(-9u) x sin(30u) (nyatanya sampai 1.23x lalu 0.91x, mereda) | `sangar/web/popup.js` baris 239-241 |
| Goresan centang | putih 12 px ujung bulat, tergambar 0.26 dtk lewat titik (-17, 1), (-4, 15), (19, -15) dari pusat kotak | `sangar/web/popup.js` baris 242 |
| Teks dan sorotan baris | Poppins ExtraBold 47 px mulai x 268, belum #9b9484, sudah #161616; sorotan warna hijau 20% setinggi 76 px sudut 18 px melebar sampai 670 px dalam 0.4 dtk | `sangar/web/popup.js` baris 240, 243 |
| Masuk dan keluar | naik 1200 px dari bawah, pegas 1.7 Hz redaman 0.52, putaran 0.14 radian menjadi lurus; keluar 0.42 dtk ke kanan 1200 px sambil berputar 0.2 radian | `sangar/web/popup.js` baris 234-235 |
| Isi dan waktu | 146.18 dtk selama 10.64 dtk, judul "BIAR NGGAK ZONK", foto bolomeja. Centang: Pastikan sudah buka 146.76; Cek cuaca 152.40; Bawa uang tunai 153.90; Sepakati harga di awal 155.42 (tiap centang 0.12 dtk sebelum katanya diucapkan). Kredit foto di kanan atas y 300 | `proyek:buat_sb.py` baris 132-133 |
| Bunyi cek | kibas 0.8 saat masuk; tiap centang pop 0.8 lalu ding 0.7 pada 0.1 dtk | `sangar/web/popup.js` baris 303 |
| Kredit foto kartu cek | "Foto: Google Maps · Bolo Duren", rupa sama dengan kredit foto selayar (20 px, pil 36 px, y 300-336, 36 px dari kanan); muncul mulai 0.5 dtk selama 0.3 dtk, memudar dalam 0.25 dtk terakhir. Fokus foto kartu [0.5, 0.6] | `sangar/web/popup.js` baris 82-84 |

## 10. Hujan durian
| Hal | Nilai | Sumber |
|---|---|---|
| Gerak jatuh dan pantul | jatuh dari y -160 dengan gravitasi 3000 px per detik kuadrat ke lantai y 1990, memantul sekali 900-1250 px/dtk; x awal 60-1020, melayang ±110 px/dtk, berputar sampai ±4.5 radian/dtk | `sangar/web/popup.js` baris 285-289 |
| Ukuran dan jadwal muncul | tiap durian 120-240 px, waktu jatuh diacak dalam 72% pertama durasi, bayangan rgba(0,0,0,0.4) kabur 18 | `sangar/web/popup.js` baris 287, 289 |
| Gambar durian | gambar vektor 2D di kanvas 260 x 260 px tanpa wajah: badan lonjong jari-jari 88 x 100 px (badan 176 x 200 px), tepi bergerigi 68 titik selang-seling 1.13x dan 0.93x, gradasi bundar #d8d765 (tengah), #93a12f (50%), #4d5a16 (tepi), garis #3a4410 4 px, tangkai #6b4a24 16 px. Saat jatuh diperkecil ke 120-240 px. Bukan durian 3D | `sangar/web/popup.js` baris 41-52 |
| Tiga kemunculan | 13.33 dtk 20 buah 1.9 dtk; 110.31 dtk 24 buah 2.0 dtk; 117.72 dtk 34 buah 2.0 dtk. Semua belakang=True: jatuh di balik judul, pil, dan kartu | `proyek:buat_sb.py` baris 79, 119, 123 |
| Bunyi hujan durian | paling banyak 9 bunyi dug volume 0.35, waktunya mulai + 0.75 dtk + acak x durasi x 0.72 (mengikuti 9 durian pertama) | `sangar/web/popup.js` baris 307 |
| Hujan jatuh di DEPAN foto selayar | hujan digambar sesudah foto bundar, foto selayar dan belah. Jadi di 119.45 sampai sekitar 121.1 dtk, sisa hujan (mulai 117.72) lewat di depan foto pogogikat. Tiap hujan paling lama durasi + 1.4 dtk | `sangar/web/popup.js` baris 79-80, 285 |
| Duri pada gambar durian | segitiga 18 x 19 px berjarak 21 px mendatar dan tegak (baris ganjil geser 10 px) di dalam lonjong 82 x 94 px; warna rgba(238,236,150,0.42), separuh kanan digelapkan rgba(40,50,10,0.35) | `sangar/web/popup.js` baris 48-52 |

## 11. Pin jatuh dan riak
| Hal | Nilai | Sumber |
|---|---|---|
| Pin jatuh dan memantul | jatuh 0.45 dtk makin cepat dari 14x ukuran pin; memantul 0.9 x ukuran pin x e^(-6u) x /sin(14u)/; badan pin: skala tegak = 1 + 0.35 x e^(-9u) x sin(30u) (nyatanya memanjang 23% lalu gepeng 9%, mereda). Hanya sekali per pin, pada kemunculan pertamanya: 3.67, 3.97, 4.73, 4.98, 5.23, 5.48, 5.93 dtk; SOLO 20.44; SUKOHARJO 22.64 | `sangar/web/lapisan.js` baris 126, 234-239 |
| Riak di tanah | cincin melebar 1.4 dtk (cepat lalu pelan) dari 13 m ke 233 m, warna titik, kekuatan 1.3; diulang tiap 2.6 dtk dengan kekuatan 0.45. Rumus: (0.021 + 0.37 x maju) x R x riak_skala, R = 33.1 km, riak_skala = 0.018 | `sangar/web/lapisan.js` baris 255-258 |
| Tebal riak | tepi lembut dengan lebar 0.0005 x R + 5% jari-jari (sekitar 17 m + 5%), ditambahkan sebagai cahaya 2.4x | `sangar/web/peta.js` baris 142, 386-390 |
| Gumpalan warna di bawah pin | jari-jari 0.163 x R x gumpal: titik 1 dan 2 gumpal 0.008 = 43 m, lainnya 0.022 = 119 m; mengembang 0.55 dtk sedikit lewat lalu pas; isi warna titik 42%, tepi menyala 2x, bentuk bergelombang 10% + 5% | `sangar/web/lapisan.js` baris 253-254 |
| Batas 6 pin | gumpalan dan riak hanya untuk 6 pin pertama yang tampil menurut urutan daftar; akibatnya titik 7 Pogog, SOLO, dan SUKOHARJO tidak mendapatnya | `sangar/web/lapisan.js` baris 252 |
| Kamera saat pin jatuh atau disebut lagi | sudut pandang menyempit = 3.2 x hentak 0.4 x sin(pi x u) x e^(-2.5u) selama 0.9 dtk, nyatanya paling besar sekitar 0.49 derajat (di 0.26 dtk); kamera bergetar naik-turun 0.6 dtk = 0.5 x 0.012 x jarak kamera x e^(-9t) x sin(46t), nyatanya paling besar sekitar 0.0045 x jarak kamera | `sangar/web/kamera.js` baris 108-110 |
| Bunyi pin | jatuh 0.7 pada 0.45 dtk sebelum mendarat, dug 1 saat mendarat, pop 0.7 pada 0.42 dtk bila labelnya tampil | `sangar/web/main.js` baris 99 |
| Sapuan radar | dimatikan di semua 15 adegan (radar=False), dan warnanya tidak terlihat di mode siang. Yang tersisa hanya satu bunyi radar 0.8 di 2.35 dtk | `proyek:buat_sb.py` baris 26 |
| Ukuran pin | jarak kamera dibagi 19, dibatasi paling kecil 0.166 km (0.005 x R) dan paling besar 6 km, lalu dikali 0.7. Di jarak 1.7 km pin = 0.116 km, di jarak 92 km = 3.4 km | `sangar/web/lapisan.js` baris 230 |
| Pin melayang dan berputar | melayang 0.9 x ukuran pin di atas tanah, naik-turun 0.08 x ukuran pin (sin 2.2t), berputar 0.8 radian per detik | `sangar/web/lapisan.js` baris 236-240 |
| Sorot cahaya di pin | tiang cahaya warna titik, tinggi tumbuh dari 3 ke 10 x ukuran pin, mulai 0.1 dtk sesudah mendarat selama 0.5 dtk; pendar di kaki pin selebar 1.9 ±0.25 x ukuran pin, kepekatan 80% | `sangar/web/lapisan.js` baris 244-249 |
| Pin lain disembunyikan bila terlalu dekat | pin yang bukan milik adegan aktif disembunyikan bila jaraknya ke kamera di bawah 0.035 x R = 1.16 km | `sangar/web/lapisan.js` baris 224-226 |

## 12. Poster pembuka
| Hal | Nilai | Sumber |
|---|---|---|
| Gambar durian di poster pembuka | foto/durian_halus.png lebar 690 px (tinggi sekitar 652), pusat (550, 1230), miring -0.04 ±0.03 radian, naik-turun ±10 px, meletup pegas 2.4 Hz redaman 0.42 (maks 1.12x); mengecil hilang mulai 1.70 dtk selama 0.6 dtk saat poster mengecil ke atas | `proyek:buat_sb.py` baris 70-71 |
