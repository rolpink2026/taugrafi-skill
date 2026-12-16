# Spesifikasi Visual & Storyboard

Semua video memakai **satu kerangka visual yang sama**. Kesannya seperti "infografis peta
yang bergerak": latar peta satelit tidak pernah hilang, dan hampir tidak ada potongan keras
(hard cut). Pergantian adegan dilakukan dengan transisi halus di atas peta yang sama.

Ukuran: **1080×1920 (9:16)**, ±30 fps.

## Lapisan layar (dari belakang ke depan)

1. **Peta satelit penuh layar.** Citra satelit bernuansa hijau tua dan laut biru tua,
   dengan nama kota dan jalan bergaya OpenStreetMap. Kredit kecil di bagian bawah adegan
   pembuka: `Citra satelit: Esri | Rute: OpenStreetMap`.
2. **Grafis peta:**
   - **Garis rute** yang tergambar perlahan. Warna merah untuk rute yang sedang dijalani.
     Saat membandingkan dua jalur, jalur pertama **hijau** dan jalur kedua **oranye**
     (atau sebaliknya, asal konsisten).
   - **Ikon pengendara** kecil yang bergerak di ujung garis. Kamera mengikuti (zoom-in
     ±kota), lalu zoom-out ke pulau atau peta Jawa saat pindah bagian besar.
   - **Penghitung km**: label putih dengan teks merah (mis. `299 km`) di bawah ikon,
     angkanya naik terus selama perjalanan.
   - **Pin kota**: penanda merah dengan label kotak putih berhuruf kapital merah
     (`SEMARANG`, `PELABUHAN KETAPANG`, `TN BALURAN`).
   - **Video daerah**: batas kabupaten disorot **kuning keemasan semi-transparan** dengan
     garis tepi putih. Kecamatan ditandai **lingkaran/blob berwarna** (hijau, biru, ungu)
     dengan pin dan label kecil. Sungai digambar sebagai garis hijau-tosca dengan label
     (`SUNGAI SERAYU`).
3. **Kartu foto "Ilustrasi AI".** Foto realistis dalam kotak berbingkai putih
   bersudut membulat, di sepertiga atas layar (±8–42% tinggi), dengan label kecil
   `Ilustrasi AI` di bawahnya. Kalau yang dipakai foto asli, labelnya `Foto Dokumentasi`. Kartu berganti setiap topik berganti (±6–20 detik sekali),
   dengan transisi crossfade atau geser.
4. **Teks** (tiga tingkat):
   - **Judul besar**: huruf serif tebal (mirip Playfair Display Bold), **kuning keemasan**,
     kapital, kadang dua baris (baris kedua lebih kuning atau lebih besar). Muncul huruf demi
     huruf seperti diketik. Contoh: `1. JALUR PANTURA`, `DOMBA Rp100 JUTA`, `AMAN NGGAK?`,
     `RINCIAN MODAL`.
   - **Pil keterangan**: kapsul berwarna dengan teks putih kapital kecil.
     - Oranye: ciri utama/info inti (`MANIS LEGIT · BIJI KEMPIS · TEBAL`, `UJUNG UTARA BANJARNEGARA`)
     - Hijau: prestasi/hal positif (`JUARA KONTES NASIONAL`, `MAKAN LANGSUNG DI KEBUN PETANI`)
     - Biru: info teknis / ajakan (`TITIK BEKU & EMBUN ES`, `TULIS JAWABANMU DI KOMENTAR`)
     - Merah: nama acara atau angka puncak (`KONTES DOMBA BATUR BANJARNEGARA`, `PULUHAN HINGGA RATUSAN JUTA / EKOR`)
     - Di video rute, di bawah judul sering ada **baris ringkasan kecil** berisi urutan
       kota: `Jogja → Solo → Purwodadi → Kudus → Jepara (Landai)`.
   - **Subtitle**: huruf sans tebal putih (mirip Poppins SemiBold) dengan bayangan, satu
     baris, di ±78–82% tinggi. **Kata kunci berwarna kuning** (nama tempat, angka, kata
     penting), kadang **merah** untuk peringatan. Teks subtitle adalah versi ringkas
     VO, bukan transkrip kata per kata.

## Zona tata letak (persentase tinggi layar)
| Zona | Video rute | Video daerah |
|---|---|---|
| Kartu foto | 3–42% | 4–42% |
| Ikon pengendara + km | 45–68% (bergerak) | — |
| Judul besar | ±68–72% | ±48–52% |
| Pil | (baris ringkasan kecil ±74%) | ±66–70% |
| Subtitle | ±80% | ±78% |

**Adegan pembuka video rute** berbeda: tanpa kartu foto. Peta satu pulau atau lebih
terlihat utuh, judul dua baris di atas (`JAKARTA – BALI` / `BENSIN CUMA 240RB?`), pin
asal dan tujuan, lalu garis rute ditarik dari asal ke tujuan.

**Adegan "Rincian modal"**: daftar dengan **centang hijau** yang muncul satu per satu
(`Bensin BeAT 1x Jalan ≈ Rp240rb`, `Feri Ketapang–Gilimanuk ≈ Rp30rb`,
`Makan & Inap 2 Malam ≈ Rp700rb`), lalu total besar kuning `± Rp1 JUTAAN!`.
Latar: peta zoom-out dengan seluruh rute.

**Adegan klimaks (fakta "wow")**: kartu foto disembunyikan, peta polos, judul pindah ke
tengah atas dua baris (baris 1 putih, baris 2 kuning lebih besar), mis. `JUARA KONTES TEMBUS`
/ `RATUSAN JUTA!`. Dipakai sekali saja per video, di angka paling mengejutkan.

**Adegan "Aman nggak?"**: judul kuning + 2 baris centang syarat aman.

**Adegan penutup**: peta zoom-out penuh dengan kedua jalur berwarna, judul dua baris
`TIM PANTURA CEPAT` / `ATAU SELATAN SANTAI?` (atau `PILIH JALUR MANA?` /
`TIMUR ATAU BARAT?`), lalu teks `FOLLOW LEWAT SINI AJAH`. Video daerah ditutup judul
pertanyaan (`MANIS ATAU PAHIT?`) + pil biru `TULIS JAWABANMU DI KOMENTAR`, lalu fade.

## Tokoh (video rute)
Satu tokoh konsisten di semua kartu foto: **pengendara berjaket puffer kuning, helm
putih, syal/kerudung pink, celana jeans, motor matic** (BeAT/NMAX sesuai rute). Pose
yang dipakai:
- dari belakang sedang melaju di jalan (paling sering)
- berdiri di samping motor (persiapan/servis)
- duduk istirahat di warung kopi pinggir jalan
- duduk di motor di area antre pelabuhan
- menaiki ramp kapal feri
- berdiri memandang pantai/tebing saat tiba di tujuan (golden hour)

## Template prompt kartu foto
Gaya: foto realistis, cahaya alami (pagi atau golden hour), orientasi lanskap 4:3, tanpa teks.

- Rute: `Photorealistic photo, rear view of a rider in a yellow puffer jacket, white helmet and pink scarf riding a [Honda BeAT/scooter] on [deskripsi jalan: wide flat Pantura highway with trucks / quiet green southern road / straight road through Baluran savanna with mountain], [waktu], natural light, 4:3`
- Istirahat: `… sitting on a wooden bench at a roadside coffee stall, scooter parked beside, …`
- Pelabuhan: `… sitting on scooter at [Ketapang] ferry port waiting area, ferry in background, …`
- Feri: `… riding scooter up the ramp into a Ro-Ro ferry, …`
- Tiba: `… standing next to scooter on a cliffside coastal road overlooking [beach], golden hour, …`
- Daerah: `Photorealistic photo of [objek: halved Simimang durian on wooden table / woolly Batur sheep on green grass / frosty potato fields on Dieng plateau at dawn], [konteks lokal], natural light, 4:3`

## Ritme
- Ganti **judul besar** setiap beat (±8–20 detik).
- Ganti **subtitle** setiap 1 kalimat VO (±3–5 detik).
- Ganti **kartu foto** setiap pergantian lokasi atau topik.
- Peta selalu bergerak pelan (pan/zoom/garis rute), tidak pernah diam total.
