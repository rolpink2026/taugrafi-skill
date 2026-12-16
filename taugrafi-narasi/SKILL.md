---
name: taugrafi-narasi
description: Menulis naskah voice-over dan storyboard lengkap untuk video vertikal 9:16 gaya Tau Grafi (peta satelit + rute animasi + kartu foto "Ilustrasi AI") yang menarasikan sebuah tempat, rute perjalanan, atau keunikan daerah di Indonesia. Pakai saat user minta "narasikan tempat X", "bikin naskah/storyboard rute A ke B", "video touring", "video keunikan daerah", atau menyebut Tau Grafi.
---

# Narasi & Storyboard gaya Tau Grafi

Skill ini menghasilkan **naskah VO + storyboard per adegan + caption** untuk video pendek
(Reels/TikTok/Shorts) dengan pola yang dipelajari dari 6 video @taugrafi.id
(Jakarta–Bali, Surabaya–Labuan Bajo, Jogja–Karimunjawa, Jogja–Pangandaran,
Durian Simimang Banjarnegara, Domba Batur Banjarnegara).

Inti gayanya: **satu peta, satu cerita, angka konkret di setiap kalimat.**
Penonton diajak "jalan" di atas peta satelit sambil dijawab tiga pertanyaan yang selalu
ada di kepala mereka: *lewat mana, aman nggak, habis berapa?* (rute) atau
*apa itu, di mana persisnya, kapan waktunya?* (daerah).

> Nama akun untuk ajakan follow (di VO dan di layar) adalah **Lewat Sini Ajah**,
> bukan Tau Grafi: "Tulis di komentar dan follow Lewat Sini Ajah ya!"
>
> Tidak ada slot jualan / promosi produk / "keranjang kiri bawah". Bagian itu
> sengaja dibuang. Tips persiapan tetap ada, tapi tanpa menyebut produk.

## Langkah kerja

### 1. Tentukan jenis video
| Jenis | Kapan dipakai | Durasi | Jumlah kata VO |
|---|---|---|---|
| **A. Rute Perjalanan** | Ada titik asal → tujuan (touring motor, road trip, nyebrang pulau) | 90–180 dtk | 230–430 kata |
| **B. Keunikan Daerah** | Satu tempat/komoditas/hewan/kuliner/tradisi di satu wilayah | 55–65 dtk | 120–140 kata |

Kalau user hanya menyebut satu destinasi wisata tanpa asal, pakai **B** (fokus: apa
istimewanya, di mana persisnya, kapan terbaik ke sana, tips singkat). Kalau user menyebut
asal + tujuan, pakai **A**. Kalau ragu, tanyakan satu kali.

Kecepatan bicara VO asli: **2,2–2,7 kata/detik**. Pakai angka ini untuk menghitung durasi.

### 2. Kumpulkan fakta wajib
Jangan mengarang angka. Cari/verifikasi (web search bila tersedia); kalau tidak yakin,
tulis angka perkiraan dengan tanda `[CEK]` agar user memverifikasi.

**Musim saat video tayang.** Tentukan bulan tayang (default: bulan sekarang). Lalu
sesuaikan sorotan, peringatan "Aman nggak?", dan saran perlengkapan dengan kondisi bulan
itu:
- **Musim hujan (±Nov–Mar):** hujan sore, kabut, jalan licin, longsor di jalur
  pegunungan, ombak tinggi dan jadwal feri bisa batal. Saran: bawa jas hujan, berangkat
  pagi, cek info cuaca BMKG dan jadwal kapal.
- **Musim kemarau (±Apr–Okt):** terik dan panas di jalur pantai dan Pantura, debu,
  serta suhu sangat dingin di dataran tinggi (embun es Dieng biasanya Juli–Agustus).
  Saran: minum cukup, jaket tebal untuk dataran tinggi.
- **Musim liburan** (Lebaran, Natal–Tahun Baru, libur sekolah): macet dan antrean
  pelabuhan panjang. Saran: beli tiket feri lebih awal.
- Musim panen dan festival (durian, Dieng Culture Festival, dll.) hanya ditonjolkan
  kalau memang jatuh di sekitar waktu tayang. Kalau tidak, sebut sebagai "waktu terbaik"
  saja, bukan "sekarang".

Jangan menulis fenomena musiman (embun es, sabana menguning, musim panen) seolah sedang
terjadi kalau tidak cocok dengan bulan tayang.

**Rute (A):** kendaraan & konsumsi BBM (km/liter), 2 pilihan jalur + kota-kota yang
dilewati + jarak km tiap jalur, plus/minus tiap jalur, titik wajib berhenti,
penyeberangan (pelabuhan, nama kapal/operator, lama pelayaran, cara beli tiket),
sorotan pemandangan, spot di tujuan, harga bensin & tiket, estimasi makan + inap.

**Daerah (B):** nama lokal yang benar, kabupaten → kecamatan → desa, ketinggian (mdpl)
atau ciri geografis, 2–3 ciri khas sensorik/fisik, 1–2 fakta "wow" (harga, juara,
sejarah/tahun), sebaran lokasi di peta dengan penanda arah (sungai, gunung, perbatasan),
waktu terbaik (musim/bulan/jadwal acara), cara menikmatinya.

### 3. Tulis naskah per beat
Ikuti struktur di:
- `references/struktur-rute.md` untuk jenis A
- `references/struktur-daerah.md` untuk jenis B

Aturan bahasa, rumus kalimat, dan bank frasa ada di `references/gaya-bahasa.md`.
Contoh naskah asli (sudah dibersihkan dari jualan, dengan label beat) ada di folder `contoh/`.

### 4. Buat storyboard
Setiap beat = satu adegan. Untuk tiap adegan tentukan: tampilan peta (zoom, pin, garis
rute, penghitung km, sorotan wilayah), kartu foto "Ilustrasi AI" (lengkap dengan prompt
gambarnya), judul besar, pil keterangan, dan subtitle. Spesifikasi visual lengkap ada di
`references/storyboard-visual.md`.

### 5. Caption & hashtag
Rumus caption: `[Hook singkat dengan angka]? [Pertanyaan pilihan / ajakan]` lalu
4–5 hashtag: `#[asal][tujuan]` atau `#[NamaObjek]`, `#[tujuan/daerah]`,
`#[kategori]` (touringmotor, KulinerJateng, …), `#[kendaraan/provinsi]`, `#lewatsiniajah`.

### 6. Cek sebelum diserahkan
- [ ] Hook ≤ 10 detik, ada angka + pertanyaan "emang bisa?"-style
- [ ] Setiap beat punya minimal satu angka konkret (km, Rp, jam, mdpl, tahun, bulan)
- [ ] Rute: ada **2 pilihan jalur** dengan plus & minus, ada "Aman nggak?" dan "Habis berapa?"
- [ ] Daerah: ada **lokasi di peta dengan penanda arah** dan **waktu terbaik**
- [ ] Penutup berupa pertanyaan pilihan "A atau B?" + ajakan komentar (+ "follow Lewat Sini Ajah ya!" untuk rute)
- [ ] Peringatan, sorotan, dan saran perlengkapan sesuai **musim di bulan tayang** (hujan/kemarau/liburan)
- [ ] Tidak ada promosi produk
- [ ] Nama tempat ditulis benar (bukan versi salah dengar), angka bertanda `[CEK]` bila belum terverifikasi
- [ ] Total kata sesuai target durasi

## Format keluaran

Serahkan dalam urutan ini:

```markdown
# [Judul Video]  — Jenis: Rute / Daerah — Durasi target: ±XX dtk (YYY kata)

## Naskah VO
[Naskah utuh, satu paragraf per beat, siap dibaca/di-TTS]

## Storyboard
| # | Waktu | Beat | VO (kutipan) | Peta & animasi | Kartu foto (prompt Ilustrasi AI) | Judul besar | Pil | Subtitle (kata kunci **kuning**) |
|---|---|---|---|---|---|---|---|---|
| 1 | 0–8 | Hook | ... | ... | ... | ... | ... | ... |

## Daftar aset
- Peta: wilayah, titik pin, jalur (warna), kredit "Citra satelit: Esri | Rute: OpenStreetMap"
- Kartu foto: daftar prompt gambar berurutan
- Tokoh: [deskripsi konsisten, mis. pengendara jaket kuning, helm putih, syal pink, motor matic]

## Caption
[Caption + hashtag]

## Fakta yang perlu dicek
- [daftar angka/nama bertanda [CEK]]
```
