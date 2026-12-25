# Tulisan: huruf komik, poster, stiker, judul, pil, subtitle, label, kredit

Bagian dari `../spek-jelajah-menyala.md`. Nilai dibaca langsung dari kode pada commit `aed494a` dan diperiksa ulang. Layar 1080x1920, (0,0) kiri atas, waktu dalam detik.
Berkas relatif dari `alat/`; `proyek:` = berkas di folder proyek Wonogiri (`contoh/wonogiri_durian/`, `buat_sb.py` di sini bernama `buat_storyboard.py`).


## Huruf dan palet komik
| Hal | Nilai | Sumber |
|---|---|---|
| Berkas huruf komik | Lilita One (LilitaOne.ttf), didaftarkan sebagai "TG Komik"; dipakai untuk judul adegan, stiker, poster pembuka, dan lencana | `sangar/web/komik.js` baris 9-10 |
| Saklar huruf komik | gaya.huruf = "komik" (aktif di video ini) | `proyek:proyek3d.json` baris 27964 |
| Susunan tiap warna | [isi atas, isi tengah, isi bawah], sisi, sisi bawah (paling gelap) | `sangar/web/komik.js` baris 3 |
| Warna krem (= putih) | isi #ffffff > #fff6dc > #ffe3a3; sisi #c4161f; sisi bawah #7a0a12 | `sangar/web/komik.js` baris 4, 8 |
| Warna oranye (= kuning = emas) | isi #ffec6b > #ffbc33 > #ff8512; sisi #7a0d10; sisi bawah #470508 | `sangar/web/komik.js` baris 4, 8 |
| Warna biru | isi #ffffff > #c4ecff > #54bcf8; sisi #0c3391; sisi bawah #061d5c | `sangar/web/komik.js` baris 4 |
| Warna hijau | isi #f7ffb8 > #b2ec45 > #4db91f; sisi #0f5520; sisi bawah #073213 | `sangar/web/komik.js` baris 5 |
| Warna merah | isi #ffe1d6 > #ff7a5f > #e8232b; sisi #650811; sisi bawah #3a0309 | `sangar/web/komik.js` baris 5 |
| Warna ungu, tosca, pink (tersedia, tidak dipakai huruf komik di video ini) | ungu #fdeaff > #dca4ff > #9a4df0, sisi #3f1080, bawah #24074f; tosca #f0fffb > #8af5e0 > #19c9b2, sisi #07514b, bawah #032f2c; pink #fff0f8 > #ffa6d3 > #f2489b, sisi #7c0c47, bawah #4a0529 | `sangar/web/komik.js` baris 5-6 |
| Huruf selain Lilita One | "TG Tebal" = Poppins-ExtraBold.ttf, "TG Semi" = Poppins-SemiBold.ttf (folder fonts di proyek). Playfair Display ("TG Judul") dan judul_preset J (Fredoka) ikut dimuat tetapi TIDAK dipakai, karena gaya.huruf = komik | `sangar/web/hamparan.js` baris 60, 65-67, 363 |

## Lapisan huruf komik
| Hal | Nilai | Sumber |
|---|---|---|
| Urutan lapisan | 0 garis luar putih, 1 sisi gelap, 2 isi. Satu lapis digambar untuk semua huruf dulu, baru lapis berikutnya, supaya sisi antar huruf menyatu | `sangar/web/komik.js` baris 12, 27 |
| Tebal sisi 3D (turun ke bawah) | d = maks(4 px, 0,11 x ukuran huruf) | `sangar/web/komik.js` baris 11 |
| Garis luar putih | #ffffff, tebal garis 0,36 x ukuran huruf, sudut bulat; digambar 2 kali: di y = d (berbayangan) dan di y = 0 (tanpa bayangan) | `sangar/web/komik.js` baris 14-15 |
| Bayangan huruf | rgba(0,0,0,0.5), kabur 0,12 x ukuran, turun 0,07 x ukuran | `sangar/web/komik.js` baris 15 |
| Sisi gelap | tebal garis 0,22 x ukuran; warna sisi bawah diulang dari y = d naik tiap 2 px, lalu warna sisi di y = 0 | `sangar/web/komik.js` baris 16 |
| Isi bergradasi | gradasi tegak dari y = -0,38 x ukuran sampai +0,36 x ukuran; titik warna 0 / 0,45 / 1 | `sangar/web/komik.js` baris 18 |
| Jarak antar huruf dan ruang tepi (stiker, poster) | jarak huruf 0,045 x ukuran; ruang kiri-kanan 0,42 x ukuran; tinggi gambar 1,75 x ukuran | `sangar/web/komik.js` baris 25-26 |
| Huruf tidak lurus sempurna (stiker, poster) | naik-turun acak tetap +/-0,0175 x ukuran; miring acak tetap +/-0,0275 rad (+/-1,6 derajat) per huruf | `sangar/web/komik.js` baris 27 |
| Tebal garis yang terlihat di luar tepi huruf (hasil hitung) | garis digambar di tengah tepi huruf, jadi yang terlihat setengahnya: sisi gelap 0,11 x ukuran, garis putih sampai 0,18 x ukuran (cincin putih yang tampak 0,07 x ukuran) | `sangar/web/komik.js` baris 15-16 |

## Poster pembuka
| Hal | Nilai | Sumber |
|---|---|---|
| Isi poster video ini | lencana "PETA LENGKAP"; baris "7 TITIK" oranye 262 px, "DURIAN" krem 262 px, "DI WONOGIRI!" biru 158 px | `proyek:buat_sb.py` baris 70 |
| Waktu poster | mulai t = -0,75 dtk (jadi di frame 0 sudah berumur 0,75 dtk dan utuh), durasi 8,91 dtk (sampai 8,16 dtk), lalu memudar 0,3 dtk; tidak ada pudar masuk dari hitam | `proyek:buat_sb.py` baris 70 |
| Mengecil ke atas | mulai 2,45 dtk sesudah poster mulai (detik video 1,70), lama 0,6 dtk, gerak inOutCubic; pusat x 540; y 640 menjadi 318; skala 1 menjadi 0,47 | `sangar/web/komik.js` baris 55 |
| Waktu poster untuk video BARU (menggantikan baris di atas) | `kecil` 1,7: penuh sampai detik video 0,95, selesai mengecil detik 1,55 (contoh: `karanganyar_durian`). Diperiksa `cek_gaya.py` bagian 3b: penuh maksimal 1,15 dtk | permintaan user 24-12-2026 |
| Keluar poster | 0,3 dtk inCubic: pudar ke 0 sambil mengecil lagi 30% | `sangar/web/komik.js` baris 55 |
| Latar sinar: gradasi bundar | radius 60 sampai 1350 px; #2fa79a (0), #0e6a72 (0,45), #04303f (1); kepekatan 0,86; hilang bersamaan dengan poster mengecil | `sangar/web/komik.js` baris 57 |
| Latar sinar: bilah berputar | 18 bilah rgba(2,34,46,0.62), panjang 2300 px, lebar tiap bilah 10 derajat, berputar 0,10 rad/dtk | `sangar/web/komik.js` baris 58 |
| Latar sinar: titik-titik komik | rgba(190,255,240,0.13); jarak 58 px, baris selang-seling; hanya di luar radius 520 px dari pusat; jari-jari membesar 0,018 x jarak, maks 15 px | `sangar/web/komik.js` baris 59 |
| Lencana | huruf komik 58 px warna #6d0b10; kapsul #fff27a tinggi 94 px radius 47, lebar = lebar teks + 90; bingkai putih 7 px (tinggi 108, radius 54); bayangan rgba(0,0,0,0.45) kabur 16 turun 8; miring -0,045 rad; memakan tinggi 110 px | `sangar/web/komik.js` baris 71 |
| Lencana muncul | pegas 2,8 Hz redaman 0,4, tunda 0,05 dtk, membesar maks 1,15 | `sangar/web/komik.js` baris 71 |
| Baris teks: jarak, miring, batas lebar | jarak baris 0,96 x ukuran; miring -0,035 rad dengan goyang +/-0,008 rad; lebar maks 1040 px (lebih dari itu diperkecil) | `sangar/web/komik.js` baris 72 |
| Baris teks muncul | pegas 2,6 Hz redaman 0,4, membesar maks 1,2; tunda 0,12 + 0,13 dtk per baris | `sangar/web/komik.js` baris 72 |
| Letak tengah di layar (hasil hitung dari rumus) | besar: lencana y 298, 7 TITIK y 493, DURIAN y 745, DI WONOGIRI! y 947. Sesudah kecil: y 157, 249, 367, 462. Ukuran tampil sesudah dibatasi 1040 px: 240, 222, 131 px | `sangar/web/komik.js` baris 62, 70-72 |
| Gambar durian di poster | foto/durian_halus.png, geser x +10, y +590 dari pusat (layar 550, 1230), lebar 690 px, miring -0,04 rad | `proyek:buat_sb.py` baris 70 |
| Gerak gambar poster | pegas 2,4 Hz redaman 0,42, tunda 0,1 dtk, maks 1,12; mengambang +/-10 px, goyang +/-0,03 rad; mengecil sampai hilang saat poster mengecil | `sangar/web/komik.js` baris 64-65 |

## Poster adegan bakso
| Hal | Nilai | Sumber |
|---|---|---|
| Isi dan warna | "MI AYAM" krem 225 px (tunda 1,6 dtk), "BAKSO!" oranye 285 px (tunda 2,14 dtk); sinar #ffcf4a, #f2651f, #8f1410, bilah rgba(120,14,8,0.42); pusat y 960, teks_y -590 | `proyek:buat_sb.py` baris 77 |
| Letak teks (hasil hitung) | Di kanvas poster: MI AYAM tengah y 233 (ukuran 189 px), BAKSO! tengah y 478 (ukuran 231 px), x 540. Di layar, karena zoom 1,0 + 0,015 per detik dari titik (540, 960): MI AYAM y 216 saat muncul (1,6 dtk) menjadi 202 saat diiris (2,9 dtk), BAKSO! y 463 saat muncul (2,14 dtk) menjadi 457 saat diiris | `sangar/web/komik.js` baris 70, 72 |
| Gambar mangkuk dan titik uap | foto/bakso_stiker.png, x 0, y +95 (layar 540, 1055), lebar 920 px, tunda 0,05 dtk; uap di x 540, y 750, jarak antar garis 110 px | `proyek:buat_sb.py` baris 78 |
| Bentuk uap | 6 garis putih meliuk +/-24 px, panjang 150 px, tebal 17 menipis ke 11 px, naik 230 px per putaran (0,42 putaran/dtk), kepekatan maks 0,62, mulai muncul 0,4 dtk | `sangar/web/komik.js` baris 66-68 |
| Beda dengan poster pembuka | tidak pernah mengecil (kecil 99) dan sinar penuh (kepekatan 1), karena gambarnya dibelah pisau | `sangar/web/popup.js` baris 89 |
| Zoom poster selama tampil | seluruh poster membesar pelan dari titik (540, 960): skala 1,0 + 0,015 x detik sejak adegan mulai; sesudah diiris ditambah hentakan 0,05 x e^(-9 t) | `sangar/web/popup.js` baris 94 |

## Stiker komik
| Hal | Nilai | Sumber |
|---|---|---|
| Muncul (pegas) | pegas 3 Hz redaman 0,38 dari 0 ke 1, lewat batas maks 1,25 (puncak kira-kira 0,18 dtk) | `sangar/web/komik.js` baris 44 |
| Kenyal tegak | skala y x (1 + 0,10 x e^(-9 t) x sin(30 t)) | `sangar/web/komik.js` baris 49 |
| Keluar | mengecil ke 0 dalam 0,22 dtk (inCubic) sesudah durasi habis | `sangar/web/komik.js` baris 44 |
| Miring dan goyang | miring bawaan -0,06 rad (bisa diganti lewat rot), goyang +/-0,018 rad dengan sin(4,5 t) | `sangar/web/komik.js` baris 49 |
| Beberapa baris dan warna | teks, warna, dan ukuran dipisah tanda "/"; jarak baris 0,98 x ukuran; ukuran bawaan 84 px, warna bawaan oranye | `sangar/web/komik.js` baris 45-46, 50 |
| Batas layar | lebar maks 1000 px (lebih besar diperkecil); st = 0,58 x lebar - 14; x dijepit antara st + 14 dan 1066 - st; bila st > 526 x dipaksa 540 | `sangar/web/komik.js` baris 46-47 |
| Dua stiker berurutan di tempat yang sama | stiker pertama harus berakhir **minimal 0,2 detik sebelum** yang kedua muncul, karena saat berakhir ia masih mengecil sebentar. Kalau bertumpuk, `cek_gaya.py` (5c) menolak. Kesalahan nyata di Karanganyar: "KAMU TIPE MANA?" menimpa "BUAT YANG MAGER!" ±0,2 detik karena stiker akhir adegan diteruskan ke adegan berikutnya | `cek_gaya.py` 5c |
| Stiker menempel pin | bila ada penanda, x dan y dihitung dari titik pin di layar (bawaan 0, -170); tanpa penanda bawaan 760, 640 | `sangar/web/komik.js` baris 46 |
| Garis aksi saat muncul | 12 garis putih memancar lonjong (y x 0,62), dari 0,42 ke 0,80 x lebar teks, lama 0,45 dtk, tebal 13 menipis ke 2 px, memudar ke 0 | `sangar/web/komik.js` baris 31-32, 49 |
| Panah: lapisan | 3 lapis: putih 40 px (turun 3), warna sisi 28 px (turun 4), warna isi tengah 15 px (turun 0); ujung bulat; warna ikut baris terakhir stiker | `sangar/web/komik.js` baris 38, 48 |
| Panah: bentuk dan waktu | kurva kuadrat, titik kendali digeser 0,22 x jarak dari titik tengah (lengkung yang terlihat di tengah 0,11 x jarak); mata panah 48 px, bukaan 0,62 rad tiap sisi; mulai digambar 0,18 dtk, selesai dalam 0,32 dtk | `sangar/web/komik.js` baris 35, 39, 48 |
| Ukuran di penyusun | angka fs di buat_sb.py dikali 1,75 lalu dibulatkan menjadi px (misalnya 46 menjadi 80 px) | `proyek:buat_sb.py` baris 54 |

## Stiker yang dipakai
| Hal | Nilai | Sumber |
|---|---|---|
| Pembuka: PALING / UNIK! | 80 px + 80 px, krem + merah, dari pin 7: x -300, y +60, miring -0,06; panah dari (+120, -40) stiker ke (-34, +6) pin; satu-satunya stiker berpanah | `proyek:buat_sb.py` baris 72 |
| HAMPIR SEMUA / NANAM DURIAN! | 88 px krem + 98 px oranye, x 540, y 1090, miring -0,04 | `proyek:buat_sb.py` baris 79 |
| DI MANA? dan SABAR... | DI MANA? 136 px biru di 540, 760 (miring bawaan -0,06); SABAR... 112 px krem di 540, 900, miring +0,04 | `proyek:buat_sb.py` baris 83 |
| POHONNYA RAPI! | 63 px hijau, diminta x 800 y 620, miring +0,07; karena batas layar x jadi kira-kira 738 (hasil hitung) | `proyek:buat_sb.py` baris 89 |
| MURAH! ENAK! JUJUR! | 77 px hijau di 235, 745 miring -0,07; 80 px oranye di 540, 650 miring +0,05; 77 px biru di 845, 745 miring +0,08 | `proyek:buat_sb.py` baris 99 |
| MENTAH? dan FOTO DULU! | 91 px merah di 300, 730 miring -0,07; 88 px hijau di 700, 705 miring +0,06 | `proyek:buat_sb.py` baris 104 |
| ADA DUSUN DUREN! dan DIGANTI! | 80 px kuning di 540, 760 miring -0,05 (baris 109); 102 px hijau di 300, 705 miring -0,04 (baris 114, x jadi kira-kira 319 karena batas layar) | `proyek:buat_sb.py` baris 109, 114 |
| AWALNYA 63 ORANG dan HAMPIR SEMUA! | 60 px biru di 800, 1130 miring +0,05 (x jadi kira-kira 702); 91 px merah di 540, 700 miring -0,05 | `proyek:buat_sb.py` baris 119 |
| NGGAK DIPETIK!, DITUNGGU JATUH!, ADA KODENYA! | 112 px merah di 540, 820 miring -0,05; 63 px hijau di 815, 640 miring +0,06 (x jadi kira-kira 730); 80 px biru di 540, 1290 miring +0,04 | `proyek:buat_sb.py` baris 123 |
| 10 / KILO! dan PESAN DULU! | 147 px + 98 px merah di 880, 930 miring +0,07; 74 px merah di 260, 1218 miring -0,05 (x jadi kira-kira 302) | `proyek:buat_sb.py` baris 127 |
| KARANGANYAR! (penutup) | 66 px merah di 540, 1735 miring -0,03 (di bawah subtitle) | `proyek:buat_sb.py` baris 137 |
| Detik mulai sampai habis semua stiker (belum termasuk 0,22 dtk mengecil) | PALING / UNIK! 6,43-8,23; HAMPIR SEMUA / NANAM DURIAN! 13,43-15,92; DI MANA? 16,27-17,67; SABAR... 17,52-19,22; POHONNYA RAPI! 31,68-33,72; MURAH! 59,80-63,90; ENAK! 61,14-63,90; JUJUR! 62,62-63,90; MENTAH? 69,57-70,92; FOTO DULU! 70,92-74,68; ADA DUSUN DUREN! 85,19-87,16; DIGANTI! 94,29-95,65; AWALNYA 63 ORANG 105,05-107,47; HAMPIR SEMUA! 110,21-112,26; NGGAK DIPETIK! 114,87-116,37; DITUNGGU JATUH! 117,87-119,35; ADA KODENYA! 121,90-123,06; 10 / KILO! 125,60-126,81; PESAN DULU! 131,77-133,37; KARANGANYAR! 165,58-168,19 | `proyek:proyek3d.json`  |

## Judul adegan
| Hal | Nilai | Sumber |
|---|---|---|
| Posisi | tengah x 540, tengah y 400; khusus adegan penutup "KAMU TIM MANA?" y 300 | `sangar/web/hamparan.js` baris 355 |
| Warna | semua judul oranye (tidak ada judul_warna di proyek ini) | `sangar/web/hamparan.js` baris 355 |
| Ukuran otomatis | mulai 92 px, turun 2 px sampai lebar total maks 940 px (paling kecil 40 px); jarak huruf 0,045 x ukuran | `sangar/web/hamparan.js` baris 355-356 |
| Ukuran jadi di video ini (hasil hitung) | 92 px untuk semua, kecuali KEBUN DURIAN ORCHARD 76 px, HARGANYA GIMANA? 88 px, SEBELUM BERANGKAT 90 px | `sangar/web/hamparan.js` baris 356 |
| Huruf masuk satu per satu | selisih 0,028 dtk per huruf, tiap huruf 0,36 dtk; membesar dari 0 dengan pantulan outBack 2,4; turun dari 60 px di atas; tampak penuh dalam 0,08 dtk; miring acak +/-0,5 rad lalu lurus | `sangar/web/hamparan.js` baris 357-358 |
| Gerak diam | tiap huruf mengombak +/-3 px (sin 1,8 t, beda 0,35 per huruf); selisih tinggi tetap +/-2 px dan miring tetap +/-0,03 rad | `sangar/web/hamparan.js` baris 358 |
| Keluar | mulai 0,3 dtk sebelum adegan habis, lama 0,28 dtk inCubic: naik 70 px, mengecil ke 0,5, memudar ke 0. Adegan terakhir dihitung habis di T - 3,4 + 0,25 dtk (167,75) | `sangar/web/hamparan.js` baris 352, 358, 363 |
| Teks dan detik muncul semua judul | DUSUN DURIAN?! 12,78; LEWAT MANA? 20,24; KEBUN DURIAN ORCHARD 27,40; KEBUN IDA PUGUH 41,41; NUNG DURIAN 52,93; BOLO DUREN 65,13; GIBRAN DURIAN 79,11; DIM DIM DURIAN 87,70; DUSUN POGOG 101,39; APA UNIKNYA? 112,66; REKORNYA BERAPA? 123,51; HARGANYA GIMANA? 133,78; SEBELUM BERANGKAT 145,98; KAMU TIM MANA? 157,42. Adegan pembuka tanpa judul | `proyek:proyek3d.json`  |

## Pil
| Hal | Nilai | Sumber |
|---|---|---|
| Huruf | Poppins ExtraBold 36 px, jarak huruf 1 px, putih #fff, bayangan teks rgba(0,0,0,0.35) turun 3 px; teks diperkecil bila lebih dari 960 px | `sangar/web/hamparan.js` baris 410-411, 428 |
| Ukuran dan posisi | tengah x 540, tengah y 1300; tinggi 80 px, lebar = lebar teks + 84 (maks 1020), sudut bulat penuh 40 px | `sangar/web/hamparan.js` baris 409, 411, 421 |
| Warna isi, garis, pendar | gradasi tegak dari warna penuh ke warna x 0,78; garis putih rgba(255,255,255,0.95) 4 px; pendar warna sendiri 0,8 kabur 34 | `sangar/web/hamparan.js` baris 419-422 |
| Daftar warna pil dan pin | oranye #f26b1d, hijau #16a34a, biru #1e6fe8, merah #e11d48, kuning #f5b400, ungu #8b3fd9, tosca #0fb5ae, pink #ec4899, emas #f7b733 | `sangar/web/util.js` baris 41-42 |
| Masuk | melebar dengan pegas 2,1 Hz redaman 0,4; tinggi penuh 0,07 dtk lalu kenyal 0,18 x e^(-7t) x sin(24t); teks muncul saat lebar lewat 0,55; cincin denyut warna pil 5 px melebar 34 px selama 0,65 dtk | `sangar/web/hamparan.js` baris 412, 416-417, 427 |
| Kilau menyapu | putih 0,55, lebar 180 px, mulai 0,32 dtk, lama 0,6 dtk, inOutSine | `sangar/web/hamparan.js` baris 424-425 |
| Keluar | mengecil ke 0,75 dan memudar (inCubic). Pil terakhir: mulai 0,26 dtk sebelum adegan habis (atau sebelum detik "sampai" bila diisi), lama 0,24 dtk. Bila ada pil berikutnya: mulai 0,2 dtk sebelum pil itu muncul, lama 0,18 dtk | `sangar/web/hamparan.js` baris 408, 413 |
| Teks, warna, dan detik muncul semua pil | LEWAT SUKOHARJO biru 22,64; ±33 KM KE TITIK PERTAMA emas 24,24; SETRO · WONOHARJO ungu 27,20; KELIHATAN DARI SATELIT hijau 30,58; MUSANG KING · BLACK THORN · BAWOR oranye 34,52; SETRO · WONOHARJO ungu 41,91; DESA KASIHAN · NGADIROJO oranye 53,63; JL. KEPYAR · NGADIROJO KIDUL oranye 65,83; KEBANYAKAN DI SISI TIMUR hijau 75,99; DESA GUNAN · SLOGOHIMO tosca 78,71; DESA SOCO · SLOGOHIMO tosca 89,34; PEDAGANG NGEBEL IKUT KULAKAN emas 96,70; DESA TENGGER · PUHPELEM emas 102,59; DATA KELOMPOK TANI · 2023 emas 107,37; CUMA YANG JATUH SENDIRI emas 117,92; DITIMBANG, BARU DIJUAL oranye 119,60; REKOR 2019 · BIASANYA 3–4,5 KG emas 123,91; DESA BIASA, BUKAN TEMPAT WISATA hijau 127,11; TULIS DI KOMENTAR YA! oranye 161,42. Tidak ada pil di pembuka, hook, harga, dan tips | `proyek:proyek3d.json`  |
| Letak dan munculnya teks di dalam pil | teks putih 2 px di bawah garis tengah pil, bayangannya 5 px di bawah garis tengah; teks memudar masuk saat lebar pil dari 0,55 sampai 0,90 lebar penuh | `sangar/web/hamparan.js` baris 427-428 |
| Pil yang keluar lebih awal (kunci "sampai") | DITIMBANG, BARU DIJUAL sampai detik adegan 9,24 (mulai keluar detik video 121,54); TULIS DI KOMENTAR YA! sampai detik adegan 5,8 (mulai keluar detik video 162,76) | `proyek:buat_sb.py` baris 122, 136 |

## Subtitle karaoke
| Hal | Nilai | Sumber |
|---|---|---|
| Huruf, ukuran, posisi | Poppins ExtraBold 44 px, satu baris, tengah x 540, tengah y 1500; diperkecil bila lebih lebar dari 970 px | `sangar/web/hamparan.js` baris 86-87, 102, 433 |
| Warna kata | putih #ffffff; kata kunci kuning #ffd84a; garis luar #0d0d0d 9 px sudut bulat; bayangan rgba(0,0,0,0.5) kabur 8 turun 3 | `sangar/web/hamparan.js` baris 441 |
| Kotak sorot kata aktif | kuning #ffd84a, lebar = kata + 18 px, tinggi 1,24 x 44 = 54,6 px, sudut 13 px; huruf di dalam kotak #151515 (menghitam hanya di dalam kotak) | `sangar/web/hamparan.js` baris 443 |
| Gerak kotak sorot | meluncur dari kata sebelumnya dalam 0,09 dtk outCubic, mulai 0,02 dtk sebelum kata; kata pertama meletup 0,16 dtk outBack | `sangar/web/hamparan.js` baris 440, 442 |
| Masuk dan keluar potongan | masuk 0,12 dtk outCubic, naik 16 px, skala 0,94 ke 1; keluar memudar 0,08 dtk | `sangar/web/hamparan.js` baris 436-437 |
| Lama tampil potongan | mulai 0,06 dtk sebelum kata pertama; habis di yang paling dulu: 0,03 dtk sebelum KATA pertama potongan berikutnya diucapkan (jadi bertumpuk 0,03 dtk dengan potongan itu), 0,55 dtk sesudah kata terakhir selesai, atau 0,05 dtk sebelum adegan habis | `sangar/web/hamparan.js` baris 104 |
| Pemecahan baris | potong sesudah tanda baca , . ? ! : bila sudah ada minimal 2 kata, atau begitu mencapai 5 kata; sisa 1 kata digabung ke potongan terakhir (jadi maks 6) | `sangar/siapkan3d.py` baris 119-128 |
| Pencocokan kata kunci | dicocokkan sebagai potongan huruf (huruf kecil semua), jadi "kebun" juga menguningkan "kebunnya"; daftar diambil dari kata_kunci di storyboard | `sangar/web/hamparan.js` baris 72, 96-98 |
| Potongan yang diperkecil di video ini (hasil hitung) | hanya 2 dari 105 potongan lebih lebar dari 970 px: "keluarga, hampir semuanya punya pohon durian." skala 0,85 (tampil kira-kira 37 px) dan "jadi sebaiknya pesan dulu sebelum datang." skala 0,97 (kira-kira 43 px); sisanya utuh 44 px | `sangar/web/hamparan.js` baris 102 |

## Label pin
| Hal | Nilai | Sumber |
|---|---|---|
| Label besar (pin adegan aktif) | Poppins ExtraBold 32 px, kotak putih tinggi 58 px, lebar = teks + 44, sudut 16 px, garis warna pin di kiri 10 px; ujung segitiga 40 px di atas titik kepala pin, tepi bawah kotak 54 px di atasnya; bayangan rgba(0,0,0,0.45) kabur 16 turun 6 | `sangar/web/hamparan.js` baris 267-268, 277-281 |
| Label kecil (pin lain yang sudah mendarat) | 23 px, tinggi 42 px, lebar = teks + 34, sudut 12 px, garis kiri 8 px, ujung segitiga 30 px di atas titik kepala pin (tepi bawah kotak 44 px di atasnya), kepekatan 0,88, bayangan rgba(0,0,0,0.45) kabur 10 turun 4 | `sangar/web/hamparan.js` baris 267-268, 274-281 |
| Warna tulisan dan penunjuk | tulisan = warna pin x 0,8 (lebih gelap); segitiga putih lebar 24 px tinggi 15 px, tetap menunjuk pin walau label digeser; label dijepit 36 px dari tepi layar | `sangar/web/hamparan.js` baris 269, 279-282 |
| Waktu muncul | label besar mulai 0,4 dtk sesudah pin mendarat, lama 0,35 dtk, meletup outBack; label kecil mulai 0,85 dtk, lama 0,4 dtk | `sangar/web/lapisan.js` baris 261-262 |
| Kapan label kecil disembunyikan | bila menimpa panel koordinat (40,100 - 470,252), kompas (890,110 - 1050,250), judul (y -75 sampai +70), daerah pil (y 1240-1360), subtitle (y 1430-1570), label lain, atau namanya sudah tertulis di foto gelembung | `sangar/web/hamparan.js` baris 257-259, 272 |
| Nama di bawah foto gelembung | Poppins ExtraBold 23 px #26221b di kotak putih tinggi 42 px sudut 12, lebar = teks + 34, garis warna kiri 8 px, 12 px di bawah foto; nomor 32 px putih di bulatan radius 27 px bergaris putih 5 px | `sangar/web/popup.js` baris 153-154 |

## HUD dan kompas
| Hal | Nilai | Sumber |
|---|---|---|
| Panel koordinat + ketinggian | kotak di x 54 y 120, 400 x 118 px, sudut 22; isi rgba(6,14,26,0.55), garis rgba(80,220,255,0.55) 2 px | `sangar/web/hamparan.js` baris 236-237 |
| Baris koordinat | Poppins SemiBold 23 px #bff3ff, rata kiri x 78, y 160; bentuk derajat menit detik + LU/LS dan BT/BB; titik yang dilihat kamera | `sangar/web/hamparan.js` baris 30, 239 |
| Baris ketinggian | "KETINGGIAN n km", Poppins ExtraBold 23 px #7fe7ff, jarak huruf 1 px, x 78, y 202; 10 km ke atas dibulatkan, di bawahnya 1 angka desimal koma | `sangar/web/hamparan.js` baris 240 |
| Kompas | pusat 960, 178, radius 52 px, isi rgba(6,14,26,0.55), garis rgba(80,220,255,0.6) 2 px; jarum utara #ff4d5e, selatan #e8f4ff, lebar 22 px panjang 42 px; berputar melawan arah kamera | `sangar/web/hamparan.js` baris 242-247 |
| Huruf U kompas | Poppins ExtraBold 20 px putih, 16 px di luar lingkaran, ikut berputar tapi hurufnya selalu tegak | `sangar/web/hamparan.js` baris 248 |
| Kapan HUD tampil | disembunyikan selama poster pembuka (sampai detik 8,16), lalu tampil terus; memudar 0,2 dtk sebelum sampai 0,2 dtk sesudah kartu follow masuk | `sangar/web/hamparan.js` baris 230 |

## Kredit bawah
| Hal | Nilai | Sumber |
|---|---|---|
| Gaya tulisan | Poppins SemiBold 19 px #e6edf3 kepekatan 0,8, tengah x 540 y 1880, bayangan rgba(0,0,0,0.55) kabur 6 turun 4 | `sangar/web/hamparan.js` baris 136, 675 |
| Isi kredit video ini | "Citra: Esri · Peta: © OpenStreetMap, BPS/OCHA · Google Maps 24 Des 2026 · Radar Solo · Ilustrasi AI"; batas aman 109 huruf | `proyek:proyek3d.json` baris 7 |
| Kapan kredit tampil | tampil dari frame 0 (di atas poster dan foto), memudar bersama HUD mulai 0,2 dtk sebelum sampai 0,2 dtk sesudah kartu follow masuk (detik 167,30 sampai 167,70) | `sangar/web/main.js` baris 165, 174 |

## Kartu follow
| Hal | Nilai | Sumber |
|---|---|---|
| Waktu dan panel | 3,4 dtk terakhir (mulai 167,50 dtk); panel 840 x 340 px tengah 540, 1000, sudut 44, isi rgba(10,16,28,0.86), garis 3 px gradasi #ff7a1a ke #ffcf4a; naik dari 420 px di bawah dengan pegas 1,6 Hz redaman 0,5, tampak penuh 0,15 dtk | `sangar/web/hamparan.js` baris 632-638 |
| Avatar | lingkaran radius 76 px di 250, 952 (geser -290, -48), gradasi #ff7a1a ke #ffcf4a, tulisan "LSA" 50 px #1b1204 | `sangar/web/hamparan.js` baris 640-641 |
| Tiga baris teks | rata kiri x 356: "Jangan lupa follow" SemiBold 30 px #9fb3c8 y 904; "Lewat Sini Ajah" ExtraBold 50 px #ffffff y 956; "@lewatsiniajah" SemiBold 30 px #ffcf4a y 1006 | `sangar/web/hamparan.js` baris 643-645 |
| Tombol | 760 x 92 px sudut 46, tengah 540, 1104; "Follow" oranye #ff5a1f; sesudah diketuk (1,35 dtk) "Mengikuti  ✓" #1f2937 bergaris #4ade80 3 px; huruf Poppins ExtraBold 40 px putih; saat diketuk skala 1 - 0,08 x sin(pi x t/0,25) x e^(-2,5 x t/0,25) selama 0,25 dtk, jadi mengecil paling banyak kira-kira 3% (sekitar 0,07 dtk sesudah ketuk) | `sangar/web/hamparan.js` baris 633, 647-651 |
| Kursor dan percikan | kursor putih bergaris #111 4 px meluncur dari 970, 1520 ke 690, 1130 mulai 0,45 dtk lama 0,8 dtk inOutCubic; sesudah ketuk riak #ffcf4a 6 px dan 14 serpihan 18 x 6 px kuning/putih selama 0,55 dtk | `sangar/web/hamparan.js` baris 654-667 |
| Bayangan panel | rgba(0,0,0,0.5), kabur 40 px, turun 14 px | `sangar/web/hamparan.js` baris 636 |

## Kilat transisi
| Hal | Nilai | Sumber |
|---|---|---|
| Kekuatan | gaya.kilat_transisi = 0,3; dipakai di setiap ganti adegan kecuali adegan pertama | `proyek:proyek3d.json` baris 27960 |
| Kilat putih | selayar #fff, kepekatan 0,42 x 0,3 x e^(-10 t), puncak kira-kira 0,09 (tipis); mulai 0,06 dtk sebelum ganti adegan | `sangar/web/hamparan.js` baris 621-623 |
| Bocoran cahaya oranye | bulatan radius 900 px menyapu x -300 ke 1380, y 384 ke 1440 selama 0,8 dtk; rgba(255,170,60,0.9), rgba(255,90,40,0.35) di 0,4, lalu bening; mode lighter, kepekatan maks 0,165 | `sangar/web/hamparan.js` baris 624-627 |

## Urutan lapisan
| Hal | Nilai | Sumber |
|---|---|---|
| Dari bawah ke atas | gambar 3D, awan pembuka (0,55 dtk pertama), garis kecepatan, HUD + kompas, label pin, popup bawah (gelap, gelembung, foto selayar, belah, hujan belakang), judul, pil, polaroid, kartu info, popup atas (poster, kredit foto cek, kipas dan cek, lalu stiker), subtitle, kilat transisi, kartu follow, kredit, hitam penutup 0,45 dtk; paling atas tanda air (dipasang saat penggabungan). Label wilayah tidak pernah tampak di video ini | `sangar/web/hamparan.js` baris 152-181 |

## Tanda air
| Hal | Nilai | Sumber |
|---|---|---|
| Gaya dan gerak (dipasang saat penggabungan akhir) | "@lewatsiniajah" Poppins SemiBold 36 px putih kepekatan 0,36, garis hitam 0,45 2 px; mulai detik 2,2; pindah tiap 7 dtk dengan pudar 0,7 dtk; mengayun +/-16 px mendatar dan +/-10 px tegak | `tanda_air.py` baris 9, 20-22 |
| Tempat bergiliran | 7 tempat (sudut kiri atas teks): kiri x 48 y 640; kanan (150 px dari tepi) y 1130; kiri y 1190; kanan (60 px dari tepi) y 590; tengah y 1408; kiri y 900; kanan (60 px) y 820 | `tanda_air.py` baris 16-17 |

## Kredit foto
| Hal | Nilai | Sumber |
|---|---|---|
| Kredit di foto selayar | Poppins SemiBold 20 px #f2f5f8 di kapsul rgba(8,12,20,0.62) tinggi 36 px sudut 18, lebar = teks + 30, menempel 36 px dari tepi kanan, y 300 sampai 336; kepekatan 0,9; muncul mulai 0,5 dtk selama 0,3 dtk, habis 0,42 dtk sebelum foto habis (pudar 0,2 dtk) | `sangar/web/popup.js` baris 141 |

## Huruf di kartu
| Hal | Nilai | Sumber |
|---|---|---|
| Polaroid: judul dan kredit | judul Poppins ExtraBold 40 px #1d1d1d, 44 px di bawah foto; kredit Poppins SemiBold 17 px #6b6b6b, 80 px di bawah foto; keduanya rata tengah | `sangar/web/hamparan.js` baris 482-484 |
| Kartu info: ukuran dan warna huruf | nama ExtraBold 44 px #1b1b1b (turun 2 px sampai muat, paling kecil 28); lokasi SemiBold 25 px #6a6a6a; angka rating ExtraBold 58 px #1b1b1b; jumlah ulasan SemiBold 24 px #6a6a6a; isi chip SemiBold 23 px #262626; kredit di foto SemiBold 15 px #f2f5f8 | `sangar/web/hamparan.js` baris 520-521, 536-538, 542, 560, 569 |
| Cap stempel kartu info | ExtraBold 32 px #e0283c; kotak rgba(255,253,247,0.92) tinggi 64 px, lebar = teks + 44, sudut 12, garis #e0283c 6 px di luar dan 2,5 px di dalam (masuk 9 px); miring -0,18 rad; menghantam dari skala 2,6 ke 1 dalam 0,18 dtk | `sangar/web/hamparan.js` baris 574-579 |
| Kartu kipas (harga dan tim): huruf | judul ExtraBold mulai 62 px putih (diperkecil sampai muat 576 px); keterangan SemiBold mulai 29 px putih (muat 580 px, paling kecil 16); cap ExtraBold 46 px #e0283c di kotak #fffdf7 tinggi 84 px, lebar = teks + 50, sudut 16, garis #e0283c 8 px, miring 0,2 rad; catatan sumber SemiBold 22 px #f2f5f8 di kapsul rgba(8,12,20,0.72) tinggi 44 px, 492 px di bawah y kartu. Ukuran pada kartu depan; kartu belakang skala 0,52 | `sangar/web/popup.js` baris 163, 222-225, 228 |
| Daftar cek (BIAR NGGAK ZONK): huruf | judul ExtraBold mulai 58 px putih di pita warna hijau #16a34a tinggi 112 px; isi ExtraBold mulai 47 px (diperkecil sampai muat 650 px), abu #9b9484 sebelum tercentang lalu #161616; jarak antar baris 122 px | `sangar/web/popup.js` baris 233, 236-237, 243 |
