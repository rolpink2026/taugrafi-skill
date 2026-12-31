# Perintah

## Yang kamu ketik
| Mau apa | Contoh kalimat |
|---|---|
| Video baru | "buatkan video durian Kudus pakai gaya Jelajah Menyala" |
| Lihat daftar gaya | "ada gaya apa saja" |
| Suara final | "oke gas VO final pakai Citra" |
| Thumbnail saja | "thumbnail saja, videonya jangan diubah" |
| Lanjut di sesi baru | "baca folder catatan dulu, lalu lanjutkan yang tertunda" |

## Yang dijalankan Claude (urut)
Semua di folder proyek, `ALAT` = folder `taugrafi-video-skill/alat`.

1. Tulis `scenes_vo.json`, `ucapan.json`, `fakta.json` (tiap angka punya sumber).
2. `python3 suara_draf.py` (suara gratis). Final, hanya setelah diizinkan: `PROJECT=$PWD VO_FINAL=1 TTS_KUNCI=<nama variabel kunci> python3 $ALAT/tts.py`, lalu `python3 rakit_citra.py 1.07`.
3. `python3 buat_sb.py`, lalu `python3 $ALAT/sangar/siapkan3d.py storyboard.json`.
4. `python3 ukur_kalimat.py --pakai <adegan,...>`, lalu `bash ulang.sh` dua kali.
5. `bash potret.sh "0.4,2,5" "9,15,20"`, lihat `lihat.jpg`.
6. `python3 $ALAT/cek_gaya.py .` harus berbunyi **BOLEH RENDER**.
7. `BAGIAN=bagian1 bash $ALAT/sangar/render_bertahap.sh . utama.mp4 11 3`.
8. `bash pasang.sh suara`, lalu gabungkan gambar dan suara dengan ffmpeg.
9. Cek layar hitam, gambar macet, dan keras suara, lalu kirim.

Lama render: ±45 menit untuk video 2 menit. Gaya 16: ±1 jam 50 menit.

## Kunci dan akun
Kunci API **tidak disimpan di sini**. Letaknya di pengaturan environment Claude Code. Tanya user dulu sebelum memakai atau berganti kunci.
