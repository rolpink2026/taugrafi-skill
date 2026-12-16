# taugrafi-skill

Skill Claude untuk menulis **naskah voice-over + storyboard** video vertikal 9:16 gaya
Tau Grafi: peta satelit, rute animasi, kartu foto "Ilustrasi AI", dan narasi santai
penuh angka (lewat mana, aman nggak, habis berapa).

## Isi
```
taugrafi-narasi/
├── SKILL.md                       # alur kerja, format keluaran, checklist
├── references/
│   ├── struktur-rute.md           # 10 beat video rute perjalanan + rumus kalimat
│   ├── struktur-daerah.md         # 6 beat video keunikan daerah + rumus kalimat
│   ├── gaya-bahasa.md             # nada, aturan angka, bank frasa, larangan
│   └── storyboard-visual.md       # lapisan layar, warna, tata letak, tokoh, prompt gambar
└── contoh/                        # 6 naskah asli berlabel beat (tanpa bagian jualan)
```

## Cara pakai
Pasang folder `taugrafi-narasi/` sebagai skill (mis. salin ke `~/.claude/skills/` atau
`.claude/skills/` di proyek), lalu minta:

- "Narasikan rute Bandung ke Dieng naik motor gaya Tau Grafi"
- "Bikin naskah dan storyboard keunikan Kopi Gayo"
- "Video Tau Grafi tentang Kawah Ijen, durasi 60 detik"

Sumber pola: 6 video @taugrafi.id (Jakarta–Bali, Surabaya–Labuan Bajo,
Jogja–Karimunjawa, Jogja–Pangandaran, Durian Simimang, Domba Batur).
