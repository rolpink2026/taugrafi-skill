# Contoh: Durian Klaten (gaya Peta Diorama)

63 detik, 125 kata, 8 adegan, suara Galang, tiap kalimat punya kejadian di layar. Kerangkanya belajar dari reel Klaten Tau Grafi; naskah, fakta, benda 3D, warna, dan sampulnya buatan sendiri.
Naskah + sumber fakta + caption: `taugrafi-skill/contoh/17-daerah-durian-klaten.md`. Aturan gaya: `references/gaya-peta-diorama.md`.

Membuat ulang di folder proyek:
1. salin `data/`, `scenes_vo.json`, `buat_storyboard.py`, dan `alat/diorama/benda/` ke proyek; huruf ke `fonts/`
2. `TILES=esri python3 alat/tiles.py tiles z09.jpg 9 108.0 -4.8 113.3 -10.6`, `z11.jpg 11 109.85 -6.6 111.4 -8.75`, `z13.jpg 13 110.33 -7.28 110.92 -8.12`, `z14.jpg 14 110.40 -7.44 110.70 -7.84`
3. `PROJECT=. TTS_PROFIL=galang_dokumenter python3 alat/tts.py` (draf gratis; final: tambah `VO_FINAL=1`, semangat per adegan di `emosi.json`) → `python3 buat_storyboard.py` → `render_diorama.py storyboard.json cek` → `render hasil.mp4 3` → `sampul sampul.png`

| Kalimat | Kejadian |
|---|---|
| Siapa juara…? Tahun 2022… Klaten! | tanda tanya di tiga tempat, stiker 2022, kamera menukik, piala jatuh, konfeti, NOMOR 1!, 0 → 25% |
| kaki Gunung Merapi | gunung jatuh ke tempatnya, balon "Kok bisa?" |
| lebih dari seribu! | kamera menukik ke satu desa, pohon tumbuh, angka berlari ke 1.000+ |
| Namanya Randulanang… halaman rumah | warga menyambut, lalu pohon di ladang dan di samping rumah |
| hambar? … nuker | durian pucat jatuh, cap HAMBAR!, terbang keluar, diganti yang bagus, TUKAR! |
| diarak, diperebutkan, ludes | gunungan digotong di peta, durian berhamburan, REBUTAN!, 0 → 6.000, cap LUDES! |
| durian jatuhan, bukan yang dipotong | motor jalan antarkecamatan, durian jatuh dari pohon, centang dan silang |
| Namanya kembang… durian | keranjang bunga, balon "Pasar bunga?", bunga terlempar, warung + DURIAN! |
| incar yang mana? | tiga pilihan muncul dan membesar saat disebut |

Batas wilayah: BIG (disederhanakan). Produksi 2022: Distanbun Jateng. Titik: © kontributor OpenStreetMap. Citra: Esri (wajib kredit).
