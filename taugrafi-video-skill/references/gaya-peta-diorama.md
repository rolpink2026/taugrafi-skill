# Gaya "Peta Diorama" (`peta_diorama`): RANCANGAN, belum ada di mesin

Peta satelit tegak dari atas + **satu benda miniatur per adegan**. Tenang dan bersih, kebalikan dari gaya 3D. Dibedah dari 7 reel (`taugrafi-skill/references/seri-sentra-taugrafi.md`).
Dasar yang cocok: mesin 2D `alat/render_daerah.py`, bukan gaya ketujuh di `gaya_acuan.json` (semuanya mesin 3D).
Semua ukuran untuk 1080×1920, 30 fps.

| Unsur | Ukuran |
|---|---|
| Peta | satelit digelapkan (luma 52–80), utara di atas, tanpa miring/putar; provinsi ±590 km, kabupaten ±95 km, kecamatan ±20 km selebar layar |
| Wilayah | batas asli, garis putih 4–5 px + pendar 15–18 px; isi tembus pandang 0,15–0,35; tiap daerah satu warna sampai rekap |
| Benda miniatur | potongan transparan 240–310 px, ukuran layar tetap saat peta membesar, naik-turun ±6 px tiap 3,7 dtk, alas elips pendar ±305×105 + elips garis tipis ±215×60 |
| Masuk (pil, label, benda) | memantul 0,45 dtk, lewat 12% (`1+2,9(t−1)³+1,9(t−1)²`) |
| Judul | serif sangat tebal, huruf besar, tinggi 43–58 px, y 340, diketik 24 huruf/dtk; putih atau kuning `#FBD142` |
| Pil | tinggi 84, radius 16–18, garis putih 3 px, y 456 (340 bila tanpa judul); biru `#1A6ECF`, oranye `#D86F0A`, hijau `#2B8E38`, merah `#C72928` untuk "tidak ada" |
| Label tempat | tinggi 54, teks putih 33 px, lebar mengikuti teks sebenarnya |
| Teks bawah | Poppins tebal 38 px, y 1500, ringkasan 4–7 kata, kata kunci kuning, memudar 0,4 dtk |
| Panah | kuning `#F9D149` 6 px, melengkung, tumbuh 0,5 dtk dari lokasi lama ke baru |
| Kamera | satu gerak per adegan 5,5–9,5 dtk (easeInOutCubic pada zoom): tenang ×1,04–1,3, menukik ×2,5–3,3, mundur di penutup |
| Transisi | bersih (semua unsur hilang serentak, peta tetap); kilat putih 0,25 dtk maksimal 2 kali: sesudah hook dan sebelum penutup |
| Suara | tanpa musik; bunyi pop di pil/label, desir di zoom besar; −14 LUFS |

Urutan masuk per adegan: wilayah 0 dtk → label +0,2 → teks bawah +0,3 → judul +0,4 → pil +0,4–0,9 → benda +0,8–1,9.

## Sampul (gambar terpisah, bukan cuplikan)
Dua baris, 3–5 kata: topik putih, nama daerah kuning lebih besar + "!", huruf tebal tegak bergaris hitam, 17–27% dari atas. Wilayah kuning menyala di peta gelap, 2–5 pin,
satu benda besar selebar ±separuh layar di bawah, logo sendiri kiri atas. Semua yang penting di y 240–1680 supaya aman dipotong 3:4 di grid.

## Yang harus lebih baik daripada aslinya
Benda tidak menutupi label tempatnya; label selebar teks; teks bawah tidak keluar layar; lokasi baru sudah di dalam bingkai saat disebut; tiap tempat yang disebut ditandai;
ada satu hal baru paling lama tiap 3 detik; benda cocok dengan ucapan (minimal 4–5 benda berbeda per video).

## Yang harus dibuat di mesin
Benda miniatur + alas + gerak mengambang · kamera halus sepanjang adegan · banyak wilayah sekaligus dengan warna sendiri · garis berpendar · label otomatis menghindar ·
teks bawah ringkasan · pil bertumpuk · judul putih/kuning yang mengecil otomatis · panah melengkung · efek suara di jalur 2D · pembuat sampul · pemeriksa tabrakan sebelum render.
