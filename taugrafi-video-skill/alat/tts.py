#!/usr/bin/env python3
"""Voice-over per adegan: Cartesia (suara final, bawaan bila ada kunci) atau Google TTS (gTTS, cadangan gratis).

Pakai:  PROJECT=/path/proyek python3 tts.py [tempo_gtts=1.32]
Baca scenes_vo.json [[kunci, teks], ...] -> vo/{i}_{kunci}.wav (48 kHz mono), cetak kata/detik.

Cartesia (sonic-3, bahasa Indonesia):
  CARTESIA_API_KEY=...            kunci API (JANGAN ditulis di file/commit). Di sesi cloud bisa disimpan sebagai
                                  network secret untuk host api.cartesia.ai (header X-API-Key); isi variabel ini
                                  dengan placeholder apa saja, proxy yang menyisipkan kunci asli.
  CARTESIA_VOICE=Citra            nama (dicari di pustaka suara) atau id suara; bawaan "Citra - Interactive Agent" (pilihan user)
  CARTESIA_MODEL=sonic-3          sonic-2 TIDAK mendukung bahasa Indonesia
  CARTESIA_SPEED=1.0              tempo (opsional)
  CARTESIA_EMOSI=excited          emosi sonic-3 (opsional; dramatis/menggebu: excited)
  TTS_JEDA=0.32 TTS_JEDA_MAKS=0.4 jeda tengah dirapatkan; gaya bercerita/dramatis: TTS_JEDA=0.5 TTS_JEDA_MAKS=0.7
  Suara laki-laki: CARTESIA_VOICE=Andi ("Andi - Dynamic Presenter", ekspresif) atau Galang (kalem)
  VO_FINAL=1                      WAJIB untuk memakai Cartesia (berbayar). Tanpa ini = gTTS gratis untuk DRAF.
                                  Aturan user: pakai Cartesia hanya sesudah video draf sudah di-oke-kan user.
Angka ditulis jadi kata ("1867" -> "seribu delapan ratus enam puluh tujuh") agar tidak dibaca ala Inggris.
Kamus ucapan opsional: ucapan.json {"De Witte Paal": "De Wite Pal"} (hanya untuk suara, subtitle tetap asli).
Sesudahnya cek dengan transkripsi balik (siapkan3d.py memakai faster-whisper) untuk nama tempat & angka.
"""
import json, os, re, subprocess, sys, time, urllib.request, urllib.parse

P = os.environ.get("PROJECT", os.getcwd()); tempo = float(sys.argv[1]) if len(sys.argv) > 1 else 1.32
os.makedirs(os.path.join(P, "vo"), exist_ok=True)

SAT = ["nol", "satu", "dua", "tiga", "empat", "lima", "enam", "tujuh", "delapan", "sembilan", "sepuluh", "sebelas"]
def eja(n):
    n = int(n)
    if n < 12: return SAT[n]
    if n < 20: return SAT[n - 10] + " belas"
    if n < 100: return SAT[n // 10] + " puluh" + (" " + SAT[n % 10] if n % 10 else "")
    if n < 200: return "seratus" + (" " + eja(n - 100) if n - 100 else "")
    if n < 1000: return SAT[n // 100] + " ratus" + (" " + eja(n % 100) if n % 100 else "")
    if n < 2000: return "seribu" + (" " + eja(n - 1000) if n - 1000 else "")
    for b, nama in ((10 ** 12, "triliun"), (10 ** 9, "miliar"), (10 ** 6, "juta"), (1000, "ribu")):
        if n >= b: return eja(n // b) + " " + nama + (" " + eja(n % b) if n % b else "")
    return str(n)

def ucap(t, kamus):
    for a, b in kamus.items(): t = t.replace(a, b)
    t = re.sub(r"Rp\s?(\d[\d.]*)(\s?(ribu|juta|miliar))?", lambda m: m.group(1) + (m.group(2) or "") + " rupiah", t)
    t = re.sub(r"(\d+),(\d+)", lambda m: eja(m.group(1)) + " koma " + " ".join(SAT[int(c)] for c in m.group(2)), t)
    t = re.sub(r"\d{1,3}(?:\.\d{3})+|\d+", lambda m: eja(m.group(0).replace(".", "")), t)
    t = re.sub(r"\bkm\b", "kilometer", t); t = re.sub(r"\bmdpl\b", "meter di atas permukaan laut", t)
    t = t.replace("±", "sekitar ")
    return t

def rapatkan(src, out, maks=0.40, sisa=0.32, ambang=-34.0):
    """Buang hening di awal/akhir dan pendekkan jeda tengah > maks dtk jadi sisa dtk (tempo Tau Grafi).
    Hening = 10 ms dengan RMS < ambang dB di bawah persentil-95 ucapan (napas tipis ikut dianggap hening)."""
    import numpy as np, wave
    x = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", src, "-f", "f32le", "-ac", "1", "-ar", "48000", "-"]), np.float32)
    h = 480; n = len(x) // h
    db = 20 * np.log10(np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9); sil = db < np.percentile(db, 95) + ambang
    on = np.flatnonzero(~sil)
    if not len(on): return
    a, b = max(0, on[0] - 3), min(n, on[-1] + 6)        # sisakan 30 ms di awal, 60 ms di akhir
    keep, i, cf = [], a, 480
    while i < b:
        if sil[i]:
            j = i
            while j < b and sil[j]: j += 1
            L = (j - i) * h
            if L > maks * 48000:
                k = int(sisa * 48000 / 2)
                keep.append((i * h, i * h + k)); keep.append((j * h - k, j * h))
            else: keep.append((i * h, j * h))
            i = j
        else:
            j = i
            while j < b and not sil[j]: j += 1
            keep.append((i * h, j * h)); i = j
    y = x[keep[0][0]:keep[0][1]].copy()
    for s0, s1 in keep[1:]:
        seg = x[s0:s1]
        if s0 != len(y) and len(seg) > cf and len(y) > cf:     # sambungan potongan: silang-pudar 10 ms
            r = np.linspace(0, 1, cf, dtype=np.float32); y[-cf:] = y[-cf:] * (1 - r) + seg[:cf] * r; seg = seg[cf:]
        y = np.concatenate([y, seg])
    w = wave.open(out, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000)
    w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()

def normalkan(f, lufs=-16.0):
    """keraskan VO ke standar media sosial (-16 LUFS, puncak -1,5 dB). Cartesia mentah ±-33 LUFS = terlalu pelan."""
    tmp = f + ".norm.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-af", f"loudnorm=I={lufs}:TP=-1.5:LRA=11,aresample=48000", "-ac", "1", tmp], check=True)
    os.replace(tmp, f)

def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
TRIM = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"

def cartesia_voice(key, v):
    if re.fullmatch(r"[0-9a-f-]{36}", v): return v
    req = urllib.request.Request("https://api.cartesia.ai/voices?" + urllib.parse.urlencode({"q": v, "limit": 20}),
                                 headers={"X-API-Key": key, "Cartesia-Version": "2025-04-16"})
    data = json.load(urllib.request.urlopen(req, timeout=30))["data"]
    data = [d for d in data if d.get("language") == "id"] or data
    if not data: sys.exit(f"suara Cartesia '{v}' tidak ditemukan")
    print(f"suara: {data[0]['name']} ({data[0]['id']})"); return data[0]["id"]

def cartesia(key, vid, teks, out):
    body = {"model_id": os.environ.get("CARTESIA_MODEL", "sonic-3"), "transcript": teks, "language": "id",
            "voice": {"mode": "id", "id": vid}, "output_format": {"container": "wav", "encoding": "pcm_s16le", "sample_rate": 48000}}
    gc = {}
    if os.environ.get("CARTESIA_SPEED"): gc["speed"] = float(os.environ["CARTESIA_SPEED"])
    if os.environ.get("CARTESIA_EMOSI"): gc["emotion"] = os.environ["CARTESIA_EMOSI"]     # mis. excited, curious, content
    if gc: body["generation_config"] = gc
    req = urllib.request.Request("https://api.cartesia.ai/tts/bytes", data=json.dumps(body).encode(), method="POST",
                                 headers={"X-API-Key": key, "Cartesia-Version": "2025-04-16", "Content-Type": "application/json"})
    for coba in range(3):
        try:
            open(out, "wb").write(urllib.request.urlopen(req, timeout=120).read()); return
        except urllib.error.HTTPError as e:
            msg = e.read()[:300]
            if e.code in (429, 500, 502, 503) and coba < 2: time.sleep(3 * (coba + 1)); continue
            sys.exit(f"Cartesia HTTP {e.code}: {msg}")

def main():
    scenes = json.load(open(os.path.join(P, "scenes_vo.json")))
    kf = os.path.join(P, "ucapan.json"); kamus = json.load(open(kf)) if os.path.exists(kf) else {}
    key = os.environ.get("CARTESIA_API_KEY")
    pakai_cartesia = key and (os.environ.get("VO_FINAL") == "1" or os.environ.get("TTS") == "cartesia")
    if pakai_cartesia: vid = cartesia_voice(key, os.environ.get("CARTESIA_VOICE", "Citra"))
    else: print("TTS: gTTS (DRAF gratis). Suara final Cartesia hanya sesudah video disetujui user: VO_FINAL=1 + CARTESIA_API_KEY")
    for i, (k, t) in enumerate(scenes):
        raw = os.path.join(P, f"vo/{i}_{k}_raw." + ("wav" if pakai_cartesia else "mp3")); out = os.path.join(P, f"vo/{i}_{k}.wav")
        if pakai_cartesia:
            cartesia(key, vid, ucap(t, kamus), raw)
            rapatkan(raw, out, maks=float(os.environ.get("TTS_JEDA_MAKS", 0.40)), sisa=float(os.environ.get("TTS_JEDA", 0.32))); af = None
        else:
            from gtts import gTTS
            gTTS(ucap(t, kamus), lang="id").save(raw); time.sleep(1); af = TRIM + f",atempo={tempo},aresample=48000"
        if af: subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", af, "-ac", "1", out], check=True)
        normalkan(out)
        d = dur(out)
        print(f"{k:12s} {len(t.split()):3d} kata {d:6.1f} dtk {len(t.split())/d:.2f} kata/dtk")

if __name__ == "__main__":
    main()
