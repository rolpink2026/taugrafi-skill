# Contoh: 11 Titik Durian Madiun (patokan gaya 14, Jelajah Ulasan)

> **Patokan gaya 14 "Jelajah Ulasan"** (`references/resep-jelajah-ulasan.md`), user 27 Des 2026: "oke simpan jadi gaya baru di skill". Status: **FINAL suara Citra**, 3.697 frame, 123,2 detik, 13 adegan.

Data Google Maps kiriman user: 11 tempat, foto, 27 video pendek, dan **teks ulasannya**. Fakta dan putusan cek silang: `taugrafi-skill/contoh/28-data-durian-madiun-maps.md`. Foto, video, nomor telepon, dan nama pengulas **tidak** disimpan di repo.

## Isi folder
| Berkas | Untuk |
|---|---|
| `buat_storyboard.py` | penyusun storyboard: komentar (`kata()`), kartu rating + telepon (`rk()`), kartu video (`kv()`), rute, kamera |
| `storyboard.json` | hasil jadinya, nilai persis tiap popup (nomor telepon diganti "NOMOR DARI DATA") |
| `ulasan_dipakai.json` | 9 potongan ulasan yang dikutip |
| `fakta.json`, `titik.json` | rating, jam, titik. Telepon dan semua ulasan ada di `fakta_semua.json` proyek (`fakta_maps.py --ulasan`), tidak di sini |
| `unduh_citra.sh`, `siapfoto.py` | petak citra satelit; potongan foto lapak |
| `suara_draf.py`, `rakit_citra.py` | suara gratis per kalimat; penyusun suara final (dengan sunyi di ujung adegan) |
| `kartu_tim.py` | tiga kartu TIM dari foto asli, plus cara menaruh objek di lokasi asli |
| `sampul.json`, `deskripsi.txt` | thumbnail dan deskripsi IG |

Skrip lain sama dengan `contoh/semarang_durian/`: `ulang.sh`, `potret.sh`, `ukur_kalimat.py`, `dengar.py`, `laju.py`, `kecilkan.py`.

Berkas yang tidak ada di folder ini (versi klik hanya memuat sebagian): `python3 alat/perbarui.py --pasang ~/taugrafi`. Rute: `alat/rute_ruas.py alun-kuning kuning-win win-organik organik-upin upin-parmin parmin-kliwon kliwon-gin`. Gambar poster dan hook: `alat/cari_stiker.py --salin pecel_pincuk foto`, begitu juga `durian_utuh_belah`.

## Isi tiap tempat
| Tempat | Urutan di layar |
|---|---|
| Kembang Kuning | video durian di pohon → video kolam → komentar + kartu |
| Pak Win | foto papan nama selayar → komentar + kartu → foto pemandangan |
| Mas Ega | foto rak selayar → video buka durian + komentar → kartu |
| Upin Ipin | foto selayar + stiker "BETUL! BETUL! BETUL!" → video + komentar → kartu + "TANYA DULU: BOLEH TUKAR?" |
| Pak Parmin | stiker "DULU TUKANG PANJAT!" → video tumpukan durian + durian runtuh → komentar + kartu |
| Mbah Kliwon | kartu dulu → video Mbah membuka durian + komentar, tiga stabilo menyusul ucapannya |
| Pak Gin | foto selayar → komentar + kartu |

## Catatan user sampai jadi
| Kata user | Yang diubah |
|---|---|
| "tampilkan komennya si visitor nya biar kerasa real dan trust" | popup `ulasan` |
| "pilih yang cuplikan B sih, tapi jangan basa basi" | "ratingnya asli" sesudah hook, satu kalimat, "yuk ikutin" cuma di situ |
| "videonya yang di card juga kok patah2" | 14 → 30 gambar/detik, `lembar.py --halus` |
| "kok gambarnya burik", lalu "kok malah stiker ya?" | kartu TIM dari foto asli; stiker hanya menumpang di lokasi asli |
| "mendingan satu request hasilnya 4 gambar" | aturan kuota Canva |
| "intronya … tiap video gak monoton", lalu "titik2 itu penting, pake aslinya aja" | gambar pembuka tetap, hanya ucapannya yang beda |
| "ajakan follow juga gak perlu omong" | kartu follow 3 detik tanpa suara |

## Pelajaran
- **Klip dibuat ulang tetapi storyboard tidak disusun ulang**: ukuran lembar lama terpakai, video Mbah Kliwon bergeser ke atas-bawah. Ketahuan sebelum dikirim, dan sekarang ditolak `cek_gaya.py`.
- Peringatan pemeriksa soal `pin_min`, `riak_skala`, dan kawan-kawan wajar: wilayahnya sedikit lebih kecil dari contoh, jadi ukurannya dikali 24,8/24,0.
- Suara final sekali rekam, 41 kalimat, 1.720 huruf. Yang dirender ulang sesudah perbaikan hanya dua potongan.
