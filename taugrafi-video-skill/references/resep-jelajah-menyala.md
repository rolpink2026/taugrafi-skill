# Resep gaya "Jelajah Menyala" (gaya 11, `jelajah_menyala`): GAYA UTAMA

Gaya video **7 Titik Durian Wonogiri** (dinilai 10 oleh user, 24-12-2026: "perlu dijadikan utama"). **Pakai ini untuk semua video daftar tempat di satu kabupaten atau kota**
(durian, kuliner, wisata, pasar, oleh-oleh) kalau user tidak menyebut gaya lain. Contoh: `contoh/wonogiri_durian/` (7 titik, jarak jauh) dan `contoh/karanganyar_durian/` (18 titik, 6 kecamatan).
Turunan Jelajah Popup: aturan foto, popup, dan kamera di `resep-jelajah-popup.md` tetap berlaku; yang di bawah ini menang bila berbeda.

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
| urutan: poster + peta menyala, hook, rute, tempat, jawaban, tim | satu kejutan visual baru per video yang cocok dengan ceritanya |

- Minimal **satu ide baru** per video, dan beri tahu user apa yang baru. Kirim cuplikannya dulu kalau perubahannya besar.
- Setelan mesin yang sengaja diubah ditulis di storyboard `"3d": {"peningkatan": ["nama_kunci"]}`; pengecek melaporkannya sebagai AWAS, bukan SALAH. Fakta tidak punya pengecualian.
- **Kalau user memuji, catat jadi standar baru**: tambahkan ke resep ini, `spek-menyala/`, dan contohnya. Kalau user menolak, catat juga sebagai larangan. Jadi catatannya selalu ikut naik.

## Ciri yang tidak boleh hilang
1. **Detik 0 = poster raksasa** huruf kartun 3D ("7 TITIK / DURIAN / DI WONOGIRI!") di atas sinar warna, langsung terisi di frame pertama (jadi sampul otomatis). **Tampil penuh cuma ±1 detik**, lalu mengecil ke atas (`"kecil": 1.7`).
   **Pin pertama menancap paling lambat detik 2**, lalu beruntun tiap ±0,12 detik sampai nama daerahnya selesai disebut. Kamera pembuka sudah di tengah kabupaten sejak frame 0, supaya pin pertama jatuh di layar, bukan di pinggir. (Kata user 24-12-2026: "pemirsa saya itu suka efek langsung pas pin nancap2"; Wonogiri masih memakai waktu lama, jangan ditiru bagian ini.)
   Karena bunyi pinnya rapat, jalankan `contoh/karanganyar_durian/kecilkan.py` di folder proyek sebelum `audio3d.py`: pin pertama tetap keras, sisanya dikecilkan supaya kalimat pertama jelas (tanpa ini "Karanganyar" terdengar "karangannya").
2. **Peta menyala**: garis batas kabupaten digambar, isinya keemasan, luarnya meredup. Pin jatuh per jenis sesuai ucapan, dan **tiap kecamatan menyala dengan warnanya sendiri** (warna pin, kartu, pil = warna kecamatan).
   Menyala lagi saat kamera berangkat ke sana, dan semuanya di penutup.
3. **Stiker berpanah** ke titik yang paling bikin penasaran ("PALING UNIK!", "KOK GEMBLONG?").
4. **Hook** dibuka lingkaran: satu benda besar yang menggugah atau lucu, bergaris putih di atas sinar warna (mangkok bakso, durian diketuk), hurufnya muncul pas katanya diucapkan, lalu **layar terbelah** ke peta. Jawabannya **jangan ditahan** ("jawabannya di titik terakhir" dilarang sejak 25-12-2026, lihat Susunan naskah). **Gambar bendanya maksimal 4 detik** (`iris` ≤ 4): 8 detik ditolak user ("kelamaan"). Caranya pendekkan kalimatnya, bukan cepatkan suaranya.
5. **Huruf kartun 3D di mana-mana** (`"huruf": "komik"`). Stiker bintang ledakan dilarang ("jelek banget kuno lawas").
6. **Kartu tiap tempat** berisi data Google Maps: bintang, jumlah ulasan, jam, foto asli. Foto selayar bergerak 3D (`kedalaman.py`), **tapi hanya bumbu**: ≤ 20% durasi, ≤ 6 detik berturut-turut, ≤ 2 per tempat, dan kartu bintang selalu di atas **peta**, bukan di atas foto (`selera-user.md` bagian 1).
7. Rute kuning mengikuti jalan asli, kamera makin tinggi kalau makin jauh, tidak ada gambar buram.
8. Penutup: tiga kartu "KAMU TIM MANA?", lalu peta lengkap yang **sama letaknya** dengan pembuka, ditahan ±3 detik supaya bisa di-screenshot.
9. **Tanda air tipis `@lewatsiniajah` yang berpindah tiap 7 detik** (`alat/tanda_air.py`, dipasang saat encode akhir; permintaan user 24-12-2026). **Selalu pakai `--proyek proyek3d.json`**: tempatnya dipilih yang tidak menimpa kartu, papan daftar, stiker, pil, dan judul. Tanpa itu tanda airnya pernah menimpa papan yang mau di-screenshot. Cek jadwalnya dengan `--laporan`.
10. Kirim sekalian **thumbnail** (`alat/sangar/sampul.mjs`) dan **deskripsi**.

## Blok `"3d"`
```json
"3d": {"acuan": "jelajah_menyala", "bangunan_pusat": [lon, lat titik terakhir], "mendarat_t": detik_mendarat}
```
Ditambah `peta.area` (batas kecamatan), `peta.rinci` (maks **12** petak), `peta.wilayah` (batas kabupaten). Rinciannya di `mesin-3d.md` → "Area menyala".

## Bahan yang diminta ke user (kalau ada, jangan dipaksa)
Data Google Maps tiap tempat (nama, rating, jumlah ulasan, jam, alamat, koordinat, beberapa ulasan) + foto/video dalam zip. Tanpa itu: riset sendiri, titik yang tidak pasti ditulis "Titik perkiraan".
Nomor telepon tidak pernah dipakai; yang tercetak di spanduk ditutup (`siapfoto.py`). Foto pengulas perlu izin sebelum diunggah: ingatkan user.

## Pembuka dan ajakan (permintaan user 25-12-2026)
> "jangan titik terakhir gitu ajakan biar stay-nya, malah dikira nyuruh, dikira pelit info, cukup ikutin yuk atau apalah … tiap intro juga yang dinamis aja jangan kok sudah aku petakan, sudah aku petakan, pakai kalimat creative yang jadi beda video bisa beda intro."
- **Tidak ada dua video dengan pembuka sejenis berurutan.** `cek_gaya.py` menolak "Aku sudah petakan" dan tiga kata pertama yang sama dengan contoh lama.
- **Jangan menahan info**: tanpa "jawabannya di titik terakhir", "tonton sampai habis", "jangan di-skip". Ajakannya santai, dan jawaban hook langsung dikasih di adegan berikutnya.
- Yang tetap: poster besar di detik 0, pin pertama paling lambat detik 2, benda hook ≤ 4 detik.
- Video sebelum tanggal ini memakai `"pembuka_lama": true` di blok `"3d"` supaya pemeriksa tidak menolaknya.

## Susunan naskah (±400–430 kata, ±2 menit 50 detik)
| Adegan | Isi | Contoh Wonogiri |
|---|---|---|
| ikhtisar (6–8 dtk) | **kalimat baru tiap video**, bukan "Aku sudah petakan …"; pin dan nama daerah tetap ikut disebut | pilih jenis yang belum dipakai dari bank pembuka di `taugrafi-skill/references/gaya-bahasa.md` |
| hook (±7 dtk: benda ≤ 4 dtk + peta ±3 dtk) | satu kebiasaan lucu/kontras sekali ucap, lalu ajakan santai ("ikutin yuk", "gas, kita keliling"), ±15 kata | "Suka ngetuk durian, padahal nggak paham bunyinya? Sama! Ikutin yuk, kita tanya penjualnya." |
| rute | dari kota terdekat, sebutkan jalannya | Solo → Sukoharjo → sisi utara |
| tempat, dari yang terdekat | satu ciri khas per tempat dari ulasan/berita, bukan pujian umum | "kalau mentah, difoto saja, bisa diganti" |
| titik terakhir (1–3 adegan) | yang paling unik atau angka paling besar, tanpa dijanjikan dulu di awal | Dusun Pogog: jatuh sendiri, 10 kilo |
| dompet dan/atau tips | harga **dengan waktunya**; cek buka, tunai, sepakati harga | |
| penutup | "kamu tim …, …, atau …?" + simpan + video berikutnya | |

**Lebih dari 8 titik = versi pendek ±2 menit (maksimal 2 menit 13 detik)**, permintaan user 24-12-2026 ("kepanjangan … nunjukin 7–8 saja, selebihnya di list aja"; sedang dicoba di Karanganyar). Contoh jadi: `contoh/karanganyar_durian/pendek/` (18 titik, 268 kata, 13 adegan, 122 detik).
- **7–8 tempat dijelaskan**. Pilih yang: dipakai tiga kartu TIM di penutup, dijanjikan di pembuka ("gemblong"), punya cerita lucu/unik dari ulasan, fotonya bagus, dan tersebar di beberapa kecamatan.
- **Sisanya di papan daftar** (popup `kilat`, judul adegan "SCREENSHOT INI!") tepat **sebelum titik terakhir**. Baris menancap tiap 0,28 detik, papan lengkap ditahan minimal 3 detik. 11 baris muat: `"tinggi_baris": 76, "y": 968`.
- **Boleh dua papan** (permintaan user 25-12-2026: "tiap list max berapa gitu jadi tampil 2x gak masalah, dipetakan berdasarkan apa gitu"). Bagi menurut hal yang **berguna buat penonton**, mis. "TINGGAL MAMPIR" (pinggir jalan besar) dan "CHAT DULU YA" (perumahan, kebun, dusun), masing-masing ±3–6 baris, satu adegan satu papan, `tinggi_baris` 104–112. Contoh: `contoh/malang_durian/`.
- **Penjual durian = yang jual buahnya** (permintaan user 25-12-2026: "bukan toko es durian tapi memang penjual durian"). Keluarkan toko es teler, olahan beku, penjual bibit, dan yang kategori Maps-nya kafe tanpa bukti jual buah, walaupun ada di data kiriman; beri tahu user apa saja yang keluar dan kenapa. Rating di bawah 3 juga jangan direkomendasikan.
- **Daerah tanpa data Google Maps dari user**: jangan menunggu. Pakai varian data (`3d.jenis_isi: "kalender"`), satu pin per desa, chip "Titik perkiraan" di kartu, benda 3D di tiap tempat, dan ucapkan apa adanya mana yang belum terbukti musim ini ("kabar terakhirnya …, cek dulu"). Contoh: `contoh/madiun_durian/`.
- **Cerita terkuat jadi pembuka walau bukan tempat belinya** (pohon berpenangkal petir): contoh `contoh/semarang_durian/`.
- **Varian data/kalender satu provinsi** (`3d.jenis_isi: "kalender"`): bukan daftar lapak, tetapi 6–7 kabupaten dengan satu benda 3D lucu di atas petanya, kartu musim + harga (dengan tahun), dan papan kalender untuk di-screenshot. Contoh dan setelan skala provinsi: `contoh/raja_durian_jatim/README.md`. Tiap tulisan berangka wajib punya tautan di `fakta.json`.
- **Nomor pin = nomor di papan = nomor di deskripsi**: yang dijelaskan 1–6, yang di papan 7–17, titik terakhir 18. Jadi peta penutup dan papan bisa di-screenshot berpasangan.
- Kalimat adegan yang dipertahankan jangan diubah supaya rekaman suara dan sebagian gambarnya bisa dipakai lagi; kalimat baru cukup untuk papan daftar dan sambungan yang berubah ("Masih satu desa" → "Naik ke Mojogedang").
- Kamera papan: `naik_turun()` (jarak berubah logaritmik) dari titik terakhir yang dijelaskan ke 58 km, lalu turun ke titik penutup.
Versi panjang (semua tempat punya adegan, 2–3 lapak digabung lewat `pindah()`) hanya kalau user meminta; di peta pembuka gelembung foto selalu diberi nama kecamatan + jumlah titik.
Setiap klaim dicocokkan dulu ke ulasan/berita; harga lebih tua dari 12 bulan tidak diucapkan tanpa tahunnya; ulasan jelek dijadikan tips halus, bukan menjelekkan usahanya.

## Langkah
1. Salin `contoh/karanganyar_durian/` (banyak titik) atau `contoh/wonogiri_durian/` (sedikit titik) → ganti titik `S1`, nama, warna kecamatan, naskah `scenes_vo.json`.
2. `alat/ambil_kecamatan.py` → `data/kec.geojson`, gabungannya → `data/kab.json`; cek semua titik ada di kecamatan yang benar. Rute per ruas dari OSRM. Citra: `unduh_citra.sh`.
3. Foto: `python3 alat/nilai_foto.py <folder>` → **lihat lembarnya** → pilih yang duriannya jelas, tulis `"objek"` di tiap popup `layar`, potong (`siapfoto.py`), lalu `kedalaman.py` untuk foto selayar. Gambar benda: **cari di koleksi dulu** (`alat/cari_stiker.py`), kalau tidak ada baru AI + `stiker_potong.py`.
4. Suara final hanya **Siti atau Citra** (aturan user 25-12-2026). Suara draf gratis (`tts.py`), lalu `siapkan3d.py` → susun ulang storyboard dengan waktu kata terukur → `siapkan3d.py`.
5. Cek: `laju.py` (≤ 1,6 layar/detik, ≤ 45°/detik; yang tertutup foto boleh lebih), tiap kartu ≥ 1,5 detik, lalu gambar diam di **semua** adegan. Yang sering salah: stiker menimpa label/pil, pin tertutup judul, label titik kejutan bocor (`tanpa_label_sampai`).
6. **`cek_gaya.py` sampai 0 SALAH**, lalu render bertahap **3 pekerja** (`render_bertahap.sh . utama1.mp4 11 3`; ±3,6 GB per pekerja sejak salinan tekstur dibuang, 24-12-2026; di mesin 16 GB jangan 4). Kirim potongan intro lebih dulu kalau gayanya baru.
7. Sesudah user bilang oke: VO final Citra sekali buat, waktu diukur ulang, render ulang.
