# Contoh: 18 Lapak Durian Klaten (gaya Jelajah Popup, satu kabupaten)

VO final: Citra (`citra_cerita_teman`), 2.428 huruf, sekali buat. Ucapan khusus: "LK" → "El Ka", "smoothie" → "smuti". Kalimat pembuka `atempo` 1,05 (menyamakan dengan draf membuatnya 1,18 dan terburu-buru). `kata.json` = waktu kata suara final.

Turunan `candimulyo_durian` untuk tempat yang tersebar **satu kabupaten**. Naskah, fakta, dan caption: `taugrafi-skill/contoh/19-daftar-durian-klaten-18-lapak.md`. Sumber foto: `sumber_foto.md`.

Yang beda dari Candimulyo:
- **Rute berkeliling**: garis kuning OSRM disambung dari satu lapak ke lapak berikutnya (`jalan()`), dan kamera menyusurinya sejak 1,2 detik sebelum adegan berganti. Urutan lapak dibuat memutar: Jogonalan → lereng Merapi → Jatinom → pulang lewat Klaten Utara.
- Titik garis harus **berjarak rata** (`jarang()`): mesin menggambar garis per titik, kamera dihitung per jarak. Kalau tidak rata, garis tertinggal dari kamera.
- Ikhtisar 18 pin jatuh tiap 0,15 detik; label dimatikan, yang diberi foto hanya 7 lapak utama. Bidikannya disimpan di `ikhtisar.json`, dipakai lagi di penutup.
- `kipas` tiga kartu (pasar, kampung, pinggir jalan) di awal, dan diulang di penutup sebagai "kamu tim mana?".
- Daftar kilat dibagi dua papan (5 + 6 lapak).
- **Peta tajam**: citra z18 di tiap lapak, z16 di jalur dari Jogja, garis jalan putih transparan, tanpa pohon dan gedung 3D (`mesin-3d.md` → Peta tajam). Draf pertama memakai z15 + pohon 3D dan ditolak user karena buram.
- **Kamera satu jalur menerus** (`terbang`, `putar`, `ke` di akhir `buat_storyboard.py`); cek lajunya dengan `laju.py`.
- Blok `"3d"` memakai angka wilayah luas dari resep (`terjun_dari`, `pembuka_jauh`, `pin_min`, `pin_skala`, `riak_skala`), `gumpal` 0,022.

Membuat ulang: `osrm_1.json` (Tugu Jogja → Rosyid) dan `osrm_<nama>.json` antarlapak dari router.project-osrm.org memakai titik `singgah.json`; `data/kab.json` = batas BIG Kab. Klaten; citra: `unduh_citra.sh` (z14, z16, 3 petak jalur, 8 petak lapak; ±4.500 petak kecil).

Titik yang hanya perkiraan: Mbok Dalmi (±900 m), Mbak Yani (±1 km), Omah Durian Aris (±400 m), Pak Sehono dan LK Durian (±350 m), Rosyid (±250 m).
