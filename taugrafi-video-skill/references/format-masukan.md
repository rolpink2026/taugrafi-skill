# Format Masukan (serah-terima naskah → video)

Skill ini menerima keluaran `taugrafi-skill` apa adanya (markdown dengan bagian **Fakta & Sumber**,
**Naskah VO**, **Storyboard**, **Daftar aset**, **Caption**). Naskah dari sumber lain juga bisa,
asal bisa diubah menjadi file-file di bawah.

## Yang diambil dari naskah
| Bagian naskah | Menjadi | Dipakai oleh |
|---|---|---|
| Naskah VO (satu paragraf per beat) | `scenes_vo.json` = `[["hook", "teks"], ["persiapan", "..."], ...]` | `tts.py` |
| Kata kunci (nama tempat, angka penting) | `keywords.json` `{"kuning": [...], "merah": [...]}` (rute) atau `kata_kunci` di storyboard (daerah) | subtitle berwarna |
| Storyboard: kata pemicu, zona, sisipan | waktu kemunculan elemen (`pemicu` = kata di VO) | `render_lsa.py` / `storyboard.json` |
| Daftar tempat dan jalur | `rute.json` → `routes.py` → `places.json`, `routes.json` | peta rute |
| Daftar aset (prompt AI, foto berlisensi) | `ai/*.png`, `photos/*.jpg` + kredit | kartu, polaroid |
| Tabel Fakta & Sumber | angka di label harga, struk, rambu | harus sama persis dengan VO |

## rute.json (video rute)
```json
{
  "places": {"JOGJA": "Tugu Jogja", "PANGANDARAN": "Pantai Pangandaran"},
  "manual": {"CONGOT": [110.0533, -7.8975]},
  "routes": {"tengah": ["JOGJA", "PURWOREJO", "KEBUMEN", "WANGON", "BANJAR", "PANGANDARAN"]},
  "bbox": [108.3, -7.2, 110.6, -8.1]
}
```
`taugrafi-skill/alat/routes.py` dan `alat/routes.py` di sini adalah **file yang sama**
(salinan agar tiap skill bisa berdiri sendiri). Kalau `routes.json` sudah dibuat saat riset,
pakai langsung; jangan hitung ulang dengan mesin lain supaya km di layar sama dengan km di VO.

## storyboard.json (video daerah)
Lihat `contoh/durian_tg/storyboard.json`. Per adegan: `vo`, `wav`, `kartu` (atau `null`),
`judul` + `judul_pemicu`, `pil` {teks, warna, pemicu}, `peta` {zoom, lat, lon, sungai,
sungai_pemicu, gumpalan[{penanda, pemicu, label}]}.

Untuk mesin 3D (`alat/sangar/`) storyboard yang sama dipakai, ditambah: `label_wilayah` (mis.
"KABUPATEN BANJARNEGARA"), adegan 0 `wilayah_pemicu` + `label_wilayah_pemicu`, opsional `kartu_pemicu`,
`kamera3d`, dan blok `"3d"` (mode campur/neon/siang, relief, warna neon, dll.) — lihat `mesin-3d.md`.
