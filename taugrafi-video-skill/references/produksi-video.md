# Produksi Video MP4

Alur dari naskah dan storyboard menjadi MP4 9:16. Semua alat ada di `alat/`. Contoh lengkap
yang sudah jadi video adalah **Ciamis–Pantai Drini** (`contoh/ciamis_drini/`).

## 0. Siapkan folder proyek

```bash
export PROJECT=/path/proyek-baru; mkdir -p $PROJECT/{ai,photos,vo,sfx}
SK=/path/taugrafi-video-skill/alat
bash $SK/fonts.sh                      # Poppins + Playfair (OFL)
pip install gTTS pycairo faster-whisper  # sekali saja; ffmpeg harus ada
```

## 1. Data peta

1. Tulis `rute.json` berisi daftar tempat, koordinat manual (untuk yang tidak ketemu), `bbox`, dan
   daftar jalur. Mesin bawaan **motor** (Valhalla, profil motor_scooter, tanpa tol; contoh uji:
   Jakarta–Surabaya Pantura 816 km, Selatan 924 km, keduanya 0 km tol). `--mesin mobil` memakai OSRM
   dan melaporkan setiap potongan tol (km, nama jalan, kota terdekat). Jalankan `python3 $SK/routes.py rute.json`, yang menghasilkan
   `places.json` dan `routes.json`. **Pakai jarak OSRM di naskah** (catat di laporan fakta).
2. Unduh citra satelit (EOX Sentinel-2 cloudless 2016, CC BY 4.0):
   ```bash
   cd $PROJECT
   python3 $SK/tiles.py tiles mosaic_z12.jpg 12 <barat> <utara> <timur> <selatan>   # area rute
   python3 $SK/tiles.py tiles mosaic_z10.jpg 10 <barat-1.5> <utara+1.5> <timur+1.5> <selatan-1.5>  # overview
   python3 $SK/tiles.py tiles detail_z15.jpg 15 <area kecil tujuan>                 # opsional, close-up
   ```
3. Cek kesejajaran: gambar garis rute dan pin di atas mosaic, lalu lihat hasilnya (lihat contoh
   di sesi Ciamis–Drini).

## 2. Voice-over

1. `scenes_vo.json` = `[["hook", "teks..."], ["persiapan", "..."], ...]`. Satu entri per beat
   Tau Grafi, teksnya diambil dari naskah final.
2. `python3 $SK/tts.py`, yang menghasilkan `vo/{i}_{beat}.wav` dan mencetak kata/detik
   (target 2,2–2,7).
3. Transkripsi balik dengan faster-whisper untuk memeriksa pelafalan. Kata yang diketahui
   bermasalah di gTTS: **"matic" terbaca "mati"**, jadi hapus atau ganti kalimatnya.
4. Opsional `keywords.json` `{"kuning": [...], "merah": [...]}` untuk mewarnai kata kunci subtitle.

## 3. Gambar AI (Canva) dan foto berlisensi

**Alur Canva yang terbukti berhasil:**
1. `generate-image` untuk **gambar referensi presenter** terlebih dahulu (9:16). Catat media id-nya.
2. Semua gambar presenter berikutnya memakai `imageReferences: [<media id presenter>]` supaya
   wajahnya konsisten.
3. Hasil `get-generate-image-job` hanya berupa thumbnail kecil. Untuk ukuran penuh:
   - `create-design` dengan format **"Instagram Reel"**, brief: *"exactly N pages, one page per
     referenced image… use the referenced images exactly as they are; do not generate, replace
     or edit any image… solid black background… no text"*, dan `references` berisi daftar media id.
   - `export-design` PNG 2160×3840, unduh URL-nya, lalu potong tepi hitam (bbox piksel > 18).
4. **Jebakan yang sudah terjadi** (selalu periksa lembar kontak hasil ekspor):
   - Format **Presentation 4:3 membuat Canva mengganti gambar** dengan gambar barunya sendiri.
     Jangan dipakai; gunakan format Reel.
   - Canva kadang **menambah teks atau grafis** (misalnya "RIDE MORE WORRY LESS", jejak ban).
     Potong bagian itu atau buat ulang gambarnya.
   - Kadang gambar **diperbesar menutupi seluruh halaman** sehingga tepinya terpotong.
5. Potongan presenter: generate di latar `#00FF00`, ekspor, lalu
   `python3 $SK/chroma.py ai/cut_x.png ai/cut_x_rgba.png`.
6. Pemakaian Canva **memakai kuota AI di akun user**. Beri tahu jumlah gambar yang akan dibuat,
   dan buat satu gambar uji terlebih dahulu.

**Foto asli:**
- Cari di Wikimedia Commons dengan `python3 $SK/commons.py hasil.json "Pantai Drini"`. API-nya
  membatasi kecepatan (429), jadi beri jeda dan jangan dibombardir.
- Pakai hanya foto berlisensi CC BY, CC BY-SA, atau PD, dan tulis kredit di layar:
  "Foto: <nama> / Wikimedia Commons · CC BY-SA 4.0".
- Hindari foto yang menampilkan wajah orang biasa dengan jelas.
- **Jangan memakai foto dari Google Images atau Bing.**

## 4. Adegan dan render

1. Salin `contoh/ciamis_drini/render_lsa.py` ke folder proyek sebagai titik awal.
   Komponen yang tersedia antara lain `photo_card`, `stamp`, `price_tag`, `starburst`,
   `road_sign`, `place_presenter`, `rain`, `confetti`, `info_chips`, `map_base`, `title_tg`,
   `pill_at`, dan `subtitle`.
2. Ubah fungsi `render(t)` per beat mengikuti **storyboard** (zona dan waktu kata pemicu), dan
   ubah `sfx_events()` agar SFX jatuh di waktu kemunculan sisipan.
3. Render beberapa gambar diam dulu untuk diperiksa:
   ```bash
   PYTHONPATH=$SK:$PROJECT python3 $PROJECT/render_lsa.py still stills 4 30 60 100
   ```
   Periksa tabrakan: kartu terpotong di tepi, judul menimpa pin, presenter menutupi subtitle,
   chip HUD menimpa bar progres.
4. `python3 $SK/sfx.py`, lalu `bash $SK/render_all.sh $PROJECT/render_lsa.py hasil.mp4`.
   Hasilnya versi penuh (untuk diunggah) dan `_ringan` (untuk dilihat di HP).
   Waktu render sekitar 4–5 menit untuk video 150 detik dengan 4 CPU.
5. Periksa hasil akhir dengan lembar kontak (1 gambar per 6 detik), lalu kirim ke user.

## 5. Batasan yang diketahui (dan jalan keluarnya)

| Batasan | Jalan keluar |
|---|---|
| Suara gTTS terdengar seperti robot; edge-tts tidak bisa lewat proxy (WebSocket) | Suara final pakai Cartesia (`tts.py`, `CARTESIA_API_KEY`, suara Safira, model sonic-3; sonic-2 menolak bahasa Indonesia) atau VO rekaman sendiri di `vo/` |
| API Wikimedia Commons membalas HTTP 429 dari server cloud | Jangan diakali (ganti UA/referer); unduh dari komputer sendiri, pakai foto yang sudah ada, atau kartu ilustrasi 3D |
| Overpass API (jaringan jalan) sering gagal | Coba lagi di lain waktu; tanpa jaringan jalan, peta tetap memakai citra + rute |
| Peta belum miring 3D (mesin 2D), pengendara masih ikon bulat, polaroid belum berselotip | Video daerah: pakai mesin 3D `alat/sangar/` (`mesin-3d.md`). Rute 3D: belum; lihat tanda ⬜/🟡 di `visual-lsa.md` |
| Fakta bisa basi | Jalankan ulang riset (lihat `riset-fakta.md`) maksimal 7 hari sebelum tayang |

## Video daerah gaya Tau Grafi (persis)

Untuk video **keunikan daerah** yang ingin tampil persis seperti Tau Grafi (contoh: Durian Simimang),
pakai `alat/render_daerah.py`. Semua isi video diatur dari **satu storyboard JSON**, tanpa menulis kode.
Contoh lengkap: `contoh/durian_tg/storyboard.json` + `scenes_vo.json`, yang sudah dibandingkan
bingkai demi bingkai dengan video asli dan hasilnya hampir sama.

Langkah:
1. `bash fonts.sh`; citra satelit gaya Tau Grafi: `TILES=esri python3 tiles.py tiles mosaic_esri_z13.jpg 13 <barat> <utara> <timur> <selatan>`
   (area kabupaten + margin; selatan dilebihkan agar bagian bawah layar tidak buram) dan `... z10` untuk area luas.
   Kredit di layar: "Citra satelit: Esri". Untuk lisensi bebas (CC BY 4.0) pakai default `TILES=eox`.
2. Batas kabupaten: Nominatim `polygon_geojson=1` → `data/kab.json`. Kecamatan cukup titik pusat
   (digambar sebagai gumpalan bulat, seperti di video asli). Sungai: daftar titik yang disederhanakan.
3. `scenes_vo.json` → `python3 tts.py` → `vo/{i}_{beat}.wav`.
4. Kartu foto: 5–6 gambar AI 4:3 (Canva, alur "Instagram Reel latar hitam" → potong tepi hitam).
5. Isi `storyboard.json`: per adegan `vo`, `wav`, `kartu` (atau `null` untuk adegan peta penuh),
   `judul` + `judul_pemicu`, `pil` {teks, warna, pemicu}, `peta` {zoom, lat, lon, sungai, gumpalan[{penanda, pemicu, label}]}.
   `pemicu` = kata di VO saat elemen muncul (atau angka detik dari awal adegan).
6. Cek gambar diam: `PROJECT=. python3 render_daerah.py storyboard.json still st 5 20 40`, lalu
   `... render hasil.mp4 4` (±2,5 menit untuk 50 detik).

Penempatan bawaan meniru video asli: kartu 760×560 berpusat di y=585, judul serif kuning y=945,
pil y=1300, subtitle 38 px di y=1495. Semua bisa diubah di storyboard (`kartu_y`, `subtitle_y`, `judul_y`, dll.).

Animasi (diukur dari video asli per 0,1 detik, lalu dicocokkan):
- Pembuka: layar hitam memudar 0,3 dtk; kartu masuk dengan pudar + skala 1,08→1,0 (0,25 dtk).
- Ganti adegan: kartu, judul, pil memudar keluar 0,2 dtk → kamera geser cepat 0,3 dtk →
  wilayah/gumpalan/sungai muncul lagi → kartu baru masuk. Tidak ada potongan keras.
- Judul: diketik huruf demi huruf ±25 huruf/detik mulai `judul_pemicu`.
- Pil: melebar dari tengah dengan sedikit pantulan (±0,25 dtk) pada `pemicu`.
- Gumpalan kecamatan: titik → membesar jadi gumpalan 0,25 dtk → label muncul +0,45 dtk.
- Sungai: digambar bertahap mulai `sungai_pemicu` (mis. "Sungai Serayu").
- Subtitle: per potongan frasa, pudar masuk 0,12 dtk / keluar 0,1 dtk; kata kunci kuning.
- Penutup: pudar ke hitam 0,45 dtk.
Warna wilayah bisa diatur `warna_wilayah` [r,g,b 0–1] dan `alpha_wilayah` (bawaan 0,46).

Batas yang jujur: hasil **mirip**, bukan identik. Yang pasti beda: suara (gTTS vs pengisi suara asli),
gambar kartu (AI baru, bukan gambar mereka), dan durasi tiap adegan mengikuti panjang VO baru.
