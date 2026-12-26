# Contoh: 16 Titik Durian Semarang (patokan gaya 13, Jelajah Video)

> **Patokan gaya 13 "Jelajah Video"** (`references/resep-jelajah-video.md`), user 26 Des 2026: "Mantabb ini josss simpan". Untuk daftar tempat tanpa video lapak, patokannya tetap `wonogiri_durian/` dan `karanganyar_durian/`.

Data Google Maps kiriman user (27 tempat, 42 foto, 20 video). Fakta: `taugrafi-skill/contoh/27-data-durian-semarang.md`. Status: **FINAL suara Citra, pembuka lumpia + ending kartu bukti** (26 Des 2026, 4.343 frame, 144,8 detik). Final kedua (pembuka petir) 151,9 detik. Final pertama 147,6 detik. Draf 3 bersuara gratis 156,4 detik, draf 2 151,5 detik.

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

## Suara final Citra (26 Des 2026)
- Profil `citra_cerita_teman` tanpa emosi, sama dengan Wonogiri. 44 kalimat, 2.198 huruf, sekali rekam. Suara draf disimpan di `vo_gratis/`.
- **Satu tempo untuk semua adegan (×1,05)**, disusun dari potongan per kalimat `vo/<n>_<adegan>_s<j>.wav` dengan jeda `?` 0,58 dan `.` `!` 0,45 detik. `tts.py` menyamakan panjang dengan draf gTTS, akibatnya pembuka ×1,13 dan enam adegan malah diperlambat ×0,94. Hasil susunan ulang 9 detik lebih pendek dan temponya rata.
- **Kata yang salah dengar**: "bukanya 24 jam" terdengar "bukannya 24 jam" (artinya terbalik). Suku "-nya" dipotong dari rekaman (2,566–2,698 detik, sambungan 10 ms), jadi "buka 24 jam", tanpa rekam ulang. Naskah ikut diganti.
- Sesudah waktu kata diukur ulang, tiga kartu jadi terlalu singkat (1,6–2,2 detik) dan diberi waktu lagi: Pasar Durian 2,2, Grebek 2,6, Kholil 2,6 detik. Pita "CATATAN RADAR SEMARANG" diturunkan (`y` 1390) karena menutupi nama tempat.

## Ending kartu bukti (26 Des 2026)
- Permintaan user: popup di akhir bahwa datanya dari ulasan Google Maps, supaya penonton percaya lalu follow. Adegan `sumber`: judul "BUKAN NGARANG!", angka naik ke **3.764** (jumlah ulasan 15 tempat yang ratingnya tampil), tiga centang, lalu kartunya naik dan kartu follow masuk di bawahnya.
- Dua kalimat baru direkam Citra (110 huruf), tempo ×1,05 seperti yang lain. Semua "kata pembeli" sudah dicocokkan ke data ulasan kiriman user.
- **Ganti rekaman = ukur ulang waktu kata.** `ulang.sh` menyimpan waktu kata dari `proyek3d.json` lama untuk rekaman baru, jadi subtitle ikut suara draf. Urutannya: hapus catatan lama di `vo/_kata_simpan.json` → `siapkan3d.py` → `ukur_kalimat.py --pakai sumber` → `siapkan3d.py` → `ulang.sh`.
- Hanya dua potongan terakhir (detik 132 ke atas) yang dirender ulang; 12 potongan sebelumnya dipakai lagi karena gambarnya sama.

## Pembuka lumpia (26 Des 2026)
- User: "klo yang durian pohonya kena petir gak mengena di saya", yang terbaik mi ayam bakso Wonogiri. Diganti lumpia (`alat/stiker/lumpia_piring.png`), sekali terbelah. Preview dua kali belah ditolak.
- Dua kalimat pertama direkam ulang Citra (207 huruf); kalimat lain tidak disentuh.
- **Pembuka berubah panjang tanpa merender ulang semuanya**: ujung suara hook ditambah sunyi 0,03 detik supaya semua adegan sesudahnya bergeser tepat 215 frame. Semua kunci waktunya dibandingkan otomatis dan sama, jadi hanya 17 detik pertama yang dirender; sisanya potongan lama mulai frame 725.
