# Contoh: 18 Lapak Durian Klaten (gaya Jelajah Popup, satu kabupaten)

Turunan `candimulyo_durian` untuk tempat yang tersebar **satu kabupaten**. Naskah, fakta, dan caption: `taugrafi-skill/contoh/19-daftar-durian-klaten-18-lapak.md`. Sumber foto: `sumber_foto.md`.

Yang beda dari Candimulyo:
- **Rute berkeliling**: garis kuning OSRM disambung dari satu lapak ke lapak berikutnya (`jalan()`), dan kamera menyusurinya 1,5 detik di awal adegan (`orbit(..., dari=...)`). Urutan lapak dibuat memutar: Jogonalan → lereng Merapi → Jatinom → pulang lewat Klaten Utara.
- Titik garis harus **berjarak rata** (`jarang()`): mesin menggambar garis per titik, kamera dihitung per jarak. Kalau tidak rata, garis tertinggal dari kamera.
- Ikhtisar 18 pin jatuh tiap 0,15 detik; label dimatikan, yang diberi foto hanya 7 lapak utama. Bidikannya disimpan di `ikhtisar.json`, dipakai lagi di penutup.
- `kipas` tiga kartu (pasar, kampung, pinggir jalan) di awal, dan diulang di penutup sebagai "kamu tim mana?".
- Daftar kilat dibagi dua papan (5 + 6 lapak).
- Blok `"3d"` memakai angka wilayah luas dari resep (`terjun_dari`, `pembuka_jauh`, `pin_min`, `pin_skala`, `riak_skala`), `gumpal` 0,04.

Membuat ulang: `osrm_1.json` (Tugu Jogja → Rosyid) dan `osrm_<nama>.json` antarlapak dari router.project-osrm.org memakai titik `singgah.json`; `data/kab.json` = batas BIG Kab. Klaten; citra `tiles.py` z13 (110.33 -7.48 110.86 -7.86) dan z15 (110.465 -7.625 110.635 -7.735).

Titik yang hanya perkiraan: Mbok Dalmi (±900 m), Mbak Yani (±1 km), Omah Durian Aris (±400 m), Pak Sehono dan LK Durian (±350 m), Rosyid (±250 m).
