# Festival Durian Doro, 5 Januari 2027 (ajakan acara + rute untuk warga Jawa Barat)

**Patokan gaya 16 "Jelajah Hajatan"** (diresmikan user 31-12-2026): ajakan datang ke satu acara, dengan kartu komentar asli warga. Langkahnya: `references/resep-jelajah-hajatan.md`. Fakta: `taugrafi-skill/contoh/31-data-festival-durian-doro.md`.

| Ucapan user | Yang dilakukan |
|---|---|
| "pas routing cuma diem aja, jelek banget" | kamera terbang mengikuti ujung garis (`susur()`), pin kota menancap saat garis lewat, waktunya cocok dengan suara |
| "info komentar dll yang saya kirim apa jadi bahan?" | naskah disusun dari komentar: ditanya di layar, dijawab satu per satu (`ulasan` + `"komentar": true`, nama "Warga") |
| "petanya masih flat … detik 5 sampai 8 sepi" | `relief` 4,2, `grid_dekat` 1400, `dem_zoom_dekat` 10, kamera miring 55–70°; sesudah pin turun kamera menukik ke lokasi sambil berputar ±170°, menghadap gunung, lalu naik lagi sebelum hook |
| "kasih semua efek biar kayak nyata … bukan nambah stiker" | `"nyata": true`: awan 3D yang ditembus kamera, bayangan awan, laut berkilau, matahari dari samping, lampu dan percikan di ujung rute |
| "render bagian depan aja agar jelas tahunnya 2027" | "SELASA / 5 JANUARI" muncul di tengah, lalu **2027** jatuh menghantam di belakangnya (`"masuk": "jleb"`) dan mendorong "5 JANUARI" ke kiri (`geser`), lengkap dengan bunyi hentakan. Idenya dari user: "2027 di belakang Januari, tapi turun jleb dari atas biar notice". Ajakan acara: tahun ditulis di layar sejak tanggal pertama disebut. Yang dirender ulang cuma detik 6,9–9,5, suara tidak diubah |
| latar poster hijau kalem | ditolak di sini (itu hanya untuk thumbnail Jateng); memakai sinar bawaan |

- **Waktu render** (3436 frame, 3 pekerja, termasuk relief yang lebih rapat):

| Bagian | Tanpa efek | Dengan efek |
|---|---|---|
| Pembuka (detik 0–11) | ±4 menit | ±18 menit |
| Rute terbang (detik 22–33) | ±4 menit | ±20 menit |
| Adegan dekat (per 11 detik) | ±4 menit | ±6 menit |
| Seluruh video (1 menit 55 detik) | ±43 menit | 1 jam 49 menit (tambah ±1 jam 5 menit) |

- `relief` 4,2 hanya ada di gaya 16; gaya lain tetap 1,7.
- `tambal_awan.py`: awan di citra satelit terlihat seperti salju di puncak gunung begitu petanya miring. Ditambal dari citra zoom lain yang bersih di titik yang sama.
- Garis rute digambar mesin menurut **jarak** dengan inOutSine; jangan mencoba menjadwalkannya lewat kerapatan titik.
- Belum ada di repo: foto, citra peta, suara, dan rute OSRM (`data/rute_*.json`).
- **Final:** suara Citra (`rakit_citra.py` 1.07), 1 menit 54 detik.
- **Subtitle menimpa judul pembuka:** poster pembuka besar menutup tinggi subtitle (y 1500) sampai mengecil, jadi "Wargi Jabar" menumpuk di "GRATIS!". Sesudah `siapkan3d.py`, buang potongan subtitle pertama dari `adegan[0].sub` di `proyek3d.json` (sapaannya sudah tertulis di poster), dan lihat still detik 0,6 **sebelum** render penuh. Kalau telanjur selesai: render 2 detik awal saja (`--dari 0 --sampai 2.0`), lalu `sambung_awal.sh`.
- **Thumbnail:** `buat_thumbnail.py` (desain "Peta Berawan", diambil dari adegan penutup yang disukai user). `sampul.json` adalah versi lamanya.
