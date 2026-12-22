#!/usr/bin/env python3
"""VO GRATIS yang ekspresif, dihitung di mesin sendiri (VoxCPM2, lisensi Apache-2.0, boleh komersial). Tidak memakai kuota Cartesia.

  PROJECT=<proyek> <venv>/bin/python alat/vo_lokal.py [--suara gokil] [--hanya hook,desa] [--ulang hook] [--rancang "deskripsi suara"]

Dibaca : scenes_vo.json  [["hook", "teks ..."], ...]
         gaya.json       (opsional) {"hook": "shouting, shocked", "desa": ["whispering", "shouting"]}  satu gaya per adegan, atau satu per kalimat;
                         bisa juga {"desa": {"gaya": "...", "bibit": 7, "jeda": 0.2, "tempo": 1.05, "nada": [0, 7], "lulus": 0.95, "rapat": 0.35}}   (jeda dan nada boleh daftar per kalimat; nada = semiton; rapat = hening terpanjang di tengah kalimat)
         kamus.json      (opsional) {"Rp35": "tiga puluh lima ribu rupiah"} pengganti ejaan khusus suara
Ditulis: vo/<nomor>_<nama>.wav (44,1 kHz, -16 LUFS). Kalimat yang sudah ada tidak dihitung ulang; --ulang hook (satu adegan) atau --ulang hook1 (kalimat kedua saja) membuat pengambilan baru.

Pasang sekali: python3 -m venv venv && venv/bin/pip install torch==2.11.* torchaudio==2.11.* --index-url https://download.pytorch.org/whl/cpu && venv/bin/pip install voxcpm faster-whisper
Model 4,7 GB diunduh otomatis. CPU 4 inti: kira-kira 4-5 detik hitung untuk 1 detik suara, RAM ±8 GB.
Suara acuan (alat/suara/<nama>.wav + .txt) adalah suara RANCANGAN komputer, bukan rekaman orang. Jangan memakai rekaman orang lain tanpa izin.
Juri otomatis: tiap kalimat didengarkan ulang (faster-whisper); kalau kurang jelas diulang sampai --coba kali dan yang paling jelas dipakai.
Gaya yang merusak ucapan: "cracking up", "crying", "screaming" di kalimat panjang; pakai "excited", "playful", "laughing" saja.
Kalimat satu-dua kata sering tidak jelas: panjangkan ("Hadir!" -> "Hadir, Pak!").
Tawa: tulis [laughing] di teks (hemat, satu per video sudah cukup).
"""
import argparse, json, os, re, shutil, subprocess, sys, time
P = os.environ.get("PROJECT", "."); A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "suara")
def kalimat(t): return [x.strip() for x in re.findall(r"[^.?!]+[.?!]+(?:\s*\[\w+\])?|[^.?!]+$", t) if x.strip()]      # jeda di tengah kalimat: pakai '…', bukan '...'
def lisan(t): return re.sub(r"\b[A-Z]{3,}\b", lambda m: m[0].lower(), t)                                                       # huruf besar semua hanya untuk mata
def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
def angka(n):
    """angka -> huruf, supaya hasil pengenal suara ("164 ribu") bisa dibandingkan dengan naskah."""
    S = "nol satu dua tiga empat lima enam tujuh delapan sembilan sepuluh sebelas".split()
    if n < 12: return S[n]
    if n < 20: return S[n - 10] + " belas"
    for b, k in ((10**9, "miliar"), (10**6, "juta"), (1000, "ribu"), (100, "ratus"), (10, "puluh")):
        if n >= b: d, m = divmod(n, b); return ("se" + k if d == 1 and b in (100, 1000) else angka(d) + " " + k) + (" " + angka(m) if m else "")
def huruf(t): return re.sub(r"[^a-z]", "", re.sub(r"\d+", lambda m: angka(int(m[0])), re.sub(r"(?<=\d)[.](?=\d{3})", "", re.sub(r"\[\w+\]", "", t.lower()))))
class Juri:
    """mendengarkan ulang tiap kalimat; nilai 0..1 = kemiripan huruf dengan naskah."""
    def __init__(s): s.m = None
    def nilai(s, f, teks):
        import difflib
        if s.m is None:
            from faster_whisper import WhisperModel; s.m = WhisperModel("small", device="cpu", compute_type="int8")
        import numpy as np; a = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"]), np.float32)
        d = " ".join(x.text.strip() for x in s.m.transcribe(a, language="id", beam_size=3)[0]); return difflib.SequenceMatcher(None, huruf(teks), huruf(d), autojunk=False).ratio(), d
JEDA = {"?": .28, "!": .22, ".": .26}

def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--suara", default="gokil"); a.add_argument("--hanya", default=""); a.add_argument("--ulang", default=""); a.add_argument("--rancang", default=""); a.add_argument("--teks", default=""); a.add_argument("--bibit", type=int, default=5); a.add_argument("--langkah", type=int, default=10); a.add_argument("--coba", type=int, default=3, help="pengambilan maksimal per kalimat bila ucapannya tidak jelas"); a.add_argument("--lulus", type=float, default=.86); a.add_argument("--per_adegan", action="store_true", help="satu adegan sekali ucap (lebih menyambung), bukan per kalimat"); a = a.parse_args()
    import numpy as np, soundfile as sf, torch
    from voxcpm import VoxCPM
    torch.set_num_threads(int(os.environ.get("INTI", "4"))); m = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False, device="cpu", optimize=False); sr = m.tts_model.sample_rate
    def ucap(teks, gaya, keluar, bibit, acuan):
        torch.manual_seed(bibit); np.random.seed(bibit); t = time.time()
        w = np.asarray(m.generate(text=(f"({gaya})" if gaya else "") + teks, cfg_value=2.0, inference_timesteps=a.langkah, **({"reference_wav_path": acuan} if acuan else {})), dtype=np.float32).squeeze()
        sf.write(keluar, w, sr); print(f"{os.path.basename(keluar)}  {len(w)/sr:.1f} dtk  ({time.time()-t:.0f} dtk hitung)", flush=True)
    if a.rancang:                                                        # membuat suara acuan baru
        os.makedirs(A, exist_ok=True); teks = a.teks or "Eh, tau nggak? Kota batik itu, ternyata juara durian! Lah, kok bisa? Ya bisa, dong! Seminggu penuh aku keliling, isinya durian semua, sampai lupa beli batik!"
        ucap(teks, a.rancang, os.path.join(A, a.suara + ".wav"), a.bibit, None); open(os.path.join(A, a.suara + ".txt"), "w").write(teks + "\n"); return
    acuan = os.path.join(A, a.suara + ".wav"); assert os.path.exists(acuan), f"suara acuan {acuan} tidak ada; buat dengan --rancang"
    juri = Juri(); buka = lambda f: json.load(open(os.path.join(P, f))) if os.path.exists(os.path.join(P, f)) else {}
    G, K = buka("gaya.json"), buka("kamus.json"); os.makedirs(os.path.join(P, "vo"), exist_ok=True); hanya, ulang = set(filter(None, a.hanya.split(","))), set(filter(None, a.ulang.split(",")))
    for i, (k, t) in enumerate(json.load(open(os.path.join(P, "scenes_vo.json")))):
        if hanya and k not in hanya: continue
        for x, y in K.items(): t = t.replace(x, y)
        g = G.get(k, "excited, playful, punchy"); o = g if isinstance(g, dict) else {"gaya": g}; L = [t] if a.per_adegan or o.get("utuh") else kalimat(t); gy = o["gaya"] if isinstance(o["gaya"], list) else [o["gaya"]] * len(L); jd, nd = o.get("jeda"), o.get("nada", []); inp, fl = [], ""
        for j, s in enumerate(L):
            f = os.path.join(P, f"vo/{i}_{k}_{j}_lokal.wav")
            lama = json.load(open(f[:-3] + "json")) if os.path.exists(f[:-3] + "json") else {}
            if k in ulang or f"{k}{j}" in ulang or not os.path.exists(f) or lama.get("teks", s) != s:
                kembar = next((os.path.join(P, f"vo/{i}_{k}_{q}_lokal.wav") for q in range(j) if L[q] == s), None)      # kalimat yang sama persis tidak dihitung dua kali
                if kembar: shutil.copy(kembar, f); shutil.copy(kembar[:-3] + "json", f[:-3] + "json") if os.path.exists(kembar[:-3] + "json") else None
                else:
                    b0 = o.get("bibit", a.bibit) + j + (100 * (1 + lama.get("bibit", 0) // 100) if lama else 0); best = None      # --ulang selalu memakai bibit baru
                    for c in range(max(1, a.coba)):
                        t_ = f[:-4] + f"_c{c}.wav"; ucap(lisan(s), gy[min(j, len(gy) - 1)], t_, b0 + 17 * c, acuan); n, d = juri.nilai(t_, s) if a.coba > 1 else (1, "")
                        print(f"   jelas {n:.2f}  {d}", flush=True)
                        if best is None or n > best[0]: best = (n, t_, b0 + 17 * c, d)
                        if n >= o.get("lulus", a.lulus): break
                    os.replace(best[1], f); json.dump({"teks": s, "jelas": round(best[0], 3), "bibit": best[2], "terdengar": best[3]}, open(f[:-3] + "json", "w"), ensure_ascii=False)
                    for c in range(max(1, a.coba)):
                        if os.path.exists(f[:-4] + f"_c{c}.wav"): os.remove(f[:-4] + f"_c{c}.wav")
            jj = 0 if j == len(L) - 1 else (jd[min(j, len(jd) - 1)] if isinstance(jd, list) else jd if jd is not None else JEDA.get(re.sub(r"\s*\[\w+\]$", "", s)[-1], .22))
            q = nd[j] if j < len(nd) else 0; geser = f"rubberband=pitch={2 ** (q / 12):.4f}:formant=shifted," if q else ""        # suara cempreng/berat per kalimat, dalam semiton
            r = o.get("rapat"); r = r[min(j, len(r) - 1)] if isinstance(r, list) else r; rapat = f"silenceremove=stop_periods=-1:stop_duration={r}:stop_threshold=-42dB:stop_silence={r}," if r else ""      # hening di tengah kalimat dibatasi r detik
            inp += ["-i", f]; fl += f"[{j}]{geser}silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.02,areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.06,areverse,{rapat}apad=pad_dur={jj}[a{j}];"
        fl += "".join(f"[a{j}]" for j in range(len(L))) + f"concat=n={len(L)}:v=0:a=1,atempo={o.get('tempo', 1.0)},highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,loudnorm=I=-16:TP=-1.5:LRA=11[o]"
        f = os.path.join(P, f"vo/{i}_{k}.wav"); subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", fl, "-map", "[o]", "-ac", "1", "-ar", "44100", "-sample_fmt", "s16", f], check=True); d = dur(f); n = len(t.split()); print(f"{k:12s} {n:3d} kata {d:5.1f} dtk {n/d:.2f} kata/dtk", flush=True)
if __name__ == "__main__": main()
