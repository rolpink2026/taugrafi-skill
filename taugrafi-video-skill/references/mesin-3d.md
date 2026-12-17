# Mesin 3D "sangar" (three.js) — video daerah dengan peta relief + neon OSM

Mesin ini mengganti tampilan 2D `render_daerah.py` dengan **peta 3D yang hidup**: relief dari data
ketinggian, citra satelit, jaringan jalan OpenStreetMap yang menyala neon, kamera drone yang
menukik/terbang/mengorbit, kartu foto 3D, dan efek pasca-proses. Masukannya **storyboard.json yang
sama** dengan mesin 2D (lihat `format-masukan.md`), ditambah blok opsional `"3d"`.

Contoh jadi: Durian Simimang (54 dtk, 1080×1920, 30 fps) — dirender ±15 menit di mesin 4 CPU tanpa GPU.

## Isi folder `alat/sangar/`
| File | Tugas |
|---|---|
| `siapkan3d.py` | storyboard.json → `proyek3d.json` (timeline, waktu kata via faster-whisper, waktu pemicu), `dem_near.bin`/`dem_far.bin` (relief, AWS Terrain Tiles), `osm.json` (jalan/sungai/waduk/puncak/kota dari OpenFreeMap) |
| `render3d.mjs` | server lokal + Chromium headless (SwiftShader) → frame JPEG → ffmpeg; mode `--still` dan `--render` paralel |
| `audio3d.py` | VO + musik sintetis (bebas hak cipta) + efek suara sesuai isyarat `sfx3d.json`, ducking, loudness −14 LUFS |
| `web/peta.js` | relief + citra (dekat z13, jauh z10), malam/senja, tekstur neon OSM (lebar + rinci), radar, kabut, langit |
| `web/lapisan.js` | garis batas bercahaya + tirai cahaya + kilatan berlari, sungai mengalir, pin jatuh + sorot, gumpalan + riak sonar, denyut "lalu lintas" di jalan |
| `web/kamera.js` | kameramen otomatis (menukik, kibas antar adegan, terbang ke tiap pin, crane penutup) + guncang + hentak zoom |
| `web/kartu.js` | kartu foto 3D: masuk berputar dengan pegas, Ken Burns, kilau menyapu, keluar membalik |
| `web/efek.js` | blur gerak (reproyeksi kamera), tilt-shift, grading (vinyet, aberasi, grain, split-tone) |
| `web/hamparan.js` | lapisan 2D: awan pembuka, judul kinetik per huruf, pil pegas, subtitle karaoke, label pin/sungai/gunung/kota, HUD koordinat + kompas, transisi kilat + bocoran cahaya, CTA follow dengan kursor |
| `web/main.js` | merangkai semuanya; `window.renderAt(t)` deterministik (frame bisa dirender acak/paralel) |

## Langkah
```bash
cd alat/sangar && npm install                     # three 0.170.0 (sekali)
pip install faster-whisper mapbox-vector-tile scipy pillow numpy   # sekali
# folder proyek: storyboard.json, vo/*.wav, ai/*.png, fonts/, mosaic_esri_z13.jpg(+.meta), mosaic_esri_z10.jpg(+.meta), data/kab.json
PROJECT=/path/proyek python3 siapkan3d.py /path/proyek/storyboard.json
node render3d.mjs /path/proyek --still 1,4.5,15,28,33,42,52      # cek gambar diam dulu -> pratinjau3d/
python3 audio3d.py /path/proyek                                    # audio3d.wav
node render3d.mjs /path/proyek --render video3d.mp4 --workers 3    # ±0,56 dtk/frame dengan 3 worker
```
Mosaik citra dibuat dengan `alat/tiles.py` (lihat `produksi-video.md`); file `.meta` berisi `z x0 y0`.
Bagian video saja: `--dari 26.5 --sampai 30.5` (tanpa audio). Kirim lembar kontak ke user sebelum render penuh.

## Suasana (gaya.mode)
- `"campur"` (bawaan): adegan kartu = senja (citra agak gelap, neon tipis di dalam wilayah, denyut lalu lintas
  pelan); **adegan peta (kartu `null`) = malam neon**: kilat putih → peta menggelap → gelombang radar dari titik
  fokus menyalakan jalan (pink = utama, magenta = tol, cyan = kedua, biru = kecil), sungai biru, waduk,
  nama kota & puncak gunung (≥1.800 mdpl) muncul saat gelombang lewat.
- `"neon"`: malam neon sepanjang video. `"siang"`: tanpa neon (citra satelit saja, seperti mesin 2D).

## Blok `"3d"` di storyboard (semua opsional)
| Kunci | Bawaan | Arti |
|---|---|---|
| `mode` | `"campur"` | `campur` / `neon` / `siang` |
| `relief` | 1.7 | pembesaran ketinggian |
| `neon` | true | ambil jalan OSM (false = tanpa neon, lebih cepat) |
| `osm_zoom` | 12 | zoom petak vektor OSM (13 = lebih rinci, lebih lama) |
| `neon_warna` | — | timpa warna per kelas: `{"utama":"#ff3d9a","kedua":"#2fe0ff","tol":"#ff4fe0","ketiga":"#5d7dff","kecil":"#3a4cd6","sungai":"#2f8bff"}` |
| `neon_px` | 4096 | resolusi tekstur neon rinci (maks 8192) |
| `tilt_shift` | 3.2 | kekuatan blur miniatur (0 = mati) |
| `hud` | true | panel koordinat + ketinggian + kompas |
| `awan3d` | false | awan 3D (jelek dari ketinggian; biarkan mati) |
| `awan_pembuka` | 1.35 | lama awan 2D yang tersibak di detik awal |
| `puncak_min`, `kota_maks` | 1800, 7 | label gunung minimum mdpl, jumlah label kota |
| `cta_durasi` | 3.0 | lama panel "follow Lewat Sini Ajah" di akhir |
| `kartu_ukuran`, `kartu_y`, `judul_ukuran`, `subtitle_ukuran`, `subtitle_y` | 760×560, 585, 84, 44, 1500 | tata letak |
| `dem_zoom_dekat`, `grid_dekat` | z−2, 512 | rincian relief |

Per adegan (tambahan untuk 3D): `kartu_pemicu` (kapan kartu masuk; adegan 0 bawaan = sesudah batas wilayah
tergambar), `wilayah_pemicu` + `label_wilayah_pemicu` (adegan 0), dan `kamera3d` untuk menimpa kamera:
```json
"kamera3d": [{"pemicu": "Sigaluh", "lon": 109.78, "lat": -7.42, "jarak": 1.2, "miring": 55, "arah": 30, "ease": "inOutCubic"}]
```
`jarak` ≤10 = kelipatan jari-jari wilayah, >10 = km. `miring` 0 = tegak lurus, 70 = hampir mendatar. `arah` derajat.

## Gerak kamera otomatis
- Adegan 0: menukik dari ±14× jari-jari wilayah (awan tersibak, HUD ketinggian menghitung mundur) → tiba
  (dentum) → mendekat pelan sambil memiring.
- Adegan kartu: kibas cepat (0,5 dtk) ke sudut baru dari 5 pola (orbit, miring rendah, samping) lalu melayang.
- Adegan peta: ikhtisar + dorong maju pelan → terbang ke tiap pin tepat saat namanya disebut → mundur ke tengah.
- Adegan terakhir: orbit lalu crane naik menjauh di bawah panel follow.
- Hentak zoom kecil di pil, judul, dan pendaratan pin; guncang kamera saat pin mendarat/judul menghantam.

## Batas & lisensi
- Citra Esri World Imagery hanya untuk tampilan gaya Tau Grafi dengan kredit "Citra satelit: Esri";
  untuk lisensi bebas pakai mosaik EOX (CC BY 4.0) dari `tiles.py`.
- Jalan/sungai/kota: **© OpenStreetMap contributors** (ODbL) lewat OpenFreeMap — kredit otomatis tampil saat neon menyala.
- Relief: AWS Terrain Tiles (Mapzen, data terbuka). Musik & efek suara disintesis sendiri (bebas hak cipta).
- Tanpa GPU: SwiftShader di 4 CPU ±1,7 dtk/frame per worker; 3 worker optimal. Memori ±1 GB per worker.
- Teks di layar memakai font proyek (`fonts/`): Playfair Display ExtraBold (judul), Poppins ExtraBold/SemiBold.
