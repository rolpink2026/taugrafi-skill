# Selera user dan cara kerja (WAJIB dibaca sebelum menyusun adegan)

Rangkuman semua koreksi user sampai 25-12-2026. Tujuannya satu: hasil sesi mana pun terasa **seperti dibuat orang yang sama**. Kalau berkas lain bertentangan dengan ini, ini yang menang.
Contoh sasaran (lembar kontak): `references/target/raja_durian_jatim.jpg` dan `references/target/durian_impor.jpg`. Buka dua-duanya dulu, lalu bandingkan lembar kontakmu dengan itu sebelum mengirim.
Dua contoh itu tidak memakai foto lapak. Untuk video lapak, patokannya angka di bagian 1 (diukur dari Wonogiri, Karanganyar, Malang); contoh storyboard dengan `objek` terisi ada di `contoh/malang_durian/`.

## 0. Patokan tertinggi: video WONOGIRI (kata user 26-12-2026: "Yang Wonogiri itu paling bagus, dia lengkap")
Contoh lengkapnya `contoh/wonogiri_durian/` (baca `storyboard.json` dan `buat_storyboard.py`-nya). Tiga hal yang membuatnya bagus, dan pernah hilang di Malang, Semarang draf 1, dan Madiun draf 1:

1. **Foto asli di setiap tempat, dipasang di atas peta.** Pola tiap tempat: rute tiba → **polaroid** miring (judul + kredit) → **kartu berfoto** (bintang, jam) → foto selayar atau **foto lebar** (`utuh=True, latar='peta'`). Wonogiri: 14 momen foto untuk 7 tempat, 7 dari 7 kartu berfoto. Sumber: foto **dan video** kiriman user (ambil bingkainya dengan ffmpeg; 360 px cukup untuk polaroid), lalu foto artikel media dengan kredit.
2. **Garis rute menyambung dari tempat pertama sampai terakhir.** Tidak ada lompatan kamera di tengah perjalanan. Urutkan tempatnya mengikuti jalan; **papan daftar ditaruh sesudah rute selesai**, bukan di tengah.
3. **Benda 3D cuma di pembuka** (Wonogiri: mangkuk mi ayam bakso). Di tempat jualan jangan ada benda 3D: penonton mau lihat tempat aslinya.

Kalau user belum mengirim data suatu daerah, **minta datanya dulu** (Google Maps, foto, video). Jangan menambal dengan benda 3D.
Semuanya dicek `cek_gaya.py`; dari semua video, hanya Wonogiri yang bersih total.

### Isi tiap tempat JANGAN sama terus (pengamatan user: "kadang full screen foto dua kali, kadang sekali, kadang foto card kecil, kadang lebar")
Itu yang membuat Wonogiri tidak membosankan. Urutan aslinya, dalam detik:

| Tempat | Isi berurutan |
|---|---|
| Hook | mangkuk mi ayam bakso berasap, huruf besar → lalu **durian runtuh** |
| Orchard | foto penuh 1,9 → foto penuh 2,4 → kartu 2,3 |
| Bu Ida | foto penuh 2,8 → kartu 3,2 → foto penuh 2,5 |
| Pak Nung | foto penuh 2,6 → kartu **4,8** |
| Mr Bolo | foto penuh 2,6 → kartu **6,0** |
| Gibran | foto penuh 1,9 → kartu 2,5 |
| Dim Dim | polaroid 2,6 → foto lebar 3,7 → kartu 2,9 |
| Pogog | polaroid 4,1 → kartu 4,5 → **durian runtuh** |
| Durian jatuh | polaroid 2,7 → **durian runtuh** → foto lebar 3,7 |

- Paling banyak dua tempat berturut-turut boleh berisi sama. Tempat singkat cukup dua hal; jangan memaksa tiga hal dalam 9 detik.
- Kartu tampil 2,5–6 detik supaya bintang dan jamnya sempat dibaca. Kartu 1,6 detik itu kilat, bukan informasi.
- **Saat video dipendekkan, periksa efek yang ikut terbuang.** Karanganyar panjang punya durian runtuh di adegan `lereng`; adegan itu dipotong untuk versi pendek, dan efeknya hilang. User langsung merasa: "kurangnya cuma satu, efek durian runtuh hilang". Pindahkan ke adegan lain.
- **Durian runtuh** (`hujan`, `belakang=True`, ± 2 detik) 2–3 kali per video, pada kata yang cocok: "ikutin", "surga", "ribuan ulasan", "jatuh dari pohon". Kata user: "bikin manis".
- **Pembuka = gambar buatan yang hidup** (`belah` + `poster`): benda khas daerah dari Canva di tengah, sinar berputar, huruf besar muncul pas katanya diucapkan, `uap` meliuk, lalu layar terbelah ke peta. Semarang: pohon durian disambar petir.

### Narasi yang dipuji user (27-12-2026: "mereka bisa fleksibel gitu ya, serta narasinya dua-duanya juga bagus")
Dua cara bercerita yang berbeda, dan keduanya berhasil. Pilih satu per video, jangan dicampur.

| | Wonogiri: ada yang dicari | Karanganyar: dijodohkan dengan tipe orang |
|---|---|---|
| Benang merah | dusun yang hampir semua warganya menanam durian, ditemukan di ujung rute | "Suka ngetuk durian, padahal nggak paham bunyinya?", dijawab di ujung |
| Masuk ke tempat | "Masih satu desa, ada …", "Terus geser ke …" | "Buat yang mager …", "Kalau takut durinya …", "Yang mau hemat, belok ke …" |
| Isi tiap tempat | satu cerita kecil: "Kalau ternyata mentah, difoto saja, bisa diganti", "desa ini punya dusun yang namanya Duren" | satu fakta + satu celetukan: "digantung di teras, persis kayak jemuran", "Dipegang ya, bukan dipetik", "Kalau ditolak, jangan baper ya" |

- **Uji tiap tempat: kalau nama lapaknya diganti nama lapak lain, kalimatnya masih cocok?** Kalau masih, itu kalimat kosong ("raknya penuh", "tinggal pilih"). Ganti dengan satu hal yang cuma ada di sana.
- Kalimat rata-rata 8–9 kata dan saling menyambung. Di bawah 7 terdengar patah-patah seperti membaca daftar.
- Benang merahnya kembali di jawaban dan penutup ("biar nggak modal ketuk-ketuk lagi").

## 1. Peta pemeran utama, foto menempel di peta
Pemicu aturan ini: video dari sesi lain (25-12-2026) sekitar separuhnya foto lapak selayar, sampai 10 detik berturut-turut, dan kata user hasilnya "lebih jelek".

| Ukuran | Video yang disetujui user | Batas |
|---|---|---|
| Porsi foto selayar | 11–20% durasi | **≤ 20%** |
| Foto berturut-turut tanpa peta | 4,2–5,8 detik | **≤ 6 detik** |
| Satu foto | 3,2–5,4 detik | **≤ 5,5 detik** |
| Foto selayar per tempat | 0–2 | **≤ 2** |
| Kartu bintang di atas foto selayar | tidak pernah | **dilarang**: kartu selalu di atas peta |

Targetnya 2–4 detik per foto; 5,5 itu batas keras. Tidak ada batas bawah porsi foto, asal tiap tempat tetap punya polaroid atau foto lebar di atas peta (ini tidak dihitung foto selayar). Polaroid dan kartu juga muncul bergantian.
Semuanya dicek `cek_gaya.py`. Ritme satu tempat (±8–12 detik): kamera terbang → pin + daerah menyala → polaroid 1,5–2,5 detik → kartu berfoto → foto selayar/lebar 2–3 detik → berangkat lagi lewat garis rute.

### Foto yang boleh selayar
Lihat **semua** foto dulu: `python3 alat/nilai_foto.py <folder>` membuat lembar bernomor + ukurannya. Yang dipilih harus lolos semua:
- dalam 1 detik penonton tahu **ini durian**: daging montok, buah menumpuk, pohon berbuah, atau orang memegang durian;
- terang, tajam, warnanya hidup; lebar potongan tegak ≥ 600 px;
- objeknya di tengah, tidak tertutup judul (y 300–500), pil (y 1260–1340), dan subtitle (y 1480–1640).

**Tolak**: rangka atap, kursi/meja kosong, dinding, kabel, kulkas/freezer, pintu ruko, lantai, ember, papan nama saja, foto gelap atau goyang, foto yang duriannya cuma kecil di pojok. Kalau itu yang ada: cari di **video** kiriman user, lalu di artikel media. Kalau tetap tidak ada, pindahkan tempat itu ke papan daftar.
Tiap popup `layar` wajib menulis `"objek"`: `daging`, `buah`, `pohon berbuah`, `orang + durian`, `keunikan` (hal yang sedang diceritakan, mis. kolam renang, jalan di kebun), atau `lapak` (depan lapak yang terang, dengan durian atau papan namanya jelas; **maksimal 2 per video**). Tidak bisa mengisi = fotonya tidak lolos.

## 2. Cerita dulu, data belakangan
- Sebelum menulis, cari **satu cerita terkuat daerah itu** di luar Google Maps (berita, sejarah, rekor, pohon tua, nama aneh). Cek `taugrafi-skill/references/daftar-daerah-durian.md`. Data Maps hanya melengkapi. Kalau cerita terkuatnya tidak dipakai, tulis alasannya ke user.
- Pembuka: kalimat baru tiap video, langsung kena, dan dijawab segera. Ajakan cukup "ikutin yuk".
- **Janji pembuka harus ditepati utuh.** Jangan membuka dengan "buka 24 jam" kalau nanti menyuruh "kabari dulu".
- Gambar tidak membocorkan jawaban: peta mulai dari cakupan netral, jawabannya menyala saat diucapkan.
- Satu ciri per tempat, dari ulasan atau berita. Bukan pujian umum ("enak", "recommended").
- Kalimat 5–14 kata, lucu tapi tidak garing: maksimal satu permainan kata per tempat.
- Harga dan musim: selalu dengan tahun/bulan dan satuannya. Harga lama jangan dipasang di samping musim sekarang.

## 3. Tampilan yang disukai dan yang ditolak
**Suka** (kata user): pin menancap beruntun di detik awal, daerah menyala beda warna, foto bergerak 3D, huruf kartun tebal, durian yang menggiurkan, benda lucu, "jelas dan detail", video ±1,5–2 menit.
**Ditolak**: buram, silau, kelamaan, stiker bintang ledakan ("kuno lawas"), judul tak terbaca (pink pucat), mi/bakso yang tidak menggugah, tebak-tebakan yang bocor, tulisan bertumpuk, "Aku sudah petakan" berulang, menahan info, toko es durian di daftar penjual durian.
- Benda utama harus **langsung dikenali**: durian harus berduri. Lihat di ukuran penuh sebelum render.
- Benda 3D besar (popup `poster`/`belah`) **hanya di poster dan hook**. Pengecualian: video data/kalender tanpa tempat jualan (Raja Durian Jatim, Durian Impor).
- Tulisan muncul **bergantian**: stiker pembuka adegan (y 500) harus sudah hilang sebelum judul muncul (y 400). Dicek `cek_gaya.py`, tetapi tetap lihat lembar kontak: kasusnya cuma 0,6–1 detik.
- Tidak ada yang menimpa tulisan: tanda air pakai `--proyek`; kartu TIM di penutup tidak boleh kena subtitle atau kredit foto; papan sudah turun sebelum kalimat berikutnya mulai.

## 4. Urutan kerja (jangan dilompati)
1. Riset + cerita terkuat → naskah → **cek silang** tiap angka ke sumbernya (`taugrafi-skill/SKILL.md`).
2. `nilai_foto.py` → pilih foto → sisanya pakai benda dari koleksi.
3. Suara **gratis** → storyboard → `siapkan3d.py` → susun ulang dengan waktu kata terukur (dua kali).
4. **Gambar diam semua adegan**, 2–3 per adegan. Lihat satu per satu dan tanya: kalau ini di-screenshot, bagus tidak? Ada yang tertutup? Duriannya kelihatan? Betulkan, ulangi sampai bersih. Biasanya butuh 3–5 putaran, itu wajar.
5. `cek_gaya.py` harus "BOLEH RENDER". Itu syarat minimal, bukan tanda sudah bagus.
6. Render → lembar kontak seluruh video → bandingkan dengan `references/target/` → baru kirim.
7. Kirim: video ringan + penuh, thumbnail, deskripsi. Sebut jujur apa yang masih kurang **sebelum** user menemukannya.
8. Suara Cartesia hanya sesudah user bilang oke, hanya Siti atau Citra, direkam sekali.

## 5. Cara bicara ke user
Bahasa Indonesia sederhana, pendek, tanpa istilah teknis. Jangan mengerjakan hal yang tidak diminta tanpa bertanya. Kasih perkiraan waktu, kirim begitu jadi. Keputusan yang perlu izinnya: suara berbayar, kunci API, foto orang lain.
