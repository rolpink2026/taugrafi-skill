# Tim Pencari Fakta

Narasi Tau Grafi terasa "joss" karena tiga hal, yang semuanya hasil riset:
1. **Angka konkret yang mengejutkan**: "cuma modal bensin 240 ribu", "harganya tembus Rp100 juta".
2. **Nama spesifik yang membuktikan si narator tahu**: Feri Roro Siginjai, aplikasi Ferizy,
   Taman Nasional Baluran, Durian Krantil dan Simas, Pelabuhan Kartini, Bukit Love.
3. **Sebab-akibat dan konteks**: "karena suhunya bisa turun hingga titik beku…", "karena stok
   bensin di pulau terbatas…", "sejak tahun 1970-an".

Riset dikerjakan sebagai **tim** dengan 4 peran. Kalau alat subagen tersedia, jalankan peran
1–3 **paralel**, lalu peran 4. Kalau tidak tersedia, kerjakan berurutan oleh satu agen.
Semua peran menulis ke **dosir riset** yang sama (format di bagian akhir).

## Alat pencarian (urutan prioritas)

1. **Google SERP + AI Overview**: `SEARCHAPI_KEY=proxy-injected python3 produksi/serp.py "<kueri>"`
   (lewat SearchApi.io; di sesi cloud kuncinya disimpan sebagai network secret untuk host
   `www.searchapi.io`, dan proxy menyisipkannya, jadi variabelnya cukup diisi placeholder; di
   komputer sendiri isi `SEARCHAPI_KEY` dengan kunci asli). Sudah diuji: AI Overview, sumber yang
   dikutip, People Also Ask, dan hasil organik bertanggal keluar. Hemat kuota: 5–8 kueri per
   topik, lalu buka sumbernya dengan web-fetch.
   Google punya indeks terlengkap, ditambah *People Also Ask* (pertanyaan yang benar-benar dicari
   orang = bahan hook) dan *Knowledge Graph* (jam buka, alamat, rating).
   **Cadangan otomatis Bing**: kalau kuota SearchApi habis atau kunci ditolak, `serp.py` beralih ke
   Bing (`--mesin bing` untuk memaksa). Hasil Bing dicek relevansinya; dari server cloud Bing sering
   memberi hasil kosong/acak (dikenali sebagai bot) dan skrip akan berkata "JANGAN dipakai". Dari
   komputer atau server sendiri, Bing biasanya normal.
   **Gambar**: `serp.py "<tempat>" --gambar` (Google Images, cadangan Bing `images/async`) hanya untuk
   **referensi** (melihat rupa tempat, bahan prompt AI). Jangan pasang gambar hasil pencarian di video.
2. **Browser** (Claude in Chrome, browser bawaan, computer use): buka
   `google.com/search?q=…&hl=id&gl=id`, lalu Google Maps untuk tempat (jam buka, foto papan
   tarif, ulasan terbaru).
3. **WebSearch** (alat pencarian bawaan): pakai kueri bahasa Indonesia yang sama; buka halaman
   sumbernya dengan web-fetch.
4. **User**: minta tempelkan AI Overview atau tangkapan layar kalau alat lain tidak mendapat hasil.

**AI Overview dan cuplikan SERP hanya petunjuk.** Contoh nyata: nama varian yang beredar di
media sosial ("Krantil") tidak dikenal Google, sedangkan varian yang terdokumentasi adalah
Sirouf, Mbenda, Keju, dan lain-lain. Pilih yang bisa dibuktikan.
 Fakta baru dianggap ada setelah halaman
sumbernya dibuka dan dicatat (penerbit, tanggal). Status ✅/🟡/🔴/⚠️ dijelaskan di `riset-fakta.md`.

## Peran 1: Pemandu Sudut (apa yang menarik)

Tugasnya mencari **bahan hook dan "wow"**, bukan sekadar data.

Kueri:
- `<tempat/rute>` (lihat AI Overview, Knowledge Graph, People Also Ask)
- `<tempat> unik`, `<tempat> keunikan`, `fakta menarik <tempat>`, `<tempat> viral`
- `<objek> termahal / terbesar / satu-satunya / juara / rekor`
- `sejarah <tempat/objek>`, `asal usul <objek>`
- `<asal> ke <tujuan> naik motor` (pengalaman orang: berapa jam, habis berapa, jalur favorit)
- `<tempat> wajib tahu`, `<tempat> tips`, `<tempat> jangan`

Cari dan beri nilai 1–3 untuk setiap kandidat sudut:

| Kriteria | Contoh dari video Tau Grafi |
|---|---|
| **Angka ekstrem atau murah tak terduga** | bensin Rp240rb Jakarta–Bali; domba Rp100 juta; 4 pulau dengan bensin Rp350rb |
| **Kontras dengan anggapan umum** ("biasanya… tapi…") | domba Indonesia berbulu tipis, tapi di Batur berbulu tebal |
| **Sebab-akibat geografis atau sejarah** | 1.600+ mdpl, titik beku, embun es; persilangan Merino sejak 1970-an |
| **Nama spesifik** (kapal, aplikasi, varian, kecamatan, jalan, landmark) | Siginjai, Ferizy, Krantil, Simas, Sigaluh, Madukara, Kalibening |
| **Manfaat praktis langsung** (hemat, aman, jalur terbaik) | Pansela mulus vs jalur tengah truk; wajib isi bensin sebelum menyeberang |
| **Bisa diperlihatkan di peta** | 3 kecamatan sentra durian dengan penanda sungai/perbatasan |
| **Waktu** (musim, jadwal, jam) | panen Desember–Februari; feri berangkat di jam tertentu |

Hasilnya: **3–5 sudut terbaik**, plus usulan **hook** (angka + pertanyaan) dan **penutup "A atau B?"**.

## Peran 2: Analis Data Keras

Isi semua kolom wajib (`riset-fakta.md` bagian 1). Untuk rute:
- jalur dihitung dengan `produksi/routes.py` (OSRM): 2 jalur alternatif, kota-kota yang dilewati, km per ruas
- BBM dari Pertamina; konsumsi motor dari spesifikasi pabrikan
- feri dari ASDP/Ferizy: tarif golongan motor + penumpang, lama pelayaran, jadwal
- tiket masuk dan parkir dari perda/dinas/pengelola
- penginapan dan makan: kisaran dari 3+ listing atau ulasan

Kueri: `tarif retribusi <kabupaten> <tahun>`, `perbup tarif objek wisata <kabupaten>`,
`tarif penyeberangan <pelabuhan>–<pelabuhan> golongan II motor <tahun>`,
`jadwal kapal <nama kapal> <bulan tahun>`, `harga pertalite <bulan tahun>`,
`konsumsi bbm <motor> km per liter`, `ketinggian <kecamatan> mdpl`.

## Peran 3: Reporter Lapangan

Cari kondisi **terkini** (3–6 bulan terakhir) dan yang relevan dengan **bulan tayang**:
- berita jalan rusak/perbaikan/penutupan, jalan baru, longsor, banjir rob
- ulasan Google Maps terbaru: harga nyata, antrean, kebersihan, ombak, parkir
- peringatan cuaca BMKG, gelombang tinggi, jadwal feri batal
- event atau musim: panen, festival, libur panjang
- tips dari kreator lokal atau forum motor: titik istirahat, SPBU terakhir, jalur favorit anak motor

Kueri: `<jalan/rute> rusak <bulan tahun>`, `<tempat> ulasan terbaru`, `<tempat> ramai libur`,
`gelombang tinggi <pantai> <bulan>`, `<jalur> macet truk`, `<tempat> <bulan> musim`.

## Peran 4: Verifikator

1. Cek silang setiap angka. Minimal 1 sumber resmi, atau 2 sumber independen.
2. Hitung ulang angka turunan (bensin, total) dan tulis rumusnya.
3. Tandai konflik (⚠️) dan pilih sumber yang tingkatnya lebih tinggi.
4. Cek ejaan nama tempat (pakai ejaan resmi atau OSM): "Sigaluh", bukan "Sigalu";
   "Madukara", bukan "Madukarah".
5. Buang fakta 🔴 dari naskah. Ganti kalimatnya, atau tanyakan ke user.

## Format dosir riset

```markdown
# Dosir: <topik> — bulan tayang <bulan tahun>

## Sudut terbaik (Peran 1)
1. <sudut> — nilai: angka 3 / kontras 2 / … — bukti: <sumber>
2. …
Usulan hook: "<…>"   Usulan penutup: "<A> atau <B>?"
People Also Ask: <daftar pertanyaan dari Google>

## Fakta keras (Peran 2)
| # | Fakta | Nilai | Status | Sumber (penerbit, tanggal, URL) | Rumus/catatan |

## Kondisi terkini & musim (Peran 3)
- <temuan> — <sumber, tanggal>

## Verifikasi (Peran 4)
- Konflik: …   Dihitung ulang: …   Dibuang: …   Ejaan: …
```

Naskah **hanya** boleh memakai isi dosir berstatus ✅ atau 🟡.
