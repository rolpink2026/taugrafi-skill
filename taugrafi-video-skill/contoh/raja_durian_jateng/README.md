# Contoh: Raja Durian Jawa Tengah + kalender panen 15 lokasi

**Patokan resmi gaya 15, Jelajah Juara** (`references/resep-jelajah-juara.md`). Turunan `contoh/raja_durian_jabar/` (foto asli selayar penuh, lalu kartu yang fotonya bergerak). Fakta dan sumber: `taugrafi-skill/contoh/30-data-raja-durian-jateng.md`. Status: **FINAL suara Citra** terkirim 31 Des 2026: 134,2 detik, 4.025 frame, 13 adegan, −14,0 LUFS, puncak −1,5 dBFS (48 kalimat, sekali rekam).

## Komentar user yang membentuk video ini
| Kata user | Yang dikerjakan |
|---|---|
| "jangan lupain bagian kamu tim mana … card muncul satu2 gantian" | penutup popup `kipas`: 3 kartu maju bergantian saat timnya disebut, cap merah miring; peta dengan foto bulat baru muncul sesudahnya |
| "intronya antar video jangan kaku … harus unik tiap intro … lebih gokil" | pembuka tidak lagi kerangka Jawa Barat; pemeriksa menolak pembuka yang tiga potong kalimatnya sama |
| (pembuka mahkota kabur) "Aneh, bagus punyaku yang disempurnakan" | **pakai kalimat contoh user, dirapikan**: "Tak kasih tau siapa juara durian Jateng? … Bukan! … Bukan juga! … Hampir sih, tapi belum! Nih, juaranya adalaaah …" |
| "Gak perlu durian pakai jubah, cukup mahkota aja" | `durian_mahkota.py`; stiker `durian_raja.png` di koleksi ikut diganti |
| "pinnya pulse … itu di proyek video Wonogiri", "Wonogiri itu bagus banget, sesuai saya banget" | cincin sonar gaya Wonogiri di titik yang baru didatangi (`gumpalan[].denyut`, ukuran dalam km) |
| (denyut versi pertama) "jelek soalnya yang ini, saya minta persis timingnya ukurannya" | denyut diukur ulang dari Wonogiri, seluruh video dirender lagi dengan suara yang sama |
| "yang ijo tua ijo muda, terus muter … gradasi aja yang kalem" | hanya untuk thumbnail Jateng (salah paham: sempat dipakai di video dan video lain, lalu dicabut) |

## Pola tiap kampung (±8 detik)
rute tiba → bidang kecil menyala + **satu cincin melebar pelan, persis Wonogiri (1,4 detik)** → foto selayar penuh ±2 detik → kartu foto bergerak + kartu info → satu tulisan besar pas kata kuncinya. Beri jeda 0,62 detik sesudah kalimat nama kampung (`rakit_citra.py`), supaya cincinnya sempat terlihat.

## Pembuka
4 kandidat dengan peringkat asli; pin dan foto bulat jatuh pas nama disebut; peringkat muncul di foto saat "Bukan!" / "Hampir sih!"; "JUARANYA ADALAAAH…" ditahan ±1,4 detik, foto bulat hilang, peta mendekat ke juaranya.

## Suara dan pemasangan
Alurnya sama dengan Jawa Barat. Tempo per kalimat bisa diatur di `TEMPO` (`rakit_citra.py`): pembuka 1,13, kalimat yang kurang jelas 0,98. `pasang.sh suara` lalu `pasang.sh sandi masuk.mp4 keluar.mp4` (kata pertama tidak tertutup efek, tanda air menghindari kartu).

## Catatan foto
Foto tugu durian Criwik ditajamkan dengan `tajam.py` (benda besar, cocok). Foto selayar lain adalah ukuran asli media. Skrip lain: `ulang.sh`, `tajam.py` di `contoh/raja_durian_jabar/`; `potret.sh`, `ukur_kalimat.py`, `laju.py` di `contoh/semarang_durian/`; `kecilkan.py` di `contoh/raja_durian_jatim/`.
