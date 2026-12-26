# Resep gaya "Jelajah Menyala" (gaya 11, `jelajah_menyala`): GAYA UTAMA

Gaya video **7 Titik Durian Wonogiri** (dinilai 10 oleh user, 24-12-2026: "perlu dijadikan utama"). **Pakai ini untuk semua video daftar tempat di satu kabupaten atau kota**
(durian, kuliner, wisata, pasar, oleh-oleh) kalau user tidak menyebut gaya lain. Contoh: `contoh/wonogiri_durian/` (7 titik, jarak jauh) dan `contoh/karanganyar_durian/pendek/` (18 titik, 6 kecamatan; **versi pendek**, bukan folder induknya).
Turunan Jelajah Popup: aturan foto, popup, dan kamera di `resep-jelajah-popup.md` tetap berlaku; yang di bawah ini menang bila berbeda.

> **Berkas ini di-rollback ke keadaan 25-12-2026, saat Karanganyar disetujui** (permintaan user 26-12-2026: "patokannya Wonogiri dan Karanganyar aja"). Sesudah itu tiap komentar user dijadikan aturan untuk semua video; aturannya membengkak 3 kali lipat dan hasilnya jadi kaku (Malang, Madiun, Semarang draf 1). Jangan diulang:
> - Komentar untuk satu video = perbaikan **video itu saja**. Jadi aturan umum hanya kalau user bilang berlaku untuk semua video.
> - Ide atau teknik baru yang bagus tidak dimasukkan ke gaya ini. Usulkan sebagai **gaya baru** di `daftar-gaya.md`.
> - `contoh/malang_durian/`, `contoh/madiun_durian/`, dan `contoh/semarang_durian/` bukan patokan.

## Yang membuat dua video itu bagus
Isi tiap tempat **sengaja tidak sama**. Urutan aslinya:

| Wonogiri | Isi | Karanganyar | Isi |
|---|---|---|---|
| Orchard | foto penuh, foto penuh, kartu | Mbah Imam | foto penuh, kartu |
| Bu Ida | foto penuh, kartu, foto penuh | Barokah | kartu, foto lebar |
| Nung Durian, Bolo Duren | foto penuh, kartu lama (5–6 detik) | Gemblong 357 | kartu saja, tanpa foto |
| Dim Dim | polaroid, foto lebar, kartu | Pak Parno | foto penuh, foto penuh, kartu |
| Pogog | polaroid, kartu, durian runtuh | Ndeso Buah | foto penuh, kartu |
| Durian jatuh | polaroid, durian runtuh, foto lebar | Tamansari | kartu lama (4,5 detik), foto penuh |
| Rekor 10 kilo | polaroid, polaroid | Pak Narto | polaroid, foto penuh, kartu |
| Gibran | foto penuh, kartu | | |

- **Foto asli dari tempatnya** hampir di setiap tempat: kiriman user (foto **dan** bingkai videonya), lalu foto artikel media dengan kredit. Daerah tanpa data: minta dulu ke user.
- **Garis rute menyambung** dari tempat pertama sampai terakhir.
- **Benda buatan (3D/AI) hanya di pembuka dan hook.** Di tempat jualan yang tampil tempat aslinya.
- **Durian runtuh** (`hujan`, `belakang=True`) di kata yang cocok. Kalau video dipendekkan, cek efeknya tidak ikut terbuang.
- **Narasi punya satu benang merah**, caranya bebas: Wonogiri mencari satu dusun, Karanganyar menjodohkan lapak dengan tipe orang ("buat yang mager …", "yang mau hemat …"). Tiap tempat satu hal yang cuma ada di sana, kalimatnya saling menyambung (8–9 kata).

## Jangan mengarang: empat berkas yang wajib dibuka (permintaan user, 24-12-2026)
"Setiap detail harus tertulis jelas, biar hasilnya ke depan tidak halu." Nilai apa pun (ukuran, warna, posisi, detik, angka) diambil dari berkas ini, **bukan dari ingatan**:
1. **`references/spek-jelajah-menyala.md`**: semua nilai desain (huruf, warna hex, posisi px, animasi, peta, kamera, bunyi, encode) lengkap dengan berkas dan baris kodenya.
2. **`contoh/wonogiri_durian/RINCIAN.md`**: isi video Wonogiri detik demi detik, dibuat otomatis dari berkas yang dibaca mesin (`alat/rinci_video.py`).
3. **`fakta.json`** di tiap proyek (`alat/fakta_maps.py durian.txt fakta.json`): satu-satunya sumber bintang, ulasan, jam, alamat, koordinat. Fakta dari riset sendiri ditambahkan dengan `"sumber"` dan `"dibaca"`; titik yang tidak pasti `"perkiraan": true`.
4. **`alat/cek_gaya.py <proyek> --deskripsi …`**: wajib **0 SALAH** sebelum render penuh. Alat ini membandingkan setelan dengan contoh dan setiap angka di kartu dengan `fakta.json`. Kalau SALAH, betulkan datanya, jangan alatnya.

Yang tidak ada di data = tidak ditulis. Jam kosong → "Tanya jam dulu". Rating kosong → tanpa bintang. Tidak ada foto → kartu tanpa foto, jangan memakai foto tempat lain.

## Catatan = standar minimal, videonya boleh makin bagus (permintaan user, 24-12-2026: "kalau makin bagus saya suka")
| Harus persis catatan | Bebas dibuat lebih bagus di setiap video |
|---|---|
| fakta: bintang, ulasan, jam, harga, alamat, letak titik | benda dan lelucon hook (bakso, durian diketuk; jangan diulang terus) |
| ciri gaya di bawah ini, huruf, keterbacaan, tidak buram | warna sinar poster, kalimat stiker, susunan foto, sudut kamera |
| urutan: poster + peta menyala, hook, rute, tempat, titik paling unik, tim | |

- Ide baru boleh, tidak wajib. Beri tahu user apa yang baru, dan kirim cuplikannya dulu kalau perubahannya besar.
- Setelan mesin yang sengaja diubah ditulis di storyboard `"3d": {"peningkatan": ["nama_kunci"]}`; pengecek melaporkannya sebagai AWAS, bukan SALAH. Fakta tidak punya pengecualian.
- Pujian dan kritik dicatat di `README.md` contoh videonya, bukan ditambahkan ke resep ini.

## Ciri yang tidak boleh hilang
1. **Detik 0 = poster raksasa** huruf kartun 3D ("7 TITIK / DURIAN / DI WONOGIRI!") di atas sinar warna, langsung terisi di frame pertama (jadi sampul otomatis). **Tampil penuh cuma ±1 detik**, lalu mengecil ke atas (`"kecil": 1.7`).
   **Pin pertama menancap paling lambat detik 2**, lalu beruntun tiap ±0,12 detik sampai nama daerahnya selesai disebut. Kamera pembuka sudah di tengah kabupaten sejak frame 0, supaya pin pertama jatuh di layar, bukan di pinggir. (Kata user 24-12-2026: "pemirsa saya itu suka efek langsung pas pin nancap2"; Wonogiri masih memakai waktu lama, jangan ditiru bagian ini.)
   Karena bunyi pinnya rapat, jalankan `contoh/karanganyar_durian/kecilkan.py` di folder proyek sebelum `audio3d.py`: pin pertama tetap keras, sisanya dikecilkan supaya kalimat pertama jelas (tanpa ini "Karanganyar" terdengar "karangannya").
2. **Peta menyala**: garis batas kabupaten digambar, isinya keemasan, luarnya meredup. Pin jatuh per jenis sesuai ucapan, dan **tiap kecamatan menyala dengan warnanya sendiri** (warna pin, kartu, pil = warna kecamatan).
   Menyala lagi saat kamera berangkat ke sana, dan semuanya di penutup.
3. **Stiker berpanah** ke titik yang paling bikin penasaran ("PALING UNIK!", "KOK GEMBLONG?").
4. **Hook** dibuka lingkaran: satu benda besar yang menggugah atau lucu, bergaris putih di atas sinar warna (mangkok bakso, durian diketuk), hurufnya muncul pas katanya diucapkan, lalu **layar terbelah** ke peta. **Gambar bendanya maksimal 4 detik** (`iris` ≤ 4): 8 detik ditolak user ("kelamaan"). Caranya pendekkan kalimatnya, bukan cepatkan suaranya.
5. **Huruf kartun 3D di mana-mana** (`"huruf": "komik"`). Stiker bintang ledakan dilarang ("jelek banget kuno lawas").
6. **Kartu tiap tempat** berisi data Google Maps: bintang, jumlah ulasan, jam, foto asli. Foto selayar bergerak 3D (`kedalaman.py`).
7. Rute kuning mengikuti jalan asli, kamera makin tinggi kalau makin jauh, tidak ada gambar buram.
8. Penutup: tiga kartu "KAMU TIM MANA?", lalu peta lengkap yang **sama letaknya** dengan pembuka, ditahan ±3 detik supaya bisa di-screenshot.
9. **Tanda air tipis `@lewatsiniajah` yang berpindah tiap 7 detik** (`alat/tanda_air.py --proyek proyek3d.json`, supaya tidak menimpa tulisan; permintaan user 24-12-2026).
10. Kirim sekalian **thumbnail** (`alat/sangar/sampul.mjs`) dan **deskripsi**.

## Blok `"3d"`
```json
"3d": {"acuan": "jelajah_menyala", "bangunan_pusat": [lon, lat titik terakhir], "mendarat_t": detik_mendarat}
```
Ditambah `peta.area` (batas kecamatan), `peta.rinci` (maks **12** petak), `peta.wilayah` (batas kabupaten). Rinciannya di `mesin-3d.md` → "Area menyala".

## Bahan yang diminta ke user (minta dulu, jangan dipaksa)
Data Google Maps tiap tempat (nama, rating, jumlah ulasan, jam, alamat, koordinat, beberapa ulasan) + foto/video dalam zip. Kalau user bilang tidak ada: riset sendiri, pakai foto artikel media dengan kredit, titik yang tidak pasti ditulis "Titik perkiraan".
Nomor telepon tidak tampil di video (nomor usaha boleh di deskripsi, tidak disimpan di repo); yang tercetak di spanduk ditutup (`siapfoto.py`). Foto pengulas perlu izin sebelum diunggah: ingatkan user.

## Beda dari dua patokan
Kalimat pembuka Wonogiri dan Karanganyar jangan disalin: user kemudian meminta **pembuka beda tiap video** (bukan "Aku sudah petakan …") dan **tidak menahan info** (bukan "jawabannya di titik terakhir"). Bank pembuka: `taugrafi-skill/references/gaya-bahasa.md`. Titik paling unik tetap boleh ditaruh terakhir, asal namanya tidak disembunyikan. Gemblong 357 di Karanganyar itu olahan; video baru hanya memuat penjual buahnya. Aturan umum lain: `selera-user.md`.

## Susunan naskah (Wonogiri 394 kata, 2 menit 51 detik)
| Adegan | Isi | Contoh dari Wonogiri |
|---|---|---|
| ikhtisar (6–8 dtk) | kalimat baru tiap video; nama daerah tetap disebut selagi pinnya jatuh | |
| hook (±7 dtk: benda ≤ 4 dtk + peta ±3 dtk) | satu kebiasaan lucu atau kontras sekali ucap, lalu ajakan santai (±15 kata) | "Wonogiri itu ibu kotanya mi ayam bakso. Tapi ada satu dusun …" |
| rute | dari kota terdekat, sebutkan jalannya | Solo → Sukoharjo → sisi utara |
| tempat, dari yang terdekat | satu ciri khas per tempat dari ulasan/berita, bukan pujian umum | "kalau mentah, difoto saja, bisa diganti" |
| titik terakhir (1–3 adegan) | yang paling unik atau angka paling besar | Dusun Pogog: jatuh sendiri, 10 kilo |
| dompet dan/atau tips | harga **dengan waktunya**; cek buka, tunai, sepakati harga | |
| penutup | "kamu tim …, …, atau …?" + simpan + video berikutnya | |
| sumber (pilihan, 6 dtk) | kartu `bukti` + ajakan follow bersuara, disetujui user untuk Semarang 26-12-2026 | "Ratingnya bukan ngarang ya, semua dari ulasan asli di Google Maps. Follow, biar kota berikutnya nggak kelewat!" |

**Kartu follow memakai foto profil asli akun**: `3d.logo_akun: true` (permintaan user 26-12-2026; tanpa itu masih bulatan bertulis "LSA"). Kartu `bukti`: `logo: "gmaps"` supaya ikon Google Maps-nya tampil; `angka` = jumlah ulasan semua tempat yang ratingnya tampil (`cek_gaya.py` menghitung ulang), hanya dipakai kalau rating, jam, dan kata pembelinya memang dari Google Maps. Contoh jadi: `contoh/semarang_durian/buat_storyboard.py` bagian "sumber data".

**Lebih dari 8 titik = versi pendek ±2 menit (maksimal 2 menit 13 detik)**, permintaan user 24-12-2026 ("kepanjangan … nunjukin 7–8 saja, selebihnya di list aja"). Contoh jadi: `contoh/karanganyar_durian/pendek/` (18 titik, 268 kata, 13 adegan, 122 detik).
- **7–8 tempat dijelaskan**. Pilih yang: dipakai tiga kartu TIM di penutup, dijanjikan di pembuka ("gemblong"), punya cerita lucu/unik dari ulasan, fotonya bagus, dan tersebar di beberapa kecamatan.
- **Sisanya di papan daftar** (popup `kilat`, judul adegan "SCREENSHOT INI!") tepat **sebelum titik terakhir** seperti Karanganyar, atau sesudahnya. Garis rutenya tetap menyambung. Baris menancap tiap 0,28 detik, papan lengkap ditahan minimal 3 detik. 11 baris muat: `"tinggi_baris": 76, "y": 968`. Sisanya cuma 1–2 tempat: gabungkan ke adegan tetangganya, tanpa papan.
- **Nomor pin = nomor di papan = nomor di deskripsi**: yang dijelaskan 1–6, yang di papan 7–17, titik terakhir 18. Jadi peta penutup dan papan bisa di-screenshot berpasangan.
- Kalimat adegan yang dipertahankan jangan diubah supaya rekaman suara dan sebagian gambarnya bisa dipakai lagi; kalimat baru cukup untuk papan daftar dan sambungan yang berubah ("Masih satu desa" → "Naik ke Mojogedang").
- Kamera papan: `naik_turun()` (jarak berubah logaritmik) dari titik terakhir yang dijelaskan ke 58 km, lalu turun ke titik penutup.
Versi panjang (semua tempat punya adegan, 2–3 lapak digabung lewat `pindah()`) hanya kalau user meminta; di peta pembuka gelembung foto selalu diberi nama kecamatan + jumlah titik.
Setiap klaim dicocokkan dulu ke ulasan/berita; harga lebih tua dari 12 bulan tidak diucapkan tanpa tahunnya; ulasan jelek dijadikan tips halus, bukan menjelekkan usahanya.

## Langkah
1. Sedikit titik: salin `contoh/wonogiri_durian/`. Banyak titik: `buat_storyboard.py` dari `contoh/karanganyar_durian/pendek/`, alat pendukungnya (`siapfoto`, `laju`, `kecilkan`, `tuntas`, `unduh_citra`, `sampul.json`) dari folder induknya. Ganti titik `S1`, nama, warna kecamatan, naskah `scenes_vo.json`.
   **Waktu pembuka selalu dari Karanganyar pendek** (`kecil` 1.7), dan hapus `waktu_lama` serta `pembuka_lama` dari blok `"3d"`: itu hanya untuk dua video lama, dan mematikan pemeriksaan pin yang telat jatuh. Tulis `"acuan": "jelajah_menyala"`.
2. `alat/ambil_kecamatan.py` → `data/kec.geojson`, gabungannya → `data/kab.json`; cek semua titik ada di kecamatan yang benar. Rute per ruas dari OSRM: `alat/rute_ruas.py a-b b-c` (titik dari `titik.json`). Citra: `unduh_citra.sh`.
3. Foto: lihat semuanya (`alat/nilai_foto.py <folder>` membuat lembar bernomor), pilih, potong (`siapfoto.py`), lalu `kedalaman.py` untuk foto selayar. Gambar benda untuk hook: cari di koleksi dulu (`alat/cari_stiker.py`), kalau tidak ada baru AI + `stiker_potong.py`.
4. Suara draf gratis (`tts.py`), lalu `siapkan3d.py` → susun ulang storyboard dengan waktu kata terukur → `siapkan3d.py`.
5. Cek: `laju.py` (≤ 1,6 layar/detik, ≤ 45°/detik; yang tertutup foto boleh lebih), kartu tampil ±3 detik dan satu-dua tempat 4,5–6 detik (jangan di bawah 2), lalu gambar diam di **semua** adegan. Yang sering salah: stiker menimpa label/pil, pin tertutup judul.
6. **`cek_gaya.py` sampai 0 SALAH**, lihat tabel PATOKAN di keluarannya (video ini dibanding Wonogiri dan Karanganyar), lalu render bertahap **3 pekerja** (`render_bertahap.sh . utama1.mp4 11 3`; ±3,6 GB per pekerja sejak salinan tekstur dibuang, 24-12-2026; di mesin 16 GB jangan 4). Kirim potongan intro lebih dulu kalau gayanya baru.
7. `selesai.sh` (Wonogiri) atau `tuntas.sh` (Karanganyar): suara, tanda air, versi ringan.
8. Sesudah user bilang oke: VO final Siti atau Citra sekali buat, waktu diukur ulang, render ulang.
