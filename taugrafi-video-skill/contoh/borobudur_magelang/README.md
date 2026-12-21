# Tahun Baru 2027 Borobudur & Magelang (kabupaten, `jalur_kuliner` + suasana per adegan)

- Gaya `"acuan": "jalur_kuliner"` + timpa untuk kabupaten: `terjun_dari` 1,5, `pembuka_jauh` 0,3, **`pin_min` 0,005 + `pin_skala` 0,7**
  (wilayah kabupaten R ±20 km → tanpa ini pin & gumpalan jadi raksasa menutupi judul), `gumpal` 0,06.
- `suasana` per adegan: `senja` (Bukit Rhema, Punthuk/fajar), `malam` (Candi s.d. Alun-Alun) di atas gaya siang → alur sore–malam–fajar.
- Rute OSRM 8 titik, kamera mengikuti ujung garis (`ease: lin`), lalu peta ikhtisar tegak (`miring` 24) saat 8 pin jatuh.
- Citra z13/z15 & batas kabupaten dipakai ulang dari proyek Magelang. Polaroid/foto kartu: ilustrasi AI lama (Artos, Alun-Alun).

## Ilustrasi SVG (tanpa AI, tanpa foto berhak cipta)
`ilustrasi_svg/buat_svg.py` menggambar 8 ilustrasi datar 1200×900 (Gereja Ayam senja, Borobudur + lampu lotus, joglo & penari,
Artos + kembang api, pesta ballroom, terowongan cahaya TKL, Menara Air + air mancur, sunrise Punthuk + Merapi/Merbabu).
Diubah ke JPG lewat Chromium (Playwright) → `foto/s_*.jpg`, dipakai di polaroid awal adegan (0,5–3,1 dtk) dan foto kartu info
(mulai 3,3 dtk) dengan label "ILUSTRASI". Dipakai saat foto asli tidak ada/berhak cipta dan kuota Canva tidak boleh dipakai.
