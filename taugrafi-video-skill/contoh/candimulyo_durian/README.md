# Contoh: Durian Candimulyo, Magelang (final, VO Citra)

Jenis C (daftar lokasi), gaya bicara Cerita Teman, gaya video **Jelajah Popup** (`"acuan": "jelajah_popup"`, resep: `references/resep-jelajah-popup.md`).
Naskah dan sumber fakta: `taugrafi-skill/contoh/16-daerah-durian-candimulyo.md`. Sumber foto: `sumber_foto.md` (berkas fotonya tidak ikut di repo).

- `buat_storyboard.py` menyusun `storyboard.json` dari panjang suara, waktu kata, dan rute OSRM.
- Popup yang dipakai: `belah` (pembuka), `duel` (Rp100 ribu & penutup), `hujan`, `stiker` (KANAN!/KIRI!), `gelembung` (ikhtisar), `layar`, `kipas` (varietas), `lotre` (rasa tidak seragam), `cek` (tips), `kilat` (8 lapak lainnya).
- Batas kecamatan: BIG (layanan RBI, `Administrasi_AR_KelDesa_10K`, gabungan 19 desa).
- Titik yang masih perkiraan: Pusat Durian Candimulyo, Pak Mahmudi (Suran), Pak Sadek (Bogelan).
- Titik dusun (GeoNames, ketelitian ±200 m): Suran -7.49139,110.26694 · Bogelan ("Bagelan") -7.51,110.26806 · Mantenan -7.48611,110.29778 · Bergola -7.50611,110.29611 · Beningan Tengah -7.51056,110.29778. Pin Bateh = tengah Bergola–Beningan.
- Mas Hari dan Pak Mahmudi berjarak ±200 m, jadi di ikhtisar label pinnya dimatikan (`"label": false`) dan namanya ditaruh di bawah foto (`nama` pada `gelembung`).
- **Intro cuplikan** (pilihan user, sekarang bawaan daftar lokasi): blok `"intro"` di `storyboard.json`, dikerjakan `alat/sangar/intro_cuplikan.py`: lima pin jatuh diulang di depan, lalu lingkaran membesar dari pin Mantenan.
