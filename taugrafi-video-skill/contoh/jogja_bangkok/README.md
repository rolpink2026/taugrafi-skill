# Jogja ke Bangkok tanpa pesawat (Januari 2027)

Rujukan: reel Instagram `Df6yiSQMkZP` (kiriman user 1-1-2027: "amati tiru modifikasi … tetap sama, cuma diubah kalimat penyampaiannya"). Urutan perjalanannya sama, kalimatnya dibuat baru. Gaya 10 "Bumi 3D" + dua hal baru: **kendaraan 3D yang berjalan di ujung rute** dan **argo ongkos**.

## Yang berbeda dari rujukan karena faktanya sudah berubah
| Di reel | Di video ini | Sumber |
|---|---|---|
| ETS langsung Johor ke Padang Besar ±Rp600.000 | dihapus mulai 1-1-2027, ganti di KL Sentral, dua tiket ±Rp900.000 | jadwal resmi KTMB 1 Jan 2027 (Northbound), paultan.org 30-10-2026, misslobang.my (harga ETS) |
| feri Rp365.000 | ±Rp380.000 + terminal fee Rp100.000 + fuel surcharge Rp65.000 | sindoferry.com.sg, batamtravelguide.com (Des 2026) |
| 17 jam | ±16 jam (17.00 sampai 09.05 waktu Thailand) | thaitrainguide.com |
| total "2 jutaan" | ±Rp2.260.000 | jumlah 11 baris di `gambar.py` |

Sambungan yang masih terkejar di hari yang sama: EG9550 JB Sentral 05.30 tiba KL Sentral 10.10, EP9226 KL Sentral 11.05 tiba Padang Besar 16.28, kereta 46 berangkat 18.00 waktu Malaysia.
Kursi ekonomi sampai Bangkok ±Rp200.000: kelas 3 Hat Yai ke Bangkok 338 baht (train36.com, thaitrainticket.com) + Padang Besar ke Hat Yai 50 baht = 388 baht, ±Rp210.000; gerbong kelas 3 dari Padang Besar dilepas di Hat Yai, jadi ganti gerbong di sana. Kasur kelas 2: 848 baht.
**Suara final Citra** (`rakit_citra.py` 1.09): "2027" di kecepatan biasa terdengar seperti "2007"; kalimat itu direkam ulang dengan kecepatan 1,0 dan koma sebelum tahunnya.

## Versi 1 ditolak, versi 2 sedang dinilai
- **Versi 1** (`versi1/`): kendaraan 3D + argo + kartu video kecil. "Gak enak banget animasi visualnya" [320].
- **Versi 2** (`buat_storyboard.py`, `klip.py`): video asli besar + peta tenang. Cuplikan detik 0–31 dinilai "mayanlah", dengan satu koreksi: bagian bawah video jangan hitam, pakai peta yang diburamkan [322].

## Cara membuat
1. `susun_jalur.py`: rel dari brouter.de (profil `rail`), jalan dari OSRM, laut dan MRT dari titik kasar. Hasilnya `data/jalur.json`.
2. `titik.json` (10 kota) lalu `siapkan_bumi.py . data`. Kota di utara khatulistiwa memakai indeks tinggi bangunan sendiri (`obt_index_utara.json`).
3. `klip.py`: potongan reel jadi lembar bingkai, dipotong di atas subtitle aslinya. **Hanya kendaraan dan tempat, tanpa orang close-up** (permintaan user). Kredit akunnya tertulis di tiap kartu.
4. `gambar.py`: bendera, jadwal, tabel biaya, dua cap.
5. `suara_draf.py`, `buat_storyboard.py` (di folder proyek bernama `buat_sb.py`), `siapkan3d.py`, `ulang.sh`, lalu `render3d.mjs . --ubin 5` dan `siapkan_bumi.py . ubin`.

## Yang bisa dipakai lagi
- `peta.kendaraan` (`web/kendaraan3d.js`): kereta bergerbong, kapal, feri, bus. Warna kereta: `ka`, `krl`, `mrt`, `tebrau`, `ets`, `thai`. Bunyi: `klakson`, `terompet`, `telolet`, dan bunyi rel otomatis.
- popup `argo` (`web/argo.js`): total ongkos bertambah tiap naik kendaraan, satu popup untuk banyak adegan.
- `rute[].lengkung`: garis ratusan kilometer ikut lengkung bumi. `rute[].bunyi: false`: tanpa bunyi garis.
- `gaya.video_hemat`: lembar video dimuat saat kartunya tampil saja. `video.tahan`: berhenti di bingkai terakhir, tidak mundur.
- `melaju()` di `buat_storyboard.py`: kamera, garis, dan kendaraan memakai satu fungsi letak, jadi selalu bersama.

## Waktu dan ukuran
3.055 frame, 3 pekerja: ±45 menit (±2,3 detik per frame per pekerja, ±6 GB memori). Petak peta ±14 ribu (±15 menit, ±1,2 GB). Draf 1: 1 menit 42 detik, 117 MB, −14 LUFS.

**Thumbnail** (`buat_thumbnail.py` lalu `th_akhir.py`): bumi dan rute dari adegan penutup, di depannya kereta ASLI (foto Lempuyangan, Rizal Febri, CC BY-SA 4.0) dipotong tangan jadi stiker bergaris putih. Versi pertama memakai kereta 3D, diganti karena user menolak kendaraan 3D [320]. Jangan isi `kartu: []` di adegan, mesinnya gagal memuat; biarkan kosong.

**Yang dibetulkan sesudah render penuh pertama:** nomor di tabel rincian disamakan dengan nomor di video (pajak feri bertanda "+", bukan nomor), "BANGKOK!" dikecilkan karena mentok tepi, biaya pelabuhan dijauhkan dari subtitle (`panel.tambahan.naik`, opsional), dan tulisan harga kasur yang cuma berkedip 0,4 detik dihapus. Cukup hapus potongan `bagian/b_*.mp4` yang berubah lalu jalankan lagi, potongan lain dipakai ulang.
