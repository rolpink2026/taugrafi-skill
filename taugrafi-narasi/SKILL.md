---
name: taugrafi-narasi
description: Membuat video pendek 9:16 (Reels/TikTok/Shorts) yang menarasikan rute perjalanan, tempat wisata, atau keunikan daerah di Indonesia. Narasi dan storyboard memakai standar Tau Grafi (terbukti menaikkan view dan follow); tampilan memakai gaya Lewat Sini Ajah (peta rute bercahaya, polaroid, rambu, pop-up, foto AI kocak); didahului riset fakta bersumber. Bisa sampai render MP4. Pakai saat user minta "narasikan tempat X", "naskah/storyboard rute A ke B", "video touring", "video keunikan daerah", "bikin video peta", atau menyebut Tau Grafi / Lewat Sini Ajah.
---

# Narasi Tau Grafi × Visual Lewat Sini Ajah

Skill ini menggabungkan kekuatan dua akun:

| Bagian | Sumber standar | Kenapa |
|---|---|---|
| **Narasi, urutan cerita (beat), storyboard: apa yang tampil, di mana, kapan** | **Tau Grafi** (@taugrafi.id, 6 video dipelajari) | Terbukti membuat orang menonton sampai habis dan follow |
| **Tampilan: peta rute, polaroid, rambu, pop-up, foto AI kocak, presenter** | **Lewat Sini Ajah** (@lewatsiniajah, 2 video dipelajari) | Tampilannya paling menarik, tapi narasi dan faktanya lemah, jadi narasinya tidak dipakai |
| **Fakta** | Riset bersumber (`references/riset-fakta.md`) | Satu angka salah merusak kepercayaan |

Inti narasinya: **satu peta, satu cerita, angka konkret di setiap kalimat.** Jawab
pertanyaan yang ada di kepala penonton: *lewat mana, aman nggak, habis berapa?* (rute) atau
*apa itu, di mana persisnya, kapan waktunya?* (daerah).

> - Ajakan follow memakai nama **Lewat Sini Ajah**: di VO untuk video rute ("Tulis di komentar dan
>   follow Lewat Sini Ajah ya!"); untuk video daerah cukup di layar dan caption. Hashtag penutup `#lewatsiniajah`.
> - **Tidak ada slot jualan** / promosi produk / "keranjang kiri bawah". Tips persiapan tetap
>   ada, tanpa menyebut produk.

## Langkah kerja

### 1. Tentukan jenis video dan bulan tayang
| Jenis | Kapan dipakai | Durasi | Jumlah kata VO |
|---|---|---|---|
| **A. Rute Perjalanan** | Ada asal → tujuan (touring motor, road trip, menyeberang pulau) | 100–170 dtk | ringkas 180–200 · 1 pulau 240–270 · etape 250–280 · epik >1.000 km 380–420 kata |
| **B. Keunikan Daerah** | Satu tempat, komoditas, hewan, kuliner, atau tradisi | ±55 dtk | 115–135 kata |

Kalau user hanya menyebut satu destinasi tanpa asal, pakai **B**. Kalau ragu, tanyakan sekali.
Kecepatan VO: **2,2–2,7 kata/detik**.

**Bulan tayang** (default: bulan sekarang) menentukan sorotan, peringatan, dan perlengkapan:
- **Musim hujan (±Nov–Mar):** hujan sore, kabut, jalan licin, longsor di pegunungan, ombak
  tinggi, feri bisa batal. Saran: jas hujan, berangkat pagi, cek BMKG dan jadwal kapal.
- **Musim kemarau (±Apr–Okt):** terik di jalur pantai dan Pantura, debu, dataran tinggi sangat
  dingin (embun es Dieng biasanya Juli–Agustus). Saran: minum cukup, jaket tebal.
- **Musim liburan** (Lebaran, Natal–Tahun Baru, libur sekolah): macet, antrean pelabuhan,
  penginapan penuh. Saran: beli tiket dan pesan penginapan lebih awal.
- Musim panen dan festival hanya ditonjolkan kalau memang jatuh di sekitar bulan tayang.
  Kalau tidak, sebut sebagai "waktu terbaik".

Jangan menulis fenomena musiman seolah sedang terjadi kalau tidak cocok dengan bulan tayang.

### 2. Riset fakta oleh tim (wajib, sebelum menulis)
Jalankan **tim pencari fakta** (`references/tim-riset.md`): Pemandu Sudut (apa yang menarik,
hook), Analis Data Keras, Reporter Lapangan (paralel bila bisa), lalu Verifikator. Pakai Google
SERP + AI Overview (`produksi/serp.py`) bila kuncinya ada, lalu browser, lalu WebSearch.
Hasilnya **dosir riset**. Aturan sumber dan status ikuti `references/riset-fakta.md`:
- Urutan sumber: resmi, lalu berita (≤12 bulan), lalu lapangan (Google Maps/ulasan), lalu
  Google SERP/AI Overview yang **hanya dipakai sebagai petunjuk**.
- Jarak dihitung sendiri dengan OSRM (`produksi/routes.py`).
- Beri status ✅/🟡/🔴/⚠️ untuk setiap fakta. Hanya fakta ✅ dan 🟡 yang boleh masuk naskah.
- Serahkan tabel **Fakta & Sumber**.

Yang perlu dicari untuk **rute (A)**:
- kendaraan dan konsumsi BBM
- 2 pilihan jalur: kota-kota yang dilewati, km, plus dan minusnya
- titik wajib berhenti
- penyeberangan (pelabuhan, kapal, lama pelayaran, cara beli tiket)
- sorotan pemandangan dan spot di tujuan
- harga bensin, tiket, dan parkir
- perkiraan makan dan inap

Yang perlu dicari untuk **daerah (B)**:
- nama yang benar
- kabupaten, kecamatan, dan desa
- mdpl atau ciri geografis
- 2–3 ciri khas
- 1–2 fakta "wow"
- sebaran lokasi dengan penanda arah
- waktu terbaik dan cara menikmatinya

### 3. Tulis naskah (standar Tau Grafi)
- Struktur beat: `references/struktur-rute.md` (A) atau `references/struktur-daerah.md` (B)
- Bahasa, angka, dan bank frasa: `references/gaya-bahasa.md`
- **Tentukan panjang secara otomatis** dengan aturan di `references/kalibrasi.md` (beat inti dulu,
  4 beat tambahan diuji dengan syarat, lalu jenis panjang), dan tulis alasannya.
- **Kalibrasi terukur** (anggaran kata per beat, kepadatan angka, panjang kalimat, sudut yang
  sering terlewat, hal yang bukan gaya Tau Grafi): `references/kalibrasi.md`
- Contoh naskah asli Tau Grafi berlabel beat: `contoh/01`–`06`. **Baca semua contoh yang
  jenisnya sama** (rute: 01–04 dan 08 ringkas, daerah: 05–06) sebelum menulis. Kolom "Layar" di contoh itu menggambarkan visual asli Tau
  Grafi; untuk tampilan, pakai gaya Lewat Sini Ajah.
- **Cek otomatis lalu revisi sampai lolos:** `python3 produksi/cek_naskah.py naskah.md --jenis
  ringkas|rute1|etape|epik|daerah`. Kalau gagal, potong fakta sampingan (jangan mempercepat bacaan),
  pindahkan angka ke "Habis berapa?", dan buang peringatan generik. Alat ini sudah diuji: keenam
  naskah asli Tau Grafi lolos.

### 4. Susun storyboard: apa, di mana, kapan
Ikuti `references/storyboard.md`:
- **Zona layar**: Z1 HUD atas, Z2 kartu, Z3 peta dan pengendara, Z4 judul dan pil, Z5 subtitle,
  Z6 HUD bawah, presenter di pojok kiri bawah.
- **Kata pemicu**: sisipan masuk 0,2–0,3 detik sebelum kata itu, tampil minimal 2,5 detik,
  dan visual berganti setiap 2–4 detik.
- **Tabel penyisipan penjelasan**: menentukan isi narasi apa diwujudkan sebagai sisipan apa,
  di zona mana, dan dengan animasi apa (pin, rambu hijau/kuning/biru, polaroid, label harga,
  struk, clipboard, kartu info tujuan, foto AI kocak, VS, kartu penutup).
- Komponen dan gaya visualnya: `references/visual-lsa.md`, termasuk template prompt gambar AI
  dan aturan tokoh pemandu.

### 5. Caption dan hashtag
`[Hook singkat dengan angka]? [Pertanyaan pilihan / ajakan]`, lalu 4–5 hashtag:
- `#[asal][tujuan]` atau `#[NamaObjek]`
- `#[tujuan/daerah]`
- `#[kategori]`
- `#[kendaraan/provinsi]`
- `#lewatsiniajah`

### 6. (Opsional) Produksi MP4
Kalau user minta videonya, ikuti `references/produksi-video.md` dengan alat-alat di `produksi/`:
1. Data peta: OSRM dan citra Sentinel-2.
2. Voice-over: gTTS, lalu cek pelafalannya.
3. Gambar AI: Canva, dengan presenter yang konsisten.
4. Foto berlisensi: Wikimedia Commons.
5. Adegan: `render_lsa.py`.
6. Efek suara dan musik buatan sendiri, lalu `render_all.sh`.

Video **daerah** persis gaya Tau Grafi: `produksi/render_daerah.py` + storyboard JSON
(contoh `produksi/contoh_durian_tg/`). Contoh jadi rute: `produksi/contoh_ciamis_drini/` + `contoh/07-ciamis-drini-storyboard-lsa.md`.
Beri tahu user sebelum memakai kuota Canva, buat satu gambar uji dulu, dan periksa gambar
diam sebelum render penuh.

### 7. Cek sebelum diserahkan
- [ ] Hook ≤ 30 kata. **Rute**: angka + pertanyaan ala "emang bisa?". **Daerah**: sapaan/kontras + fakta wow (pertanyaan boleh, tidak wajib)
- [ ] Angka konkret di hook, jalur, dan "Habis berapa?" (beat lain boleh tanpa angka), **dan setiap angka ada di tabel Fakta & Sumber**
      dengan status ✅ atau 🟡 (yang 🟡 diucapkan dengan "sekitar"/"±"); 🔵 asumsi hanya untuk makan/inap di "Habis berapa?"
- [ ] Rute: **2 pilihan jalur** dengan plus dan minus, ada "Aman nggak?" dan "Habis berapa?"
- [ ] Daerah: **lokasi di peta dengan penanda arah** dan **waktu terbaik**
- [ ] Penutup: pertanyaan "A atau B?" + ajakan komentar; **rute**: + "follow Lewat Sini Ajah ya!" di VO;
      **daerah**: tanpa follow di VO (cukup di layar/caption)
- [ ] `cek_naskah.py` lolos (panjang, kepadatan angka, hook ≤ 30 kata, tanpa peringatan generik)
- [ ] Peringatan, sorotan, dan perlengkapan sesuai **musim di bulan tayang**
- [ ] Storyboard: setiap baris punya kata pemicu, zona, dan sisipan; tidak lebih dari 1 kartu besar +
      1 stiker + presenter; subtitle dan titik aktif tidak tertutup
- [ ] Foto asli berlisensi bebas dengan kredit; foto AI berlabel "Ilustrasi AI"; tidak ada foto Google/Bing
- [ ] Tidak ada promosi produk; nama tempat dieja benar

## Format keluaran

```markdown
# [Judul Video] — Jenis: Rute / Daerah — Bulan tayang: [bulan] — Durasi: ±XX dtk (YYY kata)

## Fakta & Sumber
| # | Fakta | Nilai di naskah | Status | Sumber (penerbit, tanggal) | Catatan |

## Keputusan panjang (rute)
| Beat tambahan | Lolos? | Bukti |
Jenis: ringkas / rute1 / etape / epik — target kata — alasan singkat

## Naskah VO
[satu paragraf per beat, siap dibacakan atau di-TTS]

## Storyboard
| # | Waktu | Beat | VO (potongan) | Kata pemicu | Peta & kamera | Sisipan (apa · di mana · masuk/keluar) | Teks layar | Presenter | SFX | Aset |

## Daftar aset
- Peta: wilayah, pin, jalur dan warnanya
- Gambar AI: daftar prompt berurutan (presenter memakai gambar referensi yang sama)
- Foto berlisensi: judul file, pemilik, lisensi
- Potongan presenter: pose yang dibutuhkan

## Caption
[caption + hashtag]

## Yang masih perlu dicek
[fakta 🔴/⚠️ dan hal yang cepat berubah]
```
