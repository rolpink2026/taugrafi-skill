# Memasang taugrafi skill di PC

Kalau videonya tetap dibuat lewat Claude Code di cloud, panduan ini tidak perlu. Ini hanya untuk menjalankannya di komputer sendiri.

## 1. Salin dua folder

Ekstrak ZIP, lalu salin `taugrafi-skill` dan `taugrafi-video-skill` ke folder skill Claude:

| Sistem | Tujuan |
|---|---|
| Windows | `C:\Users\NAMA_KAMU\.claude\skills\` (buat foldernya kalau belum ada) |
| Mac / Linux / WSL | `~/.claude/skills/` |

Hasilnya harus seperti ini: `.claude\skills\taugrafi-video-skill\SKILL.md`. Tutup Claude Code, lalu buka lagi.

**`taugrafi-skill` (riset, naskah, caption) langsung bisa dipakai**, cukup ada Python. Langkah berikutnya hanya untuk membuat video.

## 2. Pasang alat video

Paling gampang, minta Claude Code di PC itu yang mengerjakan:

> Pasang kebutuhan taugrafi-video-skill di PC ini, ikuti PASANG.md, lalu jalankan cek_pasang.py sampai semuanya OK.

Kalau mau sendiri di **Windows** (PowerShell):

```powershell
winget install Python.Python.3.13
winget install OpenJS.NodeJS.LTS
winget install Gyan.FFmpeg
winget install Git.Git
setx PYTHONUTF8 1
```

Tutup PowerShell, buka lagi, lalu:

```powershell
$p = (Get-Command python).Source; Copy-Item $p (Join-Path (Split-Path $p) 'python3.exe')
cd "$HOME\.claude\skills\taugrafi-video-skill"
python -m pip install -r syarat.txt
cd alat\sangar
npm install
npm install --no-save playwright
npx playwright install chromium
cd ..\..
python alat\cek_pasang.py
```

- `PYTHONUTF8` wajib. Tanpa itu, Windows salah membaca huruf seperti "·" dan "→".
- Baris `python3.exe` perlu karena beberapa skrip memanggil `python3`.
- Nyalakan **Developer Mode** (Settings > System > For developers) kalau mau memakai intro cuplikan.

**Mac / Linux / WSL**: pasang Python 3.10+, Node.js 22, dan ffmpeg, lalu jalankan blok yang sama mulai dari `cd ~/.claude/skills/taugrafi-video-skill` (pakai `python3`, tanpa baris `$p`). Di Linux, Chromium mungkin butuh `npx playwright install --with-deps chromium`.

Skill ini dibuat dan diuji di Linux. Di Windows asli belum pernah diuji. Kalau ada yang macet, WSL (Ubuntu) paling mirip dengan tempat ujinya.

## 3. Tambahan, pasang kalau perlu saja

| Untuk | Perintah | Catatan |
|---|---|---|
| Suara final Cartesia | `setx CARTESIA_API_KEY "kunci-kamu"` | Kunci tidak ikut di ZIP. Isi sendiri di PC, jangan ditempel di chat. Tanpa kunci, drafnya tetap pakai suara gratis gTTS. |
| Foto bergerak di gaya Bumi 3D | `python -m pip install torch transformers` | Modelnya terunduh otomatis saat pertama dipakai. |
| Suara gratis Kang Duren dan Bu Duren | lihat bagian atas `alat/vo_lokal.py` | Model 4,7 GB, RAM sekitar 8 GB. |
| Membuat benda miniatur baru (Peta Diorama) | `pip install bpy` di venv terpisah | 42 gambar benda jadi sudah ikut. |

## 4. Coba

> Buat naskah 5 tempat sarapan di Solo pakai taugrafi-skill.

> Buat video 5 pantai di Tanjungsari, pakai gaya Jelajah Popup.

Contoh permintaan lain dan gambar tiap gaya: buka `panduan/index.html` di browser.

## Yang tidak ikut di dalam ZIP

- Video MP4 dan rekaman suara yang pernah jadi.
- Foto dari internet, karena milik orang lain. Sumbernya dicatat di `sumber_foto.md` pada contoh yang memakainya.
- Kunci API.
- Citra satelit dan data peta. Ini diunduh otomatis saat membuat video, jadi PC perlu internet.
