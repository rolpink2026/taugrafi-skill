# Contoh: Raja Durian Jawa Barat + kalender panen 14 lokasi

**Gaya 12, Jelajah Fakta**, tapi isinya memakai pola Wonogiri dan Karanganyar: **foto asli selayar penuh, lalu kartu yang fotonya bergerak**. Fakta dan sumbernya: `taugrafi-skill/contoh/29-data-raja-durian-jabar.md`. Status: **FINAL suara Citra** terkirim 30 Des 2026: 120,8 detik, 3.623 frame, 13 adegan, −14,0 LUFS, puncak −1,5 dBFS (44 kalimat, sekali rekam).

## Komentar user yang membentuk video ini
| Draf | Kata user | Yang diubah |
|---|---|---|
| 1 | "Gak usah pake tahunnya di awal" | tahun data cuma ada di baris sumber deskripsi; tahun harga tetap di kartu |
| 1 | "Kok isinya stiker semua gak ada foto asli" | benda 3D diganti foto asli dari desanya; benda cuma kecil di pojok, menemani kata yang diucapkan |
| 2 | "label2 dan bulatan2 ini gak ditampilkan saat di depan", "waktu menunjuk juga pinnya baru turunlah" | pin, foto bulat, dan label muncul **saat namanya disebut**, sejak pembuka |
| 2 | "gambar2 gak ada yang full", "gambar yg ada di card kok gak ada animasi gerakan" | 6 kampung punya foto selayar penuh; semua foto kartu memakai `gerak3d` |
| 3 | "masak kandidat cuma 2 … buat 3-5 dulu" | 4 kandidat dengan peringkat asli, naik sampai juaranya (`3d.pembuka_tebakan`) |
| 4 | "kok dua kali ya munculnya, … sebut satu2 lainnya walaupun cuma lokasinya" | papan kalender muncul sekali (`baris_muncul`); enam lokasi sisa disebut satu per satu dengan pin dan bulatan bulan |

## Pola tiap kampung (±7 detik)
nama bulan besar saat kamera terbang → foto selayar penuh ±2 detik (`layar()`) → kartu foto bergerak + kartu info (`susun()` + `kf()` + `kartu()`) → satu tulisan besar pas kata kuncinya. Kampung tanpa foto besar (Salopa, Kalijaya): dua kartu bergerak.

## Foto
- Foto media biasanya mendatar 1024–1200 px: potongan tegaknya cuma 325–450 px, buram kalau selayar. Cari ukuran asli dulu: Blogger (`=s0`), Kompas (`/data/photo/`), berkas WordPress tanpa akhiran ukuran. detik mentok 1024 px.
- `tajam.py` (Swin2SR, gratis, ±4 menit per foto) cocok untuk benda dekat (fosil, duri durian besar). Foto yang asalnya cuplikan video jadi seperti lukisan: jangan dipakai.
- `foto_penuh.py` = potongan selayar, foto berbingkai untuk hook, dan bulatan bulan untuk tempat tanpa foto. Daftar sumber: `sumber_foto.md`.

## Suara final
`tts.py` per kalimat (Citra, profil bawaan) → `rakit_citra.py 1.07` → `siapkan3d.py` → `ukur_kalimat.py --pakai <semua adegan>` → `siapkan3d.py` → `ulang.sh` dua kali. Jeda tebak-tebakan dan daftar nama dirapatkan di `jeda()`. Efek suara sebelum detik 1 dikecilkan ke 40% di `sfx3d.json`, karena menutupi kata pertama ("Tebak"), lalu suaranya dipasang ulang tanpa mengubah gambar (`-c:v copy`). Kalau kalimat satu adegan berubah, hapus dulu nomor adegannya dari `kata.json`, supaya waktu kalimat lama tidak terbawa.

Skrip lain sama dengan `contoh/semarang_durian/` (`potret.sh`, `ukur_kalimat.py`, `laju.py`) dan `contoh/raja_durian_jatim/` (`kecilkan.py`, `unduh_citra.sh`). Mesin cuma sanggup 8 kabupaten menyala sekaligus.
