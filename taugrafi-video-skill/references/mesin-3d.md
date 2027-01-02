# Mesin 3D "sangar" (three.js) — video daerah dengan peta relief + neon OSM

## Gaya acuan (disetujui user) — pilih dengan `"acuan"` di blok `"3d"`
`alat/sangar/gaya_acuan.json` berisi gaya bernama; `siapkan3d.py` menggabungkannya ke blok `"3d"` (kunci di storyboard menang).
Isinya daftar tempat dan user tidak menyebut gaya = `jelajah_menyala` (ada video lapak = `jelajah_video`; ada teks ulasannya = tanya user, mau `jelajah_ulasan` atau tidak). Selain itu, tanya user bila belum jelas.

| `"acuan"` | Contoh / video | Ciri |
|---|---|---|
| `true` / tidak diisi → **`nye_jogja`** (bawaan) | `contoh/jogja_tahun_baru` = draf 9 Malam Tahun Baru Jogja | malam neon penuh, cahaya meriah, gedung OSM 3D + awan 3D, terjun superhero + orbit spiral 220°, judul **preset J** (Fredoka kuning-oranye, outline putih; bawaan sejak pink C dinilai tidak kelihatan — draf 9 asli memakai C, `contoh/jogja_tahun_baru` tetap menulis C di storyboard), label di tiap pin, guncang halus (0,5/0,4/0,5) |
| `"sumbu_filosofi"` | `contoh/jogja_sumbu` = `jogja_sumbu_filosofi_kirim.mp4` | **campur**: siang satelit → senja → neon, cocok untuk **sejarah** dengan **kartu ilustrasi 3D/foto arsip** di atas peta, judul **serif emas** (`judul_gaya` klasik, y 520), pembuka menukik lama, tanpa gedung/awan 3D, guncang & hentak kuat, judul & pil menghentak, pin hilang di bidikan rendah (landmark 3D jadi penanda) |
| `"kabupaten_polaroid"` | `contoh/magelang_kabupaten` = Magelang draf 4 | turunan `nye_jogja` untuk **wilayah luas/kabupaten**: silau diturunkan, pin kecil, **polaroid ilustrasi AI** per tempat, terjun superhero dengan jarak disesuaikan (`terjun_dari` 1,5, `pembuka_jauh` 0,3). Judul preset J |
| `"jalur_kuliner"` | `contoh/kaligesing_kecamatan` = Durian Kaligesing final | turunan `kabupaten_polaroid` untuk **berburu kuliner/tempat di daerah berbukit, siang hari**: citra satelit terang + **pohon 3D**, awan tipis, terjun superhero dari ±18 km (`terjun_dari` 7), **`kamera_mdpl`** (kamera tidak naik-turun mengikuti punggungan). Resep storyboard yang menyertainya: garis `rute` kuning terang dari kota asal (kamera mengikuti ujung garis), peta ikhtisar pin bernomor (`"1 · NAMA"`), satu pin utama per adegan (`miring` ≤ 60), **kartu `info`** (bintang menancap, angka menghitung naik, chip, cap stempel). Judul preset J |
| `"rute_festival"` | `contoh/borobudur_magelang` = Tahun Baru 2027 Borobudur & Magelang final | turunan `jalur_kuliner` untuk **acara/festival yang tersebar di satu kabupaten**: terjun mendarat dekat (`terjun_dari` 1,5, `pembuka_jauh` 0,12), pin & riak diperkecil untuk wilayah luas (`pin_min` 0,005, `pin_skala` 0,7, `riak_skala` 0,25). Resep storyboard: adegan pembuka dipecah (terjun + orbit dekat landmark dengan kartu ringkasan, `off` −0,15 supaya pin di atas kartu), `suasana` per adegan sore → malam → fajar, rute ±28 km diikuti kamera lalu peta ikhtisar tegak 8 pin bernomor, tiap lokasi **polaroid ilustrasi SVG lalu kartu info bergambar**, tips & penutup juga berkartu (tidak boleh ada adegan kosong). Judul preset J |
| `"jelajah_popup"` | `contoh/candimulyo_durian` = Durian Candimulyo final | turunan `jalur_kuliner` untuk **daftar tempat di satu kecamatan** (fotonya dicari sendiri, tidak minta ke user): popup foto di tiap adegan (`belah`, `duel`, `gelembung`, `layar`, `kipas`, `cek`, `kilat`, `stiker`) dan **intro cuplikan** + transisi lingkaran. Pohon sampai dekat pin (`pohon_kota_km` 0), riak kecil (`riak_skala` 0,4). Popup dan intro ditulis di storyboard, ikuti **`resep-jelajah-popup.md`**. Judul preset J |
| **`"jelajah_menyala"`** | `contoh/wonogiri_durian`, `contoh/karanganyar_durian/pendek` | **GAYA UTAMA** daftar tempat; langkah di `resep-jelajah-menyala.md`, angkanya menang atas berkas ini |
| `"jelajah_video"` | `contoh/semarang_durian` | gaya 13: video lapak diputar di kartu, ending bukti ulasan; `resep-jelajah-video.md` |
| `"jelajah_ulasan"` | `contoh/madiun_ulasan` | gaya 14: komentar pengunjung distabilo, bukti di depan, follow tanpa diucapkan; `resep-jelajah-ulasan.md` |
| `"jelajah_juara"` | `contoh/raja_durian_jateng` | gaya 15: juara antardaerah satu provinsi, pin berdenyut persis Wonogiri, kartu TIM; `resep-jelajah-juara.md` |
| `"jelajah_hajatan"` | `contoh/festival_doro` | gaya 16: ajakan ke satu acara, `nyata` + relief 4,2, tahun jleb, komentar warga; render ±2,5 kali lebih lama; `resep-jelajah-hajatan.md` |
| `"bumi_3d"` | `contoh/durian_premium_jawa` (final) | bumi utuh sampai atap rumah, kota 3D asli, benda raksasa mendarat, foto hidup; butuh `peta.bumi`, langkah di `resep-bumi-3d.md` |
| `false` | `contoh/durian_tg` | tanpa gaya acuan (bawaan mesin mentah) |

Uji kesetaraan: proyek lama dirender ulang dengan gaya bernamanya → still identik dengan video aslinya.
Tambahan di luar gaya (siang, `pohon`, polaroid ilustrasi, preset judul lain) hanya kalau user minta.

Mesin ini mengganti tampilan 2D `render_daerah.py` dengan **peta 3D yang hidup**: relief dari data
ketinggian, citra satelit, jaringan jalan OpenStreetMap yang menyala neon, kamera drone yang
menukik/terbang/mengorbit, kartu foto 3D, dan efek pasca-proses. Masukannya **storyboard.json yang
sama** dengan mesin 2D (lihat `format-masukan.md`), ditambah blok opsional `"3d"`.

Contoh jadi: Durian Simimang (54 dtk, kabupaten) dan Rahasia Tugu Jogja & Sumbu Filosofi (54 dtk, kota; `contoh/jogja_sumbu/`)
— masing-masing dirender ±14 menit di mesin 4 CPU tanpa GPU (1080×1920, 30 fps).

## Isi folder `alat/sangar/`
| File | Tugas |
|---|---|
| `siapkan3d.py` | storyboard.json → `proyek3d.json` (timeline, waktu kata via faster-whisper, waktu pemicu), `dem_near.bin`/`dem_far.bin` (relief, AWS Terrain Tiles), `osm.json` (jalan/sungai/waduk/puncak/kota dari OpenFreeMap) |
| `render3d.mjs` | server lokal + Chromium headless (SwiftShader) → frame JPEG → ffmpeg; mode `--still` dan `--render` paralel |
| `audio3d.py` | VO + musik sintetis (bebas hak cipta) + efek suara sesuai isyarat `sfx3d.json`, ducking, loudness −14 LUFS |
| `web/peta.js` | relief + citra (dekat z13, jauh z10), malam/senja, tekstur neon OSM (lebar + rinci), radar, kabut, langit |
| `web/lapisan.js` | garis batas bercahaya + tirai cahaya + kilatan berlari, sungai mengalir, pin jatuh + sorot, gumpalan + riak sonar, denyut "lalu lintas" di jalan |
| `web/kamera.js` | kameramen otomatis (menukik, kibas antar adegan, terbang ke tiap pin, crane penutup) + guncang + hentak zoom |
| `web/kartu.js` | kartu foto 3D: masuk berputar dengan pegas, Ken Burns, kilau menyapu, keluar membalik |
| `web/efek.js` | blur gerak (reproyeksi kamera), tilt-shift, grading (vinyet, aberasi, grain, split-tone) |
| `web/nyata.js` | efek nyata opsional (`"nyata": true`): awan, laut, matahari, kabut, percikan |
| `web/hamparan.js` | lapisan 2D: awan pembuka, judul kinetik per huruf, pil pegas, subtitle karaoke, label pin/sungai/gunung/kota, HUD koordinat + kompas, transisi kilat + bocoran cahaya, CTA follow dengan kursor |
| `jalan_putih.py` | garis jalan putih transparan dari OSM (`jalan_dekat.png`, `jalan_jauh.png`), dipanggil `siapkan3d.py` bila `peta.jalan_putih` |
| `web/popup.js` | popup & efek foto (`belah`, `duel`, `layar`, `gelembung`, `kipas`, `lotre`, `cek`, `kilat`, `stiker`, `hujan`, `bukti`, `ulasan`) |
| `web/kotadekat.js` + `siapkan_kota.py` | kota 3D di dekat titik pada peta biasa (opsional, `kota_dekat`; ditolak user di jarak ±230 m, dipilih user di 600 m): bangunan, pohon, mobil, motor; langkah di `resep-jelajah-hajatan.md` |
| `intro_cuplikan.py` | intro ±6 detik dari potongan terbaik + transisi + audio menyambung |
| `gaya_acuan.json` | setelan 7 gaya bernama (`"acuan"`) |
| `siapkan_bumi.py`, `web/bumi.js`, `web/durian3d.js` | gaya Bumi 3D: bumi utuh, kota dari bangunan asli, benda raksasa (`resep-bumi-3d.md`) |
| `kedalaman.py`, `web/fotohidup.js` | foto selayar bergerak 3D (`"foto_hidup": true`), bisa dipakai gaya lain |
| `render_bertahap.sh` | render panjang per potongan, bisa dilanjutkan bila terputus |
| `web/liputan.js` | potongan video/foto asli besar dengan panel nama dan harga (opsional, `resep-bumi-3d.md`) |
| `web/kendaraan3d.js`, `web/argo.js` | kendaraan 3D di ujung rute dan argo ongkos (**ditolak user 1-1-2027**, jangan dipakai tanpa diminta) |
| `web/main.js` | merangkai semuanya; `window.renderAt(t)` deterministik (frame bisa dirender acak/paralel) |

## Langkah
```bash
cd alat/sangar && npm install                     # three 0.170.0 (sekali)
pip install faster-whisper mapbox-vector-tile scipy pillow numpy   # sekali
# folder proyek: storyboard.json, vo/*.wav, ai/*.png, fonts/, mosaic_esri_z13.jpg(+.meta), mosaic_esri_z10.jpg(+.meta), data/kab.json
PROJECT=/path/proyek python3 siapkan3d.py /path/proyek/storyboard.json
node render3d.mjs /path/proyek --still 1,4.5,15,28,33,42,52      # cek gambar diam dulu -> pratinjau3d/
python3 audio3d.py /path/proyek                                    # audio3d.wav
node render3d.mjs /path/proyek --render video3d.mp4 --workers 3    # ±0,56 dtk/frame dengan 3 worker
```
Mosaik citra dibuat dengan `alat/tiles.py` (lihat `produksi-video.md`); file `.meta` berisi `z x0 y0`.
Bagian video saja: `--dari 26.5 --sampai 30.5` (tanpa audio). Kirim lembar kontak ke user sebelum render penuh.

## Suasana (gaya.mode)
- `"campur"` (bawaan): adegan kartu = senja (citra agak gelap, neon tipis di dalam wilayah, denyut lalu lintas
  pelan); **adegan peta (kartu `null`) = malam neon**: kilat putih → peta menggelap → gelombang radar dari titik
  fokus menyalakan jalan (pink = utama, magenta = tol, cyan = kedua, biru = kecil), sungai biru, waduk,
  nama kota & puncak gunung (≥1.800 mdpl) muncul saat gelombang lewat.
- `"neon"`: malam neon sepanjang video. `"siang"`: tanpa neon (citra satelit saja, seperti mesin 2D).

## Blok `"3d"` di storyboard (semua opsional)
| Kunci | Bawaan | Arti |
|---|---|---|
| `mode` | `"campur"` | `campur` / `neon` / `siang` |
| `relief` | 1.7 | pembesaran ketinggian |
| `nyata` | mati | `true` = efek seperti rekaman udara (`web/nyata.js`): awan 3D berlapis yang ditembus kamera + bayangannya di tanah, laut berkilau, matahari dari samping, kabut jarak, berkas sinar, lampu dan percikan di ujung rute. Bisa diatur: `{"awan": 1, "tutup": 0.445, "lapang": 0.1, "sinar": 1, "percik": 1, "kabut": 1}` (`tutup` kecil = awan lebih banyak; `lapang` = area bersih di tengah, bagian dari jarak kamera). Pasangkan dengan `relief` ±4 dan kamera miring 55–70°. **Waktu render ±2,5× lebih lama** (diukur 31-12-2026, video 1 menit 55 detik, 3 pekerja: ±43 menit tanpa efek → 1 jam 49 menit; terberat saat peta terlihat dari jauh, yaitu pembuka dan rute). Beri tahu user perkiraannya sebelum render, dan render sesudah naskah disetujui. Contoh: `contoh/festival_doro` |
| `neon` | true | ambil jalan OSM (false = tanpa neon, lebih cepat) |
| `osm_zoom` | 12 | zoom petak vektor OSM (13 = lebih rinci, lebih lama) |
| `neon_warna` | — | timpa warna per kelas: `{"utama":"#ff3d9a","kedua":"#2fe0ff","tol":"#ff4fe0","ketiga":"#5d7dff","kecil":"#3a4cd6","sungai":"#2f8bff"}` |
| `neon_px` | 4096 | resolusi tekstur neon rinci (maks 8192) |
| `tilt_shift` | 3.2 | kekuatan blur miniatur (0 = mati) |
| `blur_gerak` | 1 | blur saat kamera bergerak (0 = mati, 0,2 = tipis) |
| `terang` | 1.18 | terang citra (peta tajam: 1,4) |
| `rona_wilayah` | 1 | rona kuning di dalam wilayah; membuat citra asli tampak kusam, peta tajam pakai 0,12 |
| `riak_lebar` | 0.0085 | tebal gelombang pin (× R); peta tajam 0,0005 |
| `kamera_min` | 0.05 | tinggi kamera paling rendah (× R). Kabupaten luas: 0,012 supaya kamera bisa turun sampai ±0,4 km |
| `huruf` | - | `"komik"`: judul adegan dan stiker memakai huruf kartun 3D (Lilita One: isi bergradasi, sisi gelap, garis luar putih). **Wajib untuk video baru**: stiker bintang ledakan ditolak user ("kuno lawas"). Warna: krem, oranye, biru, hijau, merah, ungu, tosca, pink. Stiker boleh beberapa baris: `"PALING|UNIK!"`, `"krem|merah"`, fs `"80|80"`; `panah: [dx, dy, dx2, dy2]` menunjuk ke `penanda` |
| `tirai_jauh` | false | tirai batas hanya tampak saat kamera tinggi, jadi tidak menutupi titik yang mepet batas |
| `kabut_rapat` | 0.0042 | 0,0018 untuk bidikan ≥ 60 km supaya warnanya tidak pucat |
| `tirai` | 1 | tebal tirai cahaya di garis batas; 0,05 bila ada titik yang mepet batas |
| `kilat_transisi` | 1 | kilat putih + cahaya oranye tiap ganti adegan (0 = mati, 0,3 = tipis) |
| `jalan_putih_alfa` | 1 | kepekatan garis jalan putih (perlu `"jalan_putih": true` di `peta`) |
| `hud` | true | panel koordinat + ketinggian + kompas |
| `awan3d` | false | awan 3D (jelek dari ketinggian; biarkan mati) |
| `awan_pembuka` | 1.35 | lama awan 2D yang tersibak di detik awal |
| `puncak_min`, `kota_maks` | 1800, 7 | label gunung minimum mdpl, jumlah label kota |
| `cta_durasi` | 3.0 | lama panel "follow Lewat Sini Ajah" di akhir |
| `kartu_ukuran`, `kartu_y`, `judul_ukuran`, `subtitle_ukuran`, `subtitle_y` | 760×560, 585, 84, 44, 1500 | tata letak |
| `dem_zoom_dekat`, `grid_dekat` | z−2, 512 | rincian relief |

Per adegan (tambahan untuk 3D): `kartu_pemicu` (kapan kartu masuk; adegan 0 bawaan = sesudah batas wilayah
tergambar), `wilayah_pemicu` + `label_wilayah_pemicu` (adegan 0), dan `kamera3d` untuk menimpa kamera:
```json
"kamera3d": [{"pemicu": "Sigaluh", "lon": 109.78, "lat": -7.42, "jarak": 1.2, "miring": 55, "arah": 30, "ease": "inOutCubic"}]
```
`jarak` ≤10 = kelipatan jari-jari wilayah, >10 = km. `miring` 0 = tegak lurus, 70 = hampir mendatar. `arah` derajat.

## Peta tajam: citra rinci + garis jalan putih (opsional; bawaan untuk video baru yang kameranya dekat)
User menolak draf Durian Klaten karena "petanya buram, kurang detail". Penyebabnya citra z15 (4,8 m/piksel) dipakai dari jarak 2 km yang butuh ±0,8 m/piksel.
**Rumus:** m/piksel yang dibutuhkan ≈ `jarak_km` × 0,38. Citra: z14 = 9,5 · z15 = 4,8 · z16 = 2,4 · z17 = 1,2 · z18 = 0,6 m/piksel.

```json
"peta": { "mosaic": ["mosaic_esri_z14.jpg", "mosaic_esri_z16.jpg"],
          "rinci": ["rinci/jalur1.jpg", "rinci/lapak_a.jpg"], "jalan_putih": true }
```
- **`rinci`**: maks 12 petak citra zoom tinggi yang ditempel di atas citra dasar, tepinya memudar sendiri. Tiap tempat yang didatangi kamera: satu petak **z18** ±2,2 km
  (`tiles.py tiles rinci/a.jpg 18 <barat> <utara> <timur> <selatan>`, ±0,020° × 0,020°, ±4.000 px). Jalur rute panjang: petak **z16** memanjang. Tiap berkas punya `.meta`.
- Citra dasar: dekat **z16** (maks 8192 px per sisi = ±0,17°), jauh **z14** dan cukup luas, supaya tidak ada ujung peta abu-abu saat kamera menjauh.
- **`jalan_putih`**: garis jalan putih transparan seperti peta hybrid (data OSM, `jalan_putih.py`). Disimpan sebagai *jarak ke jalan*, jadi tepinya tajam di zoom berapa pun:
  jalan besar tebal, gang tipis dan hilang perlahan saat kamera jauh. Pembuatan pertama ±45 detik, berikutnya dipakai lagi selama petanya sama.
- Dengan citra z18, **matikan** `pohon` dan `bangunan`: atap dan pohon asli sudah kelihatan, bola pohon 3D dan kotak gedung malah menutupinya.
- Rute: `"naik": 0.06, "kepala_naik": 0.06` supaya garis kuning dan cahayanya menempel di jalan, tidak melayang di sampingnya. Titik garis rapat (±20 m).
- Memori ±3,5 GB per pekerja: 3 pekerja di mesin 16 GB sudah batasnya, jangan menjalankan alat berat lain. Kecepatan ±2,4 dtk/frame/pekerja.

- **Kompresi berkas akhir ikut menentukan ketajaman**: isi `"mbps": 14` di blok `"intro"`. Bawaan 5 Mbps meremukkan atap dan garis jalan saat kamera bergerak. Jangan mengompres ulang berkas yang dikirim;
  bandingkan satu frame saat kamera terbang dengan hasil render aslinya sebelum mengirim.

### Kamera antartempat: rendah, tidak ngebut, berhenti pas
Fungsi `terbang`, `putar`, `ke` di `contoh/klaten_18_lapak/buat_storyboard.py`:
- **Zoom dikunci setelah tiba**: 1,7 km, miring 50, `off` −0,07 (pin di atas kartu). Sesudah itu kamera hanya berputar pelan 24–42°.
- Berangkat 1,2 detik **sebelum** adegan sebelumnya selesai, lama 1,75 + 0,21 × km (2,1–4 detik), puncak hanya 2,1–4,3 km. Arah mengikuti arah perjalanan, dibatasi 45°.
- Garis rute digambar bersamaan (mulai dan lama yang sama, dua-duanya `inOutSine`), jadi ujungnya selalu di tengah layar.
- Pindah jauh: menjauh dulu, baru bergeser. Lompatan tanpa jalur hanya boleh saat tertutup foto selayar.
- Ukur, jangan dikira-kira: geseran puncak ≤ 1,6 layar/detik, putaran ≤ 35°/detik (`laju.py` di contoh yang sama).

## Template stiker dan sampul (disukai user, 24 Des 2026)
- **Koleksi gambar benda** (`alat/stiker/` + `alat/diorama/benda/`, 56 gambar; lihat `alat/stiker/KATALOG.jpg`). **Cari dulu, baru buat** (permintaan user 25-12-2026: "klo kepepetnya gak ada baru buat"): `python3 alat/cari_stiker.py kaget mahal`, lalu `--salin <nama> <proyek>/foto`. Gambar baru wajib disimpan ke koleksi ini dan dicatat di `katalog.json` (`--cek` menolak yang belum tercatat), jadi tiap video menambah kekayaan skill. Pakai di popup `poster`, `belah` + `poster`, atau sampul.
- Gambar baru: buat dengan AI (latar putih polos, benda utuh di tengah), hapus latarnya, ekspor PNG transparan, lalu `python3 alat/stiker_potong.py`.
- Stiker bisa tersentak saat diketuk: `gambar_isi[].ketuk: [detik, …]` (ikut berbunyi).
- **Sampul/thumbnail**: `node alat/sangar/sampul.mjs sampul.json keluar.png` (1080x1920, huruf kartun yang sama; judul otomatis muat). Contoh: `contoh/wonogiri_durian/sampul.json`, `contoh/semarang_durian/sampul.json`. Isi penting di y 250–1670 supaya tidak terpotong di halaman profil.
- `peta.penanda.<nama>.tanpa_label_sampai` (detik video): label pin disembunyikan dulu, untuk titik kejutan. `tanpa_label_antara: [[dari, sampai]]`: label kecil pin disembunyikan di rentang itu, misalnya supaya nama tempat tidak muncul di bawah ulasan yang mengeluh.

## Area menyala (`peta.area`): kecamatan berwarna di dalam kabupaten
User menolak draf yang wilayahnya tidak menyala. Video daftar tempat **wajib** punya dua lapis: kabupaten (garis batas digambar, tirai naik, isi keemasan, luar meredup)
dan **tiap kecamatan yang punya titik** menyala dengan warnanya sendiri.
```json
"area": {"berkas": "data/kec.geojson", "isi": [{"nama": "Ngadirojo", "warna": "oranye", "asal": [111.0099, -7.7705],
         "nyala": [{"adegan": 0, "pemicu": 4.7, "durasi": 3}, {"adegan": 4, "pemicu": 9.4, "durasi": 26}]}]}
```
- Warna menyebar dari `asal` (pin pertama), lalu mengendap; garis tepinya tajam di zoom berapa pun (`area_peta.py` menyimpan jarak ke batas, bukan gambar). Dekat permukaan warnanya menipis otomatis.
- Nyalakan saat pinnya jatuh di intro, saat kamera **berangkat** ke sana, dan semuanya lagi di penutup. Warna pin, kartu, dan pil = warna kecamatannya. Maks 8 area.
- Dengan `area`, topeng kabupaten berlaku di semua citra (tanpa `area`, mesin hanya mewarnai bagian yang tertutup citra dekat). Pakai `rona_wilayah` ±0,6, `redup` ±1.
- Batas kecamatan: `alat/ambil_kecamatan.py` (BPS/HDX), atau `diorama/batas.py` (BIG) bila servernya hidup.

## Skala otomatis (kabupaten ↔ kota)
Semua ukuran efek dihitung dari **jari-jari wilayah R** (0,85 × jarak terjauh batas ke pusat): gumpalan 0,16R,
riak sonar sampai 0,4R, tirai cahaya 0,14R, tebal garis neon, denyut lalu lintas, gelombang radar, jarak aman kamera,
bidang dekat/jauh kamera. Jadi storyboard yang sama bekerja untuk kabupaten (R ±19 km, contoh Durian) maupun kota
(R ±4 km, contoh Jogja). Untuk kota pakai citra z16 (`tiles.py ... 16 ...`, maks 8192 px per sisi), `"osm_zoom": 14`,
dan citra jauh z13 untuk gunung/pantai di sekitarnya.

## Fitur storyboard tambahan
Per adegan:
| Kunci | Contoh | Arti |
|---|---|---|
| `pil` daftar | `[{"teks": "...", "pemicu": "gempa"}, {"teks": "...", "pemicu": "lebih pendek"}]` | beberapa pil bergantian dalam satu adegan |
| `kartu_label` | `"FOTO: KASSIAN CÉPHAS ±1910 · KITLV (CC BY 4.0)"` | label di bawah kartu (bawaan "ILUSTRASI AI") — wajib kredit foto berlisensi |
| `gempa_pemicu` (+`gempa_kuat`, `gempa_durasi`) | `"gempa"` | kamera + layar berguncang hebat ±1,8 dtk, suara gemuruh |
| `suasana` | `"siang"`/`"senja"`/`"petang"`/`"malam"` atau `{"malam":0.3,"neon":0.85}` | timpa suasana adegan ini |
| `radar` | `false` | adegan peta tanpa gelombang radar ulang |
| `kembang_api_pemicu` | `"pilih"` | 7 ledakan cahaya bergiliran ±3,5 dtk + suara roket/dentuman (ornamen perayaan; jangan klaim ada pesta kembang api resmi) |
| `kamera3d` | `{"pemicu":"Dulu,", "penanda":"TUGU", "jarak_km":2.36, "miring":83, "arah":7.5, "fov":30}` | target bisa nama penanda; `jarak_km` untuk jarak pasti; `miring` 83 = bidikan rendah hampir mendatar |
| `info` | `[{"pemicu": 0.9, "durasi": 5, "nama": "Tyo Durian", "lokasi": "Kalilo, Tlogoguwo", "nomor": 1, "warna": "emas", "rating": 4.7, "ulasan": 167, "baris": [{"ikon": "jam", "teks": "07.00–19.00"}], "cap": "GARANSI!", "foto": "foto/p.jpg", "kredit": "ILUSTRASI AI", "y": 940}]` | **kartu info lokasi** (bawah layar, pin tetap terlihat; nama panjang yang tertutup cap → `"cap_y": -34` menaikkan cap): masuk pegas + kilau, nomor pin meletup, **bintang jatuh berputar lalu menancap satu per satu** (percikan + riak, bintang terakhir terisi sebagian, mis. 4,7), angka rating & jumlah ulasan menghitung naik, chip (`ikon`: jam, parkir, cek, pohon, kalender, uang, keranjang, pin) muncul bergantian, `cap` = stempel merah menghantam (kartu bergetar). Suara otomatis: kibas, dug per bintang, ding, pop, hantam. Semua opsional; dua kartu per adegan boleh (pemicu berbeda). Foto asli hanya bila berlisensi/izin; selain itu ilustrasi berlabel. |

Di `peta`:
- `penanda.<NAMA>`: `gumpal` (pengali besar gumpalan, mis. 3 untuk gunung di bidikan luas), `angkat_km` (pin melayang di atas model).
- `rute`: `[{"titik": [[lon,lat],...], "warna": "#ffd23f", "terang": 3.2, "lebar": 7, "adegan": 3, "pemicu": "segaris", "durasi": 1.6,
  "putus": [0.3, 0.22], "alir": 0.6, "halo": false}]` — garis digambar progresif mulai kata pemicu; `putus` = garis putus-putus
  (panjang garis & celah × R), `alir` = kecepatan putus-putus mengalir. Contoh Jogja: sumbu emas Tugu→Keraton→Krapyak,
  perpanjangan imajiner putih ke utara/selatan, garis merah dari perpanjangan ke puncak Merapi (bukti "melenceng").
- `model`: ikon landmark 3D di lokasi asli (skala dibesarkan): `[{"jenis": "tugu_pal_putih", "lonlat": [...], "skala": 11,
  "adegan": 0, "pemicu": "Tugu", "hilang_adegan": 3, "hilang_pemicu": "Dulu,"}]`. Jenis: `tugu_pal_putih`, `tugu_golong_gilig`,
  `hologram_golong_gilig`, `puing_tugu`, `panggung_krapyak` (tambah model baru di `web/model3d.js`).
  Saat kamera mendatar, pin/sorot/gumpalan diredam otomatis dan model 3D jadi penandanya.

Di `"3d"`: `warna_batas`, `warna_batas_halo`, `warna_tirai` (mis. batas cyan supaya garis emas menonjol), `redup` (0–1, peredupan
luar wilayah), `pin_skala`, `sederhana` (penyederhanaan batas, derajat; kota 0,0004).

## Kota detail: gedung 3D, awan, bintang
- `"bangunan": true` (+ `bangunan_pusat` [lon,lat], `bangunan_radius_km` 2,6, `bangunan_luar_km` 4,5, `bangunan_tinggi` 1,6):
  tapak gedung OSM (OpenFreeMap z14) diekstrusi jadi gedung 3D — tembok krem/putih, atap genteng terakota
  (gedung tinggi beton/kaca), kaki tembok lebih gelap, **jendela menyala** acak saat malam. Semua gedung ≥30 m² dalam
  radius dalam + gedung ≥200 m² sampai radius luar. Jogja: 87.530 gedung (±1 juta segitiga), render tetap ±1–1,5 dtk/frame.
- Awan (`awan3d`, bawaan aktif): gugus gumpalan bertekstur di ketinggian ±1,5 km (`awan_tinggi`), `awan_jumlah` 70,
  `awan_ukuran` 1,6 km; area sekitar penanda dibiarkan bersih (`awan_bersih_km`); malam: biru gelap dengan bawah
  jingga dekat kota; memudar bila kamera menembusnya.
- Bintang otomatis muncul saat suasana malam.

## Pendar & kejernihan (jangan sampai berkabut)
Bawaan hasil panel juri (3 lensa: kejernihan, nuansa neon, keterbacaan) atas keluhan "silau sampai seperti kabut":
`bloom_siang` 0,27, `bloom_malam` 0,40, `bloom_radius` 0,24, `bloom_ambang` 1,18, `neon_terang` 0,75, `arus_terang` 0,58,
`tilt_shift` 1,2, `debu` 0,18, `awan_tebal` 0,55; aberasi kromatik 0,35; titik hitam malam diturunkan (malam pekat, bukan abu).
Pengaturan lama (bloom 0,8–1,05, radius 0,55, ambang 1,0, tilt-shift 3,2) membuat garis neon jadi pita silau dan seluruh layar berembun.
Kesan kabut juga bisa datang dari awan putih di atas kota dan ambien malam yang terlalu terang — cek itu sebelum menaikkan bloom.

### Preset `"cahaya"` (simpan ketiganya; user pernah memilih "meriah")
| Preset | bloom siang/malam | radius / ambang | neon / arus | tilt-shift / debu | kesan |
|---|---|---|---|---|---|
| `meriah` (v1, pilihan user untuk video malam/acara) | 0,80 / 1,05 | 0,55 / 1,0 | 1,0 / 1,0 | 3,2 / 1,0 | pendar neon tebal, malam agak terang, awan kejinggaan |
| `sedang` | 0,35 / 0,50 | 0,28 / 1,15 | 0,75 / 0,6 | 1,6 / 0,4 | seimbang |
| `bersih` (bawaan) | 0,27 / 0,40 | 0,24 / 1,18 | 0,75 / 0,58 | 1,2 / 0,18 | jernih, malam pekat |
`"cahaya_timpa": {...}` untuk mengubah satu-dua nilai di atas preset.

### Pembuka terjun superhero (bawaan, `"pembuka": "superhero"`; `"lama"` = menukik biasa)
Kamera mulai ±7R di atas (`terjun_dari`), meluncur makin cepat (garis kecepatan memusat, FOV 58→62), menembus gugus awan
yang sengaja ditaruh di jalur terjun, rem mendadak ±0,26R di atas fokus adegan 0 pada `mendarat_t` (1,85 dtk) — kilat putih,
dua gelombang kejut, hentakan kamera — lalu naik memperlihatkan seluruh wilayah saat batas digambar.
Pin selalu tampil di semua sudut (yang diredam di bidikan rendah hanya sorot & pendarnya); pakai `angkat_km` kecil (±0,06)
agar pin tetap di dalam bingkai bidikan rendah. Tepi lingkaran gedung 3D memudar acak (`bangunan_tepi_km` 1,0).

### Orbit spiral & slow-motion
- Terjun superhero berputar `spiral` derajat (bawaan 220°) sambil turun, lalu terus mengorbit pelan saat naik.
- Slow-motion = waktu kamera diperlambat lalu mengejar (tetap sinkron dengan narasi): otomatis saat mendarat
  (`slowmo_mendarat`, laju 0,28 selama 0,9 dtk); tambahan `"slowmo": [{"t": 31.2, "durasi": 0.8, "laju": 0.3}]`;
  `slowmo_pin: true` = melambat tiap pin mendarat. Suara "lambat" (dengung turun) ikut otomatis.
- Orbit di adegan peta: pakai `"radius_km"` + `"tinggi_km"` (ketinggian tetap, radius putar lebar 1,5–5 km untuk kota,
  20–30 km untuk ikhtisar provinsi) dan geser `arah` 90–120° antar kunci dengan `"ease": "inOutSine"` supaya putarannya jelas.
- Setiap tempat yang disebut narasi WAJIB punya penanda sendiri (pin menancap saat namanya diucapkan).

### Polaroid foto lokasi
Per adegan `"foto": [{"gambar": "foto/tugu.jpg", "pemicu": "Tugu!", "judul": "TUGU JOGJA", "kredit": "FOTO: … (CC BY-SA)", "y": 760, "durasi": 3.2, "sisi": 1}]`
→ polaroid jatuh berputar, selotip, judul, kredit, Ken Burns, keluar melayang; suara kibas + jepret.
Utamakan foto asli berlisensi (Wikimedia/Openverse sering memblokir server cloud dengan HTTP 429 — jangan diakali; minta
user mengirim foto, atau unduh dari komputer sendiri). Cadangan: **potret 3D** dari mesin sendiri
`node render3d.mjs <proyek> --potret potret.json` (`[{keluar, t, penanda|lon/lat, jarak_km, miring, arah, fov, siang}]`,
pin disembunyikan, landmark tampil) dengan kredit jujur "VISUAL 3D".

### Popup & efek foto (`web/popup.js`, opsional)
Isi `"popup": [ {...} ]` di adegan. Tanpa kunci ini video lama tidak berubah. Semua `pemicu` boleh kata di VO atau detik dari awal adegan. Suara efek otomatis.

| `jenis` | Hasil | Kunci penting |
|---|---|---|
| `belah` | foto selayar penuh diiris lalu terbelah, peta/terjunan terlihat di baliknya (pembuka) | `gambar`, `iris` (detik sampai diiris), `sudut`, `fokus`, `serpihan` (3 warna; bawaan kuning-hijau durian); `masuk: "lingkaran"`; `poster: {…}` = yang terbelah bukan foto, tapi **poster hidup** (huruf kartun + stiker + sinar warna + uap), isinya sama dengan popup `poster`, ditambah `sinar_warna` (3 warna + warna garis), `teks_y`, `uap: [x, y, jarak]`, dan `tunda` per baris supaya hurufnya muncul pas katanya diucapkan |
| `layar` | foto selayar penuh membesar dari pin, lalu masuk ke pin lagi | `gambar`, `penanda`, `durasi`, `fokus`, `geser` (pan), `kredit` (tulisan sumber / FOTO SUASANA), `utuh: true` untuk foto mendatar yang tidak boleh terpotong; tambah `latar: "peta"` supaya di belakangnya peta tajam, bukan foto yang diblur |
| `gelembung` | foto bundar bernomor menempel di pin (peta ikhtisar) | `gambar`, `penanda`, `nomor`, `dx`, `dy`, `r`, `nama` (label di bawah foto), `y_maks` (bawaan 1180; 1320 = di bawah kartu follow) |
| `duel` | dua kartu foto bertabrakan, ledakan VS; yang disebut membesar | `judul`, `kiri`/`kanan`: `gambar`, `judul`, `sub`, `pemicu`, `sampai` (kosong = sampai kartu satunya disebut), `durasi`, `y` |
| `lotre` | mesin slot durian senang/sedih | `hasil` (3 kata; `ANYEP` = sedih, lainnya senang), `henti` (kata, atau detik dari awal popup), `judul`, `sub` |
| `kipas` | kartu varietas; yang disebut maju ke depan | `isi[]`: `gambar`, `judul`, `sub`, `cap`, `pemicu`; `catatan`, `durasi`, `y` |
| `cek` | daftar tips tercentang satu per satu | `judul`, `gambar`, `tinggi_foto`, `durasi`, `y`, `isi[]`: `teks`, `pemicu` |
| `kilat` | papan daftar cepat: baris tempat menancap satu per satu + penghitung (3/8), untuk lapak yang tidak dapat adegan sendiri | `judul`, `durasi`, `y`, `tinggi_baris`, `isi[]`: `nama`, `lokasi`, `warna`, `rating`, `ulasan`, `jam`, `gambar` (tanpa foto = ikon durian, atau pin bila popupnya diberi `"ikon": "pin"`), `pemicu` |
| `stiker` | ledakan komik berisi teks pendek | `teks`, `x`, `y`, `fs`, `warna`, atau `penanda`. Opsional (huruf `komik`): `"masuk": "jleb"` = teks jatuh menghantam dari atas (`"dari": "kanan"`/`"kiri"`), penyet, debu, gelombang, kamera terhentak, bunyi hentakan; mendarat di `pemicu` + `jatuh` (0,22 dtk), jadi paskan ke katanya. `geser: {t, dx, dy, skala}` di stiker sebelahnya = tersingkir saat dihantam. Pakai untuk **satu** info yang wajib dilihat (tahun, harga), contoh `contoh/festival_doro` |
| `poster` | judul pembuka raksasa huruf kartun 3D dengan sinar memancar, lalu mengecil ke atas dan peta mengambil alih | `"sinar": "kalem"` (gradasi diam tanpa garis sinar; `sinar_warna` 3–4 warna, `sinar_alfa` 1), `lencana`, `baris[]`: `teks`, `warna`, `fs`; `gambar_isi[]`: `gambar` (PNG bergaris putih), `x`, `y`, `lebar`; `kecil` (detik mulai mengecil), `y`, `y_kecil`, `skala_kecil`. Beri `pemicu` -1,25 supaya frame pertama sudah jadi sampul |
| `papan` | papan nama jalan (P biru + nama di plat hijau) menancap di titiknya di peta dan ikut bergerak dengan kamera | `isi[]`: `teks`, `lon`, `lat`, `pemicu`, `tinggi` (tiang, px), `dx`; `durasi`, `fs` 34. Contoh: `contoh/tarif_parkir_jogja` |
| `hujan` | durian berjatuhan dan memantul | `durasi`, `n`, `belakang: true` (jatuh di balik judul, pil, dan kartu) |
| `bukti` | kartu sumber data menjelang ajakan follow (gaya 14: sesudah hook, tanpa `naik`): angka naik, sumber, centang; lalu naik memberi tempat kartu follow | `atas`, `angka`, `judul`, `bawah`, `isi: [{teks, pemicu}]`, `y`, `naik` (detik sejak muncul), `y_naik`, `warna`, `logo: "gmaps"` (ikon Google Maps berwarna, permintaan user 26-12-2026; tanpa itu pin polos). Angkanya jumlah ulasan yang benar-benar tampil di kartu (hitung dari `fakta.json`). Ajakan follow bersuara: storyboard `ekor: 0.5`, `3d.cta_durasi` = dari kata "follow" sampai habis (2,8–3,8). `3d.logo_akun: true` = kartu follow memakai foto profil asli @lewatsiniajah (tersimpan di `hamparan.js`), atau isi nama berkas foto |

- Supaya foto pembuka tampil dari frame pertama, beri `belah` `"pemicu": -0.5` (adegan 0 mulai di detik 0,5).
- `fokus: [x, y]` (0..1) menentukan bagian foto yang tampak di layar tegak. Judul ada di y≈400: jangan sampai menutupi wajah; tunda `judul_pemicu` atau pakai `judul_y` per adegan.
- `durasi` bawaan tetap (duel 5, kipas 8, cek 6, kilat 12, info 4,6 detik), tidak mengikuti panjang adegan: tulis sendiri.
- `layar` 2–4 detik, lalu kartu `info`; jangan dua efek besar bersamaan.
- Daerah pedesaan/kebun: `"pohon_kota_km": 0` di blok `"3d"` supaya pohon tumbuh sampai dekat pin.
- Ikhtisar di layar tegak: putar `arah` supaya sebaran pin memanjang ke dalam layar, bukan ke samping.
- **`susun`: kartu foto/video bertumpuk** (contoh: `contoh/semarang_durian/`). `isi` = 1–2 kartu: `{"gambar" atau "video", "masuk": "penuh" | "impak", "pemicu", "x", "y", "w", "h", "rot", "judul", "kredit", "fokus", "zoom"}`. `penuh` = selayar dulu selama `kecil` detik lalu mengecil jadi kartu; `impak` = menghantam masuk. Kartu rating muncul **sesudah** `durasi`-nya habis.
  - **Papan yang barisnya masuk satu per satu** (opsional, 30-12-2026): di `gambar_isi` popup `poster`, `"baris_muncul": {"batas": [y0, …, yn], "t": [detik tiap baris]}`. `batas` = pecahan tinggi gambar papan (tepi atas baris pertama s/d tepi bawah baris terakhir). Papannya memanjang ke bawah, tiap baris menyala kuning sebentar, ada bunyi pop. Jangan menampilkan dua versi papan berurutan: user mengira papannya muncul dua kali.
  - **Cincin berdenyut persis Wonogiri, untuk peta seluas provinsi** (opsional, 31-12-2026): di `gumpalan` adegan, `"denyut": {"mulai": 0.47, "sampai": 8.4, "r_km": 13.9, "bidang_km": 2.45}`. Bawaan `tempo` 2,6 dan `kuat` 0,45 = angka Wonogiri, jangan diubah. Ukuran lain dan cara menghitungnya: `resep-jelajah-juara.md`.
  - **`gerak3d`** (opsional, 30-12-2026; tanpa kunci ini video lama persis sama): foto di kartu bergerak pelan, tidak diam. `"gerak3d": {"zoom": [1.04, 1.26], "geser": [0.07, 0], "kuat": 1.5}`; `zoom` dibalik = menjauh, `geser` negatif = ke arah sebaliknya. Kalau ada `<nama>.dalam.png` (dari `kedalaman.py`), benda depannya ikut menonjol 3D, dan foto mendatar tetap utuh. Selang-seling arahnya di tiap kartu.
- **`ulasan`: komentar pengunjung seperti di Google Maps** (gaya 14, contoh: `contoh/madiun_ulasan/`). Kunci: `teks`, `bintang`, `waktu`, `isi: [{teks, pemicu, lama}]` (bagian yang distabilo, menyapu dari kiri), `y` (tengah kartu), `x`, `w` (960), `fs` (38), `ekor`: `"atas"` bawaan, `"bawah"`, atau `false`, `warna` (siluet), `sumber`, `nama` (nama pengulas dari data; kosong = "Pengunjung"). `"komentar": true` = komentar media sosial: tanpa bintang dan tanpa logo Google (wajib untuk komentar Facebook/IG; isi `sumber`, `waktu`, dan `nama: "Warga"`, nama aslinya jangan ditulis). Ikon `"telp"` tersedia untuk `baris` kartu info.
- **Memutar video kiriman user**: `python3 alat/lembar.py --video <video.mp4> foto/vid_x.jpg --dari 9.5 --lama 3.2` menulis lembar bingkai + `vid_x.json`; isi json itu dipasang di `"video"`. Video Google Maps biasanya 360×640: tajam di kartu lebar ≤ 640 px, buram kalau selayar. `--video` mengambil 14 gambar/detik; **`--halus`** (gaya 14) 30 gambar/detik, goyangan diredam, dan dipotong pas ukuran kartu.
- **Lingkaran petir** untuk pembuka: `belah` + `"masuk": "lingkaran", "cincin": true, "dari": <nama pin>, "buka": 0.7`; kameranya harus menukik menerus ke pin itu, jangan melompat.
- `kilat` (Jelajah Popup; untuk Jelajah Menyala lihat resepnya, 11 baris muat): maks 8 baris, 33–35 kata, ±14 detik, tanpa `judul` adegan (judulnya sudah ada di papan) supaya pin di atas papan tetap terlihat.
- **Intro cuplikan:** kalau ada potongan yang lebih menarik dari pembukanya (mis. pin ikhtisar berjatuhan), ulang di depan video, ±6 detik: `intro_cuplikan.py` (bagian di bawah). Jangan salin mentah, suaranya akan mulai di tengah kalimat.
- `kredit` maks 109 huruf (satu baris); lebih dari itu ujungnya terpotong dan `siapkan3d.py` memberi peringatan. Dahulukan Esri & OpenStreetMap; sumber berita taruh di deskripsi IG.
- Gambar uji sambil render penuh berjalan: satu proses saja, empat sekaligus pernah menghabiskan memori.
- Waktu kata disimpan di `vo/_kata_simpan.json`, jadi `siapkan3d.py` berikutnya hanya beberapa detik selama suaranya sama.

### Judul
Preset A–J (bawaan gaya acuan: **J**): `"judul_preset": "C"` (font di `alat/sangar/fonts_pilihan/`, contoh visual di `panduan/index.html`):
A Poppins kuning-oranye/putih · B Fredoka putih/pink · C Fredoka pink pastel/putih · D Baloo 2 kuning/ungu · E Baloo 2 putih/biru ·
F Lilita One cyan/navy · G Nunito Black putih/oranye · H Chewy kuning/merah · I Paytone One putih/tosca ·
**J Fredoka kuning-oranye/putih** (pilihan user untuk NYE Jogja: pink pastel C "tidak kelihatan"). Tanya user preset mana sebelum render.
Bawaan modern: Poppins ExtraBold, isian kuning→oranye, **outline putih** tebal + bayangan gelap lembut (`judul_warna`,
`judul_garis`). `"judul_gaya": "klasik"` = Playfair serif emas (user menilai terlalu kaku/kuno).
Celah antarkata judul dilebarkan otomatis (`judul_spasi`, bawaan 0,2 × ukuran) karena outline tebal menelan spasi
("KOTADARI"). Judul muncul di AWAL adegan: `judul_pemicu` = kata pertama narasi adegan, jangan kata di tengah
(adegan tanpa judul selama 7 dtk terasa kosong).

### Label pin
Pin adegan aktif berlabel besar; pin lain yang **sudah mendarat** tetap berlabel kecil (`"label_tetap": false` untuk mematikan),
jadi tiap tempat selalu bernama. Label dijepit ke dalam layar dan menghindari panel HUD, judul, pil, subtitle, serta label lain.
Jangan pakai `"label": false` di gumpalan kecuali memang tak perlu nama. Tempat di luar kota (bukit, pantai) gelap: daratkan
pinnya saat kata pertama yang menyebut tempat itu, `gumpal` kecil (±0,45) supaya gumpalan tidak menutupi layar, dan tahan
kamera di pin itu sampai namanya selesai diucapkan sebelum pindah bidikan.

### Pohon 3D perbukitan (`web/pohon.js`)
**Opsional** (`"pohon": true`; gaya acuan draf 9 tanpa pohon). Dipakai di draf 10 versi siang. Ditanam dari data: warna citra satelit = vegetasi, medan lebih tinggi
dari dataran sekitar (±`pohon_lantai_km` 5) atau lereng curam, di luar kota (radius gedung + 0,6 km), dalam `pohon_radius_pin_km` 7
dari pin (diprioritaskan yang dekat pin; tanpa ini kuota habis di lereng Merapi), kaki pin dikosongkan `pohon_bebas_pin_km` 0,3.
Ukuran stilistik: `pohon_tinggi_m` 20 × `pohon_skala` (3,2 dipakai NYE Jogja; 2,2 terlalu kecil, 4,5 seperti hutan mainan),
`pohon_jarak_km` 0,035, `pohon_rapat` 0,75, `pohon_maks` 110000 (±1,2 dtk/frame tetap). Malam: pohon menggelap otomatis.

### Siang / malam
`"mode": "siang"` = citra satelit terang, tanpa neon; pakai `"cahaya": "bersih"`, `tilt_shift` 0,5 (blur tepi kecil supaya
detail medan terlihat), `awan_tebal` 0,4. Narasi yang menyebut "lampu kota berkelip" tetap cocok ke malam: kabari user.

### Pin dekat kamera
Opsional: `"pin_sembunyi_dekat": 0.15` menyembunyikan sementara pin yang bukan bintang adegan bila jaraknya < 0,15 R dari kamera
(kalau tidak, bisa jadi gumpalan raksasa buram di bawah layar); `"pin_min": 0.008` (bawaan 0,02 R) mengecilkan pin dekat kamera.
Keduanya mati di gaya acuan (draf 9).

### Ilustrasi pengganti foto
Kalau foto asli berlisensi tidak bisa didapat (Wikimedia/Openverse 429 dari server cloud; foto Google/Bing berhak cipta),
pakai ilustrasi AI (Canva `generate-image`, kuota user, kabari dulu) sebagai polaroid dengan kredit jujur
"Ilustrasi AI (Canva) · bukan foto asli". Resolusi penuh: bungkus jadi desain lalu `export-design` jpg — PERIKSA hasilnya,
desain AI bisa menambah teks/papan nama palsu; potong bagian itu. Rasio polaroid 1,28 (lebar/tinggi), letakkan `"y": 820`
supaya tidak menimpa judul (y 400) dan pil (y 1300).

### Pil
Pil terakhir harus muncul ≥2 dtk sebelum kartu follow (3 dtk terakhir), jika tidak, yang terlihat hanya kapsul kosong.

### Gerak kamera tenang (jangan "ngebut" / bergetar tanpa sebab)
- Guncang hanya saat pin mendarat **dan** kamera tidak sedang bidikan rendah (pin disembunyikan di bidikan rendah).
  Judul tidak mengguncang lagi (`guncang_judul: true` untuk menyalakan), pil tidak menghentak (`hentak_pil: true`).
- `guncang` 0,5, `hentak` 0,4 (zoom kecil), `goyang` 0,5 (getar tangan) — 0 = mati.
- `kamera3d`: beri jeda ≥3 dtk antar kunci, pakai `"ease": "inOutSine"`; hindari kunci < 1 dtk sebelum akhir adegan.
- **Daerah berbukit: `"kamera_mdpl": true`** (blok `3d`, bawaan mati). Tanpa ini tinggi kamera mengikuti tanah di titik bidik,
  jadi saat kamera melintas punggungan/lembah kamera ikut naik-turun. Dengan ini tinggi dasar dikunci di tiap kunci (mdpl)
  lalu diinterpolasi halus. Dipakai contoh `kaligesing_kecamatan` (Menoreh).
- **Pin hilang di bidikan rendah**: kemiringan > 68° menyembunyikan pin. Adegan yang menjelaskan sebuah titik: `miring` ≤ 60,
  satu pin utama di tengah, kamera tiba ±0,5 dtk setelah adegan mulai (kunci pertama `pemicu` 0.5) dan berangkat 1 dtk sebelum
  adegan selesai (kunci terakhir `durasi_adegan - 1`), pin mendarat di awal adegan (`gumpalan.pemicu` 0.6).
- **Wilayah luas (kabupaten, R ±20 km)**: semua efek pin ikut membesar. Pakai `"pin_min": 0.005`, `"pin_skala": 0.7`,
  `gumpal` ±0,06, **`"riak_skala": 0.25`** (cincin sonar; bawaan 1) dan `rute[].naik` ±0,25 (bawaan 1,4 × tinggi angkat → garis tampak melayang).
- Layar 9:16 sempit ke samping: dua pin yang berjajar timur–barat ditaruh berbaris ke arah dalam (atur `arah`).

## Waktu kata (whisper) & tawa
`siapkan3d.py` menyejajarkan kata pakai faster-whisper dengan teks VO sebagai prompt. Bunyi non-ucapan (mis. `[laughter]` Cartesia)
bisa membuat whisper berhalusinasi ("Terima kasih sudah menonton") sehingga subtitle telat lalu kata dijejalkan di akhir.
Pengaman otomatis: bila < 60% kata cocok, adegan itu diulang tanpa prompt (dicetak `[info] adegan N: kata cocok ...`).
Cek subtitle adegan bertawa di lembar still sebelum render penuh.

## Audio
`python3 audio3d.py <proyek>` = VO + musik + efek; musik pelan (`--musik 0.32`), turun ±15 dB saat narator bicara (`--duck 0.82`) dan TETAP rendah di jeda pendek antarkalimat; efek juga mengalah ke narator (`--efek 0.7`). `--hanya-vo` = **suara narator saja (100%, tanpa backsound/efek)** —
pakai ini kalau user bilang suara tertutup musik. `--tanpa-musik` (efek tetap), `--tanpa-efek` (musik tetap).

## Kartu ilustrasi rekonstruksi 3D (tanpa AI, tanpa hak cipta)
Untuk sejarah/bangunan yang fotonya tidak ada atau tidak bebas: `node render3d.mjs <proyek> --ilustrasi ilustrasi.json`
merender kartu 1520×1120 dari model 3D (`web/model3d.js`) dengan langit, plaza, bayangan, label, penggaris tinggi, dan lencana VS:
```json
[{"keluar": "kartu/k0.png", "suasana": "senja", "objek": [{"jenis": "tugu_pal_putih", "pos": [-5.5,0,0]}, {"jenis": "hologram_golong_gilig", "pos": [6.5,0,0]}],
  "kamera": {"pos": [2,7.5,50], "lihat": [0.5,12.8,0], "fov": 40},
  "penggaris": [{"dari": [11.8,0,0], "ke": [11.8,24.9,0], "gaya": "cyan"}],
  "label": [{"teks": "DULU ±25 M", "pos": [6.5,27.4,0], "gaya": "cyan", "ukuran": 58}], "vs": [760,600]}]
```
Beri `kartu_label: "ILUSTRASI REKONSTRUKSI 3D"`. Tidak memakai kuota Canva.

### Ilustrasi SVG datar untuk polaroid/kartu info
Kalau tidak ada foto asli berlisensi dan kuota Canva tidak boleh dipakai: gambar ilustrasi SVG sendiri per tempat (ciri khas tempat,
suasana sesuai adegan), ubah ke JPG 1200×900 lewat Chromium, pasang di `foto` (polaroid di awal adegan) dan `info[].foto`
(kartu muncul sesudah polaroid keluar). Contoh lengkap: `contoh/borobudur_magelang/ilustrasi_svg/buat_svg.py`. Kredit "ILUSTRASI".
**Jangan biarkan adegan tanpa gambar**: user menilai video tanpa foto membosankan.

## Suara
**Profil bawaan sejak 21-12-2026: `citra_cerita_teman`** (`alat/suara_profil.json`): Cartesia **sonic-3.6**, Citra
(voice id 74546efd-3ac5-4c41-ba59-4756227f429a), speed 1,1, emosi tidak diatur, WAV 44,1 kHz 16-bit, −16 LUFS / puncak −1,5 dB.
Final digenerate **per kalimat**, sunyi awal/akhir dipotong, jeda minimal `?` 0,58 dtk · `.`/`!` 0,45 dtk, lalu tiap baris
**disamakan panjangnya dengan draf** (atempo 0,94–1,18×) → timing video draf tetap berlaku untuk final (tak perlu sinkron ulang).
Draf: suara Gadis (Edge TTS id-ID-GadisNeural, tempo 1,42); di server cloud Edge TTS (WebSocket) tidak lewat proxy → otomatis gTTS
1,32. Panjang draf tersimpan di `vo/_draf_durasi.json`. Storyboard baru: `"jeda_antar_adegan": 0.5` (antar baris 0,5 dtk).
Kunci: `TTS_KUNCI=CARTESIA_API_KEY_TIGA` (nama variabel, bukan nilainya). Cara lama: `TTS_PROFIL=lama`.
Naskah memakai gaya bicara "Cerita Teman" (`taugrafi-skill/references/gaya-bahasa.md`).

Riwayat (cara lama, `TTS_PROFIL=lama`): VO final: Cartesia sonic-3, suara "Citra - Interactive Agent" (alternatif Safira) (`alat/tts.py`, kunci dari `CARTESIA_API_KEY`, jangan ditulis di file).
Angka dieja otomatis, jeda > 0,4 dtk dirapatkan jadi 0,32 dtk (tempo Tau Grafi ±2,6 kata/dtk). gTTS hanya cadangan.
Gaya bercerita/dramatis: `TTS_JEDA=0.5 TTS_JEDA_MAKS=0.7` (jeda dramatis dipertahankan), `CARTESIA_EMOSI=excited`,
`CARTESIA_SPEED=0.86`. Suara laki-laki: `TTS_PROFIL=galang_dokumenter` (Galang; "Andi" sudah dihapus Cartesia, dicek 22-12-2026).
Naskah dramatis: kalimat pendek, pertanyaan retoris ("Tapi tahukah kamu?"), jeda "...", seruan di akhir beat — tetap patuh fakta.

## Gerak kamera otomatis
- Adegan 0: menukik dari ±14× jari-jari wilayah (awan tersibak, HUD ketinggian menghitung mundur) → tiba
  (dentum) → mendekat pelan sambil memiring.
- Adegan kartu: kibas cepat (0,5 dtk) ke sudut baru dari 5 pola (orbit, miring rendah, samping) lalu melayang.
- Adegan peta: ikhtisar + dorong maju pelan → terbang ke tiap pin tepat saat namanya disebut → mundur ke tengah.
- Adegan terakhir: orbit lalu crane naik menjauh di bawah panel follow.
- Hentak zoom kecil di pil, judul, dan pendaratan pin; guncang kamera saat pin mendarat/judul menghantam.

## Batas & lisensi
- Citra Esri World Imagery hanya untuk tampilan gaya Tau Grafi dengan kredit "Citra satelit: Esri";
  untuk lisensi bebas pakai mosaik EOX (CC BY 4.0) dari `tiles.py`.
- Jalan/sungai/kota: **© OpenStreetMap contributors** (ODbL) lewat OpenFreeMap — kredit otomatis tampil saat neon menyala.
- Relief: AWS Terrain Tiles (Mapzen, data terbuka). Musik & efek suara disintesis sendiri (bebas hak cipta).
- Tanpa GPU: SwiftShader di 4 CPU ±1,7 dtk/frame per worker; 3 worker optimal. Memori ±1 GB per worker.
- Teks di layar memakai font proyek (`fonts/`): Playfair Display ExtraBold (judul), Poppins ExtraBold/SemiBold.

## Intro cuplikan + transisi (`intro_cuplikan.py`)
**Jangan dipakai bila adegan aslinya sudah dekat dari awal (mulai sebelum detik ±25)**: penonton melihat potongan yang sama dua kali berurutan. Pakai hanya bila bagian menariknya jauh di belakang, atau pilih potongan lain yang jauh.

Disetujui user sebagai intro bawaan video daftar lokasi: penonton langsung melihat bagian yang paling ditunggu, baru videonya mulai.
Potongan aslinya tetap ada di tempatnya. Blok `"intro"` di `storyboard.json` (diabaikan mesin lain):

```json
"intro": { "adegan": 3, "judul": "MUSIM DURIAN!", "pusat": "1 · MANTENAN",
           "teks": "Lagi musim durian!|Ini lima titik pilihan|di Candimulyo, Magelang." }
```

| Kunci | Bawaan | Arti |
|---|---|---|
| `adegan` | wajib | urutan adegan yang dicuplik di daftar `adegan`, hook = 0 (hook, rute, ikhtisar → 2; hook, duel, rute, ikhtisar → 3). Bukan nomor beat di `struktur-daftar.md`; intro sendiri tidak ditulis di `adegan` maupun `scenes_vo.json`. **Seluruh adegan dipakai**, jadi pilih yang 4–5 detik dan paling ramai: ikhtisar dengan pin berfoto berjatuhan |
| `teks` | wajib | kalimat pembuka, 9–12 kata, sebut momen + jumlah + tempat; `\|` = ganti baris subtitle |
| `judul` | judul adegan sebelumnya | judul untuk bagian sebelum adegan itu |
| `mundur` | 1.6 | mulai sekian detik sebelum adegan, supaya kamera sempat mundur. Pil adegan sebelumnya ikut terlihat; popup, kartu, dan fotonya tidak |
| `transisi` | `lingkaran` | `lingkaran` membesar dari `pusat`, `tutup` mengecil ke `pusat`, `pudar`, `potong` |
| `transisi_detik` | 0.7 | lama transisi; menumpuk dengan awal video, jadi durasinya tidak bertambah |
| `pusat` | tengah layar | nama penanda atau `[x, y]` piksel |
| `warna` | `#ffd23f` | warna cincin |

Urutan: `siapkan3d.py` → `render3d.mjs --still` (menulis `sfx3d.json`) → `render3d.mjs --render utama.mp4 --bisu` →
`intro_cuplikan.py <proyek> utama.mp4 keluar.mp4` (nama tanpa path = di folder proyek). Alat ini membuat VO intro (aturan `tts.py` yang sama: gratis kecuali `VO_FINAL=1`;
dibuat ulang hanya kalau teksnya berubah atau draf naik ke final),
merender cuplikan, menyusun audio utuh (musik tidak terputus di sambungan), membuat transisi + efek suaranya, lalu menyambung.
Uji cepat tanpa render penuh: render 2 detik pertama (`--dari 0 --sampai 2 --bisu`) dan pakai sebagai video utama.
Mengulang hanya sambungannya: tambah `--pakai-cuplikan`. Hasil sudah dikompres untuk dikirim.

- Subtitle intro tidak boleh melintasi pergantian adegan; alat menggeser waktu VO sendiri dan memberi peringatan kalau tidak muat.
- Kalimat intro harus selesai sebelum transisi (jendela ±6 detik → VO maks ±4,8 detik).
- Pin berdempetan di ikhtisar: beri `nama` pada `gelembung` (namanya tampil di bawah foto, label kecil pinnya disembunyikan) dan `"label": false` di `gumpalan` (label besarnya mati).
- Posisi pin di layar: `node render3d.mjs <proyek> --posisi "NAMA PIN" --detik 29.2`.

## Tambahan opsional 25-12-2026 (tanpa kunci ini, video lama sama persis)
- `peta.jalan_luas: {"dekat": 8, "jauh": 7, "jarak": 1800}`: garis jalan putih untuk satu provinsi atau lebih. `dekat`/`jauh` = zoom petak jalan, `jarak` = jangkauan garis dalam meter.
- `peta.area.jangkau: 32` (km, bawaan 4): jangkauan cahaya area menyala; isi ±0,16 × jari-jari wilayah untuk skala provinsi.
- Popup `kilat`, tiap baris: `kanan` (tulisan besar merah) dan `kanan_kecil`, pengganti bintang, mis. harga dan tahunnya.
- Popup `poster` dengan `sinar: false`, `kecil: 99`, `baris: []`: benda berlatar transparan di atas peta, bisa `ketuk: [detik, …]`.
