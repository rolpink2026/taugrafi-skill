# Struktur Jenis A — Rute Perjalanan

Dipelajari dari: Jakarta–Bali (178 dtk), Surabaya–Labuan Bajo (114 dtk),
Jogja–Karimunjawa (105 dtk), Jogja–Pangandaran (96 dtk).

Panjang naskah **mengikuti anggaran kata di `kalibrasi.md`**: rute 1 pulau 240–270 kata (±100 dtk),
rute etape lintas pulau 250–280 kata, rute epik >1.000 km 380–420 kata. Angka menumpuk di
"Habis berapa?"; beat lain 0–2 angka. Cek dengan `produksi/cek_naskah.py`.

**Urutan fleksibel:** beat "Titik wajib berhenti" boleh diletakkan di jalur tempat titik itu
berada (sebelum atau sesudah Jalur 2), seperti di contoh Jakarta–Bali. Kalau rute tanpa feri,
angka tiket di "Habis berapa?" diganti tiket masuk atau parkir tujuan.

**Beat opsional:** "Sorotan" hanya dipakai kalau ada pemandangan atau tempat yang benar-benar
khas di tengah jalan; kalau tidak ada, hapus dan berikan kata-katanya ke "Tiba + spot".

**Pilih varian:**
- **Dua jalur** (default): ada 2 jalan darat yang masuk akal ke tujuan.
- **Etape** (wajib menyeberang ≥ 2 kapal, atau hanya ada satu jalur masuk akal): beat 3–4
  diganti "Kamu nggak mungkin lewat aspal terus, karena harus estafet [N] kali kapal feri.
  Etape pertama…"; penutup memakai "Berani coba…?".
- **Dua jalur + feri** (darat 2 pilihan lalu wajib menyeberang 1 kali): beat 6 berisi penyeberangan.

| # | Beat | Porsi waktu | Isi wajib |
|---|---|---|---|
| 1 | **Hook** | 0–10 dtk (5–8%) | Asal → tujuan + kendaraan, "cuma modal bensin Rp X", pertanyaan keraguan, (opsional) pertanyaan pilihan jalur |
| 2 | **Persiapan** | 5–12 dtk | Satu kalimat tips: servis rutin, cek kampas rem, tekanan ban, ganti oli, jaket/pelindung. **Tanpa produk.** |
| 3 | **Start + Jalur 1** | 10–20% | "Start dari [titik ikonik] pagi hari", "kamu punya 2 pilihan jalur." Jalur 1: kota-kota berurutan, jarak km, kondisi jalan (+), lalu kekurangannya (−) |
| 4 | **Jalur 2** | 10–15% | Kota-kota, jarak km (lebih dekat/jauh), plus & minus kebalikan jalur 1 |
| 5 | **Titik wajib berhenti** | 5–8% | "Wajib berhenti dulu di [kota/pelabuhan] buat isi bensin penuh, istirahat/makan, cek …" + alasannya (stok BBM terbatas, jalur panjang & panas, tiap 3–4 jam) |
| 6 | **Penyeberangan / Sorotan** | 8–15% | Pelabuhan asal → pelabuhan tujuan, nama kapal (Roro, Siginjai, …), lama pelayaran, beli tiket (online/aplikasi). Atau sorotan pemandangan: "Bagian paling seru sebelum sampai … adalah …" |
| 7 | **Tiba + spot** | 5–8% | "Begitu sampai/turun di …, kamu bisa langsung riding santai keliling …" + 2–3 nama spot |
| 8 | **Aman nggak?** | 5–8% | Pertanyaan retoris "Aman nggak?" → "Aman banget, asal …" + 2–3 syarat (berangkat pagi, jangan ngebut, cek jadwal kapal & cuaca, hindari jalan malam) |
| 9 | **Habis berapa?** | 10–15% | "Habis berapa?" → bensin sekali jalan/PP, tiket feri, makan + inap (2H1M / jumlah malam), **total modal** |
| 10 | **Penutup** | 5 dtk | "Kamu tim [jalur 1 + sifat] atau [jalur 2 + sifat] nih?" + "Tulis di komentar dan follow Lewat Sini Ajah ya!" |

## Rumus kalimat per beat

**1. Hook** (pilih salah satu, selalu berupa pertanyaan)
- `[Asal] ke [Tujuan] naik [kendaraan], cuma modal bensin [Rp X] sekali jalan. Emang kuat/bisa? Dan mending lewat [jalur 1] atau [jalur 2] nih?`
- `[Asal] ke [Tujuan] naik motor, nyebrang [N] pulau, cuma modal bensin [Rp X]. Emang bisa? Lewat mana aja? Dan habis total berapa ya?`
- `[Asal] ke [Tujuan] naik motor cuma modal bensin [Rp X] kali jalan. Lewat [jalur A] yang katanya sepi tapi mulus banget, atau [jalur B] yang penuh truk nih?`

**2. Persiapan**
- `Sebelum tancap gas menempuh lebih dari [X] km, pastikan motor kamu sudah servis rutin, cek kampas rem, tekanan ban, dan ganti oli baru.`
- `Biar perjalanan jauh nggak pegal atau masuk angin kena terik dan angin malam, wajib pakai jaket dan perlengkapan motor yang nyaman ya.`

**3–4. Pilihan jalur**
- `Start dari [Tugu Jogja / Jakarta / Surabaya] pagi hari, kamu punya 2 pilihan jalur.`
- `Pertama, jalur [nama] lewat [kota], [kota], [kota], lalu [kota], sejauh [X] km. Jalannya [lebar, lurus, mulus, landai], [gampang cari SPBU & bengkel]. Tapi kamu harus sabar menghadapi [truk besar, macet, panas, rob].`
- `Kedua, kalau pengen suasana yang lebih [santai dan adem], kamu bisa pilih jalur [nama] lewat … Jaraknya memang sedikit lebih [jauh dan berkelok], tapi [pemandangan hijau segar dan truk jauh lebih sedikit].`
- Untuk rute tanpa pilihan (wajib nyebrang): ganti beat 3–4 dengan **etape**: `Kamu nggak mungkin lewat aspal terus, karena harus estafet [N] kali kapal feri. Etape pertama, …`

**5. Titik wajib berhenti**
- `Sebelum naik kapal di [pelabuhan], wajib berhenti dulu buat isi bensin penuh karena stok di pulau terbatas, istirahat, makan, dan cek jadwal kapal.`
- `Setelah jalan 3–4 jam, wajib berhenti dulu di [kota] buat isi bensin, minum air yang cukup, dan dinginkan mesin serta rem.`

**6. Penyeberangan / sorotan**
- `Dari [pelabuhan], motor kamu bisa langsung naik kapal feri Roro [nama], menyeberangi [laut/selat] menuju [pelabuhan] sekitar [X] jam pelayaran.`
- `Bagian paling seru sebelum sampai pelabuhan adalah melintasi [Taman Nasional Baluran]. Jalan lurus membelah [padang sabana] dengan pemandangan [gunung] yang bikin capek di jalan langsung hilang.`

**7. Tiba**
- `Begitu turun di [dermaga/kota], kamu bisa langsung riding santai keliling [spot 1] sampai [spot 2].`

**8. Aman nggak?**
- `Aman nggak? Aman banget, asal [berangkat pagi biar sampai sebelum gelap] dan [hindari kebut-kebutan di tikungan].`

**9. Habis berapa?**
- `Habis berapa? Pakai [Honda BeAT] yang irit [50 km/liter], bensin [asal] ke [tujuan] sekali jalan cuma sekitar [Rp X] ribuan, atau pulang-pergi [Rp Y]. Ditambah tiket feri motor [rute] sekitar [Rp Z], makan, ngopi, dan penginapan [N] malam, total modal sekali jalan masih di kisaran [Rp T] jutaan.`

**10. Penutup**
- `Kamu tim [Pantura yang cepat] atau [jalur selatan yang santai] buat motoran ke [tujuan]? Tulis di komentar dan follow Lewat Sini Ajah ya!`
- `Berani coba touring estafet [N] pulau dari [asal] ke [tujuan]? Tulis di komentar dan follow Lewat Sini Ajah ya!`

## Hitungan biaya
Bensin = jarak (km) ÷ konsumsi (km/l) × harga BBM/liter, lalu bulatkan ke "puluhan ribu" dan
tulis "sekitar …ribuan". Sertakan asumsi konsumsi di naskah (mis. "BeAT irit 50 km/liter").
Total = bensin + tiket feri (motor + orang) + tiket masuk/parkir + makan + inap. Semua angka
harus masuk tabel **Fakta & Sumber** dengan statusnya (lihat `riset-fakta.md`). Jarak dihitung
dengan OSRM (`produksi/routes.py`), bukan diperkirakan.
