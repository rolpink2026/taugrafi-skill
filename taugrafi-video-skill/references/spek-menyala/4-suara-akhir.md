# Suara narator, efek suara, musik, mastering, encode, tanda air, render

Bagian dari `../spek-jelajah-menyala.md`. Nilai dibaca langsung dari kode pada commit `aed494a` dan diperiksa ulang. Layar 1080x1920, (0,0) kiri atas, waktu dalam detik.
Berkas relatif dari `alat/`; `proyek:` = berkas di folder proyek Wonogiri (`contoh/wonogiri_durian/`, `buat_sb.py` di sini bernama `buat_storyboard.py`).


## Suara narator
| Hal | Nilai | Sumber |
|---|---|---|
| Profil suara aktif | citra_cerita_teman (dipakai bila TTS_PROFIL tidak diisi; TTS_PROFIL=lama = cara lama, jangan dipakai) | `suara_profil.json` baris 3 |
| Mesin dan model suara final | Cartesia, model sonic-3.6, bahasa id | `suara_profil.json` baris 8-12 |
| Tokoh suara | Citra (cewek; ramah, muda, gesit), voice_id 74546efd-3ac5-4c41-ba59-4756227f429a | `suara_profil.json` baris 10-11 |
| Kecepatan, nada, emosi | speed 1,1; pitch 0; emosi null (tidak dikirim). Proyek ini tidak punya emosi.json, jadi semua adegan tanpa emosi | `suara_profil.json` baris 13-15 |
| Format berkas suara | WAV pcm_s16le 44.100 Hz mono (terukur sama pada vo/*.wav) | `tts.py` baris 157, 214 |
| Syarat memakai suara berbayar | Final berbayar jalan bila ada kunci (CARTESIA_API_KEY, atau variabel yang disebut TTS_KUNCI) DAN salah satu dari VO_FINAL=1 atau TTS=cartesia. Selain itu draf gratis. | `tts.py` baris 174-175 |
| Dibuat per kalimat | Naskah dipecah di tanda . ? ! lalu tiap kalimat dibuat sendiri (15 baris naskah = 42 kalimat; 2-3 kalimat per adegan) | `tts.py` baris 142, 203-205 |
| Potong sunyi awal/akhir tiap kalimat | Bagian di bawah -45 dB di awal dan akhir dibuang | `tts.py` baris 102, 146 |
| Penyamaan panjang dengan draf | faktor atempo = jumlah detik kalimat / (detik draf - jumlah jeda), dijepit 0,94-1,18. Terukur di video ini 0,943-1,031 (nyaris tempo asli) | `tts.py` baris 195, 208-209 |
| Batas penyamaan draf | aktif, batas [0,94; 1,18] | `suara_profil.json` baris 23 |
| Keras suara tiap adegan | target -16 LUFS, puncak -1,5 dBTP, LRA 11 (loudnorm satu kali). Terukur -14,7 sampai -17,4 LUFS | `tts.py` baris 98, 215 |
| Tempo bicara hasil akhir | 394 kata dalam 160,3 detik suara = rata-rata 2,46 kata/detik (per adegan 2,17-2,82) | `proyek:scenes_vo.json` baris 1-62 |
| Kamus ucapan proyek | Orchard -> Orced; creamy -> krimi; Black Thorn -> Blek Torn. Hanya untuk suara, subtitle tetap ejaan asli | `proyek:ucapan.json` baris 1 |
| Angka dan satuan dieja sendiri | angka jadi kata (25.000 -> dua puluh lima ribu), Rp -> ... rupiah, km -> kilometer, mdpl -> meter di atas permukaan laut, ± -> sekitar | `tts.py` baris 52-59 |
| Suara draf gratis | utama Gadis (id-ID-GadisNeural) tempo 1,42; cadangan gTTS tempo 1,32. Untuk Wonogiri yang terpakai gTTS 1,32 karena Gadis gagal tersambung | `suara_profil.json` baris 22 |
| Catatan panjang draf | detik tiap baris draf disimpan di vo/_draf_durasi.json, dibaca lagi saat final untuk penyamaan panjang | `tts.py` baris 176, 190-192 |
| Buat ulang sebagian baris saja | TTS_HANYA=hook,ida (hemat kuota) | `tts.py` baris 197-199 |
| Kunci profil yang tidak dibaca kode | pitch, puncak_db, dan antar_baris hanya catatan di suara_profil.json. Puncak -1,5 dB tertulis langsung di tts.py; jeda antar adegan 0,5 dtk harus diisi di storyboard (jeda_antar_adegan). Tanpa itu siapkan3d.py memakai 0,3 dtk | `suara_profil.json` baris 14, 18, 21 |
| Baris ikhtisar disusun ulang karena catatan draf basi | Catatan draf 0_ikhtisar = 4,682 dtk (basi) membuat rumus menghasilkan tempo x1,18. Berkas yang dipakai justru x1,02 (7,433 dtk), disusun ulang dari vo/0_ikhtisar_s0.wav dan _s1.wav tanpa memanggil Cartesia lagi. Bila urutan adegan berubah sesudah draf, cek kolom tempo | `proyek:vo/_draf_durasi.json`  |
| Panggilan ke Cartesia | POST https://api.cartesia.ai/tts/bytes, header Cartesia-Version 2025-04-16, batas tunggu 120 dtk, maksimal 3 percobaan (jeda 3 lalu 6 dtk) untuk kode 429/500/502/503 | `tts.py` baris 162-170 |

### Pilihan suara lain (bukan Citra)
| Hal | Nilai | Sumber |
|---|---|---|
| Siti (cewek dewasa; ceria, narator iklan) | `TTS_PROFIL=siti_ceria`, voice_id b441c4fd-4910-4c55-ae56-f0291057e2cc, speed 1,25, emosi per adegan di `emosi.json` (bawaan happy). Dipakai di Karanganyar versi pendek, permintaan user 24-12-2026 "suara female selain citra" | `suara_profil.json` |
| Galang (cowok) | `TTS_PROFIL=galang_dokumenter`, speed 1,12. Dipakai di Karanganyar versi panjang dan Malang. Sejak 25-12-2026 final hanya Siti atau Citra, kecuali user meminta Galang | `suara_profil.json` |
| Suara Indonesia di Cartesia (dicek 24-12-2026) | cewek: Citra, Siti, Safira, Ratna, Risa, Intan, Anisa; cowok: Galang saja. Selain Citra dan Siti, suara ceweknya bernada layanan pelanggan | daftar suara Cartesia |
| Siti lebih pelan dari Citra dan Galang | pada speed 1,12 cuma 1,9-2,2 kata/detik dan jeda komanya 0,34-0,40 dtk. **Jangan rekam ulang**: rapatkan dengan `rakit.py` (jeda dalam kalimat > 0,20 dtk jadi 0,15; jeda antarkalimat ? 0,36, . dan ! 0,28; tempo per adegan 1,05-1,12 di `tempo.json`). Hasil 2,2-2,7 kata/detik | `contoh/karanganyar_durian/pendek/rakit.py` |
| Waktu kata bisa salah diam-diam | whisper pernah menaruh satu kalimat penuh di detik 0 (baris Pak Narto, terjadi pada Galang dan Siti). Sesudah suara final, jalankan `ukur_kalimat.py`: mengukur per kalimat dan menampilkan kata yang beda > 0,3 dtk; `--pakai <adegan,…>` memasang hasilnya. Sesudah itu siapkan3d.py dulu, baru ulang.sh dua kali | `contoh/karanganyar_durian/pendek/ukur_kalimat.py` |
| Dengarkan balik tiap kalimat final | transkripsi `vo/<n>_<adegan>_s<j>.wav` tanpa memberi tahu naskahnya, lalu bandingkan. Cari kata yang artinya bisa terbalik ("bukanya" terdengar "bukannya"). Betulkan dengan memotong rekaman yang ada, bukan merekam ulang | `contoh/semarang_durian/README.md` |

## Jeda dan waktu
| Hal | Nilai | Sumber |
|---|---|---|
| Jeda antarkalimat dalam satu adegan | sesudah ? = 0,58 dtk; sesudah . atau ! = 0,45 dtk; tanda lain 0,35 dtk; kalimat terakhir 0. Terukur tepat 0,58 dan 0,45 di berkas jadi | `suara_profil.json` baris 20 |
| Jeda antar adegan | 0,5 detik (terukur 0,499-0,501) | `proyek:buat_sb.py` baris 3, 175 |
| Suara pertama mulai | detik 0,5 (bawaan "mulai", tidak ditimpa) | `sangar/siapkan3d.py` baris 35 |
| Ekor sesudah kalimat terakhir | 0,5 dtk jeda + 2,6 dtk ekor = 3,1 dtk. Durasi total 170,897 dtk = 5.127 frame | `sangar/siapkan3d.py` baris 40 |
| Mulai tiap adegan (dtk) | ikhtisar 0,5; hook 8,433; rute 16,12; orchard 26,198; ida 41,105; nung 51,293; bolo 63,752; gibran 75,487; dimdim 87,403; pogog 99,71; jatuh 112,56; rekor 123,414; dompet 133,678; tips 145,878; penutup 157,222 | `proyek:proyek3d.json`  |
| Waktu tiap kata (untuk subtitle dan popup) | faster-whisper model small (cpu, int8) dicocokkan dengan naskah, disimpan di vo/_kata_simpan.json supaya tidak mendengar ulang | `sangar/siapkan3d.py` baris 87-106 |
| Waktu kamera mendarat (patokan bunyi dentum) | 12,56 dtk = t0 hook + waktu kata "tapi" + 1,15 | `proyek:buat_sb.py` baris 74 |
| Pemicu berupa kata maju 0,12 dtk | Bila pemicu ditulis sebagai kata, waktunya = awal kata - 0,12 dtk. Bila berupa angka = awal adegan + angka, tanpa geseran. Di video ini yang memakai kata: empat centang tips (hubungi, cuaca, tunai, harganya) dan pil DESA SOCO (Dim) | `sangar/siapkan3d.py` baris 108-114 |
| Setelan pendengar kata | faster-whisper: bahasa id, beam_size 5, naskah dipakai sebagai petunjuk awal; diulang tanpa petunjuk bila kata yang cocok di bawah 60%; lama tiap kata minimal 0,06 dtk | `sangar/siapkan3d.py` baris 59, 64, 84 |
| Waktu kata harus dipasang ulang sesudah suara final | siapkan3d.py, lalu ulang.sh dua kali: waktu kata dari proyek3d.json ditulis ke kata.json, buat_sb.py dijalankan lagi, lalu siapkan3d.py lagi. Tanpa ini waktu popup memakai angka perkiraan | `proyek:siap.sh` baris 2 |

## Kapan efek suara berbunyi
| Hal | Nilai | Sumber |
|---|---|---|
| Cara kerja daftar bunyi | halaman 3D menyusun daftar {t, j jenis, v volume 0-1}, render3d.mjs menulisnya ke sfx3d.json, audio3d.py membunyikannya. Bunyi di luar 0..T dibuang. hamparan.js hanya memuat popup; tidak punya bunyi sendiri | `sangar/web/main.js` baris 82, 106-107 |
| Jumlah bunyi di video ini | 353: dug 95, pop 84, whoosh 31, ding 30, kibas 28, hantam 25, kilau 16, jatuh 16, jepret 14, garis 7, dan masing-masing 1: menukik, radar, sabet, krek, lambat, dentum, klik | `proyek:sfx3d.json` baris 1 |
| menukik | kode memasang di 0,0 (v 1); selesai.sh memindahkannya ke mendarat_t - 1,5 = 11,06 dtk supaya tidak bunyi saat poster foto | `proyek:selesai.sh` baris 6-9 |
| Kamera mendarat | lambat di mendarat - 0,25 (12,31; v 0,9); dentum di mendarat - 0,05 (12,51; v 1) | `sangar/web/main.js` baris 83 |
| Batas wilayah menyala di pembuka | kilau di wilayah_t (1,75; v 1); radar 0,6 dtk sesudahnya (2,35; v 0,8) | `sangar/web/main.js` baris 83 |
| Ganti adegan | whoosh 0,12 dtk sebelum adegan mulai (v 1), semua adegan kecuali yang pertama | `sangar/web/main.js` baris 85 |
| Judul adegan muncul | hantam di judul_t + 0,08 (v 1); kilau di judul_t + 0,5 (v 0,7) | `sangar/web/main.js` baris 88 |
| Pil teks | pop di t (v 1); ding di t + 0,06 (v 0,6) | `sangar/web/main.js` baris 89 |
| Foto (kartu foto di adegan) | kibas di t (v 0,9); jepret di t + 0,35 (v 0,8) | `sangar/web/main.js` baris 91 |
| Kartu info: masuk dan bintang | kibas di t (v 0,8). Tiap bintang (jumlah = rating dibulatkan ke atas, maks 5) dug v 0,45 di t + (0,75 + nomor x 0,17)/cepat, nomor mulai 0; lalu ding v 0,7 di t + 1,45/cepat. Tanpa rating = tanpa bunyi bintang | `sangar/web/main.js` baris 93-94 |
| Kartu info: baris keterangan dan cap | tiap baris pop v 0,45 di t + (1,45 + nomor x 0,2)/cepat; cap hantam v 0,9 di t + 2,5/cepat | `sangar/web/main.js` baris 95-96 |
| Nilai cepat kartu info di video ini | Orchard 1,7; Ida Puguh 1,8; Nung 1,6; Bolo 1,5; Gibran 2,1; Dim Dim 1,4; Pogog 1,4 | `proyek:proyek3d.json`  |
| Gumpalan (pin jatuh ke peta) | jatuh di t - 0,45 (v 0,7); dug di t (v 1); pop di t + 0,42 (v 0,7) hanya bila label tidak dimatikan. Hanya untuk gumpalan yang mulai > 0,2 dtk sesudah adegan mulai. 16 gumpalan, 7 di pembuka tanpa label | `sangar/web/main.js` baris 99 |
| Garis rute mulai digambar | garis di t rute (v 0,8); rute putus-putus pakai kibas v 0,6. Video ini 7 rute, semuanya garis | `sangar/web/main.js` baris 103 |
| Ajakan follow di akhir (cta_durasi 3,4) | mulai T - 3,4 = 167,497: whoosh (v 1); +1,35 klik (v 1); +1,40 ding (v 1); +1,42 kilau (v 0,8) | `sangar/web/main.js` baris 104-105 |
| Popup poster (pembuka) | hantam v 0,9 di max(0,02; t) = 0,02; whoosh v 1 saat poster mengecil, t + kecil (2,45) = 1,70 | `sangar/web/popup.js` baris 305 |
| Popup gelembung foto | pop di t (v 0,8) | `sangar/web/popup.js` baris 299 |
| Popup layar (foto penuh) | whoosh di t (v 0,8); jepret di t + 0,35 (v 0,8); kibas di t + durasi - 0,42 saat pergi (v 0,7) | `sangar/web/popup.js` baris 298 |
| Popup belah (mi ayam bakso ke peta) | sabet di t + iris - 0,12 (11,213; v 1); krek di t + iris + 0,02 (11,353; v 1); tiap baris judul: pop di t + tunda + 0,05 (v 1) dan dug di t + tunda + 0,08 (v 0,6). iris 2,9; tunda 1,6 dan 2,14 | `sangar/web/popup.js` baris 297 |
| Popup stiker kata | pop di t (v 1); dug di t + 0,03 (v 0,5) | `sangar/web/popup.js` baris 306 |
| Popup hujan durian | maksimal 9 bunyi dug v 0,35, waktunya t + 0,75 + acak(tetap) x durasi x 0,72 | `sangar/web/popup.js` baris 307 |
| Popup kipas (3 kartu) | kibas v 0,6 per kartu di t + nomor x 0,12; saat kartu dibahas whoosh v 0,6; cap hantam v 0,7 di 0,72 dtk sesudahnya | `sangar/web/popup.js` baris 302 |
| Popup cek (daftar tips) | kibas di t (v 0,8); tiap centang pop v 0,8 lalu ding v 0,7 di 0,1 dtk sesudahnya | `sangar/web/popup.js` baris 303 |
| sfx3d.json ditimpa setiap render | render3d.mjs menulis ulang sfx3d.json di setiap potongan render dan setiap --still, sehingga menukik kembali ke 0,0. Pemindahan ke 11,06 dtk harus dijalankan sesudah semua render selesai dan sebelum audio3d.py | `sangar/render3d.mjs` baris 109, 134 |

## Cara membuat efek suara
| Hal | Nilai | Sumber |
|---|---|---|
| Dasar semua bunyi | sintetis (bebas hak cipta), 48.000 Hz, angka acak dikunci 7 sehingga bunyinya selalu sama. norm(x, p) = puncak gelombang jadi p | `sangar/audio3d.py` baris 17, 22, 28 |
| menukik (desing terjun) | 1,9 dtk; desau yang makin rendah (pita 3200-6300 Hz turun ke 150-400 Hz) + nada 180 -> 45 Hz; puncak 0,8; volume campur 0,55 | `sangar/audio3d.py` baris 36-39, 194 |
| dentum (mendarat) | 1,0 dtk; nada 70 -> 32 Hz + debu di bawah 900 Hz; puncak 0,9; volume 0,7 | `sangar/audio3d.py` baris 40, 194 |
| kilau | 1,0 dtk; 18 denting kecil acak 2400-7800 Hz dalam 0,55 dtk pertama; puncak 0,55; volume 0,3 | `sangar/audio3d.py` baris 41-45, 194 |
| radar | 1,6 dtk; ping 1180 + 2360 Hz, gema di 0,32 dan 0,64 dtk (0,45 dan 0,2), dasar 90 -> 260 Hz; puncak 0,7; volume 0,38 | `sangar/audio3d.py` baris 46-49, 194 |
| whoosh | 0,55 dtk; desau 300-3500 Hz naik-turun halus (sin kuadrat); puncak 0,75; volume 0,42 | `sangar/audio3d.py` baris 50, 194 |
| kibas | 0,32 dtk; desau 1500-7000 Hz (sin pangkat 3); puncak 0,6; volume 0,32 | `sangar/audio3d.py` baris 51, 194 |
| hantam (cap/judul) | 0,7 dtk; tendangan 160 -> 42 Hz + cetar di atas 1800 Hz (0,45) + badan di bawah 500 Hz (0,25); puncak 0,95; volume 0,6 | `sangar/audio3d.py` baris 52-53, 194 |
| pop | 0,14 dtk; nada turun 1210 -> 260 Hz, padam cepat; puncak 0,7; volume 0,42 | `sangar/audio3d.py` baris 54, 194 |
| ding | 0,8 dtk; lonceng 1568 + 2349 + 3136 + 4699 Hz (1; 0,5; 0,3; 0,12); puncak 0,45; volume 0,32 | `sangar/audio3d.py` baris 55, 194 |
| jatuh (siulan jatuh) | 0,48 dtk; nada 1500 -> 380 Hz yang makin keras; puncak 0,32; volume 0,3 | `sangar/audio3d.py` baris 56, 195 |
| dug (benda mendarat) | 0,4 dtk; nada 110 -> 40 Hz + tumbukan di bawah 300 Hz; puncak 0,9; volume 0,55 | `sangar/audio3d.py` baris 57, 195 |
| garis (rute digambar) | 1,4 dtk; nada naik 500 -> 1900 Hz + desis 3000-9000 Hz yang membesar; puncak 0,5; volume 0,4 | `sangar/audio3d.py` baris 74, 195 |
| lambat (gerak lambat) | 1,1 dtk; dengung turun 320 -> 60 Hz + napas di bawah 500 Hz; puncak 0,7; volume 0,5 | `sangar/audio3d.py` baris 84, 195 |
| jepret (kamera) | 0,25 dtk; dua klik, 0,012 dtk di awal dan 0,02 dtk mulai 0,09; puncak 0,7; volume 0,45 | `sangar/audio3d.py` baris 86-88, 195 |
| sabet (pisau) | 0,30 dtk; desis 2500-11000 Hz + nada 5200 -> 1400 Hz, paling keras di 0,13 dtk; puncak 0,75; volume 0,6 | `sangar/audio3d.py` baris 89, 195 |
| krek (kulit terbelah) | 0,42 dtk; 26 retakan acak dalam 0,30 dtk (350-7500 Hz) + nada 210 -> 70 Hz; puncak 0,9; volume 0,7 | `sangar/audio3d.py` baris 90-93, 195 |
| klik | 0,05 dtk; desis di atas 2500 Hz + nada 1900 Hz; puncak 0,8; volume 0,55 | `sangar/audio3d.py` baris 98, 195 |

## Musik latar
| Hal | Nilai | Sumber |
|---|---|---|
| Gaya, tempo, birama | synthwave ringan buatan sendiri, 110 BPM, 4/4: satu ketuk 0,5455 dtk, satu bar 2,1818 dtk (selesai.sh tidak mengubah tempo) | `sangar/audio3d.py` baris 103, 190 |
| Akord | Am - F - C - G, satu bar tiap akord, nada MIDI (57,60,64) (53,57,60) (48,52,55) (55,59,62), diulang terus | `sangar/audio3d.py` baris 116, 127 |
| Drum: kick, clap, hat | kick tiap ketuk 0,4 dtk 150 -> 46 Hz (gain 0,9); clap di ketuk 2 dan 4 (0,42; pan 0,05); hat tertutup di ketukan (0,11; pan -0,3), hat terbuka di setengah ketuk (0,13; pan 0,35) | `sangar/audio3d.py` baris 118-121, 128-137 |
| Kapan drum diam | sebelum 1,6 dtk; 1 bar (2,18 dtk) di awal SETIAP adegan (semua adegan video ini tanpa kartu); sejak ajakan follow 167,497 dtk. Kick pertama berbunyi di 2,69 dtk | `sangar/audio3d.py` baris 112-115, 124 |
| Bas | nada 1/8, dua oktaf di bawah akar akord (A 55, F 43,7, C 32,7, G 49 Hz), 5 harmonik, saring 900 Hz, gain 0,3 (0,12 sebelum 1,6 dtk), jalan sampai video habis | `sangar/audio3d.py` baris 139-144 |
| Arpeggio | nada 1/16 gergaji, pola 0-1-2-1-2-0-2-1, naik 1 oktaf (langkah ke-5 naik 2), 0,16 dtk, gain 0,075 pan -0,25; gema 0,409 dtk kemudian 45% pan 0,45 | `sangar/audio3d.py` baris 146-153 |
| Pad (alas lebar) | gergaji 1 oktaf di atas akord, tiap nada 3 lapis (-9, 0, +11 sen; pan -0,7/0/0,7), saring 1500 Hz, masuk 0,6 dtk, keluar 0,5 dtk, gain 0,02 | `sangar/audio3d.py` baris 155-159 |
| Riser pembuka dan akord akhir | 0-1,6 dtk: desis naik + nada 220 -> 880 Hz; akord penutup A-E-A-C (MIDI 57,64,69,72) 3,2 dtk mulai saat ajakan follow, gain 0,05 | `sangar/audio3d.py` baris 112, 161-165 |
| Musik berdenyut mengikuti kick | seluruh musik turun ke 35% tiap kick lalu pulih dalam 0,28 dtk (lengkung pangkat 0,6) | `sangar/audio3d.py` baris 132-133, 166 |
| Awal hitungan bar | Garis bar dihitung dari 1,6 dtk. Bar yang mulai di 1,6 = F, 3,78 = C, 5,96 = G, 8,15 = Am, lalu berulang | `sangar/audio3d.py` baris 112, 126-127 |
| Isi musik sebelum hentakan 1,6 dtk | bas mulai 0,2 dtk dengan gain 0,12; arpeggio sejak awal dengan gain 0,04; pad dan riser sudah jalan; tanpa drum. Arpeggio berhenti 0,5 dtk sebelum video habis | `sangar/audio3d.py` baris 141, 144, 149, 152 |
| Bahan clap dan hat | clap 0,25 dtk: desis 900-3500 Hz ditumpuk 3 kali di 0; 0,011; 0,023 dtk. Hat tertutup 0,05 dtk di atas 7000 Hz. Hat terbuka 0,16 dtk di atas 6000 Hz. Kick diberi klik di atas 3000 Hz sebesar 0,25 | `sangar/audio3d.py` baris 118-121 |

## Campuran dan mastering
| Hal | Nilai | Sumber |
|---|---|---|
| Musik mengalah ke narator | volume musik 0,32; saat narator bicara jadi 0,32 x (1 - 0,82) = 0,058 (turun sekitar 15 dB) | `sangar/audio3d.py` baris 191-192 |
| Musik tetap rendah di jeda pendek | penurunan ditahan dengan jendela 0,6 dtk (digeser 0,25 dtk), jadi musik tidak naik-turun di jeda antarkalimat | `sangar/audio3d.py` baris 184-189 |
| Keras akhir tiap efek | Per saluran, sebelum mastering: puncak bunyi x volume campur x v x akar(0,5 x (1 - pan)) untuk kiri atau akar(0,5 x (1 + pan)) untuk kanan (0,707 bila di tengah; 0,61-0,79 pada pan 0,25) x 0,7; saat narator bicara dikali lagi 0,55 (turun 5,2 dB). | `sangar/audio3d.py` baris 201, 206-207 |
| Kiri-kanan efek | tiap efek digeser acak antara -0,25 dan +0,25. Memakai hash() Python, jadi letaknya bisa beda tiap kali audio3d.py dijalankan | `sangar/audio3d.py` baris 200-202 |
| Penguatan narator | rata-rata bagian bicara dinaikkan ke -17 dBFS RMS (maksimal 8 kali), dijepit 0,98; masuk campuran 1,0 di tengah | `sangar/audio3d.py` baris 176-179, 207 |
| Penutup suara | 0,5 dtk terakhir memudar lurus ke diam | `sangar/audio3d.py` baris 209 |
| Mastering | pembatas 0,95 lalu loudnorm target -14 LUFS, puncak -1,5 dBTP, LRA 11; hasil audio3d.wav 48 kHz stereo | `sangar/audio3d.py` baris 213-214 |
| Cara mendeteksi narator bicara | RMS sekitar 50 ms (2400 sampel), dibagi persentil 95, dijepit 0-1, ditahan jendela 0,6 dtk, dihaluskan sekitar 10 ms, lalu dikali 1,6 dan dijepit 1. Artinya musik turun penuh begitu suara mencapai 62,5% dari kerasnya | `sangar/audio3d.py` baris 184-192 |
| Musik turun lebih dulu dari suara | Musik (dan efek) mulai turun sekitar 0,55 dtk sebelum narator bicara dan naik lagi sekitar 0,05 dtk sesudah selesai. Jeda 0,45; 0,5; dan 0,58 dtk semuanya lebih pendek dari 0,6 dtk, jadi musik tetap rendah dari awal sampai narator selesai | `sangar/audio3d.py` baris 188 |
| Kenop yang bisa diubah | --bpm 110, --musik 0.32, --duck 0.82, --efek 0.7, --tanpa-musik, --tanpa-efek, --hanya-vo. Video ini memakai semua bawaan (selesai.sh tidak memberi pilihan) | `sangar/audio3d.py` baris 190-191, 203-207 |

## Render dan berkas akhir
| Hal | Nilai | Sumber |
|---|---|---|
| Ukuran dan frame | 1080x1920, 30 fps, 5.127 frame | `proyek:proyek3d.json`  |
| Potongan render | 11 dtk = 330 frame per potongan, 2 pekerja, folder bagian1; jadi 16 potongan (terakhir 177 frame). Sisa di bawah 1/4 potongan digabung ke potongan sebelumnya | `proyek:selesai.sh` baris 4 |
| Aman dilanjutkan bila mesin mati | potongan yang jumlah framenya pas dilewati; tiap potongan dicoba 2 kali. Bila adegan berubah WAJIB folder BAGIAN baru, kalau tidak potongan lama ikut terpakai | `sangar/render_bertahap.sh` baris 5, 12-18 |
| Mutu gambar saat render | tiap frame JPEG 0,95 lalu libx264 preset medium crf 19 yuv420p 30 fps, tanpa suara (--bisu); potongan disambung tanpa encode ulang | `sangar/render3d.mjs` baris 126, 135-139 |
| Lama render | 2,1-3,5 dtk per frame per pekerja (2 pekerja). Potongan 330 frame yang sudah selesai: 384, 351, dan 451 dtk (sekitar 6-7,5 menit per potongan). | `proyek:bagian1/log_0.txt`  |
| Urutan penyelesaian | render bertahap -> pindahkan bunyi menukik -> audio3d.py -> ffmpeg gabung gambar + suara + tanda air (satu kali encode) -> periksa.sh | `proyek:selesai.sh` baris 4-11 |
| Encode video akhir | libx264 preset medium, crf 20, maxrate 20M, bufsize 40M, yuv420p, +faststart, -shortest; fps ikut sumber (30) | `proyek:selesai.sh` baris 11 |
| Encode suara akhir dan nama berkas | AAC 192 kb/dtk; durian_wonogiri_final.mp4 | `proyek:selesai.sh` baris 3, 11 |
| Pemeriksaan otomatis | ukur LUFS dan puncak; cari layar hitam >= 0,1 dtk (ambang 0,06) dan gambar beku >= 0,7 dtk (ambang 0,001); 12 potret pembuka 0,05-6,9 dtk jadi qa/intro.jpg (6x2, lebar 240 px) | `proyek:periksa.sh` baris 3-7 |

## Tanda air
| Hal | Nilai | Sumber |
|---|---|---|
| Teks dan huruf | @lewatsiniajah, Poppins SemiBold 36 px (lebar sekitar 285 px), dipasang saat encode akhir sehingga selalu paling atas | `tanda_air.py` baris 9, 13, 21 |
| Warna dan tembus pandang | putih, tepi hitam 45% tebal 2 px, alfa paling tinggi 0,36 | `tanda_air.py` baris 9, 21-22 |
| Mulai dan ganti tempat | muncul sejak 2,2 dtk (poster pembuka bersih); pindah tiap 7 dtk; memudar masuk 0,7 dtk dan keluar 0,7 dtk di tiap tempat | `tanda_air.py` baris 9, 20, 22 |
| Tujuh tempat berurutan (x kiri teks, y atas teks) | 1) 48, 640; 2) rata kanan jarak 150 px (x 645), 1130; 3) 48, 1190; 4) rata kanan jarak 60 px (x 735), 590; 5) tengah (x 398), 1408; 6) 48, 900; 7) rata kanan jarak 60 px, 820. Berulang tiap 49 dtk | `tanda_air.py` baris 16-18 |
| Goyangan halus | x ±16 px (satu ayunan 11,4 dtk), y ±10 px (satu ayunan 14,6 dtk) | `tanda_air.py` baris 22 |
| Daerah yang dihindari | Letak nyata di video ini (titik tengah): judul y 400 dengan huruf maksimal 92 px (penutup y 300); pil y 1300 tinggi 80 px (1260-1340); subtitle y 1500 huruf 44 px dengan kotak kuning sekitar 1473-1527. Tanda air tidak menimpa ketiganya. Yang TIDAK dihindari: kartu info dan popup di tengah layar (y 590-1190). | `tanda_air.py` baris 6 |
| Asal berkas huruf | Dicari di <folder proyek>/fonts/Poppins-SemiBold.ttf, lalu alat/fonts (folder ini tidak ada). Jadi harus dijalankan dari folder proyek, atau diberi --huruf | `tanda_air.py` baris 11-15 |
