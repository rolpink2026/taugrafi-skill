# Gaya 15 "Jelajah Juara"

Diresmikan user 31-12-2026. **Patokan: Raja Durian Jawa Tengah** (`contoh/raja_durian_jateng/`). Leluhurnya Raja Durian Jawa Barat (`contoh/raja_durian_jabar/`).

**Pakai kalau** topiknya "siapa juaranya?" antardaerah di satu provinsi (atau satu negara): durian, kopi, mangga, apa saja yang punya tabel peringkat resmi. **Jangan pakai** untuk daftar tempat di satu kabupaten (Jelajah Menyala) atau topik jenis/musim tanpa juara (Jelajah Fakta).

Cara memakai: `"3d": {"acuan": "jelajah_juara"}`. Semua angkanya sudah tersimpan di `alat/sangar/gaya_acuan.json`; `cek_gaya.py` menolak video yang angkanya berbeda dari sampel. Kunci yang boleh diisi per video cuma `bangunan_pusat`, `mendarat_t`, dan `cta_durasi`.

## Urutan
1. **Poster**: benda juaranya pakai mahkota saja (`durian_mahkota.py`), latar sinar bawaan seperti gaya lain. Latar gradasi/peta hanya untuk **thumbnail Raja Durian Jateng** (permintaan user untuk satu gambar itu; jangan dipakai di video atau thumbnail lain kecuali diminta). Cara membuat latar peta (user 31-12-2026: "Bg thumbnailnya petanya aja"), judul di atas laut, peta menyala di tengah, foto di bawah. Caranya: salin `proyek3d.json` ke folder sementara (berkas lain cukup symlink), kosongkan `popup`, `judul`, `pil`, `sub` semua adegan, beri satu popup `poster` kosong supaya kotak koordinat hilang, `--still` pada adegan peta penutup, lalu pakai hasilnya sebagai `gambar` pertama selebar 1080 di `sampul.json`.
2. **Pembuka ngobrol**: empat kandidat dengan peringkat asli, pin dan foto jatuh pas namanya disebut, "Bukan!", "Bukan juga!", "Hampir sih!", lalu "juaranya adalaaah …". Kalimatnya wajib baru tiap video.
3. **Bukti juara**: foto asli selayar penuh dengan angka panen setahun.
4. **Delapan kampung**, urut bulan panen. Tiap kampung: rute tiba → pin berdenyut → foto selayar penuh ±2 detik → kartu foto bergerak + kartu info → satu tulisan besar.
5. **Lokasi sisanya** disebut satu per satu (pin + foto bulat), lalu papan kalender sekali.
6. **"Kamu tim mana?"**: tiga kartu `kipas` maju bergantian, lalu ajakan komentar dan simpan.

## Denyut pin: persis Wonogiri
Diukur dari `durian_wonogiri_final`, dan berlaku untuk semua gaya yang memakai `gumpalan[].denyut`:

| | Wonogiri | Aturan |
|---|---|---|
| Jumlah cincin | satu, berulang tiap 2,6 detik | `tempo` 2,6 (bawaan) |
| Melebar | 1,4 detik, cepat lalu melambat | jangan diubah |
| Kuat cahaya | 0,45 | `kuat` 0,45 (bawaan) |
| Jari-jari akhir | 0,129 × jarak kamera | kamera 108 km → `r_km` 13,9 |
| Bidang di bawah pin | 0,0227 × jarak kamera | 108 km → `bidang_km` 2,45 |
| Tebal cincin | 0,0097 × jarak kamera | `riak_lebar` 0,0065 (wilayah berjari-jari 161 km) |
| Ukuran pin | 0,068 × jarak kamera | `pin_min` 0,065 |
| Mulai | 0,33 detik sebelum garis rute tiba | `mulai` |

Foto pertama baru masuk sesudah cincinnya selesai melebar (minimal 1,4 detik). `riak_lebar` dan `pin_min` dikali jari-jari wilayah, jadi untuk provinsi lain: `riak_lebar` = 1,05 ÷ jari-jari km, `pin_min` = 10,4 ÷ jari-jari km, lalu tulis di `peningkatan` dan laporkan ke user.

**Pelajaran**: versi pertama denyutnya dipercepat, digandakan, dan diterangkan sendiri oleh Claude. User: "jelek soalnya yang ini, saya minta persis timingnya ukurannya". Kalau diminta seperti sampel, **ukur sampelnya dulu**, lalu bandingkan gambar demi gambar pada detik yang sama sebelum dikirim.
