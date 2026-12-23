# Sampul (thumbnail) gaya Bumi 3D

Hasil: `hasil_kecil.jpg`. Semua gambarnya dari mesin 3D sendiri, jadi tidak memakai foto orang lain.

1. Folder kerja `sampul/` di dalam proyek (tautkan data proyek ke situ), lalu `kamera.py` membuat satu bidikan diam: benda raksasa di depan landmark, langit di atas untuk judul. `daging: [warna1, warna2]` memberi warna beda untuk tiap belahan.
2. `render3d.mjs . --still 3.0 --polos` = gambar 3D tanpa teks dan panel. Perlu tiga gambar: dengan zona cahaya (`c1.jpg`), tanpa zona (`e2.jpg`), dan tanpa durian (`e1.jpg`). Selisih `e1` dan `e2` menjadi topeng durian: `topeng.py` → `topeng0.png`.
3. `susun.py`: langit senja, kota digelapkan, sinar dari belakang, warna dan pendar tepi durian → `plat.png`. Angka letaknya khusus bidikan ini.
4. `sampul.html` + `potret.cjs`: teks. Judul 2 baris (≤ 5 kata) dari hook video, pita jumlah tempat, nama kota.

Aturan: semua teks penting di antara y 240 dan 1680 (potongan 3:4 di grid profil); cek ukuran 150 px, judul harus tetap terbaca; isi sampul harus benar-benar ada di video.
