---
name: taugrafi-video-skill
description: Mengubah naskah + storyboard video rute/daerah menjadi MP4 9:16 (Reels/TikTok/Shorts) dengan peta satelit, garis rute motor/mobil, kartu foto, judul, pil, subtitle berwarna, voice-over, efek suara. Empat mesin - video rute gaya Lewat Sini Ajah (peta rute bercahaya, polaroid, rambu, presenter AI), video keunikan daerah gaya Tau Grafi (kabupaten disorot, gumpalan kecamatan, kartu foto, judul diketik), dan mesin 3D "sangar" three.js (relief 3D, peta neon OpenStreetMap, kamera drone, kartu 3D, subtitle karaoke, efek cahaya). Pakai saat user minta "buat videonya", "render MP4", "jadikan video", menyebut taugrafi-video-skill, atau "pakai taugrafi skill semua". Juga untuk merevisi atau memperbaiki video yang sudah jadi. Masukan dari taugrafi-skill atau naskah/storyboard buatan user sendiri.
---

# taugrafi-video-skill: Naskah + Storyboard → MP4

> **Folder ini di `.claude/skills/synced/` atau `.claude/plugins/`** (disimpan lewat akun Claude)? Isinya versi ringkas dan bisa ditimpa kapan saja. Jalankan sekali `python alat/perbarui.py --pasang ~/taugrafi`, lalu baca dan pakai semuanya dari `~/taugrafi/taugrafi-video-skill/`. Pertama kali: pasang alatnya menurut `PASANG.md` bagian 2.

Skill ini hanya **membuat video**. Naskah dan storyboard datang dari:
- **`taugrafi-skill`** (kalau terpasang): riset fakta + naskah gaya Tau Grafi + storyboard, atau
- naskah/storyboard yang dibawa user sendiri (format di `references/format-masukan.md`).

Kalau user minta video tapi **belum ada naskah**:
- `taugrafi-skill` terpasang → jalankan skill itu dulu sampai naskah lolos cek, lalu kembali ke sini.
- Tidak terpasang → minta naskahnya, atau tulis naskah sederhana dan katakan bahwa standar
  narasi Tau Grafi + riset fakta ada di `taugrafi-skill`.

User bertanya "ada gaya apa saja" → jawab dari `references/daftar-gaya.md` (16 gaya bernama; **gaya utama: Jelajah Menyala**). **Gaya yang disebut user harus persis sama dengan sampelnya**: angka, waktu, dan ukuran diambil dari `gaya_acuan.json` + contohnya, jangan diubah sendiri.

## ⭐ Baca dulu, setiap kali: `references/selera-user.md`
Satu halaman: patokan (**Wonogiri dan Karanganyar saja**), tujuh hal yang berlaku untuk semua video, dan cara kerja. Kalau ada `references/selera-lokal.md` (catatan di PC user), baca juga. Komentar user untuk satu video jangan dijadikan aturan baru.

## Revisi video yang sudah ada → `references/revisi.md`
User minta memperbaiki video yang sudah jadi (buatan sesi mana pun): **jangan mulai dari nol**, ikuti panduan itu. Mulainya `python3 alat/daftar_revisi.py <proyek> --salin <proyek>_v2`.
Skill ketinggalan versi, atau user minta "perbarui skill": `python3 alat/perbarui.py` (proyek dan node_modules tidak disentuh, versi lama dicadangkan).

## Pilih mesin
| Jenis video | Mesin | Contoh jadi |
|---|---|---|
| **⭐ Gaya 11, Jelajah Menyala: GAYA UTAMA** (pilihan user 24-12-2026). Pakai untuk semua daftar tempat di satu kabupaten/kota kalau user tidak menyebut gaya lain | mesin 3D `alat/sangar/` dengan `"acuan": "jelajah_menyala"` + `peta.area` + huruf kartun 3D | `contoh/wonogiri_durian/`, `contoh/karanganyar_durian/pendek/`, langkah lengkap: **`references/resep-jelajah-menyala.md`**, semua nilai persis: **`references/spek-jelajah-menyala.md`**, isi per detik: `contoh/wonogiri_durian/RINCIAN.md`, pengecek wajib: `alat/cek_gaya.py` |
| **Gaya 12, Jelajah Fakta**: topik data atau jenis (musim, harga, varietas, satu provinsi, lintas negara), bukan daftar tempat | mesin 3D yang sama + `"jenis_isi": "kalender"` | `contoh/raja_durian_jatim/`, `contoh/durian_impor/`, aturan: `references/resep-jelajah-fakta.md` |
| **Gaya 13, Jelajah Video**: daftar tempat satu kota/kabupaten yang **ada video lapaknya** di data kiriman user | mesin 3D yang sama dengan `"acuan": "jelajah_video"`: video diputar di kartu, ending bukti ulasan Google Maps + follow bersuara | `contoh/semarang_durian/`, langkah: `references/resep-jelajah-video.md` (dasarnya resep gaya 11) |
| **Gaya 14, Jelajah Ulasan**: daftar tempat satu kota/kabupaten yang **ada teks ulasannya** di data kiriman user (user tidak menyebut gaya: tanya dulu satu kalimat, ini atau gaya utama) | mesin 3D yang sama dengan `"acuan": "jelajah_ulasan"`: komentar asli pengunjung distabilo (popup `ulasan`), kartu bukti di depan, video kartu 30 gambar/detik (`lembar.py --halus`), follow tanpa diucapkan | `contoh/madiun_ulasan/`, langkah: `references/resep-jelajah-ulasan.md` (dasarnya resep gaya 13) |
| **Gaya 15, Jelajah Juara**: "siapa juaranya?" antardaerah di satu provinsi (ada tabel peringkatnya) | mesin 3D yang sama dengan `"acuan": "jelajah_juara"`: pembuka ngobrol 4 kandidat, foto asli selayar penuh, pin berdenyut persis Wonogiri, papan kalender, kartu TIM | `contoh/raja_durian_jateng/`, langkah: `references/resep-jelajah-juara.md` |
| **Gaya 16, Jelajah Hajatan**: ajakan datang ke **satu acara** (festival, kirab, grebeg, pasar malam) untuk warga daerah tertentu | mesin 3D yang sama dengan `"acuan": "jelajah_hajatan"`: peta hidup (awan 3D, laut berkilau, relief tinggi), tahun acara jatuh "jleb", komentar warga dijawab satu per satu, kamera terbang ikut rute | `contoh/festival_doro/`, langkah: `references/resep-jelajah-hajatan.md` |
| **Rute** (asal → tujuan, motor/mobil) | `alat/render_base.py` + adegan `render_lsa.py`, gaya Lewat Sini Ajah | `contoh/ciamis_drini/` (153 dtk) |
| **Daerah** (satu tempat/komoditas/tradisi) | `alat/render_daerah.py` + `storyboard.json`, gaya Tau Grafi, tanpa menulis kode | `contoh/durian_tg/` (53 dtk) |
| **Daerah, versi 3D "sangar"** (gaya 1–6; untuk acara malam, neon, sejarah, atau kalau nama gayanya disebut) | `alat/sangar/` (three.js headless): `siapkan3d.py` → `render3d.mjs` + `audio3d.py`, storyboard yang sama | **gaya acuan (`alat/sangar/gaya_acuan.json`, `"acuan"` di blok `"3d"`): `nye_jogja` bawaan = `contoh/jogja_tahun_baru/` (draf 9, malam neon); `sumbu_filosofi` = `contoh/jogja_sumbu/` (siang→neon + kartu sejarah, judul serif emas); `kabupaten_polaroid` = `contoh/magelang_kabupaten/` (neon, wilayah luas); `jalur_kuliner` = `contoh/kaligesing_kecamatan/` (siang, rute + kartu info); `rute_festival` = `contoh/borobudur_magelang/` (acara se-kabupaten); `jelajah_popup` = `contoh/candimulyo_durian/` (daftar tempat + popup foto + intro cuplikan, `references/resep-jelajah-popup.md`)**, `contoh/durian_tg/` (kabupaten), `contoh/jogja_sumbu/` (kota + sejarah, garis sumbu, model 3D) + `references/mesin-3d.md` |
| **Bumi 3D** (daftar tempat lintas kota/provinsi, atau kalau user mau paling realistis) | mesin 3D yang sama dengan `"acuan": "bumi_3d"` + `peta.bumi` dari `siapkan_bumi.py`: kota dari bangunan asli, benda raksasa mendarat, foto bergerak 3D. Render ±65 menit | `contoh/durian_premium_jawa/`, langkah lengkap: `references/resep-bumi-3d.md` |
| **Peta Diorama** (kalau user mau yang tenang & ringkas 50–60 detik, seperti seri "sentra durian" Tau Grafi) | `alat/diorama/render_diorama.py` (peta datar + benda miniatur 3D dari `miniatur.py`), render ±1–2 menit, sekalian sampulnya | `contoh/klaten_durian/`, aturan lengkap: `references/gaya-peta-diorama.md`. Variannya, gaya 8 **"Kang Duren"** (maskot durian) dan gaya 9 **"Bu Duren"** (ibu-ibu pasar): pakai hanya kalau namanya disebut |

## Langkah
1. **Siapkan proyek**: `PROJECT=/path/proyek`, `bash alat/fonts.sh`, pasang `gTTS pycairo numpy scipy pillow`,
   pastikan ada `ffmpeg`. **Komputer baru** (PC user, Windows): ikuti `PASANG.md`, lalu `python alat/cek_pasang.py` menunjukkan apa yang masih kurang.
2. **Peta**: rute → `alat/routes.py rute.json` (bawaan motor tanpa tol; `--mesin mobil` untuk mobil)
   menghasilkan `places.json` + `routes.json`. Citra satelit: `alat/tiles.py` (EOX CC BY 4.0, atau
   `TILES=esri` untuk tampilan Tau Grafi). Daerah → batas kabupaten dari Nominatim (`polygon_geojson`).
   **Gambar benda: cari dulu, baru buat.** `python3 alat/cari_stiker.py <kata>` (56 gambar, `alat/stiker/KATALOG.jpg`); gambar baru wajib disimpan ke koleksi itu.
3. **Voice-over**: naskah per beat → `scenes_vo.json` → `alat/tts.py`. Suara final: **Cartesia sonic-3.6, hanya Siti (`TTS_PROFIL=siti_ceria`) atau Citra (bawaan)**, berlaku untuk semua video sejak 25-12-2026 (permintaan user: "video2 selanjutnya jika sudah final pake siti atau citra saja"). `galang_dokumenter` (cowok) hanya kalau user memintanya lagi. Final tetap menunggu user bilang oke; draf pakai suara gratis
   (kunci di `CARTESIA_API_KEY` / network secret host `api.cartesia.ai`; jangan pernah ditulis ke file atau commit). Tanpa kunci → gTTS.
   **Suara gokil/ekspresif gratis**: `alat/vo_lokal.py` (VoxCPM2, tanpa kuota; gaya diatur per kalimat, kejelasan dan tanda baca dicek otomatis; suara `gokil` dan `ibu_pasar`, bisa dialog). User menilai Galang kurang semangat untuk video lucu.
   Cek pelafalan dengan transkripsi balik; ejaan khusus di `ucapan.json`.
   **Hemat kuota Cartesia**: selama draf pakai gTTS gratis (bawaan). Cartesia (`VO_FINAL=1`) HANYA sesudah user meng-oke-kan
   video drafnya, lalu render ulang dengan VO final. VO dinormalisasi otomatis ke -16 LUFS (Cartesia mentah ±-33 LUFS = terlalu pelan).
4. **Gambar**: foto berlisensi bebas lewat `alat/commons.py` (catat lisensi + pemotret untuk `kartu_label`), kartu
   **ilustrasi rekonstruksi 3D** (`render3d.mjs --ilustrasi`, gratis, cocok untuk sejarah/bangunan), atau gambar AI lewat Canva
   (beri tahu user dulu: **memakai kuota AI Canva-nya**; **satu permintaan = satu kisi 2×2 berisi 4 gambar**, lalu dipotong sendiri, permintaan user 27-12-2026). **Jangan mengambil sendiri foto dari Google/Bing.** Foto dan video Google Maps yang **dikirim user** justru dipakai lebih dulu, dengan kredit; ingatkan izinnya sebelum diunggah.
   Gaya `jelajah_popup`: foto tiap tempat **dicari sendiri tanpa meminta ke user** (artikel media → YouTube → foto sekitar → FOTO SUASANA), urutan dan aturannya di `references/resep-jelajah-popup.md`.
5. **Adegan**: rute → salin `contoh/ciamis_drini/render_lsa.py`, sesuaikan per beat storyboard;
   daerah → isi `storyboard.json` (kata pemicu tiap elemen).
6. **Cek gambar diam dulu** (mode `still`), perbaiki tabrakan, baru render penuh (`render_all.sh`
   atau `render_daerah.py ... render`). Buat lembar kontak dan kirim ke user.

7. **Intro cuplikan** (untuk Jelajah Popup dan Jalur Kuliner; **Jelajah Menyala tidak memakainya**, pembukanya sudah poster + peta menyala): ±6 detik potongan
   paling menarik diulang di depan dengan judul & kalimat pembuka sendiri, lalu lingkaran membesar masuk ke video aslinya.
   Isi blok `"intro"` di `storyboard.json`, lalu sesudah video utama jadi:
   **Jangan dipakai bila adegan aslinya sudah dekat dari awal (mulai sebelum detik ±25)**: penonton melihat potongan yang sama dua kali berurutan. Pakai hanya bila bagian menariknya jauh di belakang, atau pilih potongan lain yang jauh.
   `python3 alat/sangar/intro_cuplikan.py <proyek> video_utama.mp4 keluar.mp4`. Rincian: `references/mesin-3d.md`.

Panduan bergambar semua kemampuan (preset judul A–J, cahaya, kamera, suara): `panduan/index.html`.
Mesin 3D: setelah langkah 1–5, `siapkan3d.py` → `render3d.mjs --still` (kirim lembar kontak) →
`audio3d.py` → `render3d.mjs --render`. Rincian, opsi `"3d"`, dan suasana senja/malam neon: `references/mesin-3d.md`.

Rincian lengkap, alur Canva, jebakan yang sudah terjadi, dan spesifikasi animasi:
`references/produksi-video.md`. Katalog komponen visual + template prompt AI:
`references/visual-lsa.md`. Format serah-terima dari naskah: `references/format-masukan.md`.

## Batas yang perlu dikatakan ke user
- Hasil **mirip** gaya Tau Grafi / Lewat Sini Ajah, bukan identik: suara gTTS, gambar AI baru.
- Tarif, jadwal, dan harga di layar mengikuti naskah; kalau naskah lebih tua dari 7 hari, sarankan
  cek ulang fakta (di `taugrafi-skill`) sebelum render.
