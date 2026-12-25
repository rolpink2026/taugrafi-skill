# Selera user dan cara kerja (WAJIB dibaca sebelum menyusun adegan)

Rangkuman semua koreksi user sampai 25-12-2026. Tujuannya satu: hasil sesi mana pun terasa **seperti dibuat orang yang sama**. Kalau berkas lain bertentangan dengan ini, ini yang menang.
Contoh sasaran (lembar kontak): `references/target/raja_durian_jatim.jpg` dan `references/target/durian_impor.jpg`. Buka dua-duanya dulu, lalu bandingkan lembar kontakmu dengan itu sebelum mengirim.
Dua contoh itu tidak memakai foto lapak. Untuk video lapak, patokannya angka di bagian 1 (diukur dari Wonogiri, Karanganyar, Malang); contoh storyboard dengan `objek` terisi ada di `contoh/malang_durian/`.

## 1. Peta adalah pemeran utama, foto cuma bumbu
Pemicu aturan ini: video dari sesi lain (25-12-2026) sekitar separuhnya foto lapak selayar, sampai 10 detik berturut-turut, dan kata user hasilnya "lebih jelek".

| Ukuran | Video yang disetujui user | Batas |
|---|---|---|
| Porsi foto selayar | 11–20% durasi | **≤ 20%** |
| Foto berturut-turut tanpa peta | 4,2–5,8 detik | **≤ 6 detik** |
| Satu foto | 3,2–5,4 detik | **≤ 5,5 detik** |
| Foto selayar per tempat | 0–2 | **≤ 2** |
| Kartu bintang di atas foto selayar | tidak pernah | **dilarang**: kartu selalu di atas peta |

Targetnya 2–4 detik per foto; 5,5 itu batas keras. Tidak ada batas bawah porsi foto, asal tiap foto yang dibuang diganti isi peta (kartu, stiker, benda 3D, kamera mengitari pin). Saat revisi, kurang benda 3D cukup diusulkan ke user, jangan ditambah sendiri. Polaroid dan kartu juga muncul bergantian.
Semuanya dicek `cek_gaya.py`. Ritme satu tempat (±8–12 detik): kamera terbang → pin + daerah menyala → foto terbaik 2–4 detik **atau** benda 3D → kembali ke peta + kartu + stiker → berangkat lagi.

### Foto yang boleh selayar
Lihat **semua** foto dulu: `python3 alat/nilai_foto.py <folder>` membuat lembar bernomor + ukurannya. Yang dipilih harus lolos semua:
- dalam 1 detik penonton tahu **ini durian**: daging montok, buah menumpuk, pohon berbuah, atau orang memegang durian;
- terang, tajam, warnanya hidup; lebar potongan tegak ≥ 600 px;
- objeknya di tengah, tidak tertutup judul (y 300–500), pil (y 1260–1340), dan subtitle (y 1480–1640).

**Tolak**: rangka atap, kursi/meja kosong, dinding, kabel, kulkas/freezer, pintu ruko, lantai, ember, papan nama saja, foto gelap atau goyang, foto yang duriannya cuma kecil di pojok. Kalau itu yang ada: **jangan pakai fotonya**, ganti benda 3D dari koleksi (`alat/cari_stiker.py`) di atas peta. Lebih baik tanpa foto daripada foto jelek.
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
- Benda 3D besar (popup `poster`/`belah`): video lapak yang disetujui baru punya 2–3, dua video terakhir yang dipuji user punya 12–15. Usahakan **≥ 4**: poster, hook, dan ≥ 2 tempat. Tempat yang fotonya lemah selalu dapat benda.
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
