# Gaya "Peta Diorama" (gaya nomor 7)

Peta satelit tegak dari atas, wilayah bergaris menyala, dan **satu benda miniatur 3D per adegan**. Tenang, bersih, cepat dirender (±1–2 menit).
Polanya dipelajari dari seri "sentra durian" Tau Grafi (`taugrafi-skill/references/seri-sentra-taugrafi.md`); benda, huruf, naskah, dan identitasnya buatan sendiri.
User cukup bilang: **"pakai gaya Peta Diorama"** + topik/daerahnya. Contoh lengkap: `contoh/klaten_durian/`.

Pilih gaya ini untuk: satu daerah dengan 2–4 tempat, daftar lima sentra, profil satu kampung/produk; 50–60 detik. Kalau user mau foto asli, rute, atau panduan panjang → Jelajah Popup / Jalur Kuliner.

## Alur
1. **Riset dulu** (tim riset `taugrafi-skill`). Klaim "nomor satu/terbesar" wajib dicek ke data tahun terbaru.
2. **Naskah 105–135 kata, 6–8 adegan** (tiga pola di `seri-sentra-taugrafi.md`; `cek_naskah.py --jenis daerah`). Suara boleh tetap Cerita Teman.
3. **Batas wilayah asli**: `python3 alat/diorama/batas.py data "Pekalongan" --kec "Doro" --desa "Lolong@Karanganyar" --prov "Jawa Tengah"` (sumber resmi BIG; `--daftar` untuk melihat nama desa) + titik tempat dari OpenStreetMap.
4. **Citra**: `TILES=esri python3 alat/tiles.py tiles z09.jpg 9 …`, lalu z11, z13, z14 untuk daerah yang makin sempit. Warnanya disamakan otomatis.
5. **Benda miniatur**: pakai yang ada atau buat baru (di bawah). Satu benda berbeda untuk tiap adegan, dan **cocok dengan ucapannya**.
6. **VO draf gratis**: `alat/tts.py` → `vo/`.
7. `render_diorama.py storyboard.json cek` sampai 0 temuan → `still` → kirim lembar gambar → `render hasil.mp4 3` → `sampul sampul.png`.
8. User oke → VO final (`VO_FINAL=1`) → `cek` lagi (waktu kata berubah) → render ulang.

Pasang: `pip install opencv-python-headless pycairo pillow numpy faster-whisper`; benda butuh `pip install bpy` di venv terpisah (Blender, ±430 MB).
Huruf di `fonts/`: Abril Fatface (judul), Poppins ExtraBold/Bold/SemiBold, Archivo Black (sampul); semuanya Google Fonts, OFL.

## Storyboard
```json
{ "merek": "@lewatsiniajah", "merek_sampul": "LEWAT SINI AJAH", "kredit": "Citra: Esri · Batas wilayah: BIG", "ekor": 2.2,
  "peta": { "mosaic": ["z09.jpg","z11.jpg","z13.jpg","z14.jpg"],
            "wilayah": {"KLATEN": {"berkas": "data/klaten.geojson", "warna": "emas"}}, "penanda": {"MERAPI": {"lonlat": [110.446,-7.541]}},
            "wajib_ditandai": ["Klaten","Jatinom"] },
  "adegan": [ { "vo": "…", "wav": "vo/0_hook.wav", "kilat": false,
      "kamera": {"dari": {"pusat": "MERAPI", "lebar_km": 230}, "ke": {"pusat": "KLATEN", "lebar_km": 60, "dy": 130}, "lama": 2.3},
      "wilayah": [{"nama": "KLATEN", "warna": "emas", "isi": 0.32, "redup_luar": 0.3, "pemicu": 0}],
      "benda":   [{"gambar": "benda/pohon.png", "di": "MERAPI", "ukuran": 440, "pemicu": "pohon", "alas": "hijau"}],
      "label":   [{"teks": "KEC. JATINOM", "di": "MERAPI", "warna": "ungu", "posisi": "bawah", "pemicu": "Jatinom"}],
      "panah":   [{"dari": "A", "ke": "B", "pemicu": 0.25, "lengkung": -0.2}],
      "judul":   {"teks": "RANDULANANG", "warna": "kuning", "pemicu": "Randulanang"},
      "pil":     [{"teks": "HAMPIR TIAP RUMAH PUNYA POHON", "warna": "hijau", "pemicu": "Hampir"}],
      "teks_bawah": [{"teks": "Namanya *Randulanang*, Jatinom", "pemicu": 0.2}],
      "ajakan":  {"teks": "Tulis pilihanmu di komentar", "pemicu": 5} } ] }
```
- `pemicu`: angka = detik dari awal adegan; teks = saat kata itu diucapkan; `"kata#2"` = kemunculan kedua; `"kata+0.3"` = digeser.
- `di`/`pusat`: nama penanda, nama wilayah, atau `[lon, lat]`. `dx`/`dy` = geseran piksel (untuk kamera: letak pusat di layar).
- `kamera.dari` hanya wajib di adegan 0; adegan berikutnya meneruskan posisi terakhir. Satu gerak per adegan.
- Wilayah yang juga ada di adegan sebelumnya tidak berkedip, hanya berganti warna. `redup_luar` menggelapkan luar wilayah.
- `ikut_zoom: true` pada benda = jarak `dx`/`dy` ikut skala peta (untuk gerombolan benda kecil).
- `*kata*` di teks bawah = kuning. Teks bawah itu **ringkasan 4–7 kata**, bukan salinan ucapan.
- Warna: `biru oranye hijau merah ungu emas tosca pink kuning putih`. Merah untuk "salah/tidak ada".

## Bercerita dengan gambar (WAJIB, permintaan user)
**Tiap kalimat punya satu kejadian di layar**, bukan benda diam. Tulis dulu tabel "kalimat → kejadian" sebelum storyboard. Gambar tidak boleh membantah ucapan
("di satu desa" → semua pohon di dalam batas desa itu, bukan tersebar se-kabupaten).

| Aksi | Kunci | Contoh pakai |
|---|---|---|
| benda jatuh & memantul | benda: `"masuk": "jatuh"`, `tinggi` | durian jatuh dari pohon |
| benda berjalan di peta + jejak putus-putus | benda: `"jalan": {"dari": "TEMPAT" atau [dx,dy], "mulai", "lama", "goyang", "langkah", "lengkung", "bunyi": "motor"}` | motor pindah kecamatan, gunungan diarak |
| benda diganti di tengah adegan | benda: `"sampai": "kata"`, `"keluar": "pop" / "terbang_kiri" / "terbang_kanan"` | bunga → warung, durian hambar → bagus |
| benda membesar saat disebut | benda: `"sorot": "kata"` | tiga pilihan di penutup |
| berhamburan | `"sebar": [{"gambar","di","pemicu","n","ukuran"}]` | gunungan diperebutkan |
| cap menghantam (layar bergetar) | `"cap": [{"teks","di","pemicu","warna","rot","ukuran","sampai"}]` | HAMBAR!, LUDES! |
| balon ucapan / stiker ledakan | cap + `"gaya": "balon"` (`ekor` −1/1) / `"gaya": "ledak"` | "Emang ada?", TUKAR!, REBUTAN! |
| silang / centang | cap: `{"tanda": "silang" / "centang", "di", "pemicu"}` | bukan yang dipotong |
| judul berganti di tengah adegan | `"judul"` boleh daftar: `[{…}, {"teks": "KLATEN!", "pemicu": "Klaten"}]` | tanya dulu, jawab kemudian |
| kilat / kamera tepat di kata | `"kilat": "Klaten"`, `"kamera": {"mulai": "Tahun", …}` | menukik saat jawabannya disebut |
| angka berlari | judul/pil: `"teks": "{n} POHON"`, `"hitung": [0,1000,1.5]`, `"teks_akhir"` | 1.000+, 6.000 paket |
| bintang berkilau, konfeti, abu | `"kilau": [{"di","pemicu","jari"}]`, `"konfeti": ["kata"]`, `"efek": "abu"` + `"abu_pemicu"` | durian bagus, festival, Merapi |

Satu adegan 2–4 aksi, masing-masing tepat di katanya; satu aksi besar pada satu waktu. `jeda` per adegan (detik) memberi napas sesudah aksi: cap di kata terakhir butuh jeda 1,3–1,5 supaya sempat terbaca. `longgar: true` pada benda yang memang sengaja bertumpuk
supaya `cek` tidak menganggapnya tabrakan. `sampai` juga berlaku untuk label.

## Mode gokil: gaya 8 "Kang Duren" dan gaya 9 "Bu Duren"
| Nama | Isi | Contoh |
|---|---|---|
| **Kang Duren** | maskot durian jadi pembawa acara, suara `gokil` | `contoh/pekalongan_durian/` |
| **Bu Duren** | maskot ibu-ibu pasar, dialog dua suara, suara `ibu_pasar` | `contoh/pekalongan_durian/ibu_pasar/` |

**Penilaian user 22-12-2026: "jelek semua".** Jangan dipakai atau ditawarkan sebagai pilihan utama; pakai hanya kalau user menyebut namanya. Permintaan "Peta Diorama" tanpa nama = gaya Klaten (`contoh/klaten_durian/`), tanpa maskot.

Contoh: `contoh/pekalongan_durian/`. **Maskot durian jadi pembawa acara**, mulutnya mengikuti suara, dan tiap kalimat adalah satu lelucon yang bisa dilihat.

| Alat | Tulis di storyboard | Dipakai untuk |
|---|---|---|
| tokoh bicara | benda `"mulut": "benda/maskot_biasa_b.png"` (gambar `_a` = mulut tutup, `_b` = buka) | maskot_biasa, _kaget, _juara, _ngakak |
| gerak lucu | benda `"gerak": "joget" / "lompat" / "getar" / "ngakak"`, `gerak_dari`, `gerak_sampai` | senang, bicara, takut, tertawa |
| tetap di layar | `"layar": [x, y]` (benda, cap, sebar, kilau) sebagai ganti `di` | maskot, teks raksasa |
| teriak | cap `"gaya": "teriak"`, `ukuran` 165–230 | PEKALONGAN?!, 164 RIBU!, SERBUUU! |
| hening lucu | `"kelabu": [["empat+0.15", "Absen"]]` + bunyi `jangkrik` | "cuma… empat." |
| zoom muka / hentakan | `"zoom": [{"pemicu","lama","skala","dx","dy"}]`, `"hentak": ["kata"]` | kaget, kata kunci |
| efek bunyi | `"bunyi": [{"nama","pemicu","keras"}]`: `boing kreek badum jangkrik naik turun teng jeng` | kreek = berhenti mendadak, badum = sesudah lelucon, jeng = menunggu nama juara |

Resep lelucon yang jalan: salah paham → "salah alamat!"; jeda datar → teriak; nama nyata yang absurd; satu kata yang ditanam lalu dipanggil lagi di penutup. Lelucon hanya boleh di atas fakta yang benar, tidak mengolok orang atau daerah, dan **cek dulu apakah ada kejadian duka di tempat itu** (kecelakaan, bencana) supaya leluconnya tidak menyinggung.
Supaya leluconnya kena (hasil pemeriksaan video Pekalongan):
- **Teks bawah jangan membocorkan**: pecah tepat di jeda ("Metiknya bisa sambil…" lalu "rebahan!").
- Lelucon datar butuh hening 1 detik lebih (`jeda` di `gaya.json`), judulnya muncul sekaligus (`"sekaligus": true`), bukan diketik.
- Puncak angka ditahan 2 detik lebih (`jeda` adegan 2,6). Label penting diperbesar (`"skala": 1.7`).
- Urutan gambar harus sesuai sebab-akibat (warga masuk dulu, baru "offside"). Benda berhamburan jangan menutupi muka atau menimpa orang.
- Pil bisa berganti di tempat yang sama (`sampai` + `y`); `cermin` membalik gambar; `suasana: 1` memberi latar kebun pelan supaya jeda tidak terdengar putus; teks bawah y 1540, `teks_ukuran` 47.
Naskahnya boleh melanggar batas "Cerita Teman" (tanda seru, kalimat pendek).

**Suara gokil gratis**: `alat/vo_lokal.py` (VoxCPM2, Apache-2.0, dihitung di mesin sendiri, tanpa kuota Cartesia). Gaya ditulis per kalimat di `gaya.json` ("whispering a secret", "battle cry", "flat deadpan referee"); `nada` untuk suara cempreng; `jeda` untuk waktu komedi. Suara yang ada: `gokil` (laki-laki, food vlogger heboh), `ibu_pasar` (ibu-ibu pasar yang cerewet, `--suara ibu_pasar`). Karakter baru: `--suara nama --rancang "deskripsi"`.

**Tanda baca = cara bicara** (koreksi user 22-12-2026, dijaga otomatis oleh `vo_lokal.py`):
| Tulis | Diucapkan |
|---|---|
| `sambil… rebahan` | "sambiiiiil rebahan": katanya ditarik lalu **langsung nyambung**. Bukan ditarik lalu berhenti |
| koma | jeda pendek (paling lama ±0,25 dtk) |
| titik, tanya, seru | kalimat baru; lamanya diatur `jeda`. Kalau memang mau hening lucu, akhiri kalimatnya di situ |
| tanpa tanda baca | tidak boleh berhenti; hening yang muncul dipotong |

**Dialog**: `"suara": ["", "gokil", "", ""]` di `gaya.json` memberi suara berbeda per kalimat; di storyboard, `"mulut_saat": [["Bu", "Lho"]]` membuat tokoh hanya membuka mulut di gilirannya.
Lama tarikan diatur `tahan` (bawaan 0,62 dtk; 0,85 untuk yang jadi lelucon). Tarik kata yang berakhir vokal dan aman ("itu…", "juga…"), jangan nama tempat. Jangan render dan membuat suara bersamaan (memori 16 GB habis).
Kata yang mudah salah dengar diganti (misalnya "metiknya" pernah terdengar "matinya" → "ambil duriannya"). Nama tempat diberi pengantar: "Di Desa Rogoselo".

## Jangan jadi salinan
Pola boleh sama, tetapi kalimat, judul penutup, warna wilayah, susunan sampul, dan letak tanda air dibuat berbeda dari video yang ditiru. Sebut "durian" (topiknya) di judul dan suara dalam 2 detik pertama.

## Ukuran baku (1080×1920, 30 fps)
Judul y 340, 24 huruf/dtk · pil y 456, lalu +104 · benda utama 500–720 px, pendamping 290–390 px (±360 px bila tiga pilihan sekaligus) di y ±1050 · teks bawah y 1535 (`teks_y`) · muncul memantul 0,45 dtk, lewat 12% ·
benda mengambang ±6 px tiap 3,7 dtk · kilat putih 0,27 dtk maksimal 2 kali (sesudah hook, sebelum penutup) · tanpa musik, hanya pop, desir, ketikan pelan · −14 LUFS.
Lebar peta: provinsi 170–300 km, kabupaten 55–90 km, kecamatan 15–23 km, desa 4,5–8 km supaya bendanya besar di layar HP.

**Suara**: gokil dan gratis = `vo_lokal.py` (lihat Mode gokil); kalem laki-laki = `TTS_PROFIL=galang_dokumenter`, perempuan = bawaan (Citra). Semangat per adegan ditulis di `emosi.json`. Kalimat di bawah 2,1 kata/detik dikencangkan dengan ffmpeg `atempo` 1,04–1,11 dari berkas yang ada, jangan dibuat ulang.
**Klaim juara**: kalau peringkatnya sudah lewat, tahunnya wajib diucapkan dan ditulis ("Tahun 2022", stiker DATA 2022).

## Benda miniatur (`alat/diorama/miniatur.py`, `benda_*.py`)
`env/bin/python miniatur.py benda --ukuran 900 --sampel 96 [nama …]` → PNG transparan, 1–4 menit per benda (uji dulu dengan `--ukuran 420 --sampel 24`, ±10 detik). PNG jadinya ada di `alat/diorama/benda/`, tinggal disalin ke proyek. Sudah ada: `durian`, `durian_satu`, `durian_bagus`, `durian_hambar`, `paket`, `pohon`,
`gunung`, `bunga`, `rumah_kecil`, `warga`, `gunungan_diarak`, `rumah` (rumah Jawa dengan halaman penuh durian), `warung`, `gunungan`, `motor_keranjang`, `piala` (piala emas berisi durian). Lucu: `maskot_*` (4 pose × mulut tutup/buka), `ibu_*` (ibu-ibu pasar, 6 pose: biasa, kaget, ngomel, ngakak, kacamata, juara), `kethek` (monyet), `rebahan` (memetik sambil tiduran), `gunungan_ludes` (tukar dengan `gunungan`), `kain_batik`, `pohon_kecele` (empat pohon kesepian), `pikap_durian`.
Benda baru: fungsi ber-`@benda("nama")` di `benda_alam.py`, `benda_bangunan.py`, `benda_festival.py`, atau berkas `benda_*.py` baru (tambahkan ke baris impor di `miniatur.py`) memakai `kotak`, `batang`, `bahan`, `durian`, `salin`; cahaya dan kameranya sama untuk semua benda.
Harus terbaca di lebar 280 px: sedikit bentuk besar, siluet jelas, warna hangat. Tanpa tulisan, merek, atau bendera.

## Sampul
Blok `"sampul"`: `kamera`, `wilayah`, `judul` (dua baris: putih, lalu kuning), `pin`, `benda`. Baris 1 = kejutannya, baris 2 = tempatnya, **nama daerah harus ada** ("1.000+ POHON DURIAN / DI 1 DESA KLATEN!"). Bendanya jangan sama dengan sampul yang ditiru. `stiker`: `[{"teks": "DATA|2022", "x", "y", "ukuran", "warna"}]` untuk tahun data.
Semua yang penting di y 240–1680 supaya aman dipotong 3:4 di grid.

## Yang dijaga pemeriksa (`cek`)
Label menabrak benda/label/teks, unsur keluar layar, layar tanpa hal baru > 2,2 detik sesudah kamera berhenti, tempat di `wajib_ditandai` yang disebut tetapi tidak ditandai.
