# Gaya Bahasa Tau Grafi

## Gaya bicara BAWAAN (sejak 21-12-2026): "Cerita Teman"
Disetujui user, berpasangan dengan profil suara `citra_cerita_teman` (Cartesia sonic-3.6, Citra, speed 1,1;
`taugrafi-video-skill/alat/suara_profil.json`). Berlaku untuk semua jenis (A/B/C) kecuali user minta gaya lain.
- Seperti **teman yang sudah pernah ke sana**, bicara ke **satu orang** ("kamu").
- **Satu kalimat satu hal, 5–14 kata**, bisa diucapkan sekali napas.
- **2–4 kali bertanya lalu dijawab sendiri** ("Bensinnya cukup nggak? Cukup, asal isi penuh di Wates.").
- Kalimat disambung dengan **soalnya, terus, nah, jadi**.
- **Kalimat pertama berakhir `?` atau `!`**, jangan titik.
- Tanda seru **1–3 kali saja** dalam satu naskah.
- **Angka ditulis huruf dan dibulatkan** ("tiga puluh ribu", "sekitar dua jam"), **maksimal satu per kalimat**.
  (Ini menggantikan aturan "angka ditulis seperti diucapkan" di bawah: tulis langsung dengan huruf.)
- **Sapaan/partikel tanpa koma**: "Tunggu sebentar dik", "Aman kok", "Gas aja ya" (bukan "Tunggu sebentar, dik").
- **Tanpa teriak, tanpa "halo guys", tanpa pujian berlebihan** ("keren banget parah", "wajib banget pokoknya").
- Tanda baca menentukan jeda suara final: `?` 0,58 dtk, `.`/`!` 0,45 dtk, antar baris 0,5 dtk. Jadi pakai titik
  untuk memisahkan hal, koma hanya di dalam satu hal.
Cek: `python3 alat/cek_naskah.py naskah.md --jenis ... --gaya cerita_teman` (bawaan sejak 21-12-2026).


## Nada
- Bahasa Indonesia santai, seperti teman satu tongkrongan anak motor yang sudah pernah
  lewat rutenya. Menyapa penonton dengan **"kamu"**.
- Yakin dan menenangkan: keraguan penonton selalu dijawab "aman banget, asal …".
- Informatif dulu, baru seru. Tidak lebay, tidak pakai kata kasar.

## Aturan kalimat
1. **Satu fakta per kalimat, tapi mengalir.** Untuk video rute rata-rata 12–15 kata per kalimat: rangkai kota dengan
   koma, sambung dengan "lalu/tapi/sampai/biar", dan sisipkan satu frasa yang bisa dibayangkan.
2. **Angka konkret, tapi sedikit dan besar:** satu kalimat satu angka; angka menumpuk hanya di
   "Habis berapa?". Batas per jenis video ada di `kalibrasi.md`.
3. **Pertanyaan retoris sebagai pembuka bagian:** "Emang bisa?", "Lewat mana aja?",
   "Aman nggak?", "Habis berapa?". Lalu langsung dijawab.
4. **Daftar kota berurutan dengan koma**, ditutup "lalu [kota terakhir], sejauh X km".
5. **Plus lalu minus** dalam satu napas: "Jalannya lebar dan lurus … Tapi kamu harus sabar …".
6. **Kata "wajib"** untuk tips penting: "wajib berhenti", "wajib pakai".
7. **Akhiran partikel** untuk kesan ngobrol: "nih", "ya", "kok", "aja".

## Cara menulis angka (untuk VO, ditulis seperti diucapkan)
| Konteks | Ditulis di naskah VO | Ditulis di layar |
|---|---|---|
| Bensin | "cuma modal bensin 240 ribu" | "Rp240rb" / "≈ Rp240 ribuan" |
| Total | "sekitar 1,3 jutaan", "di kisaran 1 jutaan" | "± Rp1,3 JUTAAN!" |
| Jarak | "sejauh 285 km", "lebih dari 1.100 km" | "285 km" |
| Durasi | "sekitar 4,5 sampai 5 jam", "satu jam pelayaran" | "(±4,5–5 jam)" |
| Ketinggian | "lebih dari 1.600 meter" | "1.600+ MDPL" |
| Inap | "2 hari 1 malam" | "2H1M" |

Selalu pakai "cuma", "sekitar", "ribuan", "jutaan", karena angkanya estimasi.

## Bank frasa

**Pembuka / hook**
- "… naik motor, cuma modal bensin X sekali jalan. Emang kuat?"
- "Emang bisa? Lewat mana aja? Dan habis total berapa ya?"
- "[Pecinta X] wajib tau."
- "Biasanya di Indonesia kita lihat … Tapi di …"

**Transisi**
- "Sebelum tancap gas ke …"
- "Start dari … pagi hari, kamu punya 2 pilihan jalur."
- "Pertama, … / Kedua, kalau pengen suasana yang lebih …"
- "Etape pertama, …"
- "Dari [pelabuhan], motor kamu langsung naik …"
- "Bagian paling seru sebelum sampai … adalah …"
- "Begitu sampai / turun di …, kamu bisa langsung …"
- "Kenalan dengan …" / "Namanya …" / "Uniknya, …" / "Di peta, …"

**Kondisi jalan**
- (+) "aspalnya mulus, lebar, minim lampu merah", "lebar, lurus, dan relatif datar",
  "gampang cari SPBU serta bengkel", "pemandangannya langsung laut serta perbukitan kapur",
  "pemandangannya hijau segar"
- (−) "siap-siap ketemu bus dan truk besar yang sering bikin macet",
  "sepi penerangan kalau malam", "angin pantainya lumayan kencang",
  "kadang kena banjir rob", "panjang, panas, dan banyak tanjakan"

**Keamanan**
- "Aman banget, asal …"
- "berangkat pagi biar sampai sebelum gelap", "hindari kebut-kebutan di tikungan",
  "jangan memaksakan diri ngebut tanpa istirahat", "hindari jalan malam di jalur sepi",
  "cek jadwal kapal dan cuaca ombak sebelum berangkat", "pastikan kondisi rem dan ban prima",
  "bawa jas hujan"
- Musim hujan: "lagi musim hujan, jadi berangkat pagi sebelum hujan sore turun",
  "siapkan jas hujan dan waspada jalan licin di turunan", "cek info cuaca dan jadwal
  kapal, karena ombak bisa tinggi"
- Musim kemarau: "siang di [jalur] lumayan terik, minum yang cukup",
  "malamnya dingin banget, bawa jaket tebal"

**Penutup**
- "Kamu tim [A yang …] atau [B yang …] nih? Tulis di komentar dan follow Lewat Sini Ajah ya!"
- "Berani coba …? Tulis di komentar dan follow Lewat Sini Ajah ya!"
- "Kalau berburu … ke …, kamu lebih suka yang … atau yang …?"
- "Pernah lihat langsung … atau …-nya di …?"

## Bank pembuka (sejak 25-12-2026: beda video, beda pembuka)
**Seri yang sama pun pembukanya harus unik** (Raja Durian Jabar, Jateng, Jatim: tiga gaya bicara berbeda). Sebelum menulis, baca `taugrafi-video-skill/contoh/pembuka_terpakai.json`; pemeriksa menolak pembuka yang tiga potong kalimatnya sama dengan video lama.

Pilih jenis yang **tidak** dipakai di 3 video terakhir, lalu tulis kalimat baru (kecuali gaya 14: jenisnya tetap "jumlah titik", tiga kata pertamanya yang harus beda). Contoh di bawah cuma pola, jangan disalin. Semua angka tetap harus bersumber.

| Jenis | Pola |
|---|---|
| Ngaku dulu | "Jujur, dulu aku kira semua durian rasanya sama." |
| Tebak-tebakan | "Coba tebak, durian mana yang artinya bantal emas?" |
| Bunyi / aksi | "Tok, tok, tok! Kedengeran beda, nggak?" |
| Obrolan | "Mas, yang manis yang mana?" "Semua manis, Mbak!" Halah. |
| Kontras | "Yang satu lima ribu, yang satu lima ratus ribu. Bedanya apa?" |
| Situasi | "Sampai rumah, dibuka, eh anyep." |
| Mitos | "Katanya makin besar makin enak. Masa?" |
| Jalan-jalan | "Koper siap? Kita keliling tiga negara, cuma buat durian." |
| Dompet | "Bawa seratus ribu, dapat apa?" |
| Ngobrol "tak kasih tau" (dari user, dipakai Raja Durian Jateng) | "Tak kasih tau siapa juara durian Jateng? Banyumas, kampungnya Bawor? Bukan! Jepara, yang terkenal durian Petruknya? Bukan juga! Lah, terus siapa? … Hampir sih, tapi belum! Nih, juaranya adalaaah, Kabupaten Pekalongan!" Jawabannya langsung diberi, tiap nama disertai alasan kenapa orang mengiranya. |
| Kabar terbaru | "Per hari ini, pedagang durian di sini sudah nggak boleh jualan." |
| Jumlah titik, ucapannya ganti (gaya 14) | "Giliran Madiun nih! Ada sebelas titik …", "Orang Madiun merapat! …", "Lagi di Madiun? Tenang, …" (daftar lengkap: `taugrafi-video-skill/references/resep-jelajah-ulasan.md`) |

**Ajakan**: "ikutin yuk", "yuk, mulai dari yang paling …", "gas, kita keliling", "sini, aku tunjukin". Satu kali saja, lalu langsung kasih isinya.

## Larangan
- "Aku sudah petakan …" sebagai pembuka, dan ajakan yang menahan info: "jawabannya di titik terakhir", "tonton sampai habis", "jangan di-skip" (kata user: "malah dikira nyuruh, dikira pelit info").
- Tidak ada promosi produk, link keranjang, atau "kalau nggak mampu nggak usah diklik".
- Jangan menyebut angka tanpa satuan.
- Jangan membuka dengan salam panjang ("Halo guys, balik lagi …"). Langsung masuk ke hook.
- Jangan pakai istilah yang belum pasti benar. Tandai `[CEK]`.
