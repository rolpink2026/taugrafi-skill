# Gaya 14 "Jelajah Ulasan" (`jelajah_ulasan`)

Gaya video final **11 Titik Durian Madiun** (`contoh/madiun_ulasan/`, disimpan atas permintaan user 27-12-2026). Ciri utamanya: **komentar asli pengunjung tampil di layar dan distabilo pas diucapkan**, dan "ratingnya asli" dikatakan di depan, bukan di akhir. Alasannya dari user: penonton senang kalau datanya terasa asli dan sudah dirangkumkan.

**Pakai kalau** data kiriman user memuat **teks ulasannya** (bukan cuma angka rating), minimal untuk 70% tempat yang dijelaskan.

**Aturan memilih** (berlaku di semua halaman): user menyebut nama gaya = ikuti. Tidak menyebut dan teks ulasannya tidak ada = 13 kalau ada video lapak, 11 kalau tidak. Tidak menyebut dan teks ulasannya ada = tanya satu kalimat: "pakai Jelajah Ulasan seperti Madiun, atau gaya utama?"

Dasarnya gaya 13 (`resep-jelajah-video.md`), yang dasarnya gaya 11 (`resep-jelajah-menyala.md`). Halaman ini hanya memuat yang berbeda.

## Langkah
1. Salin `contoh/madiun_ulasan/` ke folder proyek, plus `ulang.sh`, `potret.sh`, `ukur_kalimat.py`, `dengar.py`, `laju.py`, `kecilkan.py` dari `contoh/semarang_durian/`. Hapus `storyboard.json`, `kata.json`, `fakta.json`, `ulasan_dipakai.json` milik Madiun.
2. `python3 alat/fakta_maps.py <teks kiriman user> fakta.json --ulasan fakta_semua.json`. `fakta_semua.json` memuat telepon dan semua ulasan: **cukup di folder proyek, jangan ke repo**.
3. Baca semua ulasan. Pilih satu kutipan per tempat dan satu yang mengeluh, lalu tulis `scenes_vo.json`.
4. Peta: `titik.json` → `alat/rute_ruas.py alun-kuning kuning-win …`, `unduh_citra.sh`, `alat/ambil_kecamatan.py`. Sama dengan gaya 11.
5. Gambar: `siapfoto.py`, `lembar.py --halus`, `kartu_tim.py`, dan `cari_stiker.py --salin <nama> foto` untuk poster dan hook. Lalu `alat/sangar/kedalaman.py foto`.
6. `suara_draf.py` → `buat_storyboard.py` (yang diganti tertulis di kepala berkasnya) → `siapkan3d.py` → `ulang.sh`.
7. `cek_gaya.py <proyek>` sampai "BOLEH RENDER", lihat gambar diam semua adegan, baru render draf.

| | Jelajah Menyala (11) | Jelajah Video (13) | **Jelajah Ulasan (14)** |
|---|---|---|---|
| Patokan | Wonogiri, Karanganyar | Semarang | Madiun |
| "Kata pembelinya" | hanya diucapkan | hanya diucapkan | **komentar aslinya tampil**, kalimat yang diucapkan distabilo |
| "Ratingnya asli" | tidak ada | di akhir (7 detik) | **di depan**, sesudah hook (6 detik), ditutup "yuk ikutin!" |
| Ajakan follow | kartu saja | kartu + diucapkan | **kartu saja**, 3 detik, cuma musik |
| Kartu tempat | bintang, jam, alamat | bintang, jam, alamat | bintang, jam, alamat, **nomor telepon** |
| Video di kartu | tidak ada | 14 gambar/detik | **30 gambar/detik**, goyangan diredam |
| Foto selayar | hampir tiap tempat | 6 dari 8 tempat | hanya kalau fotonya memang tajam (4 dari 7) |
| Kartu TIM di penutup | foto | foto | foto asli dulu, objek hanya cadangan |
| Kalimat pembuka | bebas | "Ada enam belas titik …" | intinya sama, **ucapannya beda tiap kota** |
| Panjang | 2 menit – 2 menit 51 | 2 menit 25 | 2 menit 3, 13 adegan, 276 kata |

## Susunan Madiun, detik demi detik
| Detik | Isi |
|---|---|
| 0–7 | poster judul, lalu peta: 11 pin jatuh satu per satu, kecamatan menyala, foto bundar |
| 7–16 | hook: "Madiun itu kotanya pecel. Tapi ada Mbah …" sekali terbelah, tembus ke pin, **komentar pertama** |
| 16–22 | "Rating di video ini asli lho, dari seribu empat ratus lebih ulasan di Google Maps. Nah, yuk ikutin!" + kartu bukti + durian runtuh |
| 22–100 | 7 tempat, 9–13 detik per tempat |
| 100–105 | papan 4 tempat lain |
| 105–113 | tips "biar nggak zonk", dibuktikan **komentar bintang 3 yang mengeluh** |
| 113–120 | tiga kartu TIM, "tulis di komentar, dan simpan videonya ya" |
| 120–123 | kartu follow muncul dan diklik sendiri, tidak ada suara orang |

## Pembuka: titiknya tetap, ucapannya ganti
Titik di peta itu yang penting, jadi **urutan gambarnya jangan diubah**: poster → pin jatuh → foto bundar. Pembuka yang langsung ke pecel pernah dicoba dan ditolak user ("titik-titik itu penting, pakai aslinya aja"). Yang berganti hanya kalimatnya, jangan selalu "Ada … titik durian di …":
- "Giliran Madiun nih! Ada sebelas titik lapak durian lho, dari pinggir jalan, sampai ke lereng Wilis."
- "Sekarang kita ke Madiun! Sebelas titik durian sudah aku tandai, ada yang di pinggir jalan, ada yang di lereng Wilis."
- "Orang Madiun merapat! Nih, sebelas tempat durian, dari jalan raya sampai naik ke lereng Wilis."
- "Lagi di Madiun? Tenang, titik duriannya ada sebelas, dari yang di pinggir jalan sampai di teras rumah warga."
- "Madiun ternyata banyak duriannya! Ketemu sebelas titik, yang paling seru di lereng Wilis."
- "Request Madiun, nih aku bikinin! Sebelas titik durian, dari jalan raya sampai ke lereng gunung." (dipakai di Madiun; hanya kalau memang ada yang minta)

Tiga kata pertamanya harus beda dari semua video sebelumnya (`contoh/pembuka_terpakai.json`, diperiksa otomatis).

## Komentar pengunjung (popup `ulasan`)
```json
{"jenis": "ulasan", "pemicu": 4.6, "durasi": 4.4, "y": 1015, "bintang": 5, "waktu": "2 tahun lalu", "ekor": "atas",
 "teks": "… setengah buah suruh habisin katanya bonus setelah itu baru boleh beli …",
 "isi": [{"teks": "setengah buah suruh habisin", "pemicu": 5.5}, {"teks": "baru boleh beli", "pemicu": 7.4}],
 "sumber": "Ulasan Google Maps · dibaca 26 Des 2026", "warna": "biru", "fs": 38}
```
- **Teksnya persis**, salah ketik pun dibiarkan. Yang dipotong ditandai "…". Bintang dan umurnya ikut ditulis. `cek_gaya.py` mencocokkannya dengan ulasan **tempat yang sedang tampil** di `fakta_semua.json` (`tempat[].ulasan_teks[]`: `nama`, `bintang`, `waktu`, `teks`).
- **Nama pengulas ditulis apa adanya dari data** (user, 27-12-2026: "tulis aja namanya, jangan cuma pengunjung, kita butuh data asli"). Kunci `nama`, diisi otomatis dari `fakta_semua.json`. Namanya tidak ada di data = minta ke user; belum dapat = "Pengunjung". **Jangan pernah mengarang nama**, `cek_gaya.py` mencocokkannya. Nama hanya untuk video, tidak disimpan di repo.
- Stabilo (`isi`) mulai pas kalimatnya diucapkan. Suaranya boleh dengan kata sendiri, artinya harus sama.
- Panjangnya 1–4 baris. Potong bagian yang tidak dibahas, terutama harga lama.
- Jangan mengulang "kata pembelinya" di tiap tempat. Kartunya sudah mengatakan itu. Ganti: "ada yang cerita", "Desember ini ada yang bilang", "dulu pernah ada".
- **Ulasan lama harus terdengar lama** ("Dulu ada yang cerita …"). Bandingkan dulu dengan ulasan terbaru; pujian 5 tahun lalu jangan jadi janji hari ini.
- **Selipkan satu yang mengeluh** (bintang 1–3) di bagian tips. Itu yang membuat semuanya terasa jujur. Nama tempatnya tidak perlu disebut di layar.
- Letak: berdua dengan kartu bintang = komentar di atas (`y` 700, `ekor: "bawah"`), kartu di bawahnya. Berdua dengan kartu video = video di atas (`y` 735, tinggi 560), komentar di bawah (`y` 1135 untuk satu baris sampai 1190 untuk tiga baris; `y` = tengah komentar).

## Kartu bukti di depan
Popup `bukti` (`logo: "gmaps"`) dipindah dari akhir ke sesudah hook. Satu kalimat, **tanpa basa-basi** ("sebelum jalan ya …" dan "sudah aku rangkumin, kamu tinggal pilih" dibuang user). Angkanya jumlah ulasan semua tempat yang ratingnya tampil. "Yuk ikutin" cukup sekali, di sini, tidak di hook.

## Alamat dan nomor telepon
Izin user (26-12-2026) untuk gaya ini: "khan itu data asli dari pelapaknya". Kartu: `{"ikon": "telp", "teks": "08…"}`; papan: di `lokasi`. Hanya nomor usaha yang tertulis di Google Maps. Nomornya diambil dari `fakta_semua.json`, dan pemeriksa menolak nomor yang tertukar dengan tempat lain. Ingatkan user mengecek nomornya masih aktif, karena video tidak bisa diedit.

## Memilih gambar (urutan dari user, 27-12-2026)
1. **Foto asli yang tajam.**
2. Tidak ada: **foto asli lokasinya + objek yang cocok di situ** (orang, hewan, benda). Objeknya ambil dari `alat/cari_stiker.py`. Contoh: kolam Kembang Kuning cuma ada di video kecil, jadi dilembutkan sebagai latar dan durian berpelampung ditaruh di kolamnya (`contoh/madiun_ulasan/kartu_tim.py`).
3. Tidak ada yang pas: foto atau video asli apa adanya.

Stiker polos tanpa lokasi asli **ditolak** untuk kartu TIM. Jangan ambil foto dari cuplikan video 360p kalau ada foto aslinya: itu yang membuat ending pertama buram. Foto selayar tidak wajib, ikuti foto yang ada (sesudah dipotong 9:16 sebaiknya masih 1.080 px, paling kecil 600).

## Video di kartu harus halus
```
python3 alat/lembar.py --halus <video.mp4> foto/vid_x.jpg --dari 20.3 --lama 9.6 --kartu 660x560 --fokus 0.5,0.36 --zoom 1.12 --redam 0
```
- Hasilnya 30 gambar/detik. Rekaman yang tersendat dari aslinya diisi, bagian yang berhenti dibuang, goyangan tangan diredam. `--kartu` = `w`×`h` kartunya; di kartu tulis `"zoom": 1, "fokus": [0.5, 0.5]`.
- `--redam 0` kalau di potongan itu ada pergantian sudut. Kamera digeser terlalu cepat: `--lambat 1.8`.
- **Lihat detik hasil yang dicetak**, bukan `--lama`: itu yang harus sama atau lebih dari `durasi` kartunya. Kurang = videonya berjalan mundur. Bagian yang berhenti dibuang, jadi lebihkan `--lama` sekitar 0,6 detik; dengan `--lambat 1.8` boleh lebih pendek.
- **Sesudah klip dibuat ulang, susun ulang storyboard** (`buat_storyboard.py`, bukan cuma `siapkan3d.py`). Ukuran lembarnya tersimpan di storyboard; di Madiun gambarnya sempat bergeser karena ini. `cek_gaya.py` sekarang menolaknya.

## Penutup
Tiga kartu TIM, "tulis di komentar, dan simpan videonya ya", lalu diam. Storyboard: tidak ada adegan ajakan, `ekor: 3.1`, `3d.cta_durasi: 3.0`.

## Gambar baru dari Canva
Cari di koleksi dulu. Kalau memang perlu, **satu permintaan berisi 4 gambar** (kisi 2×2, latar polos, jarak lebar), lalu dipotong sendiri. Jangan satu permintaan untuk satu gambar: kuotanya milik user. Hasilnya disimpan ke `alat/stiker/`.

## Suara
Draf: `contoh/madiun_ulasan/suara_draf.py` (gratis, per kalimat, jadi ganti satu kalimat tidak merekam semuanya). Final: Citra atau Siti sesudah user bilang oke, lalu langkah di `resep-jelajah-video.md` bagian "Suara final", dengan `rakit_citra.py` dari **`contoh/madiun_ulasan/`** (Madiun: tempo ×1,07). Pindahkan dulu suara drafnya ke folder lain, supaya kalau perlu bisa dibandingkan. Tambahan dari Madiun:
- Beri sunyi 0,3–0,5 detik di ujung adegan yang kartunya terlalu singkat, lewat `SISA` di `suara_draf.py` dan `rakit_citra.py`. Nama adegannya ikut diganti.
- Kalimat pendek yang berakhir "-ng" bisa terpotong pemangkas hening ("Masih kurang?" jadi "masih kura"). Pangkas ulang dari berkas `_raw`, tidak perlu merekam lagi.
