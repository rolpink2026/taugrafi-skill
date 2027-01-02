# Serah terima ke sesi baru

Diperbarui 2 Januari 2027. Baca ini sesudah `README.md`.

## Posisi terakhir
- **Jogja ke Bangkok: FINAL**, suara Citra, sudah dikirim dengan thumbnail dan caption. Belum ada komentar user atas versi final ini. Sumbernya: `taugrafi-video-skill/contoh/jogja_bangkok/`.
- **Tarif parkir Jogja: FINAL**, suara Citra, sudah dikirim. Sumbernya: `contoh/tarif_parkir_jogja/`.
- Tidak ada render yang sedang berjalan. Yang menunggu jawaban user ada di `TERTUNDA.md`.

## Aturan kerja yang belum tertulis di `KEPUTUSAN.md`
- Fitur baru di mesin harus pilihan. Video lama harus tetap sama hasilnya.
- Komentar untuk satu video hanya berlaku di video itu. Teknik baru jadi gaya tetap hanya sesudah disetujui.
- Yang sudah ditolak jangan dipakai lagi tanpa diminta: kendaraan 3D di peta, gaya 15 Boyolali.
- Potongan video orang lain: hanya dari tautan yang user berikan, tanpa orang close-up, pakai kredit, dan ingatkan soal izin pemiliknya.
- Jangan menaruh foto atau video di repo. Jangan membuat pull request kalau tidak diminta.
- Jawab pendek, bahasa Indonesia sederhana.

## Kunci suara (nama variabel saja, isinya di pengaturan environment)
| Variabel | Keadaan 1 Januari 2027 |
|---|---|
| `CARTESIA_API_KEY_TIGA` | kuota habis |
| `CARTESIA_API_KEY_EMPAT` | tidak berlaku |
| `CARTESIA_API_KEY_LIMA` | **dipakai** untuk parkir dan Bangkok |
| `CARTESIA_API_KEY_ENAM` | belum dipakai, tanya user dulu |

Sesi baru harus memakai environment yang sama supaya kuncinya terbaca.

## Yang hilang kalau PC cloud dihapus
Video jadi, thumbnail, rekaman suara, foto, potongan video, dan peta. Tidak ada di repo.
- Mengunggah video tidak terganggu, asal user sudah mengunduhnya dari chat.
- **Merevisi** video lama berarti menyiapkan ulang foto dan peta, serta merekam ulang suara (memakai kuota). Kalau mungkin, revisi di sesi lama.
