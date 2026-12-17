# Contoh Lengkap: Ciamis ke Pantai Drini (Desember), narasi Tau Grafi × visual LSA

Hasil nyata dari skill ini: naskah, storyboard, dan video MP4 (153 dtk) yang dirender dengan
`taugrafi-video-skill/contoh/ciamis_drini/render_lsa.py`.

> **Catatan kalibrasi:** naskah ini dibuat sebelum `references/kalibrasi.md` ada (338 kata). Menurut
> `alat/cek_naskah.py` sekarang terlalu panjang untuk rute1 (240–270). Pakai contoh ini untuk **format
> keluaran dan storyboard**, bukan untuk panjang naskah.
>
> **Cek ulang Desember 2026:** tarif masih **Rp15 ribu**, tetapi sejak 23 Nov 2026 pembayaran di pos pantai
> **wajib nontunai** (QRIS / uang elektronik). Sebut di "Persiapan" atau "Habis berapa?".
>
> **Koreksi setelah video dibuat:** tiket pantai Gunungkidul **Rp15 ribu** (dicek user), bukan
> Rp25 ribu seperti di render pertama. Total menjadi **±Rp550 ribu**. Naskah di bawah, `scenes_vo.json`, dan struk di
> `render_lsa.py` sudah memakai angka yang benar; VO perlu dibuat ulang (`tts.py`) sebelum
> dirender ulang.

## Fakta & Sumber
| # | Fakta | Nilai | Status | Sumber |
|---|---|---|---|---|
| 1 | Jarak jalur tengah (Banjar–Majenang–Wangon–Kebumen–Purworejo–Jogja–Wonosari–Drini) | ±360 km | ✅ | OSRM (dihitung) |
| 2 | Jarak Pansela (Kalipucang–Cilacap–Suwuk–Congot–Kabanaran–Parangtritis–Kelok 23–Drini) | ±365 km | ✅ | OSRM (dihitung) |
| 3 | Wonosari ke Drini | ±25 km | ✅ | OSRM (dihitung) |
| 4 | Pertalite | Rp10.000/l | ✅ | Pertamina via Kontan, 1 Des 2026 |
| 5 | Konsumsi Honda BeAT | ±50 km/l | 🟡 | spesifikasi umum; dipakai sebagai asumsi |
| 6 | Bensin PP | 720 ÷ 50 × 10.000 = Rp144.000 → "145 ribuan" | ✅ | dihitung |
| 7 | Tiket pantai Gunungkidul | Rp15.000 | ✅ | dicek user; detik (daftar tarif retribusi: Rp15rb) |
| 8 | Jembatan ke pulau karang Drini | Rp3.000 | 🟡 | GNFI |
| 9 | Kelok 23 JJLS | "baru diuji coba" | 🟡 | detik, 14 Sep 2026 (uji coba); cek ulang sebelum tayang |
| 10 | Makan + inap 2H1M | ±Rp390 ribu | 🔴→ diucapkan sebagai perkiraan | asumsi; sebaiknya cek harga homestay sekitar Drini |

## Naskah VO (final)
1. **Hook**: Ciamis ke Pantai Drini Jogja naik motor, cuma modal bensin 70 ribu sekali jalan. Emang aman main ke pantai selatan pas musim hujan begini? Dan mending lewat jalur tengah atau Pansela nih?
2. **Persiapan**: Sebelum tancap gas lebih dari 350 kilometer, pastikan motor kamu sudah servis, cek kampas rem dan ban, dan selipkan jas hujan di jok, karena Desember hujannya sering turun siang sampai sore.
3. **Jalur 1**: Start dari Alun-alun Ciamis pagi hari, kamu punya 2 pilihan jalur. Pertama, jalur tengah lewat Banjar, Majenang, Wangon, Kebumen, Purworejo, lalu masuk Jogja dan naik ke Wonosari, sejauh sekitar 360 kilometer. Jalannya lebar, SPBU dan bengkel gampang dicari. Tapi siap-siap ketemu bus dan truk besar, apalagi jelang libur akhir tahun.
4. **Jalur 2**: Kedua, Jalur Pantai Selatan atau Pansela lewat Kalipucang, Cilacap, Kebumen, lalu nyambung ke jalur lintas selatan Jogja lewat Jembatan Kabanaran dan Parangtritis, sampai Gunungkidul, sekitar 365 kilometer. Aspalnya mulus, minim lampu merah, dan pemandangannya laut terus. Tapi beberapa titik masih sepi penerangan, dan sambungan Kelok 23 ke Gunungkidul baru diuji coba, jadi cek dulu sudah dibuka atau belum.
5. **Titik berhenti**: Sebelum masuk perbukitan kapur Gunungkidul, wajib berhenti di Wonosari buat isi bensin penuh, makan, dan cek ramalan cuaca. Dari sini ke Pantai Drini tinggal sekitar 25 kilometer.
6. **Tiba**: Begitu sampai Pantai Drini, kamu bisa langsung main di pasir putihnya, lalu nyeberang ke pulau karang lewat jembatan, cuma 3 ribu. Dari atas pulau, kelihatan garis pantai Gunungkidul sampai ke pantai-pantai tetangga.
7. **Aman nggak?**: Aman nggak? Aman, asal berangkat pagi biar sampai sebelum hujan sore, jangan berenang ke tengah karena ombak selatan lagi tinggi, ikuti arahan petugas SAR, dan cek peringatan gelombang tinggi sebelum berangkat.
8. **Habis berapa?**: Habis berapa? Pakai Honda BeAT yang irit 50 kilometer per liter, bensin pulang-pergi cuma sekitar 145 ribuan. Ditambah tiket masuk pantai Gunungkidul 15 ribu, jembatan pulau 3 ribu, makan ikan bakar, dan penginapan 2 hari 1 malam, total modal sekitar 550 ribuan. Libur akhir tahun penginapan cepat penuh, jadi booking dari jauh hari.
9. **Penutup**: Kamu tim jalur tengah yang ramai tapi pasti, atau Pansela yang lewat pinggir laut nih? Tulis di komentar dan follow Lewat Sini Ajah ya!

## Storyboard (waktu dari render; zona sesuai `references/storyboard.md`)

| # | Waktu | Beat | VO (potongan) | Kata pemicu | Peta & kamera | Sisipan (apa · di mana · masuk) | Teks layar | Presenter | SFX | Aset |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 0:00–0:03 | Hook | "Ciamis ke Pantai Drini Jogja naik motor," | Drini | — | Foto AI presenter menunjuk Drini · layar penuh · zoom 1.0→1.12 | "CIAMIS – DRINI" / "NAIK MOTOR!" (stroke) | (di foto) | pop ×2 | ai/hook.png |
| 2 | 0:03–0:05 | Hook | "cuma modal bensin 70 ribu sekali jalan." | 70 ribu | — | Label harga gantung "BENSIN 70rb" · kanan Z2 · 0:02.8 | — | — | pop | — |
| 3 | 0:05–0:08 | Hook | "Emang aman … musim hujan begini?" | musim hujan | — | Cap biru "MUSIM HUJAN?!" · Z4 · 0:04.4 | — | — | pop | — |
| 4 | 0:08–0:12 | Hook | "Dan mending lewat jalur tengah atau Pansela nih?" | jalur tengah / Pansela | Kilat putih → peta utuh; jalur tengah oranye ditarik, lalu Pansela hijau | Pin CIAMIS & PANTAI DRINI | "LEWAT JALUR TENGAH" / "ATAU PANSELA?" + pil "±360 km · ±8–9 jam" | — | whoosh | mosaic_z10 |
| 5 | 0:12–0:19 | Persiapan | "Sebelum tancap gas … cek kampas rem dan ban," | servis | Peta Ciamis redup | Polaroid "SERVIS DULU! · cek kampas rem & ban" (ikon kunci) · Z2 · cap "WAJIB!" 0:15 | "SEBELUM BERANGKAT" + pil "LEBIH DARI 350 KM!" | menunjuk, kiri bawah | pop | ai/s_servis |
| 6 | 0:19–0:25 | Persiapan | "dan selipkan jas hujan di jok, karena Desember …" | jas hujan | — | Polaroid "JAS HUJAN DI JOK" (ikon hujan) · Z2 · efek hujan | — | menunjuk | whoosh | ai/s_jashujan |
| 7 | 0:25–0:33 | Jalur 1 | "Start dari Alun-alun Ciamis … 2 pilihan jalur. Pertama, jalur tengah lewat Banjar," | Banjar | Zoom ke Ciamis → ikuti pengendara; garis oranye; label kota | Rambu hijau "LURUS AJA · arah Majenang · Wangon · ±80 km" · Z2 | "1. JALUR TENGAH" + pil kota-kota | — | pop | — |
| 8 | 0:33–0:43 | Jalur 1 | "… lalu masuk Jogja dan naik ke Wonosari, sejauh sekitar 360 km. Jalannya lebar, SPBU …" | Jogja / SPBU | Ikuti pengendara | Rambu biru "MASUK JOGJA" · Z2 | pil hijau "LEBAR · SPBU & BENGKEL BANYAK" | — | pop | — |
| 9 | 0:43–0:50 | Jalur 1 | "Tapi siap-siap ketemu bus dan truk besar …" | truk besar | Ikuti pengendara | Polaroid "RAMAI BUS & TRUK" (ikon truk) · Z2 + cap "HATI-HATI!" | pil merah "BUS & TRUK BESAR · JELANG NATARU" | — | pop | ai/s_tengah |
| 10 | 0:50–0:57 | Jalur 2 | "Kedua, Jalur Pantai Selatan atau Pansela lewat Kalipucang, Cilacap," | Pansela | Mundur ke peta utuh → ikuti garis hijau | Pin KALIPUCANG, CILACAP | "2. PANSELA (PINGGIR LAUT)" + pil kota | — | whoosh | — |
| 11 | 0:57–1:10 | Jalur 2 | "Aspalnya mulus, minim lampu merah, … laut terus." | mulus | Ikuti pengendara di pesisir | Polaroid "PEMANDANGAN LAUT" (ikon ombak) + cap hijau "MULUS!" · Z2 | pil hijau | — | pop | ai/s_pansela |
| 12 | 1:10–1:14 | Jalur 2 | "Tapi beberapa titik masih sepi penerangan," | sepi penerangan | — | Rambu kuning "SEPI PENERANGAN MALAM" · Z2 | pil merah | — | pop | — |
| 13 | 1:14–1:19 | Jalur 2 | "… Kelok 23 … baru diuji coba, jadi cek dulu …" | Kelok 23 | Pin oranye "KELOK 23 · UJI COBA" | Polaroid foto udara jalan berkelok + cap "UJI COBA" | — | — | pop | ai/s_kelok |
| 14 | 1:19–1:31 | Berhenti | "… wajib berhenti di Wonosari … tinggal sekitar 25 km." | Wonosari / 25 km | Terbang ke Wonosari | Polaroid "ISTIRAHAT DI WONOSARI" + hujan; pil centang BENSIN PENUH/MAKAN/CEK CUACA; lalu rambu hijau "PANTAI DRINI · 25 km" | "WAJIB BERHENTI!" | — | ding ×3, pop | ai/s_warung |
| 15 | 1:31–1:35 | Tiba | "Begitu sampai Pantai Drini," | Drini | Pengendara 335→360 km, zoom ke pantai | Pin PANTAI DRINI | bar progres "sampai" | — | — | detail_z15 |
| 16 | 1:35–1:45 | Tiba | "… main di pasir putihnya, lalu nyeberang ke pulau karang lewat jembatan, cuma 3 ribu." | 3 ribu | — | Foto asli Drini layar penuh + "SAMPAI!" + konfeti; label harga "JEMBATAN 3rb" | pil "PANTAI DRINI · GUNUNGKIDUL" | melambai | ka-ching, pop | photos/drini_1 (CC BY-SA) |
| 17 | 1:45–1:58 | Aman | "Aman nggak? Aman, asal … jangan berenang ke tengah …" | Aman nggak / jangan berenang | — | Foto AI ombak + bendera merah layar penuh, redup; rambu kuning "OMBAK SELATAN TINGGI!"; kartu "SYARATNYA" 4 centang | "AMAN NGGAK?" | kaget | pop, rise, ding ×4 | ai/s_ombak |
| 18 | 1:58–2:23 | Biaya | "Habis berapa? … total modal sekitar 550 ribuan. Libur akhir tahun … booking …" | 145 ribuan / 15 ribu / 550 ribuan | Peta utuh redup | Struk "RINCIAN MODAL (HONDA BeAT)": Bensin PP Rp145rb · Tiket pantai Rp15rb · Jembatan Rp3rb · Makan + inap Rp390rb → ledakan "TOTAL ± Rp550rb"; polaroid ikan bakar | "HABIS BERAPA?" lalu pil merah "LIBUR AKHIR TAHUN: BOOKING DARI JAUH HARI!" | menghitung uang | ding ×4, ka-ching | ai/s_ikan |
| 19 | 2:23–2:27 | Penutup | "Kamu tim jalur tengah … atau Pansela …?" | tim | — | Layar terbelah: foto jalur tengah (atas) VS foto Pansela (bawah), pita TIM; cap "TULIS DI KOMENTAR!" | — | — | pop | ai/s_tengah, ai/s_pansela |
| 20 | 2:27–2:33 | Penutup | "Tulis di komentar dan follow Lewat Sini Ajah ya!" | follow | — | Foto hook buram + tombol KOMEN/SIMPAN/FOLLOW + @lewatsiniajah | "FOLLOW" / "LEWAT SINI AJAH" | melambai | pop ×3 | ai/hook.png |

## Catatan untuk versi berikutnya
- Ganti layar terbelah VS dengan **polaroid VS** ala LSA.
- Ganti kartu centang gelap dengan **papan biru "AMAN UNTUK MATIC?"** dan **clipboard TIPS WAJIB**.
- Tambahkan **kartu info tujuan** Drini setelah "SAMPAI!" (tiket 15rb, jembatan 3rb, buka, waktu terbaik).
- Pengendara di peta sebaiknya memakai **stiker kartun presenter di atas skuter**, dengan label nama jalan di bawahnya.
