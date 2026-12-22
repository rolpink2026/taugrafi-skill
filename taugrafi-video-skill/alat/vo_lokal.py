#!/usr/bin/env python3
"""VO GRATIS yang ekspresif, dihitung di mesin sendiri (VoxCPM2, lisensi Apache-2.0, boleh komersial). Tidak memakai kuota Cartesia.

  PROJECT=<proyek> <venv>/bin/python alat/vo_lokal.py [--suara gokil] [--hanya hook,desa] [--ulang hook] [--rancang "deskripsi suara"]

Dibaca : scenes_vo.json  [["hook", "teks ..."], ...]
         gaya.json       (opsional) {"hook": "shouting, shocked", "desa": ["whispering", "shouting"]}  satu gaya per adegan, atau satu per kalimat;
                         bisa juga {"desa": {"gaya": "...", "bibit": 7, "jeda": 0.2, "tempo": 1.05, "nada": [0, 7], "lulus": 0.95, "rapat": 0.35,
                         "suara": ["", "gokil"]}}   (jeda dan nada boleh daftar per kalimat; nada = semiton; rapat = hening terpanjang di tengah kalimat;
                         tahan = lama vokal ditarik di kata bertanda "…" (bawaan 0,62 dtk); maks = batas detik per kalimat; suara = nama suara per kalimat untuk dialog, "" = suara utama)
         kamus.json      (opsional) {"Rp35": "tiga puluh lima ribu rupiah"} pengganti ejaan khusus suara
Ditulis: vo/<nomor>_<nama>.wav (44,1 kHz, -16 LUFS). Kalimat yang sudah ada tidak dihitung ulang; --ulang hook (satu adegan) atau --ulang hook1 (kalimat kedua saja) membuat pengambilan baru.

Pasang sekali: python3 -m venv venv && venv/bin/pip install torch==2.11.* torchaudio==2.11.* --index-url https://download.pytorch.org/whl/cpu && venv/bin/pip install voxcpm faster-whisper
Model 4,7 GB diunduh otomatis. CPU 4 inti: kira-kira 4-5 detik hitung untuk 1 detik suara, RAM ±8 GB.
Suara acuan (alat/suara/<nama>.wav + .txt) adalah suara RANCANGAN komputer, bukan rekaman orang. Jangan memakai rekaman orang lain tanpa izin.
Tanda baca: "…" = kata ditarik lalu langsung nyambung (sambiiil rebahan); "," = jeda pendek; "." "?" "!" = kalimat baru, jedanya diatur `jeda`.
Tidak ada tanda baca = tidak boleh berhenti: hening yang tidak sesuai dipotong otomatis.
Juri otomatis: tiap kalimat didengarkan ulang (faster-whisper); kalau kurang jelas diulang sampai --coba kali dan yang paling jelas dipakai.
Gaya yang merusak ucapan: "cracking up", "crying", "screaming"; untuk suara ibu_pasar juga "laughing", "shocked", "embarrassed". Pakai "excited", "playful", "talkative, clear articulation".
Kalimat satu-dua kata sering tidak jelas: panjangkan ("Hadir!" -> "Hadir, Pak!").
Tawa: tulis [laughing] di teks (hemat, satu per video sudah cukup).
"""
import argparse, json, os, re, shutil, subprocess, sys, time
P = os.environ.get("PROJECT", "."); A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "suara")
def kalimat(t): return [x.strip() for x in re.findall(r"[^.?!]+[.?!]+(?:\s*\[\w+\])?|[^.?!]+$", t) if x.strip()]      # kata ditarik: pakai '…', bukan '...'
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
def tarik(t):
    """'…' di tengah kalimat = kata ditarik lalu LANGSUNG nyambung: "sambil… rebahan" -> "sambiiiil rebahan" (bukan berhenti)."""
    return re.sub(r"([A-Za-z]+)…\s+(?=\S)", lambda m: re.sub(r"([aiueoAIUEO])([^aiueoAIUEO]*)$", lambda v: v[1] * 5 + v[2], m[1]) + " ", t)
rapat_huruf = lambda t: re.sub(r"(.)\1+", r"\1", huruf(t))
HENING = {"…": .05, ",": .24, ":": .26, ";": .26, "": .12}      # hening terpanjang (detik) sesudah kata dengan tanda baca itu; tanpa tanda baca hanya penutupan huruf mati (k, t, p) yang wajar
def baca16(f):
    import numpy as np; return np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"]), np.float32)
def hening(x, sr=16000):
    """[(mulai, selesai)] bagian sunyi di TENGAH kalimat."""
    import numpy as np; n = sr // 100; r = np.array([np.sqrt((x[i:i + n] ** 2).mean()) for i in range(0, len(x) - n, n)]); d = 20 * np.log10(r / np.percentile(r, 95) + 1e-9) < -32; o, a = [], None
    for i, v in enumerate(list(d) + [False]):
        if v and a is None: a = i
        if not v and a is not None:
            if i - a >= 5 and a > 3 and i < len(d) - 3: o.append((a / 100, i / 100))
            a = None
    return o
def pasang(T, kata):
    """{nomor kata naskah: (terdengar, mulai, selesai)}; kata yang terdengar mirip ("irrebahan" ~ "rebahan") ikut dipasangkan."""
    import difflib; A_, B_ = [rapat_huruf(x) for x in T], [rapat_huruf(k[0]) for k in kata]; M = {}
    for b in difflib.SequenceMatcher(None, A_, B_, autojunk=False).get_matching_blocks():
        for q in range(b.size): M[b.a + q] = b.b + q
    for i in range(len(T)):
        if i in M: continue
        lo = max([M[q] for q in M if q < i], default=-1) + 1; hi = min([M[q] for q in M if q > i], default=len(B_)); c = [(difflib.SequenceMatcher(None, A_[i], B_[q], autojunk=False).ratio(), q) for q in range(lo, hi)]
        if c and max(c)[0] >= .6: M[i] = max(c)[1]
    return {i: kata[q] for i, q in M.items()}
def rapikan_jeda(f, teks, kata):
    """potong hening yang tidak sesuai tanda baca. kata = [(kata terdengar, mulai, selesai)]."""
    import numpy as np, soundfile as sf
    T = teks.split(); M = pasang(T, kata); mul = [M[i][1] if i in M else None for i in range(len(T))]
    ada = [(m, i) for i, m in enumerate(mul) if m is not None]; x, sr = sf.read(f); lap = []; sudah = 0.0; out = []
    for a, b in hening(baca16(f)):
        sblm = [i for m, i in ada if m < a + .02]; i = sblm[-1] if sblm else 0
        ssdh = [q for m, q in ada if m >= a + .02]; akhir = (ssdh[0] - 1) if ssdh else i; tb = [re.sub(r'["”)\]]', "", T[q])[-1] for q in range(i, max(i, akhir) + 1)]        # kata yang tidak terdengar ikut dihitung
        batas = max((HENING[c] if c in HENING else HENING[""]) for c in tb) if tb else HENING[""]
        if any(c == "…" for c in tb): batas = HENING["…"]
        if b - a > batas + .04: p, q = a + batas / 2, b - batas / 2; lap.append(f"{T[i]} {b - a:.2f}->{batas:.2f}"); out.append(x[int(sudah * sr):int(p * sr)]); sudah = q
    if not lap: return ""
    out.append(x[int(sudah * sr):]); h = int(.008 * sr); y = out[0]
    for z in out[1:]:
        k = min(h, len(y), len(z)); w = np.linspace(0, 1, k); y = np.concatenate([y[:-k] if k else y, y[len(y) - k:] * (1 - w) + z[:k] * w, z[k:]])
    sf.write(f, y, sr); return "; ".join(lap)
def regang(f, teks, kata, tahan=.62):
    """kata bertanda '…': vokal terakhirnya ditahan sampai kira-kira `tahan` detik, lalu langsung masuk kata berikutnya. Bagian yang ditarik dicari dari gelombang suara (spektrum paling stabil), bukan ditebak dari waktu kata."""
    import numpy as np, soundfile as sf
    T = teks.split(); lap = []; M = pasang(T, kata)
    for i in reversed([i for i, w in enumerate(T[:-1]) if w.endswith("…")]):        # dari belakang supaya waktunya tidak bergeser
        if not (i in M or i - 1 in M): continue
        x, sr = sf.read(f); y = baca16(f); a = M[i][1] if i in M else M[i - 1][2]; e = min(len(y) / 16000 - .1, (M[i + 1][1] if i + 1 in M else a + .9) + .35)
        N = np.array([np.log(np.abs(np.fft.rfft(y[k:k + 512] * np.hanning(512)))[2:160] + 1e-3) for k in range(int(a * 16000), int(e * 16000) - 512, 160)])
        if len(N) < 20: continue
        E = np.array([np.sqrt((y[k:k + 512] ** 2).mean()) for k in range(int(a * 16000), int(e * 16000) - 512, 160)]); kuat = 20 * np.log10(E / np.sqrt((y ** 2).mean()) + 1e-9) > -12
        beda = np.array([np.abs(N[min(k + 5, len(N) - 1)] - N[max(0, k - 5)]).mean() for k in range(len(N))]); bts = np.percentile(beda[kuat], 50) if kuat.any() else 0; run = []; k0 = None
        for k in range(len(N) + 1):                                      # vokal yang sedang ditarik = bagian stabil TERPANJANG
            ok = k < len(N) and kuat[k] and beda[k] <= bts
            if ok and k0 is None: k0 = k
            if not ok and k0 is not None:
                if run and k0 - run[-1][1] <= 2: run[-1] = (run[-1][0], k)
                else: run.append((k0, k))
                k0 = None
        run = [r for r in run if r[1] - r[0] >= 8]
        if not run: continue
        p, q = max(run, key=lambda r: r[1] - r[0])
        ada = (q - p) / 100 + .03; tmb = min(.55, tahan - ada)
        if tmb < .06: continue
        c = a + (p + q) / 200 + .016; h2 = max(.05, min(.14, (q - p) / 200)); p, z = c - h2, c + h2; pj = z - p; t = f[:-4] + "_r.wav"; sf.write(t, x[int(p * sr):int(z * sr)], sr); u = t[:-4] + "2.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", t, "-af", f"rubberband=tempo={pj / (pj + tmb):.4f}:transients=smooth:formant=preserved:pitchq=quality", u], check=True); v, _ = sf.read(u); os.remove(t); os.remove(u)
        h = int(.02 * sr); w_ = np.linspace(0, 1, h); A_, B_ = x[:int(p * sr) + h], x[int(z * sr) - h:]; v = v / max(1e-6, np.sqrt((v[h:-h] ** 2).mean())) * np.sqrt((x[int(p * sr):int(z * sr)] ** 2).mean())
        sf.write(f, np.concatenate([A_[:-h], A_[-h:] * (1 - w_) + v[:h] * w_, v[h:-h], v[-h:] * (1 - w_) + B_[:h] * w_, B_[h:]]), sr); lap.append(f"{T[i]} ditahan {ada:.2f}->{ada + tmb:.2f}")
    return "; ".join(lap)
class Juri:
    """mendengarkan ulang tiap kalimat; nilai 0..1 = kemiripan huruf dengan naskah, plus waktu tiap kata."""
    def __init__(s): s.m = None
    def nilai(s, f, teks):
        import difflib
        if s.m is None:
            from faster_whisper import WhisperModel; s.m = WhisperModel("small", device="cpu", compute_type="int8")
        K = [(w.word.strip(), w.start, w.end) for x in s.m.transcribe(baca16(f), language="id", beam_size=3, word_timestamps=True)[0] for w in x.words]; d = " ".join(k[0] for k in K); n = difflib.SequenceMatcher(None, rapat_huruf(teks), rapat_huruf(d), autojunk=False).ratio(); H = [rapat_huruf(k[0]) for k in K]; H += [a + b for a, b in zip(H, H[1:])]
        W = [rapat_huruf(w) for w in teks.split()]; W = [w for w in W if len(w) > 3 and not re.search("puluh|ribu|ratus|empat|enam", w)]; per = [max([difflib.SequenceMatcher(None, w, h, autojunk=False).ratio() for h in H] or [0]) for w in W]      # tiap kata penting harus terdengar
        return min(n, .4 + .6 * min(per)) if per else n, d, K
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
        sr_ = o.get("suara", []); nama = lambda j: (sr_[j] if j < len(sr_) and sr_[j] else a.suara) if isinstance(sr_, list) else sr_; suara = lambda j: os.path.join(A, nama(j) + ".wav")      # dialog: suara berbeda per kalimat
        for j, s in enumerate(L):
            f = os.path.join(P, f"vo/{i}_{k}_{j}_lokal.wav")
            lama = json.load(open(f[:-3] + "json")) if os.path.exists(f[:-3] + "json") else {}
            if k in ulang or f"{k}{j}" in ulang or not os.path.exists(f) or lama.get("teks", s) != s or lama.get("suara", nama(j)) != nama(j):
                kembar = next((os.path.join(P, f"vo/{i}_{k}_{q}_lokal.wav") for q in range(j) if L[q] == s and nama(q) == nama(j)), None)      # kalimat yang sama persis tidak dihitung dua kali
                if kembar: shutil.copy(kembar, f); shutil.copy(kembar[:-3] + "json", f[:-3] + "json") if os.path.exists(kembar[:-3] + "json") else None
                else:
                    b0 = o.get("bibit", a.bibit) + j + (100 * (1 + lama.get("bibit", 0) // 100) if lama else 0); best = None      # --ulang selalu memakai bibit baru
                    for c in range(max(1, a.coba)):
                        t_ = f[:-4] + f"_c{c}.wav"; ucap(tarik(lisan(s)), gy[min(j, len(gy) - 1)], t_, b0 + 17 * c, suara(j)); n, d, wk = juri.nilai(t_, s)
                        print(f"   jelas {n:.2f}  {d}", flush=True)
                        if best is None or n > best[0]: best = (n, t_, b0 + 17 * c, d, wk)
                        if n >= o.get("lulus", a.lulus): break
                    os.replace(best[1], f); lap = "; ".join(filter(None, [regang(f, s, best[4], o.get("tahan", .62)), rapikan_jeda(f, s, juri.nilai(f, s)[2])])); print("   tarikan & jeda: " + lap, flush=True) if lap else None; json.dump({"teks": s, "suara": nama(j), "jelas": round(best[0], 3), "bibit": best[2], "terdengar": best[3], "jeda": lap}, open(f[:-3] + "json", "w"), ensure_ascii=False)
                    for c in range(max(1, a.coba)):
                        if os.path.exists(f[:-4] + f"_c{c}.wav"): os.remove(f[:-4] + f"_c{c}.wav")
            jj = 0 if j == len(L) - 1 else (jd[min(j, len(jd) - 1)] if isinstance(jd, list) else jd if jd is not None else JEDA.get(re.sub(r"\s*\[\w+\]$", "", s)[-1], .22))
            q = nd[j] if j < len(nd) else 0; geser = f"rubberband=pitch={2 ** (q / 12):.4f}:formant=shifted," if q else ""        # suara cempreng/berat per kalimat, dalam semiton
            r = o.get("rapat"); r = r[min(j, len(r) - 1)] if isinstance(r, list) else r; rapat = f"silenceremove=stop_periods=-1:stop_duration={r}:stop_threshold=-42dB:stop_silence={r}," if r else ""      # hening di tengah kalimat dibatasi r detik
            mk = o.get("maks", []); mk = mk[j] if j < len(mk) else None; potong = f"atrim=0:{mk},afade=t=out:st={mk - .25:.2f}:d=0.25," if mk and dur(f) > mk else ""      # batas panjang satu kalimat (dtk), mis. teriakan
            inp += ["-i", f]; fl += f"[{j}]{potong}{geser}silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.02,areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.06,areverse,{rapat}apad=pad_dur={jj}[a{j}];"
        fl += "".join(f"[a{j}]" for j in range(len(L))) + f"concat=n={len(L)}:v=0:a=1,atempo={o.get('tempo', 1.0)},highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,loudnorm=I=-16:TP=-1.5:LRA=11[o]"
        f = os.path.join(P, f"vo/{i}_{k}.wav"); subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", fl, "-map", "[o]", "-ac", "1", "-ar", "44100", "-sample_fmt", "s16", f], check=True); d = dur(f); n = len(t.split()); print(f"{k:12s} {n:3d} kata {d:5.1f} dtk {n/d:.2f} kata/dtk", flush=True)
if __name__ == "__main__": main()
