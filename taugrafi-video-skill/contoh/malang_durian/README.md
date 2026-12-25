# Contoh: 14 Titik Durian Malang (Jelajah Menyala, ±2 menit, dua papan daftar)

> **Bukan patokan** (sudah terkirim, tetapi rutenya terputus 25 km karena dua papan daftar di tengah). Untuk video baru, contohnya `wonogiri_durian/` dan `karanganyar_durian/`.

Turunan `karanganyar_durian/pendek`. Naskah, saringan 21 titik, dan sumber: `taugrafi-skill/contoh/23-daftar-durian-malang.md`. Status: **FINAL suara Galang** terkirim 25 Des 2026 (124,7 detik, 3.740 frame, −13,9 LUFS, puncak −1,6 dBFS, tanda air; dikirim ulang sebagai `durian_malang_final_PAKAI_INI.mp4` karena tanda air lama menimpa papan daftar). Suara dipilih user: selain Siti dan Citra. Kalimat hook dipercepat `atempo` 1,08 supaya benda hook tampil ≤ 4 detik. Draf 1 (gTTS, 121,9 detik): stiker menutup pil harga, sudah dinaikkan ke y 1165.

- **Penjual durian saja** (permintaan user): 6 dijelaskan + 8 di papan. Toko es, olahan, bibit, rating 2,5, dan "kafe" tanpa bukti jual buah dikeluarkan.
- **Dua papan daftar yang berguna, bukan asal dibagi**: "TINGGAL MAMPIR" (3, pinggir jalan besar menurut OpenStreetMap) dan "CHAT DULU YA" (5, perumahan, kebun, dusun). Tiap papan ditahan ≥ 3 detik setelah lengkap. Tinggi baris 112 (3 baris) dan 104 (5 baris).
- **Hook terjawab di titik terakhir**: durian berkacamata renang ("beli durian bawa baju renang?") → Happy Durian Pakisaji memang punya kolam renang.
- **Wilayah luas, pin ikut diperkecil.** Mesin mengukur pin, riak, dan batas kamera relatif terhadap jari-jari wilayah. Malang 48,7 km, Karanganyar 24,8 km, jadi `pin_min`, `riak_skala`, `riak_lebar`, `kamera_min`, `pin_sembunyi_dekat`, dan `gumpal` dikali 0,51. Daftarkan di `3d.peningkatan` supaya pemeriksa memberi AWAS, bukan SALAH. Tanpa ini pin sebesar gedung menutupi peta.
- **Arah peta dihitung**, bukan dikira: cari putaran yang membuat semua pin muat di kotak x 160–920, y 600–1460 (di bawah judul, di atas subtitle). Hasil Malang: arah −24, jarak 139 km.
- **Maksimal 8 area menyala.** Lima kecamatan kota digabung jadi "Kota Malang", Ngantang + Kasembon jadi satu (`data/gabung.py`). `cek_gaya.py` menerima area gabungan.
- **Geser hanya saat kamera tinggi** (`naik_turun`): turun dari peta ke titik yang jauhnya 21 km tidak lagi ngebut (3,1 → 0,9 layar/detik).
- **Tiga gelembung di satu sisi**: jarak antarpusat ≥ 220 px; mesin menahan y paling bawah di 1180.
- Pil: `sampai` diabaikan kalau masih ada pil berikutnya di adegan itu.
- Bunyi air ditambahkan `kecilkan.py` saat "BYUR!" dan saat kolamnya terlihat.
