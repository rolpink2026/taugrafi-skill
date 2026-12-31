---
name: taugrafi-skill
description: Riset fakta + naskah + storyboard untuk video pendek 9:16 (Reels/TikTok/Shorts) yang menarasikan rute perjalanan, tempat wisata, atau keunikan daerah di Indonesia, dengan standar narasi Tau Grafi (angka konkret, lewat mana, aman nggak, habis berapa) dan tim pencari fakta (Google SERP/AI Overview, cadangan Bing/WebSearch, jarak motor/mobil dihitung sendiri). Pakai saat user minta "narasikan tempat X", "naskah/storyboard rute A ke B", "video rute/touring", "video keunikan daerah", atau menyebut taugrafi-skill / Tau Grafi / Lewat Sini Ajah. Kalau user juga minta videonya ("sekalian videonya", "narasi dan video", "pakai taugrafi skill semua"), kerjakan skill ini dulu lalu lanjut ke taugrafi-video-skill. Pakai juga saat user minta "revisi/perbaiki video durian (daerah, rute) yang sudah jadi" atau "perbarui taugrafi skill": bagian videonya dipasang dan diperbarui dari skill ini.
---

# taugrafi-skill: Riset, Naskah, dan Storyboard

## Kalau diminta membuat, merevisi, atau memperbarui VIDEO
Bagian video ada di `taugrafi-video-skill` (mesin 3D, stiker, panduan revisi). Supaya lengkap dan versi terbaru, alatnya dijalankan dari salinan GitHub. `SINI` = folder berkas ini.
1. Cari yang sudah terpasang: di samping `SINI`, di `~/.claude/skills/`, atau di `~/taugrafi/`.
   - Ada → perbarui: `python SINI/alat/perbarui.py --ke <folder yang berisi taugrafi-video-skill>`. Proyek video dan `node_modules` tidak disentuh, versi lama dicadangkan.
   - Belum ada → `python SINI/alat/perbarui.py --pasang ~/taugrafi`, lalu ikuti `~/taugrafi/taugrafi-video-skill/PASANG.md` bagian 2 sampai `cek_pasang.py` menulis SIAP DIPAKAI.
2. Baca `SKILL.md` di folder `taugrafi-video-skill` itu, lalu `references/selera-user.md`. Untuk revisi: `references/revisi.md`, jangan mulai dari nol.
3. Jalankan alatnya dari folder itu. Jangan memasang apa pun di `.claude/skills/synced/` atau `.claude/plugins/`: isinya bisa ditimpa kapan saja.

Skill ini menghasilkan **riset fakta, naskah VO, storyboard, dan caption**. Pembuatan MP4 ada di
skill terpisah, **`taugrafi-video-skill`** (lihat langkah 6). Keduanya bisa dipasang sendiri-sendiri.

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
| **C. Panduan Daftar Lokasi** | Beberapa tempat (lapak, spot acara, wisata) dalam satu kecamatan/kabupaten. Bawaan: gaya **Jelajah Menyala** | sampai 8 tempat ±170 dtk · lebih dari itu ±125 dtk | ±390 kata (Wonogiri) · ±270 kata (Karanganyar) |

Kalau user hanya menyebut satu destinasi tanpa asal, pakai **B**. Kalau user memberi **daftar beberapa tempat** di satu wilayah, pakai **C** (susunan: `taugrafi-video-skill/references/resep-jelajah-menyala.md`; `references/struktur-daftar.md` hanya untuk gaya lain yang disebut user). Kalau ragu, tanyakan sekali.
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
SERP + AI Overview (`alat/serp.py`) bila kuncinya ada, lalu browser, lalu WebSearch.
Hasilnya **dosir riset**. Aturan sumber dan status ikuti `references/riset-fakta.md`:
- Urutan sumber: resmi, lalu berita (≤12 bulan), lalu lapangan (Google Maps/ulasan), lalu
  Google SERP/AI Overview yang **hanya dipakai sebagai petunjuk**.
- Jarak dihitung sendiri dengan `alat/routes.py` (motor: Valhalla tanpa tol; mobil: OSRM + laporan tol).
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
- **Satu benang merah per naskah**, caranya bebas: cerita dari berita atau sejarah (Wonogiri), atau tipe orang (Karanganyar). Tepati apa yang disebut di pembuka. Bahan cerita: `references/daftar-daerah-durian.md`.
- **Patokan narasi daftar tempat: Wonogiri (`contoh/21`) dan Karanganyar (`contoh/22`)**, dua-duanya dipuji user (26-12-2026). Wonogiri mencari satu dusun; Karanganyar menjodohkan lapak dengan tipe orang. Tiap tempat satu hal yang cuma ada di sana, kalimat 8–9 kata dan saling menyambung. Selera user: `taugrafi-video-skill/references/selera-user.md`.
- **Daftar tempat (durian, kuliner, wisata, dll.) = gaya utama "Jelajah Menyala"** (pilihan user, 24-12-2026): **pembukanya beda tiap video** (jangan "Aku sudah petakan …" lagi) dan **jangan menahan info** (jangan "jawabannya di titik terakhir"; cukup "ikutin yuk"), permintaan user 25-12-2026, bank pembuka di `references/gaya-bahasa.md`; satu ciri khas terbukti per tempat. Susunan lengkap: `taugrafi-video-skill/references/resep-jelajah-menyala.md`; contoh naskah: `contoh/21` (Wonogiri, 7 titik) dan `contoh/22` (Karanganyar, 18 titik).
- **Cek silang sebelum kirim draf data** (pelajaran 25-12-2026, draf 1 Raja Durian Jatim). Baca ulang naskah, layar, dan deskripsi terhadap sumbernya, cari yang "benar secara huruf tapi menyesatkan":
  - persentase atau peringkat **selalu dengan tahunnya**, dan tahun di layar sama dengan yang sedang diucapkan;
  - bandingkan yang sejenis: provinsi dengan provinsi ("bukan **di** Sumatra"), bukan provinsi dengan pulau;
  - musim dan harga di satu baris harus milik durian yang **sama** (lato-lato Okt–Des jangan dipasangkan dengan panen raya Mar–Apr);
  - harga satu lapak jangan ditulis seolah harga umum, dan **satuannya selalu ditulis** (per buah / per kilo);
  - "sudah dilarang di sana": sebut siapa yang dilarang, di mana, dan sejak kapan;
  - tautan sumber harus benar-benar memuat angka yang diklaim, jadi buka lagi halamannya;
  - peta provinsi: pulau besarnya ikut (Madura termasuk Jawa Timur).
- **Daftar tempat yang ada video lapaknya** = gaya 13 "Jelajah Video": `taugrafi-video-skill/references/resep-jelajah-video.md` (contoh: Semarang). Susunan naskahnya sama dengan gaya utama, ditambah ending "Ratingnya bukan ngarang ya, semua dari ulasan asli di Google Maps", jadi semua "kata pembeli" wajib ada di data ulasannya.
- **Daftar tempat yang ada teks ulasannya** = gaya 14 "Jelajah Ulasan": `taugrafi-video-skill/references/resep-jelajah-ulasan.md` (contoh: Madiun, datanya `contoh/28-data-durian-madiun-maps.md`). Naskahnya: kalimat pembuka tentang jumlah titik tetapi **ucapannya beda tiap kota**, hook, "Rating di video ini asli lho …" di depan, satu komentar asli per tempat (persis, dengan umurnya), satu komentar yang mengeluh di bagian tips, dan **tanpa ajakan follow yang diucapkan**. User tidak menyebut gaya: tanya dulu, ini atau gaya utama. Peringatan `cek_naskah.py` soal jumlah tanda seru dan panjang kalimat boleh diabaikan (Madiun: 10 tanda seru, 6,7 kata per kalimat).
- **Ajakan datang ke satu acara** (festival, kirab, grebeg, pasar malam) = gaya 16 "Jelajah Hajatan": `taugrafi-video-skill/references/resep-jelajah-hajatan.md` (contoh: Festival Durian Doro, datanya `contoh/31-data-festival-durian-doro.md`). Naskahnya menjawab pertanyaan warga satu per satu: di mana, lewat mana, jam berapa, cara dapatnya; tanggal **dengan tahunnya** sejak awal, lalu pesan aman dan ajakan kirim. Kalau user mengirim komentar warga, itu bahan utamanya.
- **Topik data atau jenis** (musim, harga, varietas, satu provinsi) = gaya 12 "Jelajah Fakta": `taugrafi-video-skill/references/resep-jelajah-fakta.md`. Gambarnya jangan membocorkan jawaban sebelum diucapkan.
- **Info penting untuk penonton wajib disertakan** (permintaan user 25-12-2026: "jika ada info apa dan penting untuk penonton ya sertakan"). Sebelum menulis naskah, daftar semua info yang ada di data kiriman, lalu pilih tempatnya:
  - **Di video**: rating + jumlah ulasan, jam buka (termasuk hari yang beda, mis. Jumat), tutup hari apa, kisaran harga + tahunnya, garansi/icip, **waktu terbaik datang** (dari ulasan: "datang dekat jam buka, sorenya tinggal sedikit"), musim.
  - **Di deskripsi**: nomor telepon usaha yang memang terpampang di Google Maps, wajib untuk tempat yang di video ditulis "chat dulu", jamnya kosong, atau musiman; plus parkir, cara bayar, toilet. Ingatkan user mengecek nomornya masih aktif. Nomor tidak ditulis di gambar video (kecuali gaya 14, di kartu dan papan, atas izin user) atau disimpan di repo (bisa ganti, video tidak bisa diedit).
  - **Jam ramai** hanya kalau datanya lebih dari satu hari biasa. Data satu hari, apalagi hari libur, menyesatkan: tulis di laporan ke user, jangan di video.
  - Info yang sengaja tidak dipakai disebutkan ke user beserta alasannya.
- **Ide daerah durian berikutnya**: `references/daftar-daerah-durian.md` (22+ daerah, musim, keunikan, sumber, skor). Cek kabar panen dan bencana terbaru sebelum mulai.
- **"Penjual X" berarti yang menjual X-nya**: untuk durian, keluarkan toko es, olahan, bibit, dan kafe tanpa bukti jual buah, lalu laporkan yang dikeluarkan (permintaan user 25-12-2026). Contoh saringan 21 → 14 titik: `contoh/23-daftar-durian-malang.md`.
- **Lebih dari 8 tempat**: jelaskan 7–8 yang paling menarik, sisanya satu papan daftar ("Sebelas titik lainnya aku taruh di daftar ini … Screenshot dulu"). Kalau sisanya cuma 1–2, gabungkan ke adegan tetangganya, tidak perlu papan. Target ±2 menit, ±270 kata (kata user: versi 18 tempat "kepanjangan"). Contoh: `contoh/22-dosir-durian-karanganyar.md` bagian "Versi pendek".
- Struktur beat: `references/struktur-rute.md` (A) atau `references/struktur-daerah.md` (B)
- **Gaya bicara bawaan "Cerita Teman"** (sejak 21-12-2026, pasangan suara Citra sonic-3.6): kalimat 5–14 kata, 2–4 tanya-jawab sendiri, kalimat pertama berakhir ?/!, angka ditulis huruf & dibulatkan (maks 1 per kalimat), seru 1–3 kali, partikel tanpa koma, tanpa "halo guys". Rincian di `references/gaya-bahasa.md`.
- Bahasa, angka, dan bank frasa: `references/gaya-bahasa.md`
- **Tentukan panjang secara otomatis** dengan aturan di `references/kalibrasi.md` (beat inti dulu,
  4 beat tambahan diuji dengan syarat, lalu jenis panjang), dan tulis alasannya.
- **Kalibrasi terukur** (anggaran kata per beat, kepadatan angka, panjang kalimat, sudut yang
  sering terlewat, hal yang bukan gaya Tau Grafi): `references/kalibrasi.md`
- Contoh naskah asli Tau Grafi berlabel beat: `contoh/01`–`06`. **Baca semua contoh yang
  jenisnya sama** (rute: 01–04 dan 08 ringkas, daerah: 05–06; daerah sejarah: 09 Sumbu Filosofi Jogja, buatan skill ini; daftar lokasi: 21 Durian Wonogiri dan 22 Durian Karanganyar bagian "Versi pendek") sebelum menulis. Kolom "Layar" di contoh itu menggambarkan visual asli Tau
  Grafi; untuk tampilan, pakai gaya Lewat Sini Ajah.
- **Cek otomatis lalu revisi sampai lolos:** `python3 alat/cek_naskah.py naskah.md --jenis
  ringkas|rute1|etape|epik|daerah|menyala` (`menyala` = daftar tempat). Kalau gagal, potong fakta sampingan (jangan mempercepat bacaan),
  pindahkan angka ke "Habis berapa?", dan buang peringatan generik. Alat ini sudah diuji: keenam
  naskah asli Tau Grafi lolos.

### 4. Susun storyboard: apa, di mana, kapan
**Daftar tempat (Jelajah Menyala): lewati langkah ini.** Storyboard-nya dibuat `buat_storyboard.py` mengikuti `resep-jelajah-menyala.md`; tidak ada presenter, rambu, atau foto AI orang.

Ikuti `references/storyboard.md`:
- **Zona layar**: Z1 HUD atas, Z2 kartu, Z3 peta dan pengendara, Z4 judul dan pil, Z5 subtitle,
  Z6 HUD bawah, presenter di pojok kiri bawah.
- **Kata pemicu**: sisipan masuk 0,2–0,3 detik sebelum kata itu, tampil minimal 2,5 detik,
  dan visual berganti setiap 2–4 detik.
- **Tabel penyisipan penjelasan**: menentukan isi narasi apa diwujudkan sebagai sisipan apa,
  di zona mana, dan dengan animasi apa (pin, rambu hijau/kuning/biru, polaroid, label harga,
  struk, clipboard, kartu info tujuan, foto AI kocak, VS, kartu penutup).
- Rincian gaya visual dan template prompt gambar AI ada di `taugrafi-video-skill/references/visual-lsa.md`
  (kalau skill video terpasang). Tanpa skill video, cukup nama komponen dari tabel penyisipan.

### 5. Caption dan hashtag
`[Hook singkat dengan angka]? [Pertanyaan pilihan / ajakan]`, lalu 4–5 hashtag:
- `#[asal][tujuan]` atau `#[NamaObjek]`
- `#[tujuan/daerah]`
- `#[kategori]`
- `#[kendaraan/provinsi]`
- `#lewatsiniajah`

### 6. Lanjut ke video (opsional, skill terpisah)
Kalau user juga minta videonya ("sekalian videonya", "narasi dan video", "pakai taugrafi skill semua",
"lanjut pakai taugrafi-video-skill"):
1. Selesaikan dulu langkah 1–5 dan cek langkah 7. Video dibuat dari naskah yang sudah lolos.
2. Serahkan ke **`taugrafi-video-skill`**: naskah VO per beat, storyboard, tabel fakta, `routes.json`/`places.json`
   (keluaran `alat/routes.py`), dan daftar aset. Format serah-terima ada di skill video
   (`references/format-masukan.md`).
3. Kalau `taugrafi-video-skill` tidak terpasang, katakan ke user dan serahkan naskah + storyboard saja.

### 7. Cek sebelum diserahkan
- [ ] Hook ≤ 30 kata. **Rute**: angka + pertanyaan ala "emang bisa?". **Daerah**: sapaan/kontras + fakta wow (pertanyaan boleh, tidak wajib). **Daftar**: pembuka baru selagi pin jatuh, hook, lalu rute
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
- [ ] Foto asli berlisensi bebas dengan kredit; foto AI berlabel "Ilustrasi AI"; tidak ada foto yang diambil sendiri dari Google/Bing (foto kiriman user boleh, dengan kredit)
- [ ] Tidak ada promosi produk; nama tempat dieja benar

## Format keluaran

```markdown
# [Judul Video] — Jenis: Rute / Daerah / Daftar — Bulan tayang: [bulan] — Durasi: ±XX dtk (YYY kata)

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
