# Gaya 12 "Jelajah Fakta"

Dipisahkan dari Jelajah Menyala 26-12-2026 (ide user: yang bagus sesudah Karanganyar dijadikan gaya sendiri). Dua videonya sudah disetujui user: **Raja Durian Jawa Timur** (`contoh/raja_durian_jatim/`) dan **6 Durian Impor** (`contoh/durian_impor/`). Yang ketiga, **Raja Durian Jawa Barat** (`contoh/raja_durian_jabar/`), memakai foto asli selayar penuh dan kartu bergerak, bukan benda 3D, atas permintaan user. Yang keempat, **Raja Durian Jawa Tengah** (`contoh/raja_durian_jateng/`), menambah pin berdenyut gaya Wonogiri dan penutup kartu TIM: **mulai dari sini untuk provinsi berikutnya**. Rasa tampilannya: `references/target/raja_durian_jatim.jpg` dan `references/target/durian_impor.jpg`.

**Pakai kalau** topiknya data atau jenis: musim panen, harga, varietas, peringkat, asal-usul, satu provinsi atau lintas negara. **Jangan pakai kalau** isinya daftar tempat yang bisa didatangi; itu Jelajah Menyala.

| | Jelajah Menyala (11) | Jelajah Fakta (12) |
|---|---|---|
| Isi | 7–8 tempat jualan | 6–7 daerah atau varietas |
| Di atas peta | foto asli + kartu bintang | satu benda 3D lucu per daerah + kartu musim/harga |
| Perpindahan | garis rute mengikuti jalan | kamera terbang antardaerah |
| Papan | daftar tempat | kalender atau daftar penjual |
| Pembuka | poster "N TITIK …" | tebak-tebakan atau kontras harga |

- Mesin dan hurufnya sama dengan Jelajah Menyala. Tambahkan `"jenis_isi": "kalender"` di blok `"3d"`: `cek_gaya.py` lalu menuntut sumber untuk tiap tulisan berangka (`fakta.json` → `tempat[].layar`).
- Benda 3D: popup `poster` dengan `sinar: false, kecil: 99, baris: []`; cari di koleksi dulu (`alat/cari_stiker.py`). Benda harus langsung dikenali.
- **Pembuka tebak-tebakan** (opsional, `"3d": {"pembuka_tebakan": true}`; dipakai di Raja Durian Jawa Barat atas permintaan user): 3–5 kandidat asli dari data, naik dari yang gagal ke nomor 2, baru juaranya. Pin, foto bulat, dan label tiap kandidat baru muncul **saat namanya disebut**, lalu peringkatnya menempel di fotonya. Tanpa kunci itu, aturan pin beruntun yang lama tetap berlaku.
- **Gambar jangan membocorkan jawaban**: peta mulai dari cakupan netral, jawabannya menyala saat diucapkan.
- Angka, tahun, dan satuan selalu tertulis. Musim dan harga di satu baris milik durian yang sama.
- Setelan skala provinsi dan lintas negara ada di `README.md` masing-masing contoh.
