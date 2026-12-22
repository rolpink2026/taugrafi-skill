# Contoh: Durian Candimulyo, Magelang (draf 2)

Jenis C (daftar lokasi), gaya bicara Cerita Teman, gaya video `jalur_kuliner` ditambah **popup & efek foto** (`web/popup.js`).
Naskah dan sumber fakta: `taugrafi-skill/contoh/16-daerah-durian-candimulyo.md`. Sumber foto: `sumber_foto.md` (berkas fotonya tidak ikut di repo).

- `buat_storyboard.py` menyusun `storyboard.json` dari panjang suara, waktu kata, dan rute OSRM.
- Popup yang dipakai: `belah` (pembuka), `duel` (Rp100 ribu & penutup), `hujan`, `stiker` (KANAN!/KIRI!), `gelembung` (ikhtisar), `layar`, `kipas` (varietas), `lotre` (rasa tidak seragam), `cek` (tips), `kilat` (8 lapak lainnya).
- Batas kecamatan: BIG (layanan RBI, `Administrasi_AR_KelDesa_10K`, gabungan 19 desa).
- Titik yang masih perkiraan: Pusat Durian Candimulyo, Pak Mahmudi (Suran), Pak Sadek (Bogelan).
- Titik dusun (GeoNames, ketelitian ±200 m): Suran -7.49139,110.26694 · Bogelan ("Bagelan") -7.51,110.26806 · Mantenan -7.48611,110.29778 · Bergola -7.50611,110.29611 · Beningan Tengah -7.51056,110.29778. Pin Bateh = tengah Bergola–Beningan.
- `storyboard.json` di sini sudah memakai titik dusun untuk Pak Mahmudi (Suran) dan Pak Sadek (Bogelan); video draf 2 masih memakai titik lama. Pin Mas Hari dan Pak Mahmudi jadi berdempetan di ikhtisar (±200 m, satu dusun): rapikan labelnya atau pakai titik Google Maps dari user sebelum render final.
- **Intro cuplikan** (permintaan user): potongan 24,0–29,9 (lima pin jatuh) diulang di depan video dengan kalimat pembuka sendiri, `buat_intro.py`. Potongan aslinya tetap ada di tempatnya.
