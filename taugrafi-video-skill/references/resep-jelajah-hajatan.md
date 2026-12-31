# Gaya 16 "Jelajah Hajatan"

Diresmikan user 31-12-2026 ("oke resmikan Jelajah Hajatan jadi gaya 16"). **Patokan: Festival Durian Doro 2027** (`contoh/festival_doro/`).

**Pakai kalau** videonya mengajak orang datang ke **satu acara** yang ada tanggal dan tempatnya: festival, kirab, grebeg, pasar malam, bazar. **Jangan pakai** untuk daftar tempat (Jelajah Menyala), peringkat antardaerah (Jelajah Juara), atau acara yang tersebar se-kabupaten (Rute Festival).

Cara memakai: `"3d": {"acuan": "jelajah_hajatan"}`. Semua angkanya ada di `alat/sangar/gaya_acuan.json`, dan `cek_gaya.py` menolak video yang angkanya berbeda. Kunci yang boleh diisi per video cuma `bangunan_pusat`, `mendarat_t`, dan `cta_durasi`.

## Urutan
1. **Poster ±1 detik**: untuk siapa (lencana), lalu kabar terbesarnya ("5.000 DURIAN GRATIS!"). Logo acara tetap di atas sepanjang pembuka.
2. **Peta hidup**: turun menembus awan, pin kota penonton jatuh beruntun sejak detik ±1,5, lalu kamera **menukik ke lokasi** sambil berputar menghadap gunung.
3. **Tanggal**: "SELASA / 5 JANUARI" muncul dulu, lalu **tahunnya jatuh jleb** tepat di belakangnya (`"masuk": "jleb"` + `geser`), mendarat pas nama bulannya diucapkan.
4. **"Pada nanya"**: komentar asli warga di layar oranye (`ulasan` + `"komentar": true`, nama ditulis "Warga"), lalu layar terbelah.
5. **Dijawab satu per satu**: di mana → lewat mana → berapa lama → jam berapa → cara dapatnya. Satu komentar membuka tiap jawaban.
6. **Rute**: kamera terbang mengikuti ujung garis (`susur()`), pin kota menancap saat garis lewat dan waktunya cocok dengan suara, pin berdenyut saat tiba.
7. **Cerita yang pernah ikut** dan daftar "pegang ini dulu" supaya selamat.
8. **Jujur** soal enak dan tidaknya, lalu "kirim ke saudara dan teman".
9. **"Kamu tim mana?"**: tiga kartu `kipas`, lalu peta penutup dengan gelembung foto.

Tidak ada komentar warga? Langkah 4 memakai pertanyaan narator, dan **jangan mengarang komentar**.

## Yang membuatnya terasa nyata
| Kunci | Nilai | Hasil |
|---|---|---|
| `nyata` | `true` | awan 3D ditembus kamera, bayangan awan, laut berkilau, matahari dari samping, lampu di ujung rute |
| `relief` | 4,2 | gunung menonjol |
| `grid_dekat`, `dem_zoom_dekat` | 1400, 10 | lerengnya halus |
| kamera | miring 55–70° | kedalaman terlihat |

- **Denyut pin persis Wonogiri** (`DN()` di contoh). Versi 3D bervolume pernah dicoba dan ditolak user.
- Ada awan putih di citra satelit yang jadi seperti salju saat petanya miring: tambal dengan `tambal_awan.py`.
- Kotak koordinat dan kompas tidak tampil. Adegan terakhir harus punya popup `poster` (logo, atau poster kosong).
- Poster besar menutup tempat subtitle: buang potongan subtitle pertama kalau menumpuk, lihat README contohnya.

## Waktu
Render ±1 jam 50 menit untuk video 2 menit (gaya lain ±45 menit). Kabari user dari awal, terutama kalau tanggal acaranya dekat.

## Sebelum dikirim
- Tahun acara tertulis di layar, thumbnail, dan caption.
- Jadwal dicek lagi ke sumber panitia pada hari pengiriman, dan caption menyebut "info per tanggal berapa".
- Nama komentator dan nomor telepon tidak tampil.
