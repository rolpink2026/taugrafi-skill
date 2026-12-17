# Storyboard: Apa, Di Mana, Kapan

Urutan cerita (beat) dan narasi **mengikuti Tau Grafi**: lihat `struktur-rute.md` dan
`struktur-daerah.md`. Tampilan dan komponen visual **mengikuti Lewat Sini Ajah**: nama komponen
cukup dari tabel penyisipan di bawah; rincian gaya ada di `taugrafi-video-skill/references/visual-lsa.md`
(kalau skill video terpasang). Dokumen ini mengikat keduanya. Untuk setiap potongan narasi, tentukan
**apa** yang tampil, **di mana** di layar, dan **kapan** (pada kata apa).

## 1. Zona layar (1080×1920)

```
 y%   ┌──────────────────────────────┐
 0–3  │ kredit kecil / "Ilustrasi AI" │  ← kiri atas: label Ilustrasi AI · kanan atas: @lewatsiniajah
 3–9  │ HUD ATAS: chip total km · jam │  ← Z1 (mulai adegan rute; hook: judul 2 baris)
10–45 │                              │
      │   KARTU / FOTO / RAMBU BESAR  │  ← Z2 (satu sisipan besar saja)
45–68 │   PETA: pengendara + pin +    │  ← Z3 (kamera menjaga pengendara di ±50%)
      │   label jalan                 │
62–72 │   JUDUL BESAR + PIL           │  ← Z4
74–80 │   SUBTITLE (kata kunci kuning)│  ← Z5
82–93 │   HUD BAWAH: chip info + bar  │  ← Z6 (adegan rute)
      │   progres "±xx km lagi"       │
93–99 │ kredit citra/peta/foto        │
      └──────────────────────────────┘
 Pojok kiri bawah (x 0–25%, y 70–100%): PRESENTER potongan (tinggi ≤ 26% layar)
 Pojok kanan atas Z2: STIKER kecil (cap, label harga) menempel di sudut kartu
```

Aturan tata letak:
- **Maksimal tiga lapis sekaligus**: 1 sisipan besar (Z2), 1 stiker kecil, dan 1 presenter.
  Subtitle dan HUD selalu ada.
- **Jangan tutupi pengendara atau pin aktif.** Kalau Z2 terpakai, geser kamera supaya titik aktif
  berada di y ±55%.
- **Subtitle tidak boleh tertutup.** Presenter boleh menyentuh tepi kiri subtitle, tapi tidak
  menutup kata kunci.
- **Adegan foto layar penuh** (hook, tiba, aman, penutup) memakai gradasi gelap di atas
  (0–28%) dan bawah (64–100%) supaya teks terbaca.

## 2. Kapan: sinkron dengan kata pemicu

- **Kata pemicu** adalah kata di VO yang memunculkan sisipan, misalnya nama tempat, angka,
  "wajib", "tapi", "aman", atau "habis berapa".
- Sisipan **masuk 0,2–0,3 detik sebelum** kata pemicu diucapkan, supaya mata sudah melihat saat
  telinga mendengar.
- Sisipan **tampil minimal 2,5 detik** dan keluar paling lambat 0,5 detik setelah kalimat
  terkait selesai.
- **Pergantian visual setiap 2–4 detik.** Gaya Lewat Sini Ajah tidak pernah diam: kalau tidak ada
  sisipan baru, peta tetap bergerak (garis rute ditarik, kamera mengikuti, zoom pelan).
- **Pergantian adegan (beat)** memakai transisi: whoosh, kilat putih 0,2 detik, atau geser.
- **Hitung waktu** dari panjang teks: kecepatan VO sekitar 2,4 kata/detik. Setelah file VO jadi,
  waktu subtitle dibagi proporsional dengan jumlah huruf per potongan kalimat (otomatis di
  `render_base.py`).

## 3. Penyisipan penjelasan: apa, di mana, bagaimana

Pakai tabel ini untuk memilih sisipan dari isi narasi:

| Isi narasi | Sisipan (apa) | Di mana | Bagaimana (animasi, SFX) |
|---|---|---|---|
| Nama tempat baru disebut | **Pin merah + label kotak putih** di peta, dan **polaroid** foto tempat kalau penting | Pin di Z3, polaroid di Z2 | pin memantul masuk + *pop*; polaroid jatuh miring ±3° + *whoosh* |
| Arah atau jalur ("lurus", "lewat", "belok") | **Rambu hijau** (panah + nama jalan + kotak km) | Z2 | pop memantul, tahan sampai kota berikutnya |
| Pindah ke jalan lain | **Label nama jalan** di bawah pengendara, misalnya "Jl. Wonosari ↘ tenggara" | Z3, di bawah ikon | ganti teks saat ruas berganti |
| Peringatan ("tapi", "hati-hati", "sepi", "macet", "tanjakan") | **Rambu kuning belah ketupat + pita teks** | Z2 | pop + sedikit goyang; kata merah di subtitle |
| Berhenti, istirahat, SPBU | **Papan biru "ISTIRAHAT DULU"** + polaroid tempat | Z2 | pop + *ding* |
| Mampir ke tempat lain (opsional) | **Papan coklat "MAMPIR SEBENTAR"** + polaroid + 2 poin | Z2 | geser dari kanan |
| Angka uang (tiket, bensin, makanan) | **Label harga gantung** "15 RIBU" atau **struk** | Label menempel di sudut kartu; struk di Z2 | label berayun; baris struk muncul satu per satu + *ding*, total + *ka-ching* |
| Ringkasan biaya ("habis berapa?") | **Struk "BIAYA SEKALI JALAN"** + **ledakan total** + presenter menghitung uang | Struk di Z2, ledakan di Z4, presenter di pojok kiri bawah | baris mengetik, garis bawah merah pada total |
| Syarat aman ("aman nggak?") | **Papan biru "AMAN UNTUK MATIC?"** dengan ikon ✔ hijau dan ⚠ kuning | Z2 atau di tengah layar | centang muncul satu per satu + *ding* |
| Tips persiapan | **Clipboard "TIPS WAJIB"** dengan kotak centang | Z2 | kotak dicentang satu per satu |
| Fakta tujuan (tiket, parkir, buka, waktu terbaik) | **Kartu info tujuan**: foto + grid 2×3 fakta dengan sorotan kuning | Z2, lebar penuh | turun dari atas, nilai muncul berurutan |
| Fakta "wow" atau klimaks | **Judul besar di tengah atas**, peta polos, tanpa kartu (sekali per video) | Z1–Z2 | ketik huruf demi huruf + *rise* |
| Emosi atau humor ("dompet nangis", "kehujanan", "kaget") | **Foto AI kocak presenter** (ekspresi berlebihan) atau **potongan presenter** | Foto di Z2 atau layar penuh; potongan di pojok kiri bawah | masuk memantul dari bawah, napas naik-turun pelan |
| Tiba di tujuan | **Foto layar penuh** + "SAMPAI!" + konfeti + presenter melambai | layar penuh | kilat putih + *ka-ching* |
| Penutup "tim A atau tim B?" | **Polaroid VS** (2 foto + lencana VS) | Z2 | dua polaroid masuk dari kiri dan kanan, VS memantul |
| Ajakan akhir | **Kartu penutup**: polaroid tujuan + tombol 💬 🔖 👤 / KOMEN SIMPAN FOLLOW + @akun | Z2–Z4 | tombol muncul berurutan + *pop* |

## 4. Format storyboard (diserahkan bersama naskah)

Satu baris = satu potongan VO (1 kalimat atau anak kalimat, ±3–6 detik).

```markdown
| # | Waktu | Beat | VO (potongan) | Kata pemicu | Peta & kamera | Sisipan (apa · di mana · masuk/keluar) | Teks layar (judul/pil/HUD) | Presenter | SFX | Aset |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 0:00–0:03 | Hook | "Ciamis ke Pantai Drini Jogja naik motor," | "Drini" | — (foto penuh) | Foto AI presenter di tebing Drini · layar penuh · zoom 1.0→1.12 | "CIAMIS – DRINI" / "NAIK MOTOR!" (stroke tebal) | — | pop ×2 | ai/hook.png |
| 2 | 0:03–0:05 | Hook | "cuma modal bensin 70 ribu sekali jalan." | "70 ribu" | — | Label harga gantung "BENSIN 70rb" · kanan Z2 · masuk 0:02.4 | — | — | pop | — |
```

Kolom **Aset** berisi nama file atau prompt AI (kalau `taugrafi-video-skill` terpasang, pakai template prompt di `references/visual-lsa.md`-nya; kalau tidak, tulis deskripsi gambar 1 kalimat). Foto asli
wajib berlisensi bebas (Wikimedia Commons CC BY/BY-SA, atau domain publik) dan kreditnya
ditulis di layar. Foto dari Google Images atau Bing tidak boleh dipakai.

## 5. Ritme per jenis video

**Rute (90–180 detik):**

| Beat | Waktu | Visual dominan |
|---|---|---|
| Hook | 0–10 dtk | Foto AI kocak presenter layar penuh, lalu kilat ke peta utuh dengan dua jalur |
| Persiapan | 5–12 dtk | Clipboard "TIPS WAJIB" atau polaroid servis + presenter menunjuk |
| Jalur 1 | 10–20% | Peta mengikuti pengendara; rambu hijau tiap kota besar; polaroid kondisi jalan; label jalan |
| Jalur 2 | 10–15% | Kamera mundur ke peta utuh, lalu ikuti jalur 2 berwarna lain; rambu kuning untuk minusnya |
| Titik berhenti | 5–8% | Papan biru "ISTIRAHAT DULU" + polaroid SPBU atau warung |
| Penyeberangan / sorotan | 8–15% | Polaroid feri atau pemandangan; garis rute menyeberang laut; papan coklat "MAMPIR SEBENTAR" |
| Tiba | 5–8% | Foto layar penuh + "SAMPAI!" + konfeti, lalu kartu info tujuan |
| Aman nggak? | 5–8% | Papan biru "AMAN UNTUK MATIC?" ✔/⚠ + presenter kaget |
| Habis berapa? | 10–15% | Struk "BIAYA SEKALI JALAN" + ledakan total + presenter menghitung uang |
| Penutup | 5 dtk | Polaroid VS, lalu kartu penutup dengan tombol |

**Daerah (sekitar 60 detik):** foto AI kocak sebagai hook, lalu peta dengan wilayah disorot,
kartu ciri khas dengan cap ("VIRAL", "JUARA"), sebaran lokasi di peta (blob kecamatan), kartu
"kapan", dan penutup VS.
