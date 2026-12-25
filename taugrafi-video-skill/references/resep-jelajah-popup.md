# Resep gaya "Jelajah Popup" (`jelajah_popup`)

> Untuk video baru pakai penerusnya, **Jelajah Menyala** (`resep-jelajah-menyala.md`, gaya utama). Berkas ini tetap acuan untuk aturan foto, popup, dan kamera.

Gaya video final Durian Candimulyo (disetujui user). Dipakai untuk **daftar tempat di satu kecamatan/wilayah kecil**:
kuliner, wisata, pasar, oleh-oleh. User cukup bilang **"pakai gaya Jelajah Popup"** dan menyebut tempatnya.
**Fotonya dicari sendiri, jangan minta ke user** (bagian "Foto" di bawah).

Isinya tiga hal, semuanya harus ada:
1. **Blok `"3d"`**: `{"acuan": "jelajah_popup", "bangunan_pusat": [lon, lat]}` = Jalur Kuliner + pohon sampai dekat pin + riak kecil.
   `bangunan_pusat` = titik tempat paling ramai (gedung 3D hanya muncul ±3 km di sekitarnya).
2. **Popup foto di tiap adegan** (tabel di bawah). Blok `"3d"` saja tidak memunculkan popup.
3. **Intro cuplikan** dengan transisi lingkaran: blok `"intro"`, dikerjakan `intro_cuplikan.py` (rincian di `mesin-3d.md`). **Jangan dipakai bila adegan aslinya sudah dekat dari awal (mulai sebelum detik ±25)**: penonton melihat potongan yang sama dua kali berurutan. Pakai hanya bila bagian menariknya jauh di belakang, atau pilih potongan lain yang jauh.

Suara: gaya Cerita Teman, VO final Citra (`citra_cerita_teman`), hanya sesudah user bilang oke. Selama draf: gTTS gratis.

## Foto: cari sendiri, urutan cadangannya
Jangan menunggu atau meminta foto. Kalau user mengirim foto, pakai itu dulu, sisanya tetap dicari. Untuk **tiap tempat**, turuni urutan ini
dan berhenti di yang pertama berhasil (sama dengan yang dipakai di Candimulyo):

| Urutan | Sumber | Cara ambil | Di Candimulyo |
|---|---|---|---|
| 1 | Artikel yang **menyebut nama tempatnya**: detik, Radar/Jawa Pos, Kompas, TVRI, TelusuRI, portal pemkab, situs desa, blog | WebSearch `"<nama tempat>" <kecamatan>` → gambar `og:image` atau foto isi artikel | Pak Tohirin, Pak Mahmudi, Pak Sadek, Mantenan, Lembah Pinus |
| 2 | Video YouTube yang judulnya menyebut tempatnya | gambar mini `i.ytimg.com/vi/<ID>/maxresdefault.jpg`, kalau 404 `hqdefault.jpg` | Pusat Durian, Bu Sri |
| 3 | Dusun, desa, atau kecamatan yang sama | seperti nomor 1, kata kunci dusunnya; tambahan: Wikimedia Commons (`alat/commons.py`) | pohon durian pembuka, lapak di awal daftar kilat |
| 4 | **Foto suasana** topik yang sama dari media | seperti nomor 1, wajib diberi tulisan **FOTO SUASANA** (jenis/varian: **FOTO CONTOH**) | Mas Hari, kartu Ketan & Mentega |
| 5 | Tidak ada foto sama sekali | tempatnya masuk `kilat` memakai ikon, bukan adegan sendiri | 7 dari 8 baris daftar kilat |

- Lihat tiap foto dengan alat Read sebelum dipakai. Buang yang buram, lebar < 600 px, penuh tulisan/tanda air besar, atau close-up pengunjung/anak.
- **Foto selayar penuh (`layar`, `belah`) dihitung dari lebar potongan tegaknya**, bukan lebar fotonya: `min(lebar, tinggi × 9/16)`. Minimal **600 px**, ideal 1080. Foto media 1200×675 hanya punya 380 px →
  melar 2,8 kali dan ditolak user ("buram, jelek"). Pilihan bila kurang: cari berkas aslinya (situs kecamatan/pemkab, blog, srcset terbesar), pakai `foto` polaroid, atau `"utuh": true`.
  Siapkan dengan `contoh/klaten_18_lapak/siapfoto.py` (potong tegak, perbesar halus, pertajam ringan).
- Ganti foto sesudah final tidak perlu render ulang semua: render potongannya saja (`--dari`, `--sampai`), tempel, lalu `intro_cuplikan.py ... --pakai-cuplikan`.
- Situs menolak (403/429/captcha/minta login) → tinggalkan, turun ke sumber berikutnya. Jangan diakali. Tidak mengambil dari Google Images,
  Google Maps, Instagram, Facebook, TikTok.
- Jangan mengaku-aku: foto yang belum pasti tempatnya tidak diberi nama tempat itu.
- **Satu foto per tempat sudah cukup**: foto yang sama dipakai di `gelembung`, `layar`, dan `info.foto`, bedakan potongannya dengan `fokus`.
- Catat semua di `sumber_foto.md` (berkas, dipakai di mana, pemilik, halaman; contoh: `contoh/candimulyo_durian/sumber_foto.md`). Berkas fotonya tidak di-commit.
- Tulisan sumber di layar: kunci `kredit` pada `layar`, `foto`, `info`; `catatan` pada `kipas`; `sub` pada `duel`. `belah`, `gelembung`, `cek`, `kilat`
  tidak punya tempat kredit, jadi jangan pakai foto suasana di sana tanpa pil penjelas.
- Saat mengirim video, sebut singkat: tempat mana yang masih FOTO SUASANA, dan bahwa foto media perlu izin atau ditukar sebelum diunggah. Tidak perlu menahan draf untuk itu.

## Urutan adegan
Lengkap ±2,5 menit, 14–16 adegan, 320–350 kata (`cek_naskah.py --jenis popup`). Kalau user mau ±1:45: buang jenis, peringatan, kilat, dan bonus
→ 10 adegan, 240–270 kata (`--jenis daftar`).

| Adegan | Kata | Yang muncul di layar |
|---|---|---|
| **Intro cuplikan** | 9–12 | potongan ikhtisar: kamera mundur, pin berfoto berjatuhan, lalu lingkaran membesar masuk ke hook |
| Hook | ±10 | `belah` (foto paling menarik selayar, terbelah dua, kamera terjun), `"pemicu": -0.5`; tanpa `kamera3d` |
| Pilihan / tantangan | ±18 | `duel` foto dua hal yang paling berbeda: yang disebut membesar |
| Rute | ±27 | kamera mengikuti garis kuning + `stiker` KANAN!/KIRI! tepat saat arahnya diucapkan + pil nama jalan |
| Ikhtisar | ±11 | pin bernomor jatuh berurutan (jeda 0,32 dtk) + `gelembung` foto per pin, `judul_y` 300; panjang 4–5 detik karena seluruhnya jadi intro |
| Tiap tempat (5–6×) | 19–28 | `layar` (foto selayar dari pin, 2–2,8 dtk) atau `foto` polaroid → kartu `info` di detik ±3,3 (`y` 940: bintang, ulasan, jam, cap) → `stiker` untuk satu angka terkuat |
| Perbandingan jenis | ±22 | `kipas` 3 kartu; yang disebut maju, diberi cap satu kata |
| Peringatan yang lucu | ±19 | `lotre` (gambarnya durian; topik lain → pakai `duel` atau `cek`) |
| Tips | ±19 | `cek` 4 baris, tercentang saat diucapkan |
| Daftar kilat | ±33 | `kilat` maks 8 tempat yang tidak dapat adegan sendiri, tanpa `judul` |
| Tempat penutup / bonus | ±15 | sama dengan "tiap tempat" |
| Penutup | ±19 | `duel` yang sama dengan pembuka, "Kamu tim mana?", lalu kamera mundur + kartu follow |

Adegan boleh dibuang, kecuali intro, hook, rute, ikhtisar, tiap tempat, dan penutup. Selain rute dan lotre, tiap adegan harus ada fotonya.

## Contoh satu adegan tempat
`foto` (polaroid) dan `info` (kartu bintang) ditulis **sejajar** dengan `popup`, bukan di dalamnya. `penanda` harus sama persis dengan nama di
`peta.penanda`, dan pinnya dijatuhkan lewat `gumpalan`.

```json
{ "vo": "…", "wav": "vo/4_drini.wav", "kartu": null, "radar": false, "judul": "PANTAI DRINI", "judul_pemicu": 0.2,
  "pil": [{"teks": "DESA BANJAREJO", "warna": "biru", "pemicu": "Drini"}],
  "peta": {"lon": 110.577, "lat": -8.138, "zoom": 15, "gumpalan": [{"penanda": "1 · DRINI", "pemicu": 0.3}]},
  "popup": [{"jenis": "layar", "gambar": "foto/drini.jpg", "penanda": "1 · DRINI", "kredit": "Detik Travel", "pemicu": 0.95, "durasi": 2.2}],
  "info": [{"pemicu": 3.3, "durasi": 5.5, "y": 940, "nama": "Pantai Drini", "lokasi": "Banjarejo, Tanjungsari", "nomor": 1, "warna": "biru",
            "rating": 4.6, "ulasan": 1200, "foto": "foto/drini.jpg", "baris": [{"ikon": "jam", "teks": "Buka 24 jam"}]}],
  "kamera3d": [{"pemicu": 0.5, "penanda": "1 · DRINI", "jarak_km": 4.6, "miring": 44, "arah": -20, "ease": "inOutSine"},
               {"pemicu": 4.5, "penanda": "1 · DRINI", "jarak_km": 2.9, "miring": 52, "arah": 15, "ease": "inOutSine"},
               {"pemicu": 8.5, "penanda": "1 · DRINI", "jarak_km": 2.1, "miring": 56, "arah": 50, "ease": "inOutSine"}] }
```
(Angka rating di contoh ini karangan untuk menunjukkan bentuknya; isi dengan data yang sudah dicek.)

Penanda: `"1 · DRINI": {"lonlat": [110.577, -8.138], "warna": "biru", "gumpal": 0.16}`. `gumpal` wajib kecil (0,10–0,16); bawaannya 1 menutupi satu layar.

## Peta tajam (wajib untuk video baru)
Petanya harus setajam peta hybrid: atap rumah, sawah, dan garis jalan putih transparan terlihat. Resep lengkap: bagian "Peta tajam" di `mesin-3d.md`. Ringkasnya:
1. `mosaic` z14 + z16, `rinci` satu petak z18 per tempat (dan z16 untuk jalur rute), `"jalan_putih": true`.
2. Blok `"3d"`: `"pohon": false, "bangunan": false, "tilt_shift": 0, "blur_gerak": 0.2, "terang": 1.4, "rona_wilayah": 0.12, "riak_skala": 0.018, "riak_lebar": 0.0005, "kilat_transisi": 0.3`.
3. Kamera memakai `terbang`/`putar` dari `contoh/klaten_18_lapak/buat_storyboard.py`: rendah saat pindah, zoom dikunci setelah tiba.
4. Blok `"intro"`: `"mbps": 14`, dan kirim berkas itu apa adanya (dikompres ulang = buram lagi).

Candimulyo (contoh lama) belum memakai ini; jangan meniru peta dan kameranya, tiru popup dan susunan adegannya saja.

## Aturan yang membuatnya enak dilihat
- **Kamera tidak otomatis**: tulis `kamera3d` seperti contoh (3 kunci, mendekat, `arah` berputar ±70°). Rute: satu kunci tiap ±15% panjang garis,
  `lon`/`lat` dari titik garisnya, `ease` `lin`, `jarak_km` 6–8. Kamera sampai di pin sebelum namanya diucapkan.
- **`durasi` selalu ditulis** untuk `duel`, `kipas`, `cek`, `kilat`, `info` = panjang adegan − `pemicu` − 0,4. Bawaannya tetap (5, 8, 6, 12, 4,6 detik) dan tidak mengikuti adegan.
- **`y` selalu ditulis** untuk popup besar supaya tidak menutup judul adegan (y 400): `duel` 930, `kipas` 930, `cek` 935 dengan `tinggi_foto` 250,
  `kilat` 1015 dengan `tinggi_baris` 78. Kalau `duel` punya `judul` sendiri: `y` 900 dan judul adegan ditunda sampai duel selesai.
- `"radar": false` di semua adegan selain hook (siang hari gelombangnya tidak terlihat, tetapi suaranya tetap berbunyi).
- Stiker KANAN!/KIRI! muncul **sebelum** kamera meninggalkan tikungan (±0,6 detik sebelum kata "kanan"/"kiri"), bukan sesudahnya.
- Kartu `info` tampil minimal 3 detik, supaya bintang dan chip-nya sempat terbaca sebelum foto berikutnya.
- Dua pin berdekatan di adegan yang sama: pilih `arah` kamera yang membuatnya berdampingan, dan jangan jatuhkan pin tempat yang belum disebut.
- Nama tempat panjang di kartu: `"cap_y": -34` supaya cap tidak menutupi namanya. Foto orang di `cek`: `fokus` y ±0,25 supaya kepala tidak terpotong.
- Satu efek besar pada satu waktu: `layar` selesai dulu, baru kartu `info`.
- Tiap tempat punya satu warna dan satu nomor yang sama di pin, gelembung, kartu, dan pil. Warna yang dikenal: `oranye`, `hijau`, `biru`, `merah`, `kuning`,
  `ungu`, `tosca`, `pink`, `emas`, `putih`, atau `#rrggbb`.
- Pin berdempetan (<300 m): beri `nama` pada `gelembung`-nya, supaya namanya tampil di bawah foto; label pinnya disembunyikan selama gelembung itu tampil.
- **Topik selain durian**: `hujan` dan `lotre` jangan dipakai; `kilat` diberi `"ikon": "pin"` supaya baris tanpa foto tidak bergambar durian;
  `belah` diberi `"serpihan"` tiga warna yang cocok (pantai: `["#e8d5a3", "#ffffff", "#7fd4e8"]`).
- **Tempat lintas kecamatan**: gabungkan batasnya jadi satu poligon `wilayah` (mesin hanya memakai satu garis batas). Kalau memakai batas kabupaten, tambahkan di `"3d"`:
  `"terjun_dari": 1.5, "pembuka_jauh": 0.12, "pin_min": 0.005, "pin_skala": 0.7, "riak_skala": 0.25`, dan `gumpal` ±0,06.

`siapkan3d.py` memberi peringatan untuk popup, warna, penanda, atau berkas gambar yang salah tulis: baca keluarannya sebelum render.

**Kabupaten luas dengan titik sedikit** (3–7 titik, jarak puluhan km): ikuti `contoh/wonogiri_durian/`. Titik yang paling unik diberi beberapa adegan (jangan dijanjikan "di titik terakhir"), kamera naik dulu sebelum terbang jauh.
**Pembuka wajib (pilihan user, 24 Des 2026)**: detik 0 = kalimat pembuka (sejak 25-12-2026 **beda tiap video**, tidak lagi "aku sudah petakan…") dengan `poster` ("7 TITIK / DURIAN / DI WONOGIRI!"), kabupaten menyala, pin jatuh per jenis sesuai ucapannya, tiap kecamatan ikut menyala, dan stiker berpanah ke titik yang paling menarik. Baru sesudah itu hook. Bagiannya **dipindah**, bukan diulang. **Waktunya cepat (koreksi user, 24 Des 2026): poster penuh ±1 detik, pin pertama menancap paling lambat detik 2 lalu beruntun, gambar benda hook maksimal 4 detik.**
**Huruf**: `"huruf": "komik"`. Stiker bintang ledakan jangan dipakai lagi. **Data Google Maps kiriman user** (rating, ulasan, jam) harus tampil di kartu `info` tiap tempat.
**Makanan di hook harus menggugah (24 Des 2026)**: foto stok datar ditolak ("kurang menarik"). Pakai satu benda besar yang mengilap sebagai stiker bergaris putih di atas sinar warna hangat, lewat `belah` + `poster` (contoh: mangkok mi ayam bakso Wonogiri). User mengizinkan **gambar AI** (Canva) untuk benda umum seperti ini; jangan dipakai untuk menggambarkan lapak, orang, atau buah milik tempat tertentu.
**Selesai video = kirim juga thumbnail (`sampul.mjs`) dan deskripsi** (daftar titik, rating, jam, tips, sumber; nomor telepon usaha hanya untuk yang perlu dihubungi dulu, tidak disimpan di repo). User selalu memintanya.
**Tiap stiker tampil minimal 1,2 detik** dan tidak menutup wajah, pil, atau subtitle; ukur dengan render gambar diam tepat di detiknya. Tanda `*` pada harga dilarang kalau tidak ada keterangannya: tulis chip "Harga Jan 2026".
**Titik dari pencarian sendiri** (tanpa daftar user): desa penghasil tanpa lapak bernama ditulis sebagai desa, dan jumlahnya disebut "titik", bukan "semua lapak".

Contoh lengkap: `contoh/candimulyo_durian/` (`buat_storyboard.py` menghitung waktu dari ucapan yang sudah diukur `siapkan3d.py`; jalankan
storyboard → siapkan3d → storyboard → siapkan3d). Rincian kunci tiap popup: tabel popup di `mesin-3d.md`. Pola naskah: `taugrafi-skill/references/struktur-daftar.md`.
