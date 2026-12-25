# Peta satelit, batas, kecamatan menyala, cahaya, pin, garis rute, kamera

Bagian dari `../spek-jelajah-menyala.md`. Nilai dibaca langsung dari kode pada commit `aed494a` dan diperiksa ulang. Layar 1080x1920, (0,0) kiri atas, waktu dalam detik.
Berkas relatif dari `alat/`; `proyek:` = berkas di folder proyek Wonogiri (`contoh/wonogiri_durian/`, `buat_sb.py` di sini bernama `buat_storyboard.py`).


## 1. Skala dan satuan
| Hal | Nilai | Sumber |
|---|---|---|
| Pusat koordinat dan satuan dunia 3D | 1 satuan = 1 km. x ke timur, z ke selatan, y ke atas. Pusat = rata-rata titik batas kabupaten: bujur 111,01940, lintang -7,90610 | `sangar/web/peta.js` baris 14-16, 27 |
| R = jari-jari wilayah, dasar hampir semua ukuran efek | R = 0,85 x jarak titik batas terjauh dari pusat. Untuk Wonogiri hasil hitungan R = 33,12 km. Kabupaten lain punya R lain, jadi ukuran km di bawah ikut berubah | `sangar/web/peta.js` baris 23 |
| Relief (tinggi gunung dibesarkan) | 1,7 kali tinggi asli | `proyek:proyek3d.json` baris 27911 |
| Data ketinggian (DEM) | Ubin Terrarium AWS. Lapis dekat: z12, grid 512x529 (jarak titik 147 m). Lapis jauh: z11, grid 256x224 (912 m). Dihaluskan gaussian 0,8 px | `sangar/siapkan3d.py` baris 161, 173-175 |

## 2. Citra satelit
| Hal | Nilai | Sumber |
|---|---|---|
| Lapis jauh | mosaic_esri_z12.jpg, zoom 12, 24x21 petak = 6144x5376 px, menutup 232,6 x 203,5 km, 37,9 m/px | `../contoh/wonogiri_durian/unduh_citra.sh` baris 4 |
| Lapis dekat (seluruh kabupaten) | mosaic_esri_z14.jpg, zoom 14, 31x32 petak = 7936x8192 px, menutup 75,1 x 77,5 km, 9,46 m/px | `../contoh/wonogiri_durian/unduh_citra.sh` baris 5 |
| Petak rinci jalur (dilewati kamera) | dekat16 z16 7936x7168 (18,8x17,0 km, 2,37 m/px); jalurA z15 2816x4608 (13,3x21,8 km, 4,73 m/px); jalur3 z16 6144x3328; timur1 z16 6400x4352; timur2 z16 3584x2560 | `../contoh/wonogiri_durian/unduh_citra.sh` baris 6-8 |
| Petak rinci tiap titik | zoom 18, titik +-0,007 derajat, 2816x2816 px (nung dan gibran 3072x2816), kira-kira 1,67x1,67 km, 0,59 m/px. Ada untuk orchard, nung, bolo, gibran, dimdim, pogog. Ida Puguh tidak punya petak sendiri | `../contoh/wonogiri_durian/unduh_citra.sh` baris 9-11 |
| Petak paling tajam kebun Orchard | orchard19.jpg 3584x3584 px (1,06x1,06 km). BUKAN citra z19 asli: 7x7 petak z18 diperbesar 2x lalu dipertajam, karena z19 Esri kosong di sini | `../contoh/wonogiri_durian/unduh_citra.sh` baris 12 |
| Urutan tempel petak rinci (yang belakang menimpa yang depan) | dekat16, jalurA, jalur3, timur1, timur2, orchard, orchard19, nung, bolo, gibran, dimdim, pogog = 12 petak (batas mesin 12) | `proyek:buat_sb.py` baris 172 |
| Tepi petak memudar supaya sambungan tidak kelihatan | petak rinci memudar 9% dari tiap sisi; lapis dekat memudar 3,5% dari tiap sisi ke lapis jauh | `sangar/web/peta.js` baris 53, 155 |
| Cahaya matahari di relief | arah matahari (0,45; 0,8; 0,35) dinormalkan; warna citra x (0,74 + 0,48 x sinar) x (1 - 0,22 x kemiringan lereng); kejenuhan 1,1 | `sangar/web/peta.js` baris 132, 139, 348-349 |
| Terang peta keseluruhan | warna peta dikali 1,4 (kunci terang) | `proyek:proyek3d.json` baris 27961 |
| Relief lapis jauh diturunkan di bawah lapis dekat | 0,99 km (0,03 R) lebih rendah, mulai 4% dari tepi lapis dekat dan penuh di 7%, supaya tidak tembus ke atas | `sangar/web/peta.js` baris 182-186 |

## 3. Jalan putih
| Hal | Nilai | Sumber |
|---|---|---|
| Sumber dan bentuk data | Jalan OpenStreetMap (OpenFreeMap) dijadikan gambar JARAK ke jalan terdekat, 0-96 m = nilai 0-255. Merah = jalan besar, hijau = sedang, biru = kecil. Hasil: jalan_dekat.png dan jalan_jauh.png | `sangar/jalan_putih.py` baris 11-12, 71 |
| Zoom data jalan | lapis dekat pakai petak vektor z14; lapis jauh z12, tetapi di dalam petak rinci zoom 16 ke atas pakai z14 (lengkap sampai gang) | `sangar/jalan_putih.py` baris 78-86 |
| Lebar garis (setengah lebar) | besar 7,0 m, sedang 4,2 m, kecil 2,4 m; paling tipis 2,3 / 1,6 / 1,05 px; paling lebar 57,6 m. Lebar penuh = dua kalinya | `sangar/web/peta.js` baris 411 |
| Warna dan ketembusan | abu putih 0,80 (warna linear, sebelum dikali terang 1,4). Kuat campur: besar 80%, sedang 64%, kecil 46% | `sangar/web/peta.js` baris 413-414 |
| Bayangan tepi jalan | menggelapkan 34% / 28% / 20% (besar/sedang/kecil), dari 0,4 px sampai 2,4 px di luar garis | `sangar/web/peta.js` baris 413-414 |
| Jalan hilang perlahan saat kamera jauh | jalan kecil memudar di 3,2-6,5 m/px; jalan sedang di 11-19 m/px; jalan besar selalu tampak | `sangar/web/peta.js` baris 412 |

## 4. Batas kabupaten
| Hal | Nilai | Sumber |
|---|---|---|
| Garis batas utama | warna #5fe8ff x 1,7 (menyala), tebal 3 px, melayang 0,237 km di atas tanah | `sangar/web/lapisan.js` baris 48-50 |
| Pendar garis batas | warna #1aa8ff x 0,6, tebal 7 px, ketembusan 0,55, di bawah garis utama | `sangar/web/lapisan.js` baris 51, 197 |
| Kilatan yang berlari di garis batas | warna #fff1c2 x 4,5, tebal 4,6 px, ketembusan 0,95. Panjang 0,074 R (2,45 km), jeda 0,58 R (19,2 km), laju 0,37 R (12,3 km) per detik. Muncul 1,9 detik sesudah garis mulai, selama 0,5 detik | `sangar/web/lapisan.js` baris 53, 198-199 |
| Cara garis digambar | mulai detik 1,75 video (1,25 sejak adegan 0), selesai dalam 2,0 detik, gerak inOutCubic | `sangar/web/lapisan.js` baris 193-195 |
| Kepala komet saat garis digambar | bulatan cahaya #ffd36b x 4, garis tengah 0,05 x jarak kamera (kira-kira 132 px termasuk pudar), hilang begitu garis selesai | `sangar/web/lapisan.js` baris 78, 201-202 |
| Kehalusan bentuk batas | sederhana 0,0004 derajat: 6533 titik jadi 869 titik. Berkas data/kab.json | `proyek:proyek3d.json` baris 27920 |
| Nama wilayah di peta | TIDAK tampil: label_wilayah_pemicu sengaja 99, dan ketembusannya 0 karena semua adegan adalah adegan peta | `proyek:buat_sb.py` baris 69 |

## 5. Tirai cahaya
| Hal | Nilai | Sumber |
|---|---|---|
| Warna dan jenis | dinding cahaya tegak sepanjang batas, #3fc8ff x 1,0, dicampur menambah terang (additive), terang di bawah memudar ke atas dengan pangkat 1,7 | `sangar/web/lapisan.js` baris 64-74 |
| Tinggi tirai | naik ke 0,137 R (4,54 km) dalam 1,6 detik outCubic mulai +0,2 detik; turun menetap ke 0,058 R (1,92 km) mulai +2,2 detik selama 1,5 detik inOutSine | `sangar/web/lapisan.js` baris 203-204 |
| Kuat tirai | 0,85 saat naik, menetap di 0,60 | `sangar/web/lapisan.js` baris 205 |
| Gerak di dalam tirai | garis sapuan naik 0,45 putaran per detik (kuat 0,6); belang tegak 0,75 + 0,25 sin dengan laju 4,0 | `sangar/web/lapisan.js` baris 70-71 |
| Tirai hilang saat kamera dekat (tirai_jauh) | tinggi tirai 0 bila kamera di bawah 3 km dari tanah, penuh di atas 13 km. Di jarak pas 1,7 km tirai tidak ada | `sangar/web/main.js` baris 131 |
| Tirai muncul mengikuti garis batas | tirai hanya ada di bagian yang garisnya sudah digambar; ujung depannya lebih terang +1,5 sepanjang 10,5 km (5,96 x 0,053 R) selama garis masih berjalan | `sangar/web/lapisan.js` baris 66, 69, 72, 206 |

## 6. Kecamatan menyala
| Hal | Nilai | Sumber |
|---|---|---|
| Warna tiap kecamatan dan titik asal gelombang | Wonogiri ungu #8b3fd9 dari pin Orchard; Ngadirojo oranye #f26b1d dari pin Nung; Slogohimo tosca #0fb5ae dari pin Gibran; Puhpelem emas #f7b733 dari pin Pogog | `proyek:buat_sb.py` baris 165 |
| Data dan tekstur area | data/kec.geojson (BPS/OCHA). Tekstur jarak ke batas 1800x1639 px (40 m/px), menyimpan sampai 4,0 km, lebihan 5 km di tiap sisi, maksimal 8 area | `sangar/area_peta.py` baris 9, 13-16 |
| Isi warna | 66% x kuat: warna = citra x 0,42 + warna kecamatan x (0,17 + 0,85 x terang citra), jadi citra tetap terbaca di bawah warna | `sangar/web/peta.js` baris 428 |
| Pendar dekat batas area | ke dalam kuat 0,55 meluruh tiap 0,62 km; ke luar kuat 0,34 meluruh tiap 0,39 km (angka km dari R/32 x 0,60 dan x 0,38) | `sangar/web/peta.js` baris 159, 429 |
| Garis tepi area | warna kecamatan dicampur 55% putih lalu x 1,15; padat sampai 1,3 px dan memudar habis di 2,6 px ke dua sisi, tebalnya tetap di zoom berapa pun | `sangar/web/peta.js` baris 430 |
| Gelombang menyebar dari pin | jari-jari membesar dari pin sampai 53,7 km dalam 1,2 detik (outCubic); muka gelombang terang 0,95 selebar 0,57 km; hilang antara 0,8 dan 1,2 detik | `sangar/web/peta.js` baris 292, 427-429 |
| Nyala, mengendap, padam | muncul 0,25 detik; mulai detik 1,1 isi turun dari 100% ke 66% (laju exp 1,3); padam pelan 0,5 detik terakhir | `sangar/web/peta.js` baris 291-292 |
| Kilau garis miring yang berjalan | kuat 0,13, laju 0,17 putaran per detik | `sangar/web/peta.js` baris 427, 429 |
| Warna menipis dekat permukaan | kamera setinggi 1,6 km atau kurang dari tanah: isi tinggal 10%; 4,8 km ke atas: 100%. Garis tepi hanya turun sampai 41,5% | `sangar/web/peta.js` baris 289, 292 |
| Jadwal menyala (detik video) | Wonogiri 3,67-8,43; 23,02-50,89; 161,92-akhir. Ngadirojo 4,73-8,43; 50,60-75,19; 162,14-akhir. Slogohimo 5,23-8,43; 75,68-99,40; 162,36-akhir. Puhpelem 5,93-8,43; 11,11-17,72; 99,31-158,82; 162,58-akhir | `proyek:buat_sb.py` baris 168-170 |
| Aturan waktu nyala | pembuka: menyala tepat saat pin pertama kecamatan itu jatuh. Penutup: menyala bergiliran, jeda 0,22 detik, mulai 0,5 detik sesudah kata 'tulis' | `proyek:buat_sb.py` baris 168-170 |

## 7. Dalam dan luar wilayah
| Hal | Nilai | Sumber |
|---|---|---|
| Wilayah keemasan | warna #ffb72b ditambahkan 0,062 (0,10 x rona 0,62) di dalam kabupaten; paling kuat di awal lalu mengendap; berdenyut 0,8 + 0,2 sin(2,2 t); ikut menipis sampai 10% saat kamera dekat | `sangar/web/lapisan.js` baris 208 |
| Peredupan luar kabupaten | kuat 0,651 (0,62 x redup 1,05); mulai +0,3 detik sesudah garis batas mulai, selama 1,2 detik inOutSine | `sangar/web/lapisan.js` baris 207 |
| Warna bagian luar yang redup | citra dibuat 65% abu lalu dikali (0,55; 0,62; 0,74), jadi gelap kebiruan | `sangar/web/peta.js` baris 359-360 |
| Tepi batas terang dan redup | peralihan dalam ke luar kabupaten tajam: 0,03 km ditambah 1 piksel ke tiap sisi, diambil dari tekstur jarak area (saluran pertama), bukan dari topeng 1024 px | `sangar/web/peta.js` baris 423-425 |

## 8. Udara dan langit
| Hal | Nilai | Sumber |
|---|---|---|
| Kabut | warna #a9c0d3, kerapatan 0,0018. Rumus 1 - exp(-(0,0018 x jarak km)^2): di 92 km 2,7%, di 150 km 7%, di 1,7 km hampir nol | `sangar/web/peta.js` baris 129-130, 393-394 |
| Langit | atas #163a66, kaki langit = warna kabut #a9c0d3, pangkat 0,55. Di video ini tidak kelihatan: miring terbesar 52 derajat, jadi tepi atas layar masih melihat tanah | `sangar/web/peta.js` baris 145, 168 |
| Awan 3D | awan_tebal 0,2 (ketembusan akhir 0,11-0,18). Gugus ditambah sampai jumlah gumpal mencapai 420 (awan_jumlah bawaan 70 x 6); untuk Wonogiri jadinya 79 gugus = 422 gumpal (4-7 gumpal per gugus) + 7 gumpal pembuka. Tinggi gugus 2,2-3,1 km, ukuran dasar 1,1-2,6 km, lebar gambar 1,6 x tingginya, melayang ke timur 0,397 km per detik, tersebar di kotak 298 x 298 km | `sangar/web/peta.js` baris 235-245, 308, 313 |
| Awan tidak menutupi pin | Titik tengah gugus acak tidak ditaruh dalam 26,5 km (0,8 R) dari pin mana pun PADA DETIK 0. Sesudah itu awan bergeser ke timur 0,397 km/detik, jadi tetap bisa lewat dekat pin (hitungan: 4,2 km dari pin Ida di detik 170). Ditambah satu gugus 7 gumpal (ukuran 1,4-2,6 km, tinggi kira-kira 2,55 km) di titik tengah peta pembuka (111,142; -7,792), 3,6 km dari pin Gibran, tidak ikut aturan jarak | `sangar/web/peta.js` baris 234, 239, 251-257 |
| Bayangan awan di tanah | bercak yang bergerak pelan, menggelapkan sampai 32% | `sangar/web/peta.js` baris 350-351 |
| Debu cahaya di udara | 240 butir warna (2,2; 1,6; 0,8), kuat 0,045 (0,25 x 0,18), hampir tidak kelihatan | `sangar/web/main.js` baris 131 |
| Awan putih 2D di detik pertama | 0 sampai 0,55 detik: layar #eef4fa ketembusan 0,95 yang memudar + 16 gumpal putih jari-jari 260-580 px yang menyebar dari tengah; digambar di atas peta tetapi di bawah semua popup, jadi di bawah poster pembuka | `sangar/web/hamparan.js` baris 153, 213-227 |
| Ukuran dan laju bayangan awan di tanah | pola acak 4 tingkat dengan skala 0,05 per km (bercak kira-kira 20 km), bergeser 0,7 km per detik ke barat dan 0,28 km per detik ke utara | `sangar/web/peta.js` baris 343, 350 |

## 9. Cahaya akhir layar
| Hal | Nilai | Sumber |
|---|---|---|
| Suasana | mode siang: malam 0 dan neon jalan 0. Data neon tetap dimuat (neon true) tetapi tidak tampil | `sangar/web/main.js` baris 114 |
| Bloom (pendar benda terang) | kuat 0,27, radius 0,24, ambang 1,15 (hanya warna yang lebih terang dari 1,15 yang berpendar) | `sangar/web/main.js` baris 62, 161 |
| Vinyet (sudut gelap) | 0,42: sudut layar jadi 58% terang; mulai menggelap di jarak 0,27 dari tengah (satuan lebar/tinggi layar) | `sangar/web/efek.js` baris 44, 60 |
| Warna akhir | kejenuhan 1,12; kontras 0,12; hangat 0,3; bintik halus 0,03; geser warna tepi 0,35 | `sangar/web/efek.js` baris 44-45, 51-61 |
| Blur gerak | 0,064 (0,32 x blur_gerak 0,2), 12 contoh, paling jauh 3,5% layar. Tilt-shift 0 (mati) | `sangar/web/main.js` baris 58 |
| Kilat ganti adegan | putih paling banyak 9,3% (0,42 x 0,3 x exp(-10 lt) x naik 0,03 detik), lalu cahaya oranye rgba(255,170,60) radius 900 px menyapu dari x -300 ke 1380 px dan y 384 ke 1440 px selama 0,8 detik, kuat puncak 0,165, mode lighter; mulai 0,06 detik sebelum adegan; adegan pertama tidak pakai | `sangar/web/hamparan.js` baris 618-627 |

## 10. Pin
| Hal | Nilai | Sumber |
|---|---|---|
| Bentuk pin | kerucut membulat ke bola (Lathe 32 sisi): ujung di bawah, bola jari-jari 0,42, tinggi total 1,42 satuan pin; bulatan putih jari-jari 0,17 di depan bola, selalu menghadap kamera | `sangar/web/lapisan.js` baris 92-95, 102, 242-243 |
| Bahan pin | warna titik, menyala sendiri 0,65, kasar 0,3, logam 0,05 | `sangar/web/lapisan.js` baris 101 |
| Warna pin | 1 dan 2 ungu #8b3fd9; 3 dan 4 oranye #f26b1d; 5 dan 6 tosca #0fb5ae; 7 emas #f7b733; SOLO merah #e11d48; SUKOHARJO biru #1e6fe8 | `proyek:buat_sb.py` baris 23-24 |
| Ukuran pin | satuan pin = jarak kamera/19 x 0,7, dengan batas bawah 0,1159 km. Kepala pin tetap kira-kira 82 px di jarak 3,1 km ke atas; di jarak pas 1,7 km kira-kira 151 px | `sangar/web/lapisan.js` baris 230 |
| Jatuh dan memantul | jatuh 0,45 detik dari ketinggian 14 x satuan pin (makin cepat, inCubic), mendarat di t; pantulan exp(-6t) x /sin(14t)/ x 0,9 satuan pin (paling tinggi 0,50 satuan pin di 0,08 detik); bentuk: tinggi pin mulur sampai +23% di 0,04 detik lalu gepeng -9% di 0,15 detik, lebar mengikuti 1/akar(sq), rumus sq = 1 + 0,35 exp(-9t) sin(30t) | `sangar/web/lapisan.js` baris 234-239 |
| Pin melayang dan berputar | melayang 0,9 satuan pin di atas tanah, naik-turun 0,08, berputar 0,8 radian per detik | `sangar/web/lapisan.js` baris 236, 240 |
| Sinar tegak di pin | tabung cahaya warna pin x 2,2, tinggi 10 satuan pin (tumbuh dari 3 dalam 0,5 detik), jari-jari bawah 0,45 dan atas 0,14 satuan pin, 7 belang naik terus, kuat 0,5 | `sangar/web/lapisan.js` baris 96, 104-106, 244-245 |
| Pendar di kaki pin | bulatan cahaya warna pin x 1,3, garis tengah 1,9 satuan pin berdenyut +-0,25, ketembusan 0,8. Pusatnya tetap 0,265 km (0,008 R) di atas tanah: dari jauh tampak di kaki pin, tetapi di jarak pas 1,7 km ada di sekitar kepala pin (pusat kepala 0,22 km) | `sangar/web/lapisan.js` baris 108, 249 |
| Riak lingkaran di tanah | jari-jari 0,0125 sampai 0,233 km dalam 1,4 detik (outCubic), diulang tiap 2,6 detik; kuat 1,3 saat mendarat lalu 0,45. riak_skala 0,018, riak_lebar 0,0005 | `sangar/web/lapisan.js` baris 255-257 |
| Gumpal warna di tanah | jari-jari 0,163 R x gumpal: 0,119 km (gumpal 0,022), Orchard dan Ida Puguh 0,043 km (gumpal 0,008); isi 42%, tepi terang x 2,0; membesar memantul 0,55 detik | `sangar/web/lapisan.js` baris 253 |
| Batas 6 riak dan gumpal | mesin hanya menggambar riak dan gumpal untuk 6 pin pertama. Pin 7 (Pogog), SOLO, dan SUKOHARJO tidak kebagian: hanya pin, sinar, dan pendar | `sangar/web/lapisan.js` baris 252, 264 |
| Pin lain disembunyikan saat terlalu dekat | pin disembunyikan bila berjarak kurang dari 1,16 km (0,035 R) dari kamera DAN tidak aktif. Aktif = sedang di adegannya dan t >= waktu pin di adegan itu - 0,6 detik. Di video ini hanya terjadi pada pin Orchard, kira-kira detik 30,9-33,7, waktu kamera melihat kebun dari atas; pinnya muncul lagi menjelang 34,32 | `sangar/web/lapisan.js` baris 226 |
| Jadwal pin jatuh di pembuka | Orchard 3,67; Ida 3,97; Nung 4,73; Bolo 4,98; Gibran 5,23; Dim Dim 5,48; Pogog 5,93 detik video. Semua tanpa label pin | `proyek:buat_sb.py` baris 67, 69 |
| Label nama pin | kotak putih di atas pin, Poppins ExtraBold. Pin adegan aktif 32 px, tinggi 58 px, sudut 16; pin lain 23 px, tinggi 42 px, sudut 12, ketembusan 0,88. Strip warna pin di kiri 10 atau 8 px; tulisan warna pin digelapkan 0,8 | `sangar/web/hamparan.js` baris 267-282 |
| Jadwal pin untuk video BARU (menggantikan baris di atas) | pin pertama mendarat paling lambat detik 2 (Karanganyar: 1,70; 1,96; 2,18; lalu tiap 0,12 dtk sampai 3,61), minimal 5 pin sebelum detik 4; pin jenis lain jatuh tepat di katanya ("kebunnya" 4,01 dan 4,36; "gemblong" 6,96). Kamera di tengah kabupaten sejak frame 0, hanya berputar 20 derajat dan mendekat dari 124 ke 104 km sampai detik 2,1 | permintaan user 24-12-2026, `karanganyar_durian/buat_storyboard.py` |
| Pin hanya jatuh SEKALI seumur video | waktu jatuh = waktu paling awal pin itu disebut di semua adegan. Tujuh pin durian jatuh di pembuka, SOLO di 20,44, SUKOHARJO di 22,64. Saat disebut lagi di adegannya, pin sudah berdiri: yang muncul hanya label besar, hentak kamera, dan suara | `sangar/web/lapisan.js` baris 124-127 |
| Jadwal label besar tiap pin di adegannya | label mulai muncul 0,4 detik sesudah waktu pin, selama 0,35 detik, hilang saat adegan selesai. Waktu pin: SOLO 20,44; SUKOHARJO 22,64; Orchard 34,32; Ida 41,71; Nung 54,47; Bolo 65,70; Gibran 80,19; Dim Dim 88,75; Pogog 102,69 | `sangar/web/lapisan.js` baris 261 |
| Batas atas ukuran pin | satuan pin paling besar 4,2 km (pin_maks bawaan 6 x pin_skala 0,7), tercapai bila kamera lebih dari 114 km dari pin | `sangar/web/lapisan.js` baris 230 |
| Lampu yang menerangi pin | lampu langit #dfeaff dengan pantulan tanah #40402c kuat 1,3, dan lampu matahari putih #ffffff kuat 2,4 dari arah (30; 60; 20) | `sangar/web/main.js` baris 46-47 |
| Bentuk gumpal warna di tanah | bukan lingkaran rata: tepinya bergelombang 10% dengan 3 lekuk dan 5% dengan 5 lekuk yang berputar pelan (0,6 radian per detik); pinggir terang di 86-105% jari-jari | `sangar/web/peta.js` baris 379-384 |
| Tebal dan terang garis riak | setengah lebar garis 0,0166 km (riak_lebar 0,0005 x R) + 5% jari-jari riak; warna pin x 1,2 x 2,4 x kuat | `sangar/web/peta.js` baris 142, 389-390 |
| Letak label pin | ujung bawah label 44 px (besar) atau 34 px (kecil) di atas kepala pin, minimal 36 px dari tepi kiri dan kanan layar, segitiga penunjuk lebar 24 px; label kecil disembunyikan bila menimpa judul, y 1240-1360, y 1430-1570, panel koordinat, kompas, label lain, atau bila namanya sudah tertulis di gelembung foto | `sangar/web/hamparan.js` baris 257-280 |

## 11. Garis rute kuning
| Hal | Nilai | Sumber |
|---|---|---|
| Garis utama | warna #fff06a x 4,0 (berpendar lewat bloom), tebal 10 px, melayang 0,013 km di atas tanah (naik 0,06) | `proyek:buat_sb.py` baris 60, 82 |
| Pendar garis | warna sama x 1,2, tebal 25 px (2,5 kali), ketembusan 0,45, di bawah garis utama | `sangar/web/lapisan.js` baris 167, 272 |
| Kepala cahaya yang berjalan | bulatan putih #ffffff x 4, garis tengah 0,06 x jarak kamera (kira-kira 158 px termasuk pudar), selalu di atas peta, hilang begitu garis sampai | `sangar/web/lapisan.js` baris 172-173, 276-277 |
| Gerak garis | tumbuh dengan inOutSine, sama dengan kamera, jadi kepala garis selalu bersama kamera. Titik rute dibuat berjarak rata dulu. Garis tidak dihapus sesudah lewat | `sangar/web/lapisan.js` baris 270 |
| Tujuh ruas: mulai, lama, panjang | Solo-Orchard 22,11 dtk, 5,30 dtk, 32,7 km. Ida 39,91; 2,10; 0,9 km. Nung 50,56; 3,60; 14,0 km. Bolo 62,55; 3,45; 8,1 km. Gibran 74,91; 4,77; 24,2 km. Dim Dim 86,20; 2,85; 5,2 km. Pogog 98,51; 4,48; 13,0 km | `proyek:buat_sb.py` baris 59-60, 82, 151 |
| Asal bentuk jalan | rute OSRM (osrm_*.json) dijadikan titik rata: Solo-Orchard 900, Ida 120, Nung 520, Bolo 420, Gibran 900, Dim Dim 300, Pogog 520 | `proyek:buat_sb.py` baris 21 |

## 12. Kamera: aturan dasar
| Hal | Nilai | Sumber |
|---|---|---|
| Arti angka kamera | jarak_km = kamera ke titik bidik; miring 0 = lurus dari atas, 90 = mendatar; arah = arah pandang kompas (0 utara, 90 timur). Lensa 40 derajat tegak, jadi tinggi layar = 0,728 x jarak | `sangar/web/kamera.js` baris 22, 121-122 |
| Bidikan pas di pin | jarak 1,7 km, miring 50 derajat, geser -0,015. Hasil: layar menutup 1,24 x 0,70 km, 0,64 m/px, kamera 1,09 km di atas tanah, titik pin di y = 931 px | `proyek:buat_sb.py` baris 31 |
| Geser layar (off) | y titik bidik = 960 + off x 1920. off 0 = 960 px, -0,015 = 931 px, -0,02 = 922 px | `sangar/web/kamera.js` baris 126 |
| Antar kunci kamera | posisi, miring, arah, lensa, geser: lurus x gerak kunci berikutnya. Jarak: dihitung di skala log, jadi zoom terasa rata. Gerak yang dipakai: lin, inOutSine, inCubic, outCubic | `sangar/web/kamera.js` baris 100-103 |
| Tinggi dasar kamera | tinggi tanah dikunci di tiap kunci lalu dihaluskan (kamera_mdpl), jadi kamera tidak naik-turun mengikuti bukit di bawahnya | `sangar/web/kamera.js` baris 11, 120 |
| Jarak terdekat ke tanah | kamera minimal 0,397 km di atas tanah (kamera_min 0,012 x R) | `sangar/web/kamera.js` baris 123 |
| Goyang halus seperti drone | geser sampai 0,375% jarak, miring sampai 0,3 derajat, arah sampai 0,35 derajat (goyang 0,5) | `sangar/web/kamera.js` baris 118-119 |
| Hentak dan guncang tiap pin jatuh | terjadi 16 kali: 3,67; 3,97; 4,73; 4,98; 5,23; 5,48; 5,93; 20,44 (SOLO); 22,64 (SUKOHARJO); dan saat pin disebut lagi 34,32; 41,71; 54,47; 65,70; 80,19; 88,75; 102,69. Hentak: lensa menyempit paling banyak 0,49 derajat per kejadian selama 0,9 detik (hentak 0,4), dijumlah bila bertumpuk (di pembuka sampai 1,0 derajat). Guncang tegak: 0,006 x jarak x exp(-9t) x sin(46t) selama 0,6 detik, puncak nyata 0,45% jarak (guncang 0,5) | `sangar/web/kamera.js` baris 109-110 |
| Getar saat mendarat | satu kali di detik 12,56: kuat 0,55, lama 0,9 detik, luruh exp(-1,9t). Kamera geser sampai 2,5% jarak (0,05 x 0,55, sudah kena luruh), tegak 0,035 x kuat, putar sampai 0,0225 radian. Gambar 3D-nya juga digeser di kanvas (rumus 46 x kuat px mendatar dan 38 x kuat px tegak, kira-kira 23 dan 19 px), diputar sampai 0,009 radian, diperbesar 1,06. Teks dan gambar 2D di atasnya TIDAK ikut diguncang | `sangar/web/main.js` baris 73 |
| Gerak lambat saat mendarat | detik 12,36-13,26 kamera melambat sampai 0,28 kali, lalu mengejar sampai 14,52 (paling cepat 1,51 kali). Pin tidak pakai gerak lambat | `sangar/web/kamera.js` baris 14, 17-19 |
| Kamera telat karena gerak lambat | dari detik 12,36 sampai 14,52 waktu kamera tertinggal dari waktu video. Kunci mendarat 12,56 baru tercapai di layar pada detik 12,67, sedangkan kilat, cincin, dan getar tetap tepat di 12,56 | `sangar/web/kamera.js` baris 16-21, 107 |
| Batas pandang dekat dan jauh kamera | dekat = 1% jarak, dibatasi 0,008 sampai 0,3 km; jauh = 60 x jarak, minimal 300 km | `sangar/web/kamera.js` baris 125 |
| Panel koordinat dan kompas di atas peta | tampil sejak poster pembuka selesai (detik 8,16) sampai ajakan follow (kira-kira 167,5). Panel di x 54, y 120, ukuran 400x118 px, sudut 22, isi rgba(6,14,26,0.55), garis 2 px rgba(80,220,255,0.55); kompas pusat (960,178) jari-jari 52 px. Ketinggian yang tertulis = tinggi kamera dibagi relief 1,7 | `sangar/web/hamparan.js` baris 229-250 |

## 13. Kamera: fungsi penyusun
| Hal | Nilai | Sumber |
|---|---|---|
| kunci(): satu kunci kamera | kunci(detik video, titik, jarak km, miring, arah, gerak, geser). Gerak bawaan lin, arah terakhir diingat | `proyek:buat_sb.py` baris 33 |
| putar(): berputar di pin | titik, jarak 1,7 km, dan miring 50 tetap, hanya arah yang ditambah; gerak inOutSine | `proyek:buat_sb.py` baris 50-51 |
| tiba(): lama terbang | lama = 1,75 + 0,21 x panjang jalan km, dibatasi 2,1 sampai 6,2 detik | `proyek:buat_sb.py` baris 63 |
| tiba(): jarak puncak dan batas laju | puncak = panjang x 1,57 / lama / 0,73 / 0,85, minimal 2,1 km. Angka 0,85 hanya laju rancangan (tinggi layar per detik); laju geser nyata paling cepat: Ida 0,43; Nung 0,94; Bolo 0,90; Gibran 1,06; Dim Dim 0,86; Pogog 0,91. Rute Solo tidak memakai rumus ini dan sampai 1,4 | `proyek:buat_sb.py` baris 63 |
| Hasil lama terbang / jarak puncak | Ida 2,10 dtk / 2,10 km; Nung 4,68 / 7,54; Bolo 3,45 / 5,94; Gibran 6,20 / 9,85; Dim Dim 2,85 / 4,64; Pogog 4,48 / 7,34 | `proyek:buat_sb.py` baris 62-63, 177 |
| terbang(): bentuk naik-turun | log jarak = log awal ke log akhir memakai gerak halus hl(w) = 3w^2 - 2w^3, ditambah log(puncak/akar(awal x akhir)) x sin(pi w)^1,5. Tepat di puncak saat w = 0,5. Kalau awal = akhir (semua terbang antar pin) itu titik tertingginya; di rute Solo jarak naik dulu ke 31,9 km (detik 22,5) lalu turun. Dibuat satu kunci lin tiap kira-kira 0,12 detik (minimal 8) | `proyek:buat_sb.py` baris 46-48 |
| terbang(): jalur dan arah pandang | kamera mengikuti jalan yang dihaluskan (rata-rata 1/9 jumlah titik ke tiap sisi). Arah menoleh ke tujuan, paling banyak 45 derajat (Nung dan Gibran 72, rute Solo 36), selesai di 85% waktu | `proyek:buat_sb.py` baris 46, 49, 145, 151 |
| terbang(): naik dulu, tiba dulu (jalur jauh) | untuk Solo, Nung, Gibran: 10% waktu pertama kamera hanya naik, perjalanan selesai di 87% waktu, sisanya turun. Jalur lain 0% dan 100% | `proyek:buat_sb.py` baris 81, 149 |
| ke(): pindah ke titik berikutnya | berputar di pin 24-42 derajat ke arah tujuan, lalu berangkat 1,2 detik SEBELUM adegan lama selesai. Garis kuning digambar bersamaan | `proyek:buat_sb.py` baris 61, 147-151 |

## 14. Kamera: bidikan video ini
| Hal | Nilai | Sumber |
|---|---|---|
| Pembuka (peta 7 titik) | detik 0: (111,037; -7,955) 150 km, miring 22, arah 34. 1,60: 142 km, arah 40, lin. 3,92: (111,142; -7,792) 98 km, miring 26, arah 78. 8,38: 92 km, arah 84. Dua terakhir inOutSine | `proyek:buat_sb.py` baris 25, 142 |
| Terjun hook ke Pogog | 8,90: 15 km, miring 38, arah -58, lensa 58 (lompat, tertutup gambar mi ayam). 10,81: 12 km, 40, -50. 12,26: 2,5 km, 50, -7, lensa 60, inCubic. 12,56 mendarat: 1,7 km, miring 52, arah 0, lensa 40, outCubic. 15,92: arah 24 | `proyek:buat_sb.py` baris 143-144 |
| Detik mendarat | saat kata 'tapi' + 1,15 detik = 12,56 (dipakai juga untuk getar, gerak lambat, kilat) | `proyek:buat_sb.py` baris 74 |
| Efek 2D di sekitar mendarat | 90 garis kecepatan memusat ke (540,960) dari detik 0,35 sampai 12,56, dua pertiga #dff6ff dan sepertiga #ffe2a8, tebal tetap 1,5-4,5 px, mode lighter; makin jelas (ketembusan sampai 0,55 x a, a = kemajuan^1,6) dan makin panjang (90 ke 510 px), digambar di bawah semua popup. Saat mendarat: kilat putih 0,75 luruh habis dalam 0,35 detik dan dua cincin lonjong berpusat (540,1080), jari-jari 60 ke 960 px dalam 1 detik (tinggi 0,42 x lebar), tebal 28 ke 2 px, warna (255,236,190) lalu (120,230,255) menyusul 0,12 detik | `sangar/web/hamparan.js` baris 185-209 |
| Naik dari Pogog ke Solo | 17,72: Pogog 11 km, miring 44. 19,22: (111,06; -7,75) 66 km, miring 30. 21,42: Solo 30 km, miring 38. Semua inOutSine | `proyek:buat_sb.py` baris 144-145 |
| Terbang Solo ke Orchard | mulai 21,42, dari 30 km turun ke 1,7 km lewat 15,5 km di tengah, miring 40 ke 50 | `proyek:buat_sb.py` baris 145 |
| Kebun Orchard dilihat dari atas | titik kebun (110,96835; -7,74455). 31,58: 0,84 km, miring 16. 33,32: 0,76 km, miring 14, lin (0,29 m/px). 34,32: kembali 1,7 km, miring 50, geser -0,02 | `proyek:buat_sb.py` baris 25, 153-154 |
| Adegan diam di Pogog | hanya berputar: pogog 32, jatuh 32, rekor 28 derajat di 1,7 km; dompet dan tips 28 derajat di 2,0 km dengan geser 0 dan gerak lin | `proyek:buat_sb.py` baris 156 |
| Penutup (mundur ke peta awal) | 158,72: Pogog 15 km, miring 42, arah 170. 160,92: (111,142; -7,792) 38 km, 38, arah 115. 162,42: 92 km, 26, arah 84 (sama dengan pembuka). 171,10: 89 km, 28, arah 98. Semua inOutSine | `proyek:buat_sb.py` baris 157-158 |
| Jadwal tiba dan berangkat di tiap pin (arah pandang) | Orchard 28,30 (141) sampai 39,91 (209); Ida 42,01 (243) sampai 50,09 (201); Nung 54,77 (129) sampai 62,55 (171); Bolo 66,01 (178) sampai 74,29 (136); Gibran 80,49 (87) sampai 86,20 (122); Dim Dim 89,05 (122) sampai 98,51 (80); Pogog 102,99 (46) sampai 157,02 (194). Semua jarak 1,7 km miring 50, kecuali dompet dan tips 2,0 km dan selingan kebun Orchard | `proyek:buat_sb.py` baris 145-156 |
| Rute Solo: selesai dan lompatan kecil | selesai di detik 28,30; jarak naik dulu ke 31,9 km (detik 22,5) baru turun. Di detik 21,42 ada dua kunci: miring melompat dari 38 ke 40 derajat | `proyek:buat_sb.py` baris 145 |

## 15. Urutan lapisan
| Hal | Nilai | Sumber |
|---|---|---|
| Lapisan 3D dari bawah ke atas | Dua rombongan. (1) Padat dulu: langit (-1), peta jauh (0), pin (8), bulatan putih pin (9). (2) Lalu tembus pandang: peta dekat (1), pendar garis dan awan (5), garis batas dan rute (6), kilatan batas, tirai, sinar pin, pendar pin (7), kepala garis batas (8), kepala rute dan debu (9). Pin tetap terlihat karena menulis kedalaman; tirai, sinar, dan pendar yang ada di depan pin menambah cahaya di atas pin | `sangar/web/lapisan.js` baris 34, 51-53, 76, 79, 119, 173 |
| Urutan olah gambar 3D | gambar 3D, blur gerak, tilt-shift (0), kartu 3D, bloom, keluaran warna, warna akhir + vinyet; sesudah itu baru teks dan gambar 2D di atasnya | `sangar/web/main.js` baris 57-65, 164, 178 |

## Wilayah yang ukurannya jauh beda dari contoh (teknis)
Hanya kalau R di luar ±20–35 km. Wonogiri (R ±33 km) dan Karanganyar (24,8 km) sama-sama memakai nilai aslinya.

| Hal | Nilai | Sumber |
|---|---|---|
| Ukuran relatif | pin, riak, dan batas kamera dikali jari-jari wilayah R = 0,85 × titik batas terjauh dari pusat. Karanganyar R 24,8 km, Malang R 48,7 km | `sangar/web/peta.js` baris 18-24 |
| Cara menyamakan | kalikan `pin_min` 0,005, `riak_skala` 0,018, `riak_lebar` 0,0005, `kamera_min` 0,012, `pin_sembunyi_dekat` 0,035, dan `gumpal` 0,022 dengan 24,8 / R, lalu daftarkan namanya di `3d.peningkatan` | `contoh/malang_durian/buat_storyboard.py` |
| Area menyala | maksimal 8. Gabungkan kecamatan bertetangga jadi satu poligon bernama sendiri | `sangar/area_peta.py`, `contoh/malang_durian/data/gabung.py` |
| Turun atau naik jauh | geser posisi hanya saat kamera tinggi: turun = selesai di 55% waktu, naik = mulai di 45% | `naik_turun` di `contoh/karanganyar_durian/pendek/buat_storyboard.py` |
