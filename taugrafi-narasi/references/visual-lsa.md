# Gaya Visual Lewat Sini Ajah (LSA)

Dipelajari dari dua video @lewatsiniajah: "Tugu Jogja ke Pantai Krakal" (rute, 124 dtk)
dan "Kedai Makan Mbak Pesta" (kuliner + rute, 159 dtk). Narasinya **tidak** dipakai (narasi
mengikuti Tau Grafi); yang diambil adalah tampilan, animasi, peta, dan pop-up.

Kesan keseluruhannya: **peta navigasi gelap yang hidup, ditempeli polaroid dan rambu seperti
scrapbook, dengan tokoh pemandu AI yang ekspresif dan lucu.**

Kolom **Status kode** menunjukkan apakah komponen sudah ada di `produksi/`
(`render_base.py` dan `contoh_ciamis_drini/render_lsa.py`):
- ✅ sudah ada
- 🟡 versi sederhana
- ⬜ belum dibuat, kerjakan saat dibutuhkan

## 1. Peta rute

| Unsur | Deskripsi | Status kode |
|---|---|---|
| Latar | Citra satelit gelap kebiruan (Sentinel-2 cloudless 2016, CC BY 4.0) dengan **jaringan jalan OSM putih tipis**; garis pantai/batas wilayah bercahaya tosca | 🟡 citra ✅, jaringan jalan ⬜ (butuh Overpass API) |
| Sudut kamera | **Miring 3D** (pitch ±45°) saat mengikuti pengendara; tegak lurus saat menampilkan peta utuh | ⬜ (sekarang tegak lurus) |
| Garis rute | **Emas bercahaya** (inti kuning muda + glow oranye lebar), ditarik progresif di belakang pengendara; jalur kedua warna lain (hijau/tosca) | ✅ (glow berlapis) |
| Pengendara | **Stiker kartun presenter di atas skuter** (bukan titik), sedikit memantul | 🟡 (ikon bulat); buat stiker dari pose AI + chroma |
| Label jalan | Pita hijau kecil di bawah pengendara: "Jl. Wonosari ↘ tenggara" + km kecil "10,8 km" | ⬜ |
| Pin | Pin merah + label kotak putih huruf merah; tujuan = pin kuning dengan ikon kategori (pantai/kuliner) + pita "pantai" | ✅ merah, ⬜ pin kategori |
| HUD atas | Dua chip gelap: "⛽ ±70,3 km" dan "🕑 ±2 jam" | 🟡 (chip info di bawah) |
| HUD bawah | Bar progres: ikon start merah, ikon tujuan, titik pengendara, teks "±50,3 km lagi" | ✅ |
| Kredit | "Citra © EOX Sentinel-2 cloudless 2016 (CC BY 4.0) · Peta © OpenStreetMap" di dasar layar | ✅ |

Gerak kamera: mulai dari **peta utuh** (asal–tujuan, garis ditarik), lalu **zoom masuk ke titik
start** (pin "MULAI"), lalu **ikuti pengendara**, lalu **zoom keluar** di akhir rute untuk
biaya dan penutup.

## 2. Kartu dan pop-up

| Komponen | Ciri | Dipakai untuk | Status kode |
|---|---|---|---|
| **Polaroid** | Bingkai putih, foto 4:3, **selotip washi** di tepi atas, miring ±2–4°, **ikon kategori** di sudut kiri atas (kotak berwarna), judul tebal kapital + 1 baris keterangan abu-abu; label kecil "Ilustrasi AI" atau kredit foto | Tempat, kondisi jalan, SPBU, kuliner | 🟡 (kartu foto berlabel, belum ada selotip dan kemiringan) |
| **Rambu hijau jalan** | Panah putih + nama jalur + keterangan + kotak "Krakal 70 km" | Arah/jalur | ✅ |
| **Rambu kuning** | Belah ketupat kuning bergaris hitam, ikon (tanjakan, !, bulan) + pita teks gelap | Peringatan | ✅ (ikon "!") |
| **Papan biru** | Kotak biru berbingkai putih ala rambu info: "ISTIRAHAT DULU", "AMAN UNTUK MATIC?" + baris ✔/⚠ | Istirahat, syarat aman | ⬜ (pakai kartu centang gelap) |
| **Papan coklat wisata** | "📷 MAMPIR SEBENTAR" + polaroid + 2 poin | Mampir ke tempat lain | ⬜ |
| **Kartu info tujuan** | Polaroid + grid fakta (Tiket terpadu, Parkir motor, Seafood, Buka, Paling enak, Catatan) dengan sorotan kuning/oranye | Fakta tujuan | ⬜ |
| **Struk** | Kertas putih, judul "BIAYA SEKALI JALAN", baris huruf mesin ketik + nilai bersorot kuning, garis bawah merah pada total, catatan "*dibulatkan · tarif bisa berubah" | Habis berapa | ✅ (struk) |
| **Clipboard** | Papan klip coklat + kertas "TIPS WAJIB" + kotak centang yang dicentang berurutan | Tips | ⬜ (pakai kartu centang) |
| **Label harga gantung** | Tag putih bertali, angka besar hijau "9 RIBU" | Satu harga | ✅ |
| **Cap stempel** | Kotak bergaris ganda miring, merah atau hijau: "VIRAL", "FAVORIT", "WORTH IT", "KALAP!", "WAJIB" | Penekanan, humor | ✅ |
| **Ledakan** | Bintang kuning bergerigi + teks merah: "Rp39 RIBU KENYANG!" | Total, klimaks | ✅ |
| **Papan kapur menu** | Papan hitam berbingkai kayu: "PESAN APA DI SINI?" + daftar item + stempel BOLEH/WAJIB | Kuliner | ⬜ |
| **Papan TUTUP** | Gantungan merah "TUTUP setiap hari Senin" + kalender kecil | Jadwal tutup | ⬜ |
| **Kartu rating** | ★★★★★ 4,6 + jumlah ulasan Google | Tempat makan | ⬜ |
| **Chip status** | "BERANGKAT 07.20" hijau, "MASIH TUTUP" merah | Jam | ⬜ |
| **Judul hook** | 2 baris di pita putih/kuning: "70 KM KE KRAKAL" / "BENSIN CUMA **12** RIBU?" (angka merah) | Hook | 🟡 (judul stroke tebal) |
| **Polaroid VS** | 2 polaroid miring + lencana kuning "VS" + pita "TIM KARANG / TIM SEAFOOD" | Penutup | 🟡 (layar terbelah) |
| **Kartu penutup** | Polaroid tujuan + 3 tombol ikon (💬 komen, 🔖 simpan, 👤+ follow) | Ajakan akhir | 🟡 (tombol teks) |

Animasi standar:
- **Masuk**: memantul (back-out, 0,3 detik) atau jatuh miring.
- **Keluar**: mengecil 0,25 detik.
- **Diam**: goyang ±2° atau "napas" skala 1–1,02.
- **Teks hook**: muncul kata demi kata.
- **Struk**: baris mengetik.
- **Centang**: muncul satu per satu.

## 3. Tokoh pemandu (presenter) dan foto AI kocak

- **Tokoh tetap**: perempuan muda Indonesia, kerudung krem, kardigan pink, jeans, sepatu putih,
  helm putih, skuter merah-putih. Gunakan **gambar referensi yang sama** setiap membuat gambar
  baru supaya wajahnya konsisten. Simpan media id-nya di catatan proyek.
- **Humor** datang dari ekspresi berlebihan dan situasi yang lebay tapi dekat dengan penonton:
  rebutan makanan, dompet menangis melihat struk, basah kuyup kehujanan, kaget melihat
  tanjakan, kalap di prasmanan, tertidur di warung, atau berlagak pembalap di jalan lurus.
- **Potongan presenter** untuk pojok layar: badan penuh di latar hijau polos `#00FF00`, lalu
  dipotong dengan `produksi/chroma.py`. Pose wajib: menunjuk, kaget, melambai, menghitung uang,
  dan berpikir.
- **Label "Ilustrasi AI"** wajib tampil kecil di setiap foto AI.

### Template prompt (Canva generate-image, sertakan gambar referensi presenter)
- Adegan: `Photorealistic photo of the same young Indonesian woman from the reference image (beige hijab, pink cardigan, jeans, white helmet) <aksi> at <tempat spesifik, Indonesia>, <cuaca sesuai bulan tayang>, natural light, no text, no logos.`
- Kocak: `... with an exaggerated comedic expression: <situasi, mis. hugging her empty wallet and crying while holding a long receipt> ...`
- Potongan: `... full body, <pose>, isolated on a perfectly flat solid pure green (#00FF00) chroma key background, even studio lighting, no shadows on the background, no text.`
- Pemandangan tanpa orang: `Photorealistic aerial drone photo of <tempat> ..., no people, no text.`
- Rasio: 4:3 untuk polaroid, 9:16 untuk layar penuh, 3:4 untuk potongan presenter.

## 4. Warna dan huruf

| Unsur | Nilai |
|---|---|
| Rute aktif | emas `#FFC83D` dengan glow `#FF8C1A` |
| Jalur alternatif | hijau `#2ECC71` atau tosca `#2BD9D9` |
| Peringatan | kuning `#FFCC1A` + hitam |
| Info | biru `#2E6FE0` |
| Bahaya / total | merah `#E53935` |
| Sorotan teks | kuning `#FFD54A` |
| Huruf | Poppins ExtraBold (judul, label, tombol), Poppins SemiBold (subtitle, isi kartu); huruf mesin ketik/monospace untuk struk; Playfair Display ExtraBold hanya untuk judul ala Tau Grafi bila perlu |
| Subtitle | putih, kata kunci kuning, kata peringatan merah, garis tepi hitam tipis + bayangan |

## 5. Audio

- **VO**: suara perempuan bahasa Indonesia, sekitar 2,4 kata/detik. Kalau memakai TTS, transkripsi
  balik untuk memeriksa nama tempat dan angka.
- **Musik latar**: lo-fi ringan sekitar 92 bpm, −24 dB di bawah VO, fade in/out.
- **SFX**:
  - *pop*: setiap stiker, pin, atau rambu
  - *whoosh*: pergantian adegan
  - *ding*: setiap centang atau baris struk
  - *ka-ching*: total biaya dan "SAMPAI!"
  - *rise*: klimaks

  Semua SFX dibuat sendiri dengan `produksi/sfx.py` sehingga bebas hak cipta.
