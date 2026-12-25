# Revisi video yang sudah ada

Dipakai kalau user bilang "revisi", "perbaiki", "kurang bagus", "ganti …", atau mengirim catatan untuk video yang sudah pernah dibuat (di sesi ini atau sesi lain). **Jangan mulai dari nol.** Perbaiki yang disebut, biarkan yang sudah bagus.

Aturan tetap:
- Proyek asli dan video lama **tidak ditimpa**. Kerjakan di salinan `<proyek>_v2`.
- Yang tidak dikeluhkan user **tidak diubah**, termasuk pembuka yang sudah ia suka.
- **Rekaman suara tidak dibuat ulang** kalau kalimatnya sama. Kalimat yang berubah: draf pakai suara gratis. Cartesia hanya sesudah user bilang oke.
- Baca `selera-user.md` dulu. Patokannya Wonogiri dan Karanganyar. Lihat videonya sendiri sebelum memberi pendapat.

> Perintah di sini untuk **Git Bash** (alat Bash di Claude Code). Di PowerShell awalan `NAMA=isi` tidak jalan: tulis `$env:PROJECT="…"; python alat\tts.py; Remove-Item Env:PROJECT`. Jalankan berkas `.sh` lewat Git Bash.

## 1. Temukan proyeknya, lihat videonya
Folder proyek berisi `storyboard.json`, `scenes_vo.json`, `proyek3d.json`. Kalau yang ada cuma MP4: minta folder proyeknya. Tanpa itu videonya harus disusun ulang, katakan terus terang.
```
python3 alat/daftar_revisi.py <proyek> --salin <proyek>_v2                  # salin + ukur + tulis REVISI.md dan REVISI_foto.jpg
python3 alat/lembar.py video_lama.mp4 <proyek>_v2/lembar_lama.jpg            # lihat seluruh video sekaligus
```
Semua perintah di panduan ini dijalankan dari folder `taugrafi-video-skill`. Buka `lembar_lama.jpg` dan `REVISI_foto.jpg`.
Kalau isi MP4 beda dengan `REVISI.md`, proyeknya sudah diubah sesudah diekspor. Yang diperbaiki `proyek3d.json`-nya; beri tahu user bedanya, dan render ulang semua.
`cek_gaya.py` di hasilnya bisa mengeluhkan aturan yang lebih baru dari videonya. Yang menyangkut pembuka: betulkan hanya kalau user memang minta, atau pasang `"pembuka_lama": true` di blok `"3d"`.

## 2. Isi `REVISI.md`
Tulis tiap catatan user **persis kata-katanya**, satu baris satu catatan, lalu golongkan:

| Golongan | Contoh | Yang dikerjakan ulang |
|---|---|---|
| **A. Gambar saja** | foto jelek, foto kelamaan, stiker menutup tulisan, tambah benda | ubah popup/kartu → gambar diam → render potongan yang berubah saja |
| **B. Kalimat** | cerita kurang, pembuka diganti, fakta salah | cek fakta ke sumber → ubah `scenes_vo.json` → suara adegan itu saja → ukur waktu lagi → render ulang semua |
| **C. Peta/titik** | titik salah, tempat ditambah atau dibuang, warna daerah | ubah data dan storyboard → render ulang semua |

Catatan yang bertabrakan atau membuat tempat hilang: tanya user dulu, sekali, semuanya sekaligus. Selebihnya langsung kerjakan.

## 3. Resep perbaikan yang paling sering
Kalau proyeknya punya `buat_storyboard.py` (atau `buat_sb.py`), **ubah skrip itu**, bukan `storyboard.json`, karena berkas JSON-nya akan tertimpa. Urutan tiap perubahan:
```
(cd "<proyek>_v2"; python3 buat_storyboard.py)                                  # hanya kalau skripnya ada
python3 <skill>/alat/sangar/siapkan3d.py <proyek>_v2/storyboard.json
python3 <skill>/alat/cek_gaya.py <proyek>_v2
```
**Sebelum perubahan pertama**, jalankan skripnya sekali dan bandingkan: `storyboard.json` harus sama dengan yang lama. Kalau beda, skripnya bukan versi terakhir; ubah `storyboard.json` langsung.
Kalau hampir semua foto kelamaan, lihat dulu fungsi pembuat foto di skrip itu (`layar`, `hidup`): sering ada pengali durasi di sana.

| Masalah | Perbaikan |
|---|---|
| Foto terlalu banyak | Per tempat sisakan satu foto terbaik 2–4 detik. Sisa kalimatnya di atas peta: kamera mengitari pin, kartu bintang, stiker kata. |
| Fotonya jelek semua | Ambil bingkai dari video kiriman user, atau foto artikel media dengan kredit. Tetap tidak ada: kartu tanpa foto (seperti Gemblong 357), atau pindah ke papan daftar. Jangan diganti benda 3D. |
| Rute terputus | Urutkan tempat mengikuti jalan, sambungkan semua ruas. Papan daftar boleh sebelum atau sesudah titik terakhir, asal garisnya menyambung. |
| Kartu di atas foto | Pindahkan kartu ke sesudah foto, tampil ≥ 1,5 detik. Kalau sisa adegannya tidak cukup, taruh kartu **sebelum** foto: mulai saat pin mendarat, selesai 0,1 detik sebelum foto. |
| Stiker menutup pin sesudah foto dibuang | Pin dan labelnya kira-kira di y 620–900 bagian tengah. Stiker di y 540–580 (satu baris kecil), atau y 1060–1120 kalau tidak ada kartu. |
| Peta kosong setelah foto dibuang | Tambah `kamera3d`: dekat pin lalu mengitar 15–25°, tidak diam. Daerah sawah atau hutan yang gelap: tambah polaroid. Batas laju ada di `resep-jelajah-menyala.md`. |
| Tulisan bertumpuk | Geser stiker ke y ≤ 1165; judul y 300–500, pil y 1260–1340, subtitle y 1480–1640 dikosongkan. Kartu TIM di penutup selesai di atas y 1440. |
| Cerita hambar | Cari satu cerita terkuat (`taugrafi-skill/references/daftar-daerah-durian.md`, lalu berita), jadikan satu adegan sendiri atau hook. Cek sumbernya. |
| Janji pembuka tidak ditepati | Ubah pembukanya, bukan menambah penjelasan di belakang. |
| Pembuka mirip video lain | Bank pembuka di `taugrafi-skill/references/gaya-bahasa.md`. |

Suara sebagian (golongan B), suara draf gratis: `TTS_HANYA=<adegan,adegan> PROJECT=<proyek>_v2 python3 alat/tts.py`. Jangan mencampur suara gratis dan suara Cartesia dalam satu video yang dikirim: kalau video lamanya sudah Cartesia, kirim drafnya dengan catatan "suara adegan X masih sementara".

## 4. Periksa sebelum render
1. `python3 alat/cek_gaya.py <proyek>_v2` sampai "BOLEH RENDER".
2. Gambar diam tiap adegan yang berubah, 2–3 per adegan: `node alat/sangar/render3d.mjs <proyek>_v2 --still "12.5,15,18"`. Hasilnya di `<proyek>_v2/pratinjau3d/`; jadikan satu lembar dengan `python3 alat/lembar.py --diam <proyek>_v2 lembar_diam.jpg`. Perintah ini juga menulis `sfx3d.json` baru, jadi jalankan minimal sekali sesudah perubahan terakhir. Tanpa itu bunyinya masih mengikuti versi lama.
3. Lihat satu per satu. Tanya: catatan user yang mana yang sudah beres? Ada kerusakan baru?

## 5. Render
Golongan A saja, dan potongan render lama masih ada:
```
python3 alat/sangar/potongan_sama.py <proyek> <proyek>_v2 --bagian bagian1            # lapor dulu
python3 alat/sangar/potongan_sama.py <proyek> <proyek>_v2 --bagian bagian1 --salin    # salin yang tidak berubah
BAGIAN=bagian1 bash alat/sangar/render_bertahap.sh <proyek>_v2 utama1.mp4 11 3
```
`bagian1` = nama folder potongan di proyek lama (bisa `bagian`, `bagian2`). Angka pekerja (3) samakan dengan cara render lama. Kalau alatnya bilang "RENDER ULANG SEMUA", ikuti: jalankan baris ketiga saja.
Kalau proyek lamanya pernah disiapkan ulang sesudah dirender, alatnya juga menolak; itu benar, jangan dipaksa.
Kalau ditolak karena "berkas mesin lebih baru" padahal skill cuma diunduh ulang: pakai `--mesin-sama`, lalu bandingkan 3 gambar diam (`--still`) di detik yang mau dipakai lagi dengan video lamanya. Sama = lanjut.
Sesudah itu suara, tanda air, dan versi ringan: pakai skrip penyelesai proyeknya (`selesai.sh` / `tuntas.sh`; contoh di `contoh/wonogiri_durian/selesai.sh`), dengan nama keluaran baru.

## 6. Bandingkan, lalu kirim
```
python3 alat/lembar.py video_baru.mp4 lembar_baru.jpg
python3 alat/lembar.py --banding video_lama.mp4 video_baru.mp4 banding.jpg     # baris atas lama, bawah baru
```
Yang dikirim ke user: video baru (ringan + penuh), dan tabel pendek **catatan kamu → yang saya ubah**. Kalau ada catatan yang tidak bisa dipenuhi, sebut di situ juga. Thumbnail dan deskripsi hanya dibuat ulang kalau isinya ikut berubah.
Catatan user berlaku untuk video ini saja. Hanya kalau user bilang untuk semua video, simpan. Di repo ini: `selera-user.md`. Di PC user: `references/selera-lokal.md` (buat kalau belum ada), karena `selera-user.md` ditimpa saat skill diperbarui. Stiker buatan sendiri di PC dicatat di `alat/stiker/katalog_lokal.json`.
