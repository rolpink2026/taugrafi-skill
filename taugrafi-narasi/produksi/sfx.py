#!/usr/bin/env python3
"""Buat efek suara & musik latar lo-fi sendiri (bebas hak cipta) -> sfx/*.wav

Pakai:  PROJECT=/path/proyek python3 sfx.py
Hasil: pop, whoosh, ding, kaching, rise, bed (loop 8 bar, 92 bpm).
"""
import os, wave
import numpy as np
P = os.environ.get("PROJECT", os.getcwd()); os.makedirs(os.path.join(P, "sfx"), exist_ok=True)
SR = 48000; rng = np.random.default_rng(1)
def save(n, x):
    d = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    with wave.open(os.path.join(P, "sfx", n), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(d.tobytes())
t = lambda s: np.arange(int(SR * s)) / SR
tt = t(0.12); save("pop.wav", 0.6 * np.sin(2 * np.pi * np.cumsum(900 * np.exp(-tt * 30) + 250) / SR) * np.exp(-tt * 35))
tt = t(0.55); n = np.convolve(rng.standard_normal(len(tt)), np.ones(40) / 40, "same"); hp = n - np.convolve(n, np.ones(400) / 400, "same")
save("whoosh.wav", 0.9 * hp * np.sin(np.pi * tt / 0.55) ** 2 / np.abs(hp).max())
tt = t(0.7); save("ding.wav", 0.35 * sum(a * np.sin(2 * np.pi * f * tt) for f, a in ((1568, 1), (2349, .5), (3136, .25))) * np.exp(-tt * 7))
tt = t(0.9); x = np.zeros_like(tt)
for st in (0.0, 0.08):
    m = tt >= st; u = tt[m] - st; x[m] += sum(np.sin(2 * np.pi * f * u) for f in (2200, 3300, 4700, 6100)) * np.exp(-u * 25) * 0.2
m = tt >= 0.15; u = tt[m] - 0.15; x[m] += 0.35 * (np.sin(2 * np.pi * 2637 * u) + 0.6 * np.sin(2 * np.pi * 3951 * u)) * np.exp(-u * 5); save("kaching.wav", x)
tt = t(0.35); save("rise.wav", 0.25 * np.sin(2 * np.pi * np.cumsum(300 + 2500 * tt / 0.35) / SR) * np.sin(np.pi * tt / 0.35))
bpm = 92; beat = 60 / bpm; bar = 4 * beat; L = int(SR * bar * 8); x = np.zeros(L)
def add(sig, at):
    i = int(at * SR); j = min(L, i + len(sig)); x[i:j] += sig[:j - i]
kt = t(0.35); kick = np.sin(2 * np.pi * np.cumsum(55 + 90 * np.exp(-kt * 30)) / SR) * np.exp(-kt * 9)
st_ = t(0.25); snare = rng.standard_normal(len(st_)) * np.exp(-st_ * 18) * 0.35
ht = t(0.06); hat = np.diff(rng.standard_normal(len(ht) + 1)) * np.exp(-ht * 70) * 0.12
chords = [(220, 261.6, 329.6, 392), (174.6, 220, 261.6, 329.6), (196, 246.9, 293.7, 349.2), (164.8, 207.7, 246.9, 329.6)]
for b in range(8):
    b0 = b * bar
    for k in (0, 2.5): add(kick, b0 + k * beat)
    for k in (1, 3): add(snare, b0 + k * beat)
    for k in range(8): add(hat * (1 if k % 2 else .6), b0 + k * beat / 2)
    ct = t(bar); pad = sum(np.sin(2 * np.pi * f * ct) + .3 * np.sin(4 * np.pi * f * ct) for f in chords[b % 4]) / 4
    add(.18 * pad * np.minimum(1, ct / .3) * np.minimum(1, (bar - ct) / .4), b0)
x = np.convolve(x, np.ones(6) / 6, "same"); save("bed.wav", .5 * x / np.abs(x).max())
print("sfx siap di", os.path.join(P, "sfx"))
