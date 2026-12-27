# Gaya 13 "Jelajah Video" (`jelajah_video`)

Gaya video final **16 Titik Durian Semarang** (`contoh/semarang_durian/`, disetujui user 26-12-2026: "Mantabb ini josss"). Ciri utamanya: **video asli dari lapaknya diputar di kartu**, lalu ditutup bukti bahwa datanya dari ulasan Google Maps.

**Pakai kalau** isinya daftar tempat di satu kota/kabupaten **dan ada video lapaknya** (biasanya ikut di data Google Maps kiriman user), minimal untuk separuh tempat yang dijelaskan. **Tidak ada video** = gaya 11 Jelajah Menyala. Topik data atau jenis = gaya 12. **Datanya memuat teks ulasan** = ada pilihan gaya 14 (`resep-jelajah-ulasan.md`), tanyakan dulu ke user.

| | Jelajah Menyala (11) | Jelajah Video (13) |
|---|---|---|
| Patokan | Wonogiri, Karanganyar | Semarang |
| Di tiap tempat | foto selayar + kartu bintang | **video di kartu** + foto selayar + kartu bintang |
| Hook | makanan khas kotanya, sekali terbelah, tembus ke pin | sama (Semarang: lumpia) |
| Durian runtuh | 3 kali / tidak ada | 3 kali, dari atas ke bawah, di belakang tulisan |
| Ending | kartu TIM lalu ajakan follow tanpa suara | kartu TIM, **kartu bukti ulasan**, ajakan follow **bersuara** |
| Panjang | 2 menit – 2 menit 51 | 2 menit 25 detik, 15 adegan |

Mesin, huruf, peta, kecamatan menyala, rute, dan cara kerjanya sama: ikuti langkah di `resep-jelajah-menyala.md`, tapi salin `contoh/semarang_durian/` dan tulis `"acuan": "jelajah_video"`. Yang berbeda hanya yang ditulis di halaman ini.

## Hook: ikon kota yang semua orang tahu, lalu dibelokkan ke durian
Semarang sempat memakai pohon durian disambar petir (fakta unik, tapi tidak dikenal dan bukan makanan). Kata user: "gak mengena"; yang terbaik tetap mi ayam bakso Wonogiri. Finalnya:
1. *"Semarang itu kotanya lumpia."* Sepiring lumpia besar beruap, tulisan "KOTANYA LUMPIA!" jatuh pas diucapkan, sekitar 2,3 detik.
2. *"Tapi ada satu pohon durian di sini, yang sampai dipasangi penangkal petir!"* Layar terbelah tepat di kata "Tapi", tembus ke pin, durian runtuh.
3. *"Nih, tiangnya."* Foto asli buktinya, lalu mulai rute.
- **Satu gambar, satu kali terbelah.** Versi dua gambar (lumpia dibelah, isinya durian, terbelah lagi) ditolak: "User ntar blm apa2 udah bosen".
- Kalimat ikhtisar jangan membocorkan fakta di hook. Thumbnail memakai benda yang sama: "BUKAN CUMA LUMPIA!".

## Isi tiap tempat (Semarang), sengaja tidak seragam
| Tempat | Urutan di layar |
|---|---|
| Pasar Durian | kartu bintang → foto daging selayar + stiker "MELELEH!" → kartu video |
| Pak RT | foto piramida **selayar lalu mengecil jadi kartu** → kartu video menghantam di sebelahnya → kartu bintang |
| Grebek Duren | kartu video → kartu bintang + stiker |
| Pak Sarkoni | foto selayar → kartu video → durian runtuh → kartu bintang |
| Surga Durian | stiker lucu + durian runtuh → kartu bintang → **dua kartu video** |
| Pak Muhibin | foto selayar → kartu video → kartu bintang |
| Gardenida | kartu bintang → kartu video → foto selayar "SEGEDE INI!" |
| Kholil (titik kejutan) | polaroid pohonnya → foto lebar → kartu bintang |

Tempat yang fotonya kurang atau tidak ada videonya masuk papan daftar (8 titik, dua papan, sesudah tempat terakhir).

## Video di kartu
- Potong: `python3 alat/lembar.py --video <video.mp4> foto/vid_x.jpg --dari 9.5 --lama 3.2`, lalu pasang isi `vid_x.json` di popup `susun` → `isi[].video` (rincian di `mesin-3d.md`). Itu 14 gambar/detik, seperti Semarang; user mengeluh patah-patah di Madiun, jadi untuk video baru pakai `--halus` (30 gambar/detik, `resep-jelajah-ulasan.md`).
- Panjang potongan 2,2–3,6 detik. Pilih detik yang ada geraknya: durian dibuka, dipilih, motor berkeranjang. Tonton dulu semua videonya.
- Video Google Maps biasanya 360×640. **Di kartu lebar maksimal 640 px tajam, selayar buram.** Yang selayar tetap foto (minimal 600 px sesudah dipotong 9:16).
- Potong nomor telepon dan cap kamera. Kredit kartu: `VIDEO: GOOGLE MAPS · NAMA TEMPAT`.
- Kartu bintang muncul **sesudah** kartu videonya selesai, tampil 2,2–3,6 detik.

## Naskah
Satu kejadian nyata dari ulasan per tempat, lalu candaan pendek: "Dari raja, sekilo lagi sudah sampai surga. Tenang, kamu masih hidup!", "manis-manis pahit. Persis kayak mantan." Candaannya harus baru di tiap video.

## Ending: bukti lalu follow (7 detik)
1. Adegan terakhir `sumber`, judul "BUKAN NGARANG!", popup `bukti` dengan `logo: "gmaps"`: angka naik sampai jumlah ulasan, lalu Rating, Jam buka, dan Kata pembeli tercentang.
2. Begitu kata "Follow" diucapkan, kartunya naik dan kartu follow masuk di bawahnya, memakai foto profil asli (`logo_akun`, sudah ada di setelan gaya ini). Storyboard: `ekor: 0.5`, `3d.cta_durasi` = dari kata "follow" sampai habis.
3. Kalimatnya: "Ratingnya bukan ngarang ya, semua dari ulasan asli di Google Maps. Follow, biar kota berikutnya nggak kelewat!"
- **Angkanya harus benar**: jumlah ulasan semua tempat yang ratingnya tampil di kartu dan papan. `cek_gaya.py` menghitung ulang.
- Tiga centang itu janji. Cocokkan dulu semua rating, jam, dan "kata pembelinya" dengan data Google Maps. Yang bukan dari sana (berita, dinas) ditulis sumbernya sendiri di layar.

## Suara final
Siti atau Citra, sesudah user bilang oke, direkam sekali (`tts.py`). Lalu, di folder proyek dengan `ALAT=<folder alat>`, skripnya ada di `contoh/semarang_durian/`:
1. `dengar.py`: dengarkan balik tiap kalimat. Di Semarang "bukanya 24 jam" terdengar "bukannya 24 jam", artinya terbalik.
2. `rakit_citra.py 1.05`: satu tempo untuk semua adegan.
3. `siapkan3d.py` → `ukur_kalimat.py --pakai <adegan>` → `siapkan3d.py` → `ulang.sh`, supaya subtitle ikut suara baru, bukan suara draf.
4. Periksa lagi lama kartu bintang (jangan di bawah 2 detik), karena suara final biasanya lebih cepat dari draf.
