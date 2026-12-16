# taugrafi-skill

Skill Claude untuk membuat video pendek 9:16 yang menarasikan rute perjalanan, tempat wisata,
atau keunikan daerah di Indonesia:

- **Narasi dan storyboard** mengikuti standar **Tau Grafi**: lewat mana, aman nggak, habis
  berapa, dengan angka konkret di setiap kalimat.
- **Tampilan** mengikuti gaya **Lewat Sini Ajah**: peta rute bercahaya, polaroid, rambu,
  pop-up, dan foto AI kocak.
- **Riset fakta** bersumber, dengan status verifikasi untuk setiap angka.
- Bisa sampai **render MP4** (peta satelit, voice-over, efek suara, musik).

## Isi
```
taugrafi-narasi/
├── SKILL.md                       # alur kerja, checklist, format keluaran
├── references/
│   ├── riset-fakta.md             # urutan sumber, Google SERP/AI Overview, status ✅🟡🔴⚠️
│   ├── struktur-rute.md           # 10 beat video rute + rumus kalimat (Tau Grafi)
│   ├── struktur-daerah.md         # 6 beat video keunikan daerah (Tau Grafi)
│   ├── gaya-bahasa.md             # nada, angka, bank frasa, larangan (Tau Grafi)
│   ├── storyboard.md              # zona layar, kata pemicu, tabel penyisipan, format storyboard
│   ├── visual-lsa.md              # katalog komponen visual Lewat Sini Ajah + prompt AI
│   └── produksi-video.md          # langkah render MP4 + alur Canva + batasan
├── contoh/
│   ├── 01–06                      # naskah asli Tau Grafi berlabel beat (tanpa jualan)
│   └── 07-ciamis-drini-storyboard-lsa.md   # contoh lengkap hasil skill (fakta + naskah + storyboard)
└── produksi/                      # alat render (Python + ffmpeg)
    ├── routes.py  tiles.py  tts.py  sfx.py  chroma.py  commons.py  mix.py
    ├── render_base.py             # peta, rute, teks, kartu dasar
    ├── render_all.sh  fonts.sh
    └── contoh_ciamis_drini/       # render_lsa.py (adegan + komponen LSA), scenes_vo.json, places.json
```

## Cara pakai
Pasang folder `taugrafi-narasi/` sebagai skill (misalnya salin ke `~/.claude/skills/` atau
`.claude/skills/` di proyek), lalu minta:

- "Narasikan rute Ciamis ke Pantai Drini naik motor, tayang Desember"
- "Bikin naskah dan storyboard keunikan Kopi Gayo"
- "Bikin videonya sekalian jadi MP4"

Sumber pola: 6 video @taugrafi.id (narasi) dan 2 video @lewatsiniajah (visual).
