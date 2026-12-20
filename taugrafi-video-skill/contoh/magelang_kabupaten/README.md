# Contoh: Malam Tahun Baru di Magelang = gaya acuan `kabupaten_polaroid` (draf 4)

Naskah + fakta: `taugrafi-skill/contoh/12-daerah-malam-tahun-baru-magelang.md`. Video acuan: `magelang_draf4_kirim.mp4` (pilihan user, suara gTTS).
Turunan `nye_jogja` untuk **wilayah luas (kabupaten)**: silau diturunkan (`cahaya_timpa`), pin kecil (`gumpal` 0,22), polaroid ilustrasi AI per tempat
(`"foto"`, kredit "ILUSTRASI AI"), terjun superhero dengan titik awal diturunkan (`terjun_dari` 1,5) dan jarak sesudah mendarat dikecilkan (`pembuka_jauh` 0,3).
Tidak ada kamera3d di adegan 0 (supaya terjun tetap hidup); `fokus` Borobudur; garis batas mulai digambar `wilayah_pemicu` 1,0.

**PENTING:** `pembuka_jauh` BELUM didukung engine (satu baris di `web/kamera.js`, pengali jarak pada dua `push` terakhir pembuka superhero).
Tanpa itu kamera sesudah mendarat mundur ±25 km. Tambahkan baris itu hanya dengan izin user. Gaya ini belum dirender ulang untuk uji kesetaraan.
Aset peta (mosaik z15 + z13 Esri, `data/kab.json`) tidak disimpan; buat dengan `TILES=esri alat/tiles.py`.
