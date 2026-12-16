#!/usr/bin/env python3
"""Gabung VO + musik latar + efek suara jadi satu trek (mix.m4a).

Pakai:  PROJECT=/path/proyek python3 mix.py render_lsa.py
Modul render (render_lsa.py) harus punya sfx_events() -> [(detik, "pop"|"whoosh"|...)]
"""
import importlib.util, os, subprocess, sys
P = os.environ.get("PROJECT", os.getcwd()); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("scn", sys.argv[1]); M = importlib.util.module_from_spec(spec); sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[1]))); spec.loader.exec_module(M)
import render_base as R
T = R.TOTAL; vol = {"pop": .55, "whoosh": .35, "ding": .45, "kaching": .6, "rise": .4}
inp, fl, lab = [], [], []
def add(path, f):
    i = len(lab); inp.extend(path); fl.append(f.format(i=i)); lab.append(f"[v{i}]")
for s in R.SCN:
    d = int(s["t0"] * 1000); add(["-i", os.path.join(P, s["wav"])], "[{i}:a]aformat=sample_rates=48000:channel_layouts=mono,adelay=%d|%d[v{i}]" % (d, d))
add(["-stream_loop", "-1", "-i", os.path.join(P, "sfx/bed.wav")], "[{i}:a]aformat=sample_rates=48000:channel_layouts=mono,atrim=0:%.2f,volume=0.16,afade=t=in:d=1.5,afade=t=out:st=%.2f:d=2.5[v{i}]" % (T, T - 2.5))
for tt, name in M.sfx_events():
    d = int(max(0, tt) * 1000); add(["-i", os.path.join(P, f"sfx/{name}.wav")], "[{i}:a]aformat=sample_rates=48000:channel_layouts=mono,adelay=%d|%d,volume=%s[v{i}]" % (d, d, vol[name]))
mix = "".join(lab) + f"amix=inputs={len(lab)}:normalize=0:duration=longest,atrim=0:{T:.3f},alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5:LRA=9[out]"
subprocess.run(["ffmpeg", "-v", "error", "-y"] + inp + ["-filter_complex", ";".join(fl) + ";" + mix, "-map", "[out]", "-ar", "48000", "-ac", "2", "-c:a", "aac", "-b:a", "192k", os.path.join(P, "mix.m4a")], check=True)
print("mix.m4a siap,", round(T, 1), "detik")
