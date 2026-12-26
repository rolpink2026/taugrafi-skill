# Contoh: 16 Titik Durian Semarang (Jelajah Menyala, patokan Wonogiri)

> **Bukan patokan** (masih draf, belum dinilai user). Untuk video baru, contohnya `wonogiri_durian/` dan `karanganyar_durian/`.

Data Google Maps kiriman user (27 tempat, 42 foto, 20 video). Fakta: `taugrafi-skill/contoh/27-data-durian-semarang.md`. Status: **DRAF 3, suara gratis** terkirim 26 Des 2026 (156,4 detik, 4.691 frame, −13,9 LUFS, puncak −1,5 dBFS), menunggu penilaian user. Draf 2: 151,5 detik.

**Kenapa ada draf 2.** Draf 1 memakai 6 foto selayar, benda 3D di tengah video, dan kameranya melompat 9 km karena papan daftar ditaruh di tengah. Kata user: "foto2 di card tempat penjual duriannya kok jadi gak pernah dipakai ya? Yang Wonogiri itu paling bagus, dia lengkap", dan rutenya terputus. Draf 2 mengikuti Wonogiri:

- **Isi tiap tempat berbeda-beda** seperti Wonogiri: ada yang kartu lalu foto penuh, ada yang durian runtuh → polaroid → kartu lama, ada yang foto lebar → kartu lama. Percobaan pertama memakai pola yang sama di semua tempat dengan kartu 1,6 detik; itu diganti sebelum dirender.
- **Pembuka**: pohon durian Canva disambar petir, huruf besar muncul pas katanya, ada uap, lalu layar terbelah. Durian runtuh 3 kali (hook, Raja Durian, Surga Durian).
- Bingkai **video** kiriman user (360 px) cukup tajam untuk polaroid: rak penuh, motor berkeranjang durian.
- **Foto lebar jangan dari bingkai video** (buram); pakai foto asli ≥ 1.200 px.
- **Satu garis rute** Tugu Muda → Bubakan, 8 ruas tanpa lompatan. Urutan: `ke()` berantai. Dua papan daftar ditaruh sesudah tempat terakhir.
- **Benda 3D cuma di poster dan hook**, lalu dibuktikan foto asli: polaroid tiang penangkal petirnya (Year of the Durian, 2021).
- Tempat tanpa foto (Mas Yanto) dipindah ke papan daftar, digantikan tempat yang fotonya ada (Pak Muhibin).
- Syarat dari cek silang tetap: tahun catatan ditulis, umur pohon "diperkirakan", tidak dibilang masih berdiri.
- Wilayah kecil, pin dibesarkan × 24,8/14,8. Nomor telepon di spanduk dipotong.
- **Klaim yang dibetulkan**: "Pak Muhibin jujurnya kebangetan" dibuang. Pujian itu dari satu ulasan setahun lalu, sedangkan dua ulasan Desember 2026 mengeluh harganya tidak terbuka. Sekarang: "tahun lalu ... jawabnya kosong" + "harganya ditanya di depan ya". Siapa penanam pohon Kholil juga beda antar sumber (neneknya di IDN Times, kakeknya di Year of the Durian), jadi ditulis "dua generasi di atas Pak Kholil".

## Draf 3 (26 Des 2026), catatan user untuk video ini
| Kata user | Yang diubah |
|---|---|
| "Pak RT 10 detik cuma nampilin rating, padahal bisa dibagi 2 … full trus zoomout jadi card, lalu impact card lagi, baru ratingnya" | popup baru `susun`: foto piramida penuh, mengecil jadi kartu, kartu video menghantam, baru rating 3,9 detik |
| "transisi di detik 8-9 mendadak" | kamera menukik menerus ke pin, petir menyambar pin, lingkaran listrik membesar dari pin (`belah` + `"cincin": true, "dari": pin, "buka": 0.7`) |
| "Pak Sarkoni gambar pertama bagus klo full" | foto durian gantung selayar dengan gerak 3D |
| "Surga durian perlu narasi yang gokil" | "Tenang, kamu masih hidup! Surga yang ini ada di Google Maps … manis-manis pahit. Persis kayak mantan." |
| "gak ada video yang diputar blas" | 8 potongan video kiriman user diputar di kartu (sumbernya 360 px, jadi jangan selayar) |
