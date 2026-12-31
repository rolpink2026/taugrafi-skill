# taugrafi-skill

Dua skill Claude yang **terpisah tapi saling nyambung**, untuk video pendek 9:16 tentang rute
perjalanan, tempat wisata, atau keunikan daerah di Indonesia.

| Skill | Isi | Butuh |
|---|---|---|
| **`taugrafi-skill/`** | Tim riset fakta (Google SERP/AI Overview, cadangan Bing → WebSearch), jarak motor/mobil, naskah standar **Tau Grafi**, penentuan panjang otomatis, pengecek naskah, storyboard, caption | Python 3 saja (tanpa ffmpeg) |
| **`taugrafi-video-skill/`** | Naskah + storyboard → **MP4**: peta satelit, rute bercahaya gaya **Lewat Sini Ajah**, video daerah gaya **Tau Grafi**, voice-over, SFX; plus mesin 3D **"sangar"** (three.js: relief 3D, peta neon OpenStreetMap, kamera drone, kartu 3D, subtitle karaoke, musik + SFX sintetis) | Python 3, ffmpeg, pycairo; suara Cartesia (kunci API) atau gTTS; mesin 3D: Node + Playwright Chromium |

Catatan kerja (permintaan, keputusan tiap video, yang tertunda) ada di folder [`catatan/`](catatan/README.md); tidak ikut terpasang.

Pasang salah satu atau dua-duanya (salin foldernya ke `~/.claude/skills/` atau `.claude/skills/`
di proyek). Memasang di PC, termasuk Windows: `taugrafi-video-skill/PASANG.md`.

## Cara pakai di sesi baru (Claude Code web/aplikasi)
Pilih repo `rolpink2026/taugrafi-skill` waktu membuka sesi. Kedua skill langsung terbaca, karena `.claude/skills/` berisi pintasan ke dua folder ini. (Di PC Windows pintasannya tidak jalan: pasang lewat `taugrafi-video-skill/PASANG.md`.) Lalu cukup tulis:

> Pakai taugrafi-skill lalu taugrafi-video-skill. Buatkan video durian di Kota Semarang, gaya utama Jelajah Menyala. Drafnya pakai suara gratis dulu.

- Naskah saja: `/taugrafi-skill naskah durian Kota Semarang`
- Video dari naskah sendiri: `/taugrafi-video-skill jadikan naskah ini video: …`
- Revisi video yang sudah jadi: *"Revisi video durian Semarang pakai panduan revisi di skill: fotonya kebanyakan, …"*
- Perbarui skill di PC: *"Perbarui taugrafi skill dari GitHub"*
- Final sesudah draf disetujui: *"Oke, finalkan pakai suara Siti"* (atau Citra)
- Gaya tidak disebut = otomatis **Jelajah Menyala** (gaya utama).
- Ide daerah berikutnya: *"Lihat daftar daerah durian di skill, mana yang musimnya pas sekarang?"*

## Isi
```
taugrafi-skill/
├── SKILL.md
├── references/  tim-riset, riset-fakta, kalibrasi, struktur-rute, struktur-daerah, gaya-bahasa, storyboard
├── contoh/      01–06 & 08 naskah asli Tau Grafi berlabel beat; 07 contoh lengkap Ciamis–Drini; 09 Sumbu Filosofi Jogja (sejarah), 10 rute Jogja–Sukomakmur, 11 malam tahun baru Jogja (dramatis)
└── alat/        serp.py (SERP + cadangan Bing), routes.py (motor tanpa tol / mobil + laporan tol), cek_naskah.py
taugrafi-video-skill/
├── SKILL.md
├── references/  produksi-video (alur + spesifikasi animasi), visual-lsa (komponen + prompt AI), format-masukan,
│                mesin-3d (mesin three.js)
├── contoh/      ciamis_drini (rute, render_lsa.py), durian_tg (daerah, storyboard.json), jogja_sumbu (3D kota + sejarah), jogja_tahun_baru (3D, dramatis),
│                wonogiri/karanganyar/malang_durian (daftar lapak), semarang_durian (8 lapak + dua papan), madiun_durian (tanpa data Maps, tanpa foto), madiun_ulasan (gaya 14, komentar pengunjung),
│                raja_durian_jatim, raja_durian_jabar, raja_durian_jateng (data + kalender satu provinsi), durian_impor (lintas negara)
└── alat/        render_base.py, render_daerah.py, tiles.py, tts.py, sfx.py, mix.py, chroma.py, commons.py,
                 render_all.sh, fonts.sh, routes.py
                 stiker/ + cari_stiker.py (56 gambar benda siap pakai, lihat stiker/KATALOG.jpg), cek_gaya.py, tanda_air.py,
                 sangar/ siapkan3d.py, render3d.mjs, audio3d.py, web/ (peta, lapisan, kamera, kartu, efek, hamparan, model3d, ilustrasi)
```

`routes.py` ada di kedua skill (salinan, agar masing-masing bisa berdiri sendiri). Kalau
mengubahnya, ubah di `taugrafi-skill/alat/` lalu jalankan `bash cek_salinan.sh --salin`.

Sumber pola: 6 video @taugrafi.id (narasi) dan 2 video @lewatsiniajah (visual).
