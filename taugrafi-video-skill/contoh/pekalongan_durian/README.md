# Arsip percobaan: "Kang Duren" dan "Bu Duren" (Durian Pekalongan)

User menilai hasilnya jelek (22-12-2026). Pakai hanya kalau namanya disebut.

Maskot durian jadi pembawa acara, mulutnya mengikuti suara. Suaranya gratis (`alat/vo_lokal.py`, suara rancangan "gokil").
Naskah, sumber fakta, rambu, dan caption: `taugrafi-skill/contoh/18-daerah-durian-pekalongan.md`. Aturan: `references/gaya-peta-diorama.md` bagian "Mode gokil".

**Dua versi**: folder ini = "Kang Duren", maskot durian (suara `gokil`); `ibu_pasar/` = "Bu Duren", maskot ibu-ibu pasar yang cerewet, dialog dua suara (`vo_lokal.py --suara ibu_pasar`). Data peta dan bendanya sama.

Membuat ulang di folder proyek:
1. salin `data/` ke proyek (dibuat dengan `batas.py data Pekalongan --kec "Doro,Karanganyar" --desa "Lolong@Karanganyar,Rogoselo@Doro"`, sekali lagi untuk `"Kota Pekalongan"`, dan `--prov "Jawa Tengah"` yang diganti nama jadi `jateng`)
2. citra: `TILES=esri python3 alat/tiles.py tiles z09.jpg 9 108.0 -4.8 113.3 -10.6`, `z11.jpg 11 109.05 -6.45 110.25 -7.65`, `z13.jpg 13 109.40 -6.78 109.88 -7.28`, `z14.jpg 14 109.57 -6.97 109.76 -7.16`
3. salin `scenes_vo.json`, `gaya.json`, `buat_storyboard.py`, `alat/diorama/benda/`, dan huruf ke proyek
4. `PROJECT=. <venv>/bin/python alat/vo_lokal.py` → `python3 buat_storyboard.py` (butuh `shapely`) → `render_diorama.py storyboard.json cek` → `render hasil.mp4 3` → `sampul sampul.png`

| Kalimat | Lelucon di layar |
|---|---|
| Pekalongan?! Kota batik kok durian? | teks raksasa menghantam, maskot melotot, kain batik jatuh di sampingnya, zoom ke muka, "Jangaaan!" |
| cuma… empat | peta jadi kelabu, jangkrik, empat pohon kurus di taman kota |
| Hadir, Pak! (4 kali) | tiap pohon menjawab absen dengan suara cempreng yang berbeda |
| salah alamat! | cap merah menghantam |
| empat juga… 164 ribu! | empat pohon muncul, hening, lalu hutan meledak dan angka berlari ke 164.472 |
| Pak, aku pak tuku duren! | warungnya jadi dua ("bapaknya dua?"), lalu PAK = MAU |
| durian kethek | monyet belepotan, durian berhamburan, LANGGANAN! |
| sambil rebahan | zoom pelan, "Nyaman…", lalu cap ATLET REBAHAN |
| Tukul Arwana | tiga tanda tanya + bunyi jeng, piala jatuh, "Salah baca?", cap SAH! |
| Serbuuu! | baru hitungan "Satu… du…", warga sudah menyerbu, "Eh, BELUM!", gunungan tinggal rangka, LUDES!, OFFSIDE! |
| kamu pak yang mana? | empat pilihan, lalu "Tulis di komentar!" |
