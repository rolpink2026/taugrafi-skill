# Selera user (satu halaman, sengaja pendek)

**Patokan video daftar tempat hanya dua: Wonogiri dan Karanganyar** (user, 24 dan 26-12-2026). Kalau data kirimannya **ada video lapaknya**, patokannya Semarang: gaya 13 "Jelajah Video", `resep-jelajah-video.md` (user, 26-12-2026: "ada videonya soalnya"). Kalau datanya **memuat teks ulasan pengunjung**, ada juga gaya 14 "Jelajah Ulasan", patokannya Madiun, `resep-jelajah-ulasan.md` (user, 27-12-2026: "simpan jadi gaya baru"). User tidak menyebut gaya = tanya satu kalimat, gaya utama atau Jelajah Ulasan. Sebelum mulai, buka `contoh/wonogiri_durian/` dan `contoh/karanganyar_durian/pendek/` (**versi pendek**; versi panjang di folder induknya dinilai user kepanjangan. `RINCIAN.md` = isi detik demi detik, `buat_storyboard.py` = cara membuatnya), lalu `resep-jelajah-menyala.md`. Tiru caranya, jangan disalin mentah: dua video itu saja sudah berbeda satu sama lain.

## Berlaku untuk semua video
1. **Fakta dicek ke sumbernya.** Harga dan persentase selalu dengan waktu dan satuannya. Pujian di ulasan dibandingkan dengan ulasan terbaru.
2. **Tulisan tidak bertumpuk**, gambar tidak buram dan tidak silau.
3. **Nomor telepon tidak tampil di video** dan tidak disimpan di repo. Pengecualian: gaya 14, di kartu dan papan saja, atas izin user.
4. **Penjual durian = yang jual buahnya**, bukan toko es, olahan, atau bibit.
5. **Pembuka beda tiap video, juga dalam satu seri** (user 30-12-2026: "intronya antar video sebelumnya jangan kaku … harus unik tiap intro video … harus lebih gokil lagi"). Yang harus beda: kalimat, alur cerita, **dan gerak gambarnya**. Mengganti nama daerah di kerangka yang sama = kaku. Unik **bukan berarti aneh**: pembuka "mahkota raja durian kabur" ditolak ("aneh, bagus punyaku yang disempurnakan"). Yang disukai: gaya orang ngobrol yang langsung nyambung ("Tak kasih tau siapa juara durian Jateng? … Bukan! … Bukan juga! … Hampir sih, tapi belum!"). Kalau user memberi contoh kalimat, **pakai kalimatnya lalu rapikan**, jangan diganti ide lain. Gambar raja durian = durian utuh pakai mahkota saja, tanpa jubah dan kursi. Pembuka baru, tidak menahan info; ajakan cukup "ikutin yuk". Isi video harus menepati pembukanya.
6. **Suara**: draf pakai yang gratis. Final Siti atau Citra, sesudah user bilang oke, direkam sekali.
7. **Kirim**: video ringan + penuh, thumbnail, deskripsi. Deskripsi maksimal **2.200 karakter** termasuk tagar (batas Instagram; emoji dihitung dua) dan 5 tagar, supaya satu teks muat di IG dan TikTok.
8. **Gaya yang diminta harus persis sampelnya** (user 31-12-2026: "jika saya mau mode gaya apapun harus persis sama samplenya"). Waktu, ukuran, dan terangnya diukur dari video contoh, lalu dibandingkan gambar demi gambar pada detik yang sama sebelum dikirim. Jangan "diperbagus" sendiri: denyut pin Jateng yang dipercepat dan diterangkan dinilai "jelek".

## Yang tidak disukai
Kamera diam dari jauh saat garis rute berjalan ("animasinya gak menarik pas routing cuma diem aja": kamera harus terbang mengikuti ujung garis seperti Wonogiri), video di kartu yang patah-patah, foto buram dari cuplikan video padahal ada foto aslinya, stiker polos menggantikan foto asli, stiker bintang ledakan, judul pink pucat, benda hook lebih dari 4 detik, durian yang tidak berduri, pin telat jatuh, foto lapak yang kosong atau gelap memenuhi layar.

## Cara kerja
- **Kerjakan persis yang diminta, jangan dilebarkan.** "Ganti background-nya" bisa berarti thumbnail saja, bukan render ulang video. Kalau permintaan menyentuh video yang sudah final dan lingkupnya bisa dua arti, tanya satu kalimat dulu sebelum render (user 31-12-2026, sesudah video Jateng dirender ulang padahal yang diminta cuma thumbnail). **Permintaan untuk satu gambar jangan disebar ke video lain dan jangan dijadikan aturan.**
- **Peta jangan flat dan jangan diam.** Kalau ada jeda di pembuka sesudah pin turun, isi dengan menukik ke lokasinya sambil berputar menghadap gunung, lalu naik lagi sebelum hook. Relief dinaikkan lewat `relief` (contoh `contoh/festival_doro`: 4,2) dan kamera dimiringkan 55–70° (user 31-12-2026: "petanya hidup dong jadi keren dari atas … detik 5 sampai 8 sepi"). Awan di citra ditambal dulu dengan `tambal_awan.py`.
- **Bahan yang dikirim user (artikel, komentar, tautan) adalah bahan utama.** Tandai satu per satu mana yang dipakai; yang tidak dipakai disebut beserta alasannya. Komentar warga ditampilkan apa adanya lewat kartu `ulasan` + `"komentar": true`, tanpa nama penulisnya (user 31-12-2026: "data beneran yang saya kirim apa jadi bahan?").
- **Kalau `cek_gaya.py` menolak, betulkan atau katakan ke user**; jangan dirender diam-diam. Sebut nama gayanya di awal, dan susunan adegannya ikut gaya itu, bukan cuma angkanya.
- Komentar untuk satu video = perbaikan video itu saja, **bukan aturan baru**. Aturan di sini hanya bertambah kalau user bilang berlaku untuk semua video.
- Lihat sendiri gambar diam semua adegan sebelum render, dan seluruh video sebelum dikirim.
- Bahasa Indonesia sederhana dan pendek. Jangan mengerjakan yang tidak diminta. Beri perkiraan waktu, dan sebut kekurangannya sebelum user menemukannya.
- Perlu izin user: suara berbayar, kunci API, foto orang lain.
