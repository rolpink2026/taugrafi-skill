#!/usr/bin/env python3
"""Voice-over per adegan dengan Google TTS (gTTS), dipercepat ke ±2,4 kata/detik.

Pakai:  PROJECT=/path/proyek python3 tts.py [tempo=1.32]
Baca scenes_vo.json [[kunci, teks], ...] -> vo/{i}_{kunci}.wav, cetak kata/detik.
Cek ejaan yang sering salah ucap: "matic" terdengar "mati" -> hindari / ganti kalimat.
Lalu transkripsi balik (faster-whisper) untuk memastikan nama tempat & angka terbaca benar.
"""
import json, os, subprocess, sys, time
from gtts import gTTS
P = os.environ.get("PROJECT", os.getcwd()); tempo = float(sys.argv[1]) if len(sys.argv) > 1 else 1.32
os.makedirs(os.path.join(P, "vo"), exist_ok=True)
for i, (k, t) in enumerate(json.load(open(os.path.join(P, "scenes_vo.json")))):
    raw = os.path.join(P, f"vo/{i}_{k}_raw.mp3"); out = os.path.join(P, f"vo/{i}_{k}.wav")
    gTTS(t, lang="id").save(raw); time.sleep(1)
    af = f"silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,atempo={tempo},aresample=48000"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", af, "-ac", "1", out], check=True)
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out], capture_output=True, text=True).stdout)
    print(f"{k:12s} {len(t.split()):3d} kata {d:6.1f} dtk {len(t.split())/d:.2f} kata/dtk")
