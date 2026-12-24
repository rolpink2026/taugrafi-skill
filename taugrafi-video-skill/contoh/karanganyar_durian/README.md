# Contoh: 18 Titik Durian Karanganyar (Jelajah Popup, satu kabupaten, 6 kecamatan menyala)

Turunan `wonogiri_durian`. Naskah, fakta, dan data Google Maps: `taugrafi-skill/contoh/22-dosir-durian-karanganyar.md`. Status: draf 2 terkirim 24 Des 2026 (188,1 detik, −14,0 LUFS, suara gTTS, tanda air), menunggu persetujuan suara Citra. Draf 1 (192,6 detik) dikoreksi user: poster depan dan adegan ketuk durian kelamaan. Draf 2: poster penuh 1 detik, pin pertama menancap di detik 1,70, 15 pin beruntun sampai 3,61, ketuk durian 3,9 detik, kartu Barokah "Makan di tempat". **Contoh acuan untuk waktu pembuka** (Wonogiri masih memakai waktu lama).

- **Pembuka**: poster "18 TITIK", tiap kecamatan menyala saat pinnya jatuh; gelembung foto diberi nama **kecamatan + jumlah titik** (18 nama sekaligus tidak terbaca).
- **Hook**: durian diketuk (`belah` + `poster`, gambar `alat/stiker/durian_ketuk.png`, `ketuk: [detik, …]` membuat durian tersentak dan berbunyi "dug"). Pertanyaannya dijawab di titik terakhir, jadi label titik itu disembunyikan dulu dengan `penanda.<nama>.tanpa_label_sampai`.
- **Koreksi pembuka tanpa render ulang penuh**: kalau yang berubah cuma adegan awal, buat selisih panjang VO kelipatan 0,1 detik (tambah hening), pastikan adegan sesudahnya sama persis kecuali bergeser, render pembukanya saja, lalu sambung dengan `trim` + `concat` di titik kamera bergerak cepat. Draf 2 selesai ±25 menit, bukan ±1,5 jam.
- **Beberapa lapak dalam satu adegan**: `pindah(titik, detik)` = kamera menyusuri jalan di tengah adegan; judul adegannya memakai nama wilayah, bukan nama satu lapak.
- **Versi pendek 2 menit** ada di `pendek/` (7 tempat + papan daftar 11 titik; draf 1 terkirim 24 Des 2026, 122,3 detik, −14,1 LUFS, menunggu penilaian user). `buat_storyboard.py`-nya memakai bahan yang sama ditambah tiga rute baru `osrm_p_<gemblong|ndeso|narto>.json` (jalan yang melompati tempat lain).
- **Versi panjang final memakai suara cowok** (permintaan user: "bapak-bapak muda"): `TTS_PROFIL=galang_dokumenter TTS_KUNCI=CARTESIA_API_KEY_TIGA VO_FINAL=1`, semangat per adegan di `emosi_galang.json` (disalin jadi `emosi.json` di proyek). Galang masih satu-satunya suara laki-laki Indonesia di Cartesia (dicek 24-12-2026). Kalau whisper gagal membaca satu baris (semua kata di detik 0), ukur per kalimat dari `vo/<n>_<adegan>_s<j>.wav` lalu tulis ke `vo/_kata_simpan.json`.
- **Penyelesaian sekali jalan**: `KERJA=<folder berisi proyek> SK=<skill>/alat ./tuntas.sh <proyek> <nama>` (render bertahap, suara, tanda air, periksa, lembar gambar, versi ringan). Aman diulang kalau terputus.
- **Kartu**: `kartu()`; tiap kartu minimal 1,5 detik supaya angkanya sempat dibaca.
- **Citra**: mesin memuat paling banyak **12 petak rinci**; titik yang berdekatan digabung di z17, sisanya z18, jalur z15.
- **Peta penutup sama dengan pembuka**: sisa putaran kamera dibagi ke adegan sebelum penutup (`BT`), supaya letak gelembungnya sama.
- `vo/17_penutup.wav` diberi hening 1,5 detik di belakang (`apad`) supaya peta lengkap sempat dibaca sebelum kartu follow.

Membuat ulang: `osrm_<titik>.json` dari router.project-osrm.org mengikuti urutan `S1`; `data/kab.json` = gabungan `data/kec.geojson`; `unduh_citra.sh`; `siapfoto.py` (nomor telepon di spanduk ditutup); `kedalaman.py`; `sampul.json` → `alat/sangar/sampul.mjs`.
