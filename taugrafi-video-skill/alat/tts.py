#!/usr/bin/env python3
"""Voice-over per adegan: Cartesia (suara final, bawaan bila ada kunci) atau Google TTS (gTTS, cadangan gratis).

Pakai:  PROJECT=/path/proyek python3 tts.py [tempo_gtts=1.32]

PROFIL SUARA (bawaan sejak 21-12-2026: alat/suara_profil.json -> "citra_cerita_teman"):
  Draf : suara Gadis (Edge TTS id-ID-GadisNeural, tempo 1,42); kalau Edge tidak bisa (mis. server cloud: WebSocket
         tidak lewat proxy) -> gTTS tempo 1,32. Panjang tiap baris draf disimpan di vo/_draf_durasi.json.
  Final: Cartesia sonic-3.6, Citra (voice id tetap), speed 1,1, emosi tidak diatur, WAV 44,1 kHz 16-bit.
         Per kalimat digenerate, sunyi awal/akhir dipotong, jeda minimal sesudah ? 0,58 dtk / . ! 0,45 dtk,
         tiap baris disamakan panjangnya dengan draf (atempo, batas 0,94-1,18x), lalu -16 LUFS puncak -1,5 dB.
         Antar baris 0,5 dtk: isi "jeda_antar_adegan": 0.5 di storyboard (siapkan3d.py).
  Kunci: CARTESIA_API_KEY (atau TTS_KUNCI=NAMA_VARIABEL, mis. CARTESIA_API_KEY_TIGA).
  Suara laki-laki: TTS_PROFIL=galang_dokumenter. Emosi per adegan: emosi.json {"hook": "excited"}. Buat sebagian baris saja: TTS_HANYA=hook,desa.
  Cara lama: TTS_PROFIL=lama.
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
  Suara laki-laki: CARTESIA_VOICE=Galang (Andi sudah tidak ada di Cartesia per 22-12-2026)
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

def normalkan(f, lufs=-16.0, sr=48000):
    """keraskan VO ke standar media sosial (-16 LUFS, puncak -1,5 dB). Cartesia mentah ±-33 LUFS = terlalu pelan."""
    tmp = f + ".norm.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-af", f"loudnorm=I={lufs}:TP=-1.5:LRA=11,aresample={sr}", "-ac", "1", "-sample_fmt", "s16", tmp], check=True)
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

def profil():
    nama = os.environ.get("TTS_PROFIL")
    if nama == "lama": return None
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "suara_profil.json")
    if not os.path.exists(f): return None
    J = json.load(open(f)); nama = nama or J.get("bawaan")
    p = J["profil"].get(nama)
    if p is None: sys.exit(f"profil suara '{nama}' tidak ada di suara_profil.json")
    p = json.loads(json.dumps(p)); p["_nama"] = nama; return p

def kalimat(t):
    """pecah teks jadi kalimat, tanda baca akhir ikut (?, ., !)."""
    parts = [x.strip() for x in re.findall(r"[^.?!]+[.?!]*", t) if x.strip()]
    return parts or [t]

def potong(src, out, sr):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", TRIM, "-ac", "1", "-ar", str(sr), "-sample_fmt", "s16", out], check=True)

def draf_gadis(teks, out_mp3, suara):
    import asyncio, ssl, edge_tts, aiohttp   # Edge TTS memakai WebSocket
    async def go():
        c = edge_tts.Communicate(teks, suara); await c.save(out_mp3)
    asyncio.run(go())

def cartesia_profil(key, F, teks, out, emosi=None):
    body = {"model_id": os.environ.get("CARTESIA_MODEL", F["model"]), "transcript": teks, "language": F.get("bahasa", "id"),
            "voice": {"mode": "id", "id": F["voice_id"]},
            "output_format": {"container": "wav", "encoding": "pcm_s16le", "sample_rate": F.get("sample_rate", 44100)}}
    gc = {"speed": float(os.environ.get("CARTESIA_SPEED", F.get("speed", 1.0)))}
    emo = emosi or os.environ.get("CARTESIA_EMOSI", F.get("emosi"))
    if emo: gc["emotion"] = emo
    body["generation_config"] = gc
    req = urllib.request.Request("https://api.cartesia.ai/tts/bytes", data=json.dumps(body).encode(), method="POST",
                                 headers={"X-API-Key": key, "Cartesia-Version": "2025-04-16", "Content-Type": "application/json"})
    for coba in range(3):
        try:
            open(out, "wb").write(urllib.request.urlopen(req, timeout=120).read()); return
        except urllib.error.HTTPError as e:
            msg = e.read()[:300]
            if e.code in (429, 500, 502, 503) and coba < 2: time.sleep(3 * (coba + 1)); continue
            sys.exit(f"Cartesia HTTP {e.code}: {msg}")

def main_profil(Pf, scenes, kamus):
    F, J, D = Pf["final"], Pf["jeda"], Pf["draf"]; sr = F.get("sample_rate", 44100)
    kn = os.environ.get("TTS_KUNCI"); key = os.environ.get(kn) if kn else os.environ.get("CARTESIA_API_KEY")
    final = key and (os.environ.get("VO_FINAL") == "1" or os.environ.get("TTS") == "cartesia")
    fd = os.path.join(P, "vo/_draf_durasi.json"); dd = json.load(open(fd)) if os.path.exists(fd) else {}
    if not final:   # ---------------- DRAF
        print(f"TTS profil {Pf['_nama']}: DRAF {D['mesin']} (gratis). Final Cartesia hanya sesudah video disetujui user: VO_FINAL=1 + kunci")
        gadis_ok = D.get("mesin") == "gadis"
        for i, (k, t) in enumerate(scenes):
            out = os.path.join(P, f"vo/{i}_{k}.wav"); raw = os.path.join(P, f"vo/{i}_{k}_raw.mp3"); tempo_d = D.get("tempo", 1.42)
            if gadis_ok:
                try: draf_gadis(ucap(t, kamus), raw, D.get("suara", "id-ID-GadisNeural"))
                except Exception as e:
                    print(f"[info] suara Gadis tidak bisa dipakai di sini ({type(e).__name__}); pakai cadangan gTTS"); gadis_ok = False
            if not gadis_ok:
                from gtts import gTTS
                gTTS(ucap(t, kamus), lang="id").save(raw); time.sleep(1); tempo_d = D.get("tempo_cadangan", 1.32)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", TRIM + f",atempo={tempo_d},aresample={sr}", "-ac", "1", "-sample_fmt", "s16", out], check=True)
            normalkan(out, F.get("lufs", -16.0), sr); d = dur(out); dd[f"{i}_{k}"] = round(d, 3)
            print(f"{k:12s} {len(t.split()):3d} kata {d:6.1f} dtk {len(t.split())/d:.2f} kata/dtk  (draf {'Gadis' if gadis_ok else 'gTTS'})")
        json.dump(dd, open(fd, "w"), indent=1); return
    # ---------------- FINAL (Cartesia per kalimat, jeda minimal, samakan dengan draf)
    print(f"TTS profil {Pf['_nama']}: FINAL Cartesia {os.environ.get('CARTESIA_MODEL', F['model'])} · {F['nama']} · speed {F.get('speed')} · {sr} Hz")
    lo, hi = Pf.get("samakan_draf", {}).get("batas", [0.94, 1.18]); aktif = Pf.get("samakan_draf", {}).get("aktif", True)
    fe = os.path.join(P, "emosi.json"); EM = json.load(open(fe)) if os.path.exists(fe) else {}      # opsional: {"hook": "excited", "desa": "content"}
    hanya = set(filter(None, os.environ.get("TTS_HANYA", "").split(",")))                             # opsional: buat baris ini saja (hemat kuota)
    for i, (k, t) in enumerate(scenes):
        if hanya and k not in hanya: continue
        out = os.path.join(P, f"vo/{i}_{k}.wav"); kid = f"{i}_{k}"
        if kid not in dd and os.path.exists(out): dd[kid] = round(dur(out), 3)    # draf lama belum tercatat: ukur sebelum ditimpa
        segs, jeda = [], []
        for j, s in enumerate(kalimat(t)):
            raw = os.path.join(P, f"vo/{kid}_s{j}_raw.wav"); seg = os.path.join(P, f"vo/{kid}_s{j}.wav")
            cartesia_profil(key, F, ucap(s, kamus), raw, EM.get(k)); potong(raw, seg, sr); segs.append(seg)
            jeda.append(J.get(s.strip()[-1], 0.45) if s.strip()[-1] in J else 0.35)
        jeda[-1] = 0.0
        S = sum(dur(x) for x in segs); Pz = sum(jeda); f = 1.0
        if aktif and kid in dd: f = min(hi, max(lo, S / max(0.1, dd[kid] - Pz)))
        inp, fl = [], ""
        for n, (seg, jd) in enumerate(zip(segs, jeda)):
            inp += ["-i", seg]; fl += f"[{n}]atempo={f:.4f},apad=pad_dur={jd}[a{n}];"
        fl += "".join(f"[a{n}]" for n in range(len(segs))) + f"concat=n={len(segs)}:v=0:a=1[o]"
        subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", fl, "-map", "[o]", "-ac", "1", "-ar", str(sr), "-sample_fmt", "s16", out], check=True)
        normalkan(out, F.get("lufs", -16.0), sr); d = dur(out); nk = len(t.split())
        print(f"{k:12s} {nk:3d} kata {d:6.1f} dtk {nk/d:.2f} kata/dtk  tempo x{f:.2f}" + (f"  (draf {dd[kid]:.1f} dtk)" if kid in dd else "  (tanpa draf)"))
    json.dump(dd, open(fd, "w"), indent=1)

def main():
    scenes = json.load(open(os.path.join(P, "scenes_vo.json")))
    kf = os.path.join(P, "ucapan.json"); kamus = json.load(open(kf)) if os.path.exists(kf) else {}
    Pf = profil()
    if Pf: return main_profil(Pf, scenes, kamus)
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
