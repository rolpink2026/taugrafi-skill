# Spesifikasi gaya 11 "Jelajah Menyala": semua nilai persis

489 nilai, dibaca dari kode video **7 Titik Durian Wonogiri** (commit `aed494a`), masing-masing dengan berkas dan nomor barisnya. Dicatat satu asisten, diperiksa ulang asisten lain, lalu cuplikan kodenya dicocokkan dengan skrip.

**Aturan pakai:** jangan menulis nilai dari ingatan. Buka bagian yang diperlukan saja:

| Berkas | Isi | Nilai |
|---|---|---|
| [`spek-menyala/1-tulisan.md`](spek-menyala/1-tulisan.md) | Tulisan: huruf komik, poster, stiker, judul, pil, subtitle, label, kredit | 122 |
| [`spek-menyala/2-foto-kartu.md`](spek-menyala/2-foto-kartu.md) | Foto, kartu bintang, polaroid, layar terbelah, tiga kartu, daftar centang, pin jatuh | 133 |
| [`spek-menyala/3-peta-kamera.md`](spek-menyala/3-peta-kamera.md) | Peta satelit, batas, kecamatan menyala, cahaya, pin, garis rute, kamera | 124 |
| [`spek-menyala/4-suara-akhir.md`](spek-menyala/4-suara-akhir.md) | Suara narator, efek suara, musik, mastering, encode, tanda air, render | 110 |

## Isi tiap berkas
- **1-tulisan.md**: Huruf dan palet komik; Lapisan huruf komik; Poster pembuka; Poster adegan bakso; Stiker komik; Stiker yang dipakai; Judul adegan; Pil; Subtitle karaoke; Label pin; HUD dan kompas; Kredit bawah; Kartu follow; Kilat transisi; Urutan lapisan; Tanda air; Kredit foto; Huruf di kartu
- **2-foto-kartu.md**: 1. Umum; 2. Kartu info; 3. Polaroid; 4. Foto selayar hidup; 5. Foto utuh di atas peta; 6. Foto bundar (gelembung); 7. Belah (mi ayam bakso); 8. Kipas (tiga kartu); 9. Cek (daftar centang); 10. Hujan durian; 11. Pin jatuh dan riak; 12. Poster pembuka
- **3-peta-kamera.md**: 1. Skala dan satuan; 2. Citra satelit; 3. Jalan putih; 4. Batas kabupaten; 5. Tirai cahaya; 6. Kecamatan menyala; 7. Dalam dan luar wilayah; 8. Udara dan langit; 9. Cahaya akhir layar; 10. Pin; 11. Garis rute kuning; 12. Kamera: aturan dasar; 13. Kamera: fungsi penyusun; 14. Kamera: bidikan video ini; 15. Urutan lapisan
- **4-suara-akhir.md**: Suara narator; Jeda dan waktu; Kapan efek suara berbunyi; Cara membuat efek suara; Musik latar; Campuran dan mastering; Render dan berkas akhir; Tanda air

## Yang berubah per video, dan yang tidak
| Tetap sama di setiap video (dari mesin, jangan diubah) | Diganti per video (dari data) |
|---|---|
| semua setelan `"acuan": "jelajah_menyala"`, huruf, palet, ukuran, animasi, bunyi, mastering, encode, tanda air | naskah, titik, kecamatan dan warnanya, foto, isi kartu dari `fakta.json`, benda hook, warna sinar hook, bidikan pembuka/penutup sesuai luas wilayah |

## Berkas pasangannya
- Isi video per detik: `contoh/wonogiri_durian/RINCIAN.md` (buat ulang: `python3 alat/rinci_video.py <proyek> RINCIAN.md`)
- Langkah kerja: `references/resep-jelajah-menyala.md`
- Pengecek wajib sebelum render: `python3 alat/cek_gaya.py <proyek> --deskripsi deskripsi.txt`

Kalau kode mesinnya diubah, nomor baris bisa bergeser: cari dengan nama kunci atau fungsinya, dan perbarui berkas ini.
