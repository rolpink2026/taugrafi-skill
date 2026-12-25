#!/usr/bin/env python3
"""Cek naskah VO terhadap kalibrasi Tau Grafi (references/kalibrasi.md).

Pakai:  python3 cek_naskah.py naskah.md [--jenis ringkas|rute1|etape|epik|daerah|daftar|menyala] [--gaya cerita_teman|tau_grafi]
Gaya bawaan sejak 21-12-2026: cerita_teman (angka ditulis huruf; panjang kalimat, tanya-jawab, seru, partikel dicek).
Naskah: bagian "## Naskah VO", satu paragraf per beat diawali [Nama Beat] atau "1. **Nama Beat**:".
Mencetak total kata, angka per 100 kata, kata per kalimat, panjang hook, angka per beat,
serta peringatan bila keluar dari kalibrasi.
"""
import re, sys
BUD = {"ringkas": (180, 205, 3, 6.5), "rute1": (240, 270, 2.5, 6), "etape": (250, 280, 3, 7), "epik": (380, 420, 2.5, 6), "daerah": (115, 135, 0.5, 3.5), "daftar": (240, 300, 0.8, 3.5), "popup": (320, 350, 0.8, 5), "menyala": (230, 430, 0.8, 9)}
BEAT = [(r"^hook", 30), (r"persiapan", 20), (r"jalur 1|start", 62), (r"jalur 2", 36), (r"berhenti", 30), (r"sorotan|penyeberangan|etape", 45),
        (r"tiba|spot", 26), (r"aman", 32), (r"habis|biaya|modal", 38), (r"penutup", 24)]
TOT = {"ringkas": (6, 13), "rute1": (7, 16), "etape": (7, 18), "epik": (8, 18), "daerah": (1, 5), "daftar": (2, 10), "popup": (2, 16), "menyala": (2, 30)}
p = sys.argv[1]; jenis = sys.argv[sys.argv.index("--jenis") + 1] if "--jenis" in sys.argv else None
gaya = sys.argv[sys.argv.index("--gaya") + 1] if "--gaya" in sys.argv else "cerita_teman"
s = open(p).read()
m = re.search(r"## Naskah VO[^\n]*(.*?)(\n## |\Z)", s, re.S); body = m.group(1) if m else s
beats = re.findall(r"\*?\*?\[([^\]]+)\]\*?\*?\s*(.+?)(?=\n\s*\*?\*?\[|\Z)", body, re.S)
if not beats:  # format "1. **Hook**: teks" / "**Hook**: teks" (satu beat per baris)
    beats = [(a.strip(), b.strip()) for a, b in re.findall(r"(?m)^\s*(?:\d+\.\s*)?\*\*([^*\n]+?)\*\*\s*:?\s*(.+)$", body)]
NUM = r"\d[\d.,]*"
KATA_ANGKA = r"\b(?:nol|satu|dua|tiga|empat|lima|enam|tujuh|delapan|sembilan|sepuluh|sebelas|seratus|seribu|sejuta|setengah|seperempat)(?:\s+(?:belas|puluh|ratus|ribu|juta|miliar|koma|setengah|satu|dua|tiga|empat|lima|enam|tujuh|delapan|sembilan))*\b"
if gaya == "cerita_teman": NUM = r"(?:\d[\d.,]*|(?<!salah )(?<!per )(?!satu per satu|satu-satu|satu sama)" + KATA_ANGKA + ")"
allt = " ".join(t for _, t in beats); w = allt.split(); n = len(re.findall(NUM, allt))
sents = [x for x in re.split(r"[.?!]+", allt) if x.strip()]
if not jenis and len(beats) >= 9 and 220 <= len(w) <= 320: jenis = "daftar"   # Jenis C: banyak beat titik
if not jenis and len(beats) >= 14 and 320 < len(w) <= 360: jenis = "popup"    # Jenis C gaya Jelajah Popup
if not jenis:
    jenis = "daerah" if len(w) < 200 else ("epik" if len(w) > 340 else "rute1")
lo, hi, dlo, dhi = BUD[jenis]
dens = 100 * n / max(1, len(w))
print(f"jenis={jenis}  kata={len(w)} (target {lo}-{hi})  angka={n}  angka/100kata={dens:.1f} (target {dlo}-{dhi})  kata/kalimat={len(w)/max(1,len(sents)):.1f} (target {'8-10' if jenis == 'menyala' else '12-15'})")
warn = []
if not lo <= len(w) <= hi: warn.append(f"panjang di luar anggaran: {len(w)} kata")
if gaya != "cerita_teman" and not dlo <= dens <= dhi: warn.append(f"kepadatan angka {dens:.1f}/100 kata di luar {dlo}-{dhi}")
if gaya != "cerita_teman" and not TOT[jenis][0] <= n <= TOT[jenis][1]: warn.append(f"total angka {n} di luar {TOT[jenis][0]}-{TOT[jenis][1]}")
if beats:
    hk = len(beats[0][1].split())
    if hk > 30: warn.append(f"hook {hk} kata (> 30)")
for name, t in beats:
    k = len(re.findall(NUM, t)); kw = len(t.split())
    flag = ""
    if gaya != "cerita_teman" and k > 2 and not re.search(r"habis|biaya|modal|etape|penyeberangan", name, re.I): flag = "  <- terlalu banyak angka untuk beat ini"
    if jenis in ("daftar", "popup") and kw > 35: warn.append(f"beat '{name}' {kw} kata (daftar: maks ±35 kata per titik)")
    for pat, mx in BEAT:
        if jenis == "rute1" and re.search(pat, name, re.I) and kw > mx:
            warn.append(f"beat '{name}' {kw} kata (anggaran maks {mx})"); break
    try: print(f"  [{name}] {kw} kata, {k} angka{flag}")
    except BrokenPipeError: pass
    if flag: warn.append(f"beat '{name}' punya {k} angka")
    for sent in re.split(r"(?<=[.?!])\s+", t):
        if gaya != "cerita_teman" and len(re.findall(NUM, sent)) >= 3 and not re.search(r"habis|biaya|modal", name, re.I):
            warn.append(f"kalimat padat angka: \"{sent.strip()[:90]}\"")
if jenis == "daerah" and re.search(r"jas hujan|hati-hati jalan|licin", allt, re.I): warn.append("peringatan musim generik di video daerah")
if re.search(r"menurut |berdasarkan data|kementerian", allt, re.I): warn.append("menyebut sumber di VO (pindahkan ke dosir)")
if re.search(r"keranjang|link di bio|diskon", allt, re.I): warn.append("ada unsur jualan")
if gaya == "cerita_teman":
    ks = [x.strip() for x in re.split(r"(?<=[.?!])\s+", allt) if x.strip()]
    pend = [x for x in ks if len(x.split()) < 5]; panj = [x for x in ks if len(x.split()) > 14]
    LUNAK = jenis == "menyala"      # patokannya naskah Wonogiri dan Karanganyar (disukai user), jadi batasnya mengikuti dua naskah itu
    if LUNAK: panj = [x for x in ks if len(x.split()) > 26]; pend = []
    if panj: warn.append(f"[cerita teman] {len(panj)} kalimat kepanjangan, mis. \"{panj[0][:80]}\"")
    if pend: warn.append(f"[cerita teman] {len(pend)} kalimat < 5 kata, mis. \"{pend[0][:60]}\"")
    tq = allt.count("?")
    if not 2 <= tq <= 4: warn.append(f"[cerita teman] {tq} pertanyaan (target 2-4, dijawab sendiri)")
    ts = allt.count("!")
    if not 1 <= ts <= (5 if LUNAK else 3): warn.append(f"[cerita teman] {ts} tanda seru (target 1-3)")
    if ks and not LUNAK and ks[0][-1] not in "?!": warn.append("[cerita teman] kalimat pertama harus berakhir ? atau !")
    if re.search(r"\d", allt): warn.append("[cerita teman] ada angka digit; tulis dengan huruf dan bulatkan")
    for x in [] if LUNAK else ks:
        if len(re.findall(NUM, x, re.I)) > 1: warn.append(f"[cerita teman] >1 angka dalam kalimat: \"{x[:80]}\""); break
    m = re.search(r",\s*(ya|nih|dong|kok|sih|deh|dik|kak|bro|mas|mbak|lho|loh)\b", allt, re.I)
    if m: warn.append(f"[cerita teman] partikel/sapaan pakai koma: \"{allt[max(0,m.start()-25):m.end()]}\"")
    if re.search(r"halo guys|hai guys|gaes|keren banget parah|wajib banget", allt, re.I): warn.append("[cerita teman] sapaan/pujian berlebihan")
print("\nPERINGATAN:" if warn else "\nLolos kalibrasi.")
for x in warn: print(" -", x)
