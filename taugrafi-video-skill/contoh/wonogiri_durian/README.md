# PATOKAN 1 gaya Jelajah Menyala: 7 Titik Durian Wonogiri

**Status: FINAL, disetujui user 24-12-2026 (nilai 10).** 170,9 detik, -14,2 LUFS, watermark `@lewatsiniajah`. Contoh utama gaya 11. Yang tidak ditiru untuk video baru: `waktu_lama` (pembuka lambat), kalimat "Aku sudah petakan", dan `acuan` lama `jelajah_popup` (tulis `jelajah_menyala`).

VO final: Citra (`citra_cerita_teman`), 2.477 huruf, sekali buat. Ucapan khusus: `ucapan.json` ("Orchard" → "Orced", "creamy" → "krimi", "Black Thorn" → "Blek Torn"). `kata.json` = waktu kata suara final. Kalau urutan adegan berubah sesudah draf, `vo/_draf_durasi.json` bisa basi dan membuat satu baris terlalu cepat (tempo x1,18): cek kolom tempo, lalu susun ulang dari `vo/<n>_s*.wav` tanpa memanggil Cartesia lagi.

Turunan `klaten_18_lapak`. Naskah, fakta, caption: `taugrafi-skill/contoh/21-daftar-durian-wonogiri.md`.

Yang beda dari Klaten:
- **Pembuka**: `poster` + peta menyala di detik 0, lalu hook dibuka lingkaran (`belah` + `"masuk": "lingkaran"`).
- **Area menyala**: `data/kec.geojson` (26 kecamatan, BPS/HDX), empat yang dipakai; ketujuh titik terbukti ada di kecamatan yang benar.
- **Citra**: jauh z12 (kamera sampai 150 km), dekat z14 seluas kabupaten, z16 Slogohimo-Puhpelem jadi petak rinci.
- **Titik jawaban ditunda**: hook menyebut "satu dusun", peta 7 titik menunjuk ujungnya ("DUSUNNYA DI SINI!"), dusunnya baru didatangi terakhir dan diberi 3 adegan. Peta diputar menghadap timur (`arah` 84) supaya deretan titik barat-timur jadi tegak lurus di layar tegak.
- **Pembuka dua foto jadi satu** (mi ayam bakso di atas, durian di bawah, sambungan miring 14°) lalu `belah` dengan `sudut` -14 tepat di kata "Tapi"; `iris` dan `mendarat_t` dihitung dari waktu katanya. Bunyi `menukik` di `sfx3d.json` digeser ke waktu terjun.
- **Kebun dilihat dari satelit**: kamera turun ke 0,8 km, `miring` 14, pin disembunyikan (`pin_sembunyi_dekat`). Selalu cek dulu titiknya di citra: kebun yang rapi langsung kelihatan, jadi sekaligus bukti lokasi.
- **Foto mendatar ditaruh di atas peta tajam**: `layar` + `"utuh": true, "latar": "peta"` (tanpa latar buram). `hujan` + `"belakang": true` supaya durian tidak menutupi tulisan.
- **Kabupaten luas** (R ±33 km): `kamera_min` 0,012 (bawaan 0,05 R = kamera tertahan 1,6 km), `tirai` 0,05 (titik 200 m dari batas tertutup tirai cahaya), `gumpal` kecil.
- **Terbang jauh (30+ km)**: `tiba()` memanjang sampai 6,2 dtk dan puncaknya dihitung dari jarak; `naik`/`dulu` = kamera naik dulu, baru bergeser, lalu turun. Laju maks ±1,6 layar/detik (`laju.py`).
- **Memori**: petak z18 cukup 2.816 px dan pakai 2 pekerja (±4–5 GB per pekerja). Tiga pekerja kehabisan memori di mesin 16 GB.
- **Foto selayar bergerak 3D**: 8 foto tegak kiriman user + `foto/<nama>.dalam.png` + `"foto_hidup": true`. Kunci `gerak` berisi dua angka, bukan kata (salah isi = layar cokelat polos).
- Titik desa yang tidak punya lapak bernama ditulis apa adanya: pil "TITIK DESA, BUKAN LAPAK", chip "Titik perkiraan", chip "Harga Jan 2026".

Membuat ulang: `osrm_solo_orchard.json`, `osrm_{ida,nung,bolo,gibran,dimdim,pogog}.json` dari router.project-osrm.org (titik di `S1`), `data/kab.json` = batas OSM (Nominatim) karena server BIG sedang mati, citra `unduh_citra.sh`, kedalaman foto selayar `kedalaman.py`. `petik_foto.py <nomor> <halaman...>` mengumpulkan gambar besar dari halaman artikel.
