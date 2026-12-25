# Contoh: 6 durian impor + belinya di mana (Asia Tenggara)

**Gaya 12, Jelajah Fakta** (`references/resep-jelajah-fakta.md`), untuk **lintas negara**. Naskah disetujui user 25-12-2026. Status: **FINAL suara Citra** terkirim 25 Des 2026 (98,3 detik, 2.948 frame, −14,1 LUFS, puncak −1,5 dBFS). Durian Musang King sudah diganti yang **berduri** (gambar pertama terlalu mulus, mirip melon); bintang limanya dilengkapi sendiri dengan `duri.py`.

- **Pembuka baru** (bukan "Aku sudah petakan"): kontras harga, "Musang King di Malaysia pernah cuma empat puluh ribuan sekilo. Di sini, bisa setengah juta!". Pin asal jatuh saat Malaysia disebut, pin kota penjual jatuh saat "di sini". Ajakannya "Ikutin yuk!", tidak ada info yang ditahan.
- **Satu benda per varietas** yang menjelaskan cirinya: bantal emas, pola bintang + kaca pembesar, bola boling, ratu + bambu, tupai, udang. Semuanya di koleksi `alat/stiker/`.
- **Dua papan penjual** (Jawa, luar Jawa): `kanan` = kota, `kanan_kecil` = yang harus ditanyakan. Tanpa harga, karena harga tiap toko beda tanggal.
- **Skala Asia Tenggara** (R ±1.500 km):
  - satu cincin batas: Thailand + Semenanjung + Sumatra + Jawa disambung koridor tipis di tempat yang tidak kelihatan kamera (Johor–Riau, Selat Sunda), `data/batas.py`, sumber Natural Earth.
  - `area.jangkau` 130: harus ≥ 2,3 × R/32 km, kalau kurang seluruh laut jadi keunguan.
  - `pin_maks` 250, `pin_min` .004, `tirai` .12, `kabut_rapat` .00005, `osm_zoom` 6, `jalan_putih` false.
  - kamera: 4.900 km (pembuka), 200–560 km (tiap daerah, `JK`), 2.100–2.500 km (Jawa, Sumatra).
- **Benda utama harus langsung dikenali.** Di prompt gambar tulis cirinya dengan tegas ("completely covered with large sharp thorns"), lalu lihat hasilnya di ukuran penuh sebelum render.
- **Kredit suara habis di tengah rekaman**: jangan ulang dari awal. Yang sudah terekam disimpan, sisanya direkam dengan `TTS_HANYA=<adegan,...>`; ganti kunci hanya dengan izin user. Adegan yang suaranya sudah final boleh dirender duluan (potongan 330 frame sebelum adegan yang belum), asal `proyek3d.json`-nya terbukti sama.
