# Riset Fakta

Narasi gaya Tau Grafi hidup dari **angka konkret**: km, rupiah, jam, mdpl, tahun, bulan.
Satu angka salah bisa dikoreksi di kolom komentar dan merusak kepercayaan penonton. Karena
itu riset fakta dikerjakan **sebelum** naskah ditulis, dan setiap angka di naskah harus punya
sumber.

> Pelajaran nyata: untuk video Ciamis–Pantai Drini, pencarian web pertama menemukan tiket
> pantai Gunungkidul "Rp20–25 ribu" (artikel Desember 2025). Setelah dicek user, tarif
> sebenarnya **Rp15 ribu**, sesuai daftar tarif retribusi resmi yang dimuat detik
> (Rp15 ribu untuk kelompok pantai Drini) dan sejalan dengan info Lewat Sini Ajah untuk
> Krakal (±Rp10–15 ribu). Artikel populer bisa keliru. Utamakan tabel tarif resmi.

## 1. Daftar fakta yang wajib dicari

**Rute:**
- Jarak tiap jalur (km), dihitung sendiri dengan OSRM (`produksi/routes.py`)
- Lama tempuh motor: jarak ÷ 40–45 km/jam, ditambah waktu istirahat
- Harga BBM resmi (Pertamina) dan konsumsi motor (km/l) dari spesifikasi pabrikan
- Tarif dan jadwal feri (ASDP/Ferizy) serta lama pelayaran
- Kondisi jalan: tanjakan, rawan macet, jalan baru, perbaikan, penutupan
- Tiket masuk, parkir, jam buka
- Harga makan dan penginapan (perkiraan)

**Daerah atau tempat:**
- Nama resmi dan ejaan yang benar
- Letak administratif (kabupaten, kecamatan, desa)
- Ketinggian (mdpl)
- Fakta "wow" (harga, prestasi, sejarah)
- Musim atau jadwal acara
- Jam buka dan tarif

**Musim:** kondisi di bulan tayang, yaitu hujan, kemarau, atau libur panjang (lihat `SKILL.md`).

## 2. Urutan sumber (dari yang paling dipercaya)

| Tingkat | Sumber | Contoh |
|---|---|---|
| A, resmi | Pemerintah atau operator | Perda/Perbup retribusi, situs Dinas Pariwisata kabupaten, Pertamina (harga BBM), ASDP/Ferizy (tarif feri), KAI, pengelola objek wisata, akun Instagram resmi pengelola |
| B, berita | Media nasional atau lokal, maksimal 12 bulan terakhir | detik, Kompas, Antara, Tribun, Radar, RRI |
| C, lapangan | Google Maps: jam buka, foto menu atau papan tarif, ulasan 3 bulan terakhir; video kreator lokal terbaru | ulasan "tiket masuk 15rb per orang" |
| D, petunjuk awal | **Google SERP dan AI Overview**, Rome2rio, blog wisata | hanya untuk menemukan sumber A, B, dan C |

**AI Overview Google dipakai sebagai petunjuk, bukan bukti.** Buka tautan sumber yang
dikutipnya, lalu catat sumber aslinya. AI Overview sering mencampur tarif lama dan baru,
hari kerja dan akhir pekan, atau tempat yang namanya mirip.

### Cara mengakses Google SERP dan AI Overview
1. Kalau ada alat browser (Claude in Chrome, browser bawaan aplikasi desktop, atau computer use),
   buka `https://www.google.com/search?q=<kueri>&hl=id&gl=id`, baca AI Overview dan
   hasil teratas, lalu buka 2–3 sumber yang dikutip.
2. Kalau tidak ada browser, pakai alat pencarian web yang tersedia (WebSearch) dengan kueri
   bahasa Indonesia yang sama. Kalau hasilnya tipis, minta user menempelkan isi AI Overview
   atau tangkapan layar SERP. Jangan menebak.
3. Kueri yang efektif (bahasa Indonesia, sertakan tahun):
   - `tarif retribusi pantai gunungkidul 2026`
   - `harga tiket masuk <tempat> 2026 terbaru`
   - `jam buka <tempat>`
   - `jarak <A> ke <B> lewat <kota>`
   - `tarif penyeberangan <pelabuhan> <pelabuhan> motor 2026`
   - `perbup retribusi <kabupaten> objek wisata`

## 3. Aturan verifikasi

Setiap fakta diberi status:

| Status | Syarat | Boleh dipakai di naskah? |
|---|---|---|
| ✅ Terverifikasi | 1 sumber tingkat A, **atau** 2 sumber B/C independen yang sama, **atau** dicek langsung oleh user | Ya, apa adanya |
| 🟡 Cukup | 1 sumber B atau C terbaru, tidak ada yang bertentangan | Ya, dengan kata "sekitar" atau "±" |
| 🔴 Lemah | Hanya AI Overview, blog lama (lebih dari 12 bulan), atau tebakan | Tidak. Cari lagi atau tanyakan ke user |
| ⚠️ Bertentangan | Sumber saling beda | Tidak, sampai jelas. Tulis kedua angka di laporan dan pilih yang tingkatnya lebih tinggi |

Aturan tambahan:
- **Angka yang dihitung sendiri** (jarak OSRM, bensin, total biaya) dicatat lengkap dengan rumusnya.
  Contoh: `bensin PP = 2 × 360 km ÷ 50 km/l × Rp10.000 = Rp144.000 → "sekitar 145 ribuan"`.
- **Bulatkan untuk diucapkan**: 72.000 menjadi "70 ribuan", 1.180 km menjadi "1.180 km"
  (jarak tetap presisi), dan 553 ribu menjadi "sekitar 550 ribuan".
- **Sebutkan kondisi** kalau tarif berbeda, misalnya hari kerja dan akhir pekan, wisatawan
  lokal dan asing, atau motor dan orang.
- **Hal yang cepat berubah** (status jalan baru, penutupan, harga BBM) dicek dalam 7 hari
  sebelum video tayang.
- **Jangan menyalin kalimat** dari sumber. Ambil faktanya, lalu tulis ulang dengan gaya Tau Grafi.

## 4. Format laporan fakta (diserahkan bersama naskah)

```markdown
## Fakta & Sumber
| # | Fakta | Nilai di naskah | Status | Sumber (penerbit, tanggal) | Catatan |
|---|---|---|---|---|---|
| 1 | Tiket masuk pantai Gunungkidul | Rp15 ribu/orang | ✅ | Dicek user Des 2026; detik (daftar tarif retribusi) | artikel Metro TV Des 2025 menyebut Rp20–25rb → kalah |
| 2 | Jarak jalur tengah Ciamis–Drini | ±360 km | ✅ | OSRM (dihitung) | via Banjar–Majenang–Wangon–Kebumen–Purworejo–Jogja–Wonosari |
| 3 | Harga Pertalite | Rp10.000/l | ✅ | Pertamina via Kontan, 1 Des 2026 | |
| 4 | Status Kelok 23 JJLS | "baru diuji coba" | 🟡 | detik, Sep 2026 | belum ada kabar dibuka penuh → cek ulang sebelum tayang |
```

Kalau ada fakta berstatus 🔴 atau ⚠️, **tulis di laporan dan jangan masukkan ke naskah**.
Ganti kalimatnya supaya tidak bergantung pada angka itu, atau tanyakan ke user.
