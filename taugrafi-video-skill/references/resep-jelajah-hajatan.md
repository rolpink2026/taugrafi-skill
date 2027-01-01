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

## Kota 3D di dekat titik (opsional)
Permintaan user 1-1-2027 di tes sarapan Jogja: "kurang mendekat, mobil/motor jalan gak kelihatan, bangunannya gak kelihatan kayak bangunan". **Ditolak user di jarak 0,23–0,26 km ("terlalu deket dan ternyata jelek"), jadi bukan bagian gaya 16.** **Jarak yang dipilih user: 600 m** (1-1-2027, dari gambar 500 m, 1 km, 1,7 km). Contoh: `contoh/tarif_parkir_jogja`. Pakai untuk lokasi di kota kalau user memintanya.

1. `"3d": {"kota_dekat": [{"nama", "lon", "lat"}, ...]}`, lalu `siapkan3d.py` → `siapkan_kota.py <proyek>` (±2 menit untuk 5 titik) → `siapkan3d.py` lagi.
2. Hasilnya: bangunan bertinggi asli beratap citra satelit, pohon, bayangan, mobil, dan motor (jaket hijau ojol ikut). Muncul larut saat kamera turun di bawah ±4,6 km, dan denyut pin ikut merambat ke tembok.
3. Kamera: jarak 0,60–0,66 km, miring 60°, `off` 0,128. **Arahkan menyusuri jalan besar terdekat** supaya kendaraannya kelihatan, dan jangan ada gedung tinggi di antara kamera dan pin (lihat dari sisi seberangnya).
4. Terbang antartitik yang dekat: puncaknya setengah jarak rute, supaya kotanya tetap kelihatan.
5. Pakai `"kota_opsi": {"besar": 1.6, "mobil": 1, "motor": 1}` untuk ukuran dan ramainya kendaraan (dari 600 m: `besar` 2,4). `"parkir": [[geser_m, [[lon, lat], ...]], ...]` = deretan motor dan mobil parkir di tepi jalan itu, `parkir_km` = jangkauannya dari pusat kota 3D; `tinggi_bangunan` 1,15.
6. Tulisan besar di antara foto dan pin: y 708, dua baris `25|37`, satu baris 50. Lebih besar dari itu menutupi label pinnya.

## Waktu
Render ±1 jam 50 menit untuk video 2 menit (gaya lain ±45 menit). Dengan kota 3D: ±1 jam 20 menit untuk video 1 menit. Beberapa kota 3D berdekatan memakai ±2,4 GB per pekerja: kosongkan `/dev/shm` dulu, dan kalau "Target crashed" ulangi perintah yang sama dengan 2 pekerja (potongan yang jadi dilewati). Kabari user dari awal, terutama kalau tanggal acaranya dekat.

## Sebelum dikirim
- Tahun acara tertulis di layar, thumbnail, dan caption.
- Jadwal dicek lagi ke sumber panitia pada hari pengiriman, dan caption menyebut "info per tanggal berapa".
- Nama komentator dan nomor telepon tidak tampil.
