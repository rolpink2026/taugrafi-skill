#!/usr/bin/env python3
"""Trek audio untuk video 3D: VO + musik latar sintetis (bebas hak cipta) + efek suara sesuai isyarat render.

Pakai:  python3 audio3d.py <folder_proyek> [--bpm 110] [--tanpa-musik] [--tanpa-efek] [--hanya-vo]
        --hanya-vo = suara narator saja (100%, tanpa musik/backsound dan tanpa efek suara)
Butuh:  proyek3d.json (siapkan3d.py) dan sfx3d.json (ditulis render3d.mjs saat --still/--render).
Hasil:  audio3d.wav (48 kHz stereo, loudness -14 LUFS) -> otomatis digabung oleh render3d.mjs --render.

Efek: menukik, dentum, kilau, radar, whoosh, kibas, hantam, pop, ding, jatuh, dug, air, klik.
Musik: synthwave ringan (Am-F-C-G): kick, clap, hat, bass berdenyut, arpeggio pluck + delay, pad lebar;
riser di awal, jeda drum 1 bar saat adegan peta mulai, drum berhenti saat ajakan follow. Musik turun saat VO bicara.
"""
import json, os, subprocess, sys
import numpy as np
from scipy.signal import lfilter, butter, sosfilt

SR = 48000
PROJ = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else '.')
arg = lambda k, d=None: sys.argv[sys.argv.index('--' + k) + 1] if '--' + k in sys.argv else d
D = json.load(open(os.path.join(PROJ, 'proyek3d.json')))
T = float(D['T']); N = int(T * SR) + SR
rng = np.random.default_rng(7)
tt = lambda s: np.arange(int(SR * s)) / SR

def lp(x, f, o=2): return sosfilt(butter(o, f / (SR / 2), 'low', output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f / (SR / 2), 'high', output='sos'), x)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a / (SR / 2), b / (SR / 2)], 'band', output='sos'), x)
def norm(x, p=0.9): m = np.abs(x).max(); return x * (p / m) if m > 0 else x
def sweep(f0, f1, d, kind='exp'):
    t = tt(d); f = f0 * (f1 / f0) ** (t / d) if kind == 'exp' else f0 + (f1 - f0) * t / d
    return np.sin(2 * np.pi * np.cumsum(f) / SR)

# ------------------------------------------------------------------ efek suara
def sfx_bank():
    B = {}
    t = tt(1.9); n = rng.standard_normal(len(t))
    env = np.minimum(1, t / 0.25) * np.exp(-np.maximum(0, t - 1.2) * 4)
    band = np.concatenate([bp(n[i:i + 4800], max(150, 3200 * (1 - i / len(t)) ** 2), max(400, 6000 * (1 - i / len(t)) ** 1.5 + 300)) for i in range(0, len(t), 4800)])[:len(t)]
    B['menukik'] = norm(band * env * 0.8 + 0.35 * sweep(180, 45, 1.9) * env * np.minimum(1, t / 1.2), 0.8)
    t = tt(1.0); B['dentum'] = norm(sweep(70, 32, 1.0) * np.exp(-t * 4.5) + 0.3 * lp(rng.standard_normal(len(t)), 900) * np.exp(-t * 18), 0.9)
    t = tt(1.0); x = np.zeros(len(t))
    for k in range(18):
        st = rng.uniform(0, 0.55); f = rng.uniform(2400, 7800); u = t[t >= st] - st
        x[t >= st] += np.sin(2 * np.pi * f * u) * np.exp(-u * rng.uniform(9, 16)) * rng.uniform(0.3, 1)
    B['kilau'] = norm(x, 0.55)
    t = tt(1.6); ping = np.sin(2 * np.pi * 1180 * t) * np.exp(-t * 7) + 0.4 * np.sin(2 * np.pi * 2360 * t) * np.exp(-t * 11)
    echo = ping.copy()
    for k, g in ((0.32, 0.45), (0.64, 0.2)): d = int(k * SR); echo[d:] += g * ping[:-d]
    B['radar'] = norm(echo + 0.25 * sweep(90, 260, 1.6) * np.exp(-t * 2.5), 0.7)
    t = tt(0.55); n = lp(rng.standard_normal(len(t)), 3500); B['whoosh'] = norm(hp(n, 300) * np.sin(np.pi * t / 0.55) ** 2, 0.75)
    t = tt(0.32); n = bp(rng.standard_normal(len(t)), 1500, 7000); B['kibas'] = norm(n * np.sin(np.pi * t / 0.32) ** 3, 0.6)
    t = tt(0.7); kick = sweep(160, 42, 0.7) * np.exp(-t * 7); snap = hp(rng.standard_normal(len(t)), 1800) * np.exp(-t * 30)
    B['hantam'] = norm(kick + 0.45 * snap + 0.25 * lp(rng.standard_normal(len(t)), 500) * np.exp(-t * 9), 0.95)
    t = tt(0.14); B['pop'] = norm(np.sin(2 * np.pi * np.cumsum(950 * np.exp(-t * 28) + 260) / SR) * np.exp(-t * 32), 0.7)
    t = tt(0.8); B['ding'] = norm(sum(a * np.sin(2 * np.pi * f * t) for f, a in ((1568, 1), (2349, .5), (3136, .3), (4699, .12))) * np.exp(-t * 6), 0.45)
    t = tt(0.48); B['jatuh'] = norm(sweep(1500, 380, 0.48) * np.minimum(1, t / 0.05) * (0.4 + 0.6 * t / 0.48), 0.32)
    t = tt(0.4); B['dug'] = norm(sweep(110, 40, 0.4) * np.exp(-t * 10) + 0.2 * lp(rng.standard_normal(len(t)), 300) * np.exp(-t * 25), 0.9)
    t = tt(1.3); x = 0.2 * bp(rng.standard_normal(len(t)), 300, 1800) * np.minimum(1, t / 0.2) * np.exp(-t * 1.6)
    for k in range(22):
        st = rng.uniform(0, 1.0); d = rng.uniform(0.03, 0.07); u = tt(d); f0 = rng.uniform(350, 900)
        i = int(st * SR); seg = np.sin(2 * np.pi * np.cumsum(f0 + f0 * 1.8 * u / d) / SR) * np.sin(np.pi * u / d)
        x[i:i + len(seg)] += 0.5 * seg[:len(x) - i]
    B['air'] = norm(x, 0.5)
    # gempa: gemuruh rendah + derak puing
    t = tt(2.2); n = rng.standard_normal(len(t))
    rumble = lp(n, 120, 4) * 3.0 + 0.6 * lp(n, 400) * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * t))
    env = np.minimum(1, t / 0.08) * np.exp(-np.maximum(0, t - 0.5) * 1.6)
    crk = np.zeros(len(t))
    for k in range(40):
        st = rng.uniform(0.02, 1.4); i = int(st * SR); u = tt(rng.uniform(0.01, 0.04))
        crk[i:i + len(u)] += hp(rng.standard_normal(len(u)), 1500) * np.exp(-u * 120) * rng.uniform(0.2, 0.8)
    B['gempa'] = norm(rumble * env + crk * env * 0.6 + 0.5 * sweep(48, 30, 2.2) * env, 0.95)
    # garis: sinar digambar (naik, berkilau)
    t = tt(1.4); B['garis'] = norm(0.5 * sweep(500, 1900, 1.4) * np.sin(np.pi * t / 1.4) ** 2 + 0.3 * bp(rng.standard_normal(len(t)), 3000, 9000) * (t / 1.4) * np.exp(-np.maximum(0, t - 1.1) * 8), 0.5)
    # kembang api: roket mendesing naik + ledakan dengan derak
    t = tt(0.4); B['roket'] = norm(bp(rng.standard_normal(len(t)), 2500, 7000) * (t / 0.4) * np.exp(-np.maximum(0, t - 0.33) * 40) + 0.3 * sweep(900, 2600, 0.4) * (t / 0.4), 0.4)
    t = tt(1.8); boom = lp(rng.standard_normal(len(t)), 300, 4) * 4 * np.exp(-t * 4) + 0.6 * sweep(90, 35, 1.8) * np.exp(-t * 3)
    crk = np.zeros(len(t))
    for k in range(70):
        st = rng.uniform(0.15, 1.5); i = int(st * SR); u = tt(rng.uniform(0.004, 0.015))
        crk[i:i + len(u)] += hp(rng.standard_normal(len(u)), 3000) * rng.uniform(0.2, 0.7) * np.exp(-st * 1.2)
    B['ledak'] = norm(boom + crk, 0.95)
    # slow-motion: dengung turun dalam + napas
    t = tt(1.1); B['lambat'] = norm(sweep(320, 60, 1.1) * np.sin(np.pi * t / 1.1) * 0.6 + 0.5 * lp(rng.standard_normal(len(t)), 500) * np.sin(np.pi * t / 1.1) ** 2, 0.7)
    # jepret kamera (polaroid)
    t = tt(0.25); x = np.zeros(len(t)); x[:int(0.012 * SR)] += hp(rng.standard_normal(int(0.012 * SR)), 2000) * 0.9
    i2 = int(0.09 * SR); x[i2:i2 + int(0.02 * SR)] += hp(rng.standard_normal(int(0.02 * SR)), 1500) * 0.7
    B['jepret'] = norm(x + 0.2 * lp(rng.standard_normal(len(t)), 800) * np.exp(-t * 18), 0.7)
    t = tt(0.30); n = bp(rng.standard_normal(len(t)), 2500, 11000); B['sabet'] = norm(n * np.exp(-((t - 0.13) / 0.05) ** 2) + 0.5 * sweep(5200, 1400, 0.30) * np.exp(-((t - 0.13) / 0.045) ** 2), 0.75)   # sabetan pisau
    t = tt(0.42); x = np.zeros(len(t))                                                                      # krek: kulit durian terbelah
    for k in range(26):
        st = 0.30 * rng.random() ** 1.6; u = np.maximum(0, t - st); x += (t >= st) * rng.standard_normal(len(t)) * np.exp(-u * rng.uniform(90, 260)) * rng.uniform(0.4, 1)
    B['krek'] = norm(lp(hp(x, 350), 7500) + 0.5 * sweep(210, 70, 0.42) * np.exp(-t * 16), 0.9)
    t = tt(2.0); x = np.zeros(len(t)); st = 0.0                                                             # gulir: gulungan mesin slot melambat
    while st < 1.95:
        u = np.maximum(0, t - st); x += (t >= st) * np.sin(2 * np.pi * 1450 * u) * np.exp(-u * 210) * (1 - 0.35 * st); st += 0.045 + 0.05 * (st / 2.0) ** 2
    B['gulir'] = norm(x, 0.45)
    t = tt(0.05); B['klik'] = norm(hp(rng.standard_normal(len(t)), 2500) * np.exp(-t * 160) + 0.5 * np.sin(2 * np.pi * 1900 * t) * np.exp(-t * 120), 0.8)
    # kendaraan (peta.kendaraan[].bunyi): klakson kereta dua nada, terompet kapal, klakson bus, ketukan sambungan rel. Ditaruh paling akhir dan memakai acak sendiri: bunyi lain tidak berubah
    r2 = np.random.default_rng(23); nada = lambda F, d, det: sum(np.sign(np.sin(2 * np.pi * f * (1 + det * q) * tt(d))) * .5 + np.sin(2 * np.pi * f * (1 + det * q) * tt(d)) for f in F for q in (-1, 1)); amp = lambda d, a, z: np.minimum(1, tt(d) / a) * np.minimum(1, (d - tt(d)) / z)
    B['klakson'] = norm(lp(np.concatenate([nada((311, 370, 466), .34, .002) * amp(.34, .03, .07), np.zeros(int(SR * .07)), nada((311, 370, 466), .75, .002) * amp(.75, .03, .30)]), 2600), .5)
    B['terompet'] = norm(lp(nada((98, 147, 196), 1.7, .003) * amp(1.7, .12, .55), 900), .7); B['telolet'] = norm(lp(np.concatenate([nada((440, 554), .13, .002) * amp(.13, .01, .03), np.zeros(int(SR * .05)), nada((440, 554), .26, .002) * amp(.26, .01, .10)]), 3000), .42)
    t = tt(1.3); x = np.zeros(len(t))
    for st in (0, .13, .64, .77): u = t[t >= st] - st; x[t >= st] += (np.sin(2 * np.pi * 190 * u) * np.exp(-u * 42) + .7 * bp(r2.standard_normal(len(u)), 700, 3200) * np.exp(-u * 55)) * (1 if st in (0, .64) else .75)
    B['rel'] = norm(x + .10 * lp(r2.standard_normal(len(t)), 420), .5)
    return B

# ------------------------------------------------------------------ musik
def musik(bpm):
    beat = 60 / bpm; bar = 4 * beat; L = N
    L_, R_ = np.zeros(L), np.zeros(L)
    def add(sig, at, g=1.0, pan=0.0):
        i = int(at * SR)
        if i < 0: sig = sig[-i:]; i = 0
        j = min(L, i + len(sig))
        if i >= L or j <= i: return
        s = sig[:j - i] * g; L_[i:j] += s * np.sqrt(0.5 * (1 - pan)); R_[i:j] += s * np.sqrt(0.5 * (1 + pan))
    A = D['adegan']; ctaD = (D.get('gaya') or {}).get('cta_durasi', 3.0)
    drop = 1.6                                   # hentakan pertama (kamera tiba)
    peta = [a for a in A if not a.get('kartu')]
    jeda = [(a['t0'], a['t0'] + bar) for a in peta]
    stop = T - ctaD
    akord = [(57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)]     # Am F C G (midi)
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    t = tt(0.4); kick = sweep(150, 46, 0.4) * np.exp(-t * 9) + 0.25 * hp(rng.standard_normal(len(t)), 3000) * np.exp(-t * 200)
    t = tt(0.25); clap = sum(np.concatenate([np.zeros(int(k * SR)), bp(rng.standard_normal(len(t)), 900, 3500) * np.exp(-t * 22)])[:len(t)] for k in (0, 0.011, 0.023))
    t = tt(0.05); hat = hp(rng.standard_normal(len(t)), 7000) * np.exp(-t * 90)
    t = tt(0.16); ohat = hp(rng.standard_normal(len(t)), 6000) * np.exp(-t * 22)
    pump = np.ones(L)                               # sidechain dari kick
    nbar = int(np.ceil(T / bar)) + 1
    def drum_on(x): return x >= drop and x < stop and not any(a <= x < b for a, b in jeda)
    for b in range(nbar):
        b0 = drop + (b - 1) * bar
        ch = akord[b % 4]
        for k in range(4):
            x = b0 + k * beat
            if drum_on(x):
                add(kick, x, 0.9)
                i = int(x * SR); n = int(0.28 * SR); j = min(L, i + n)
                if 0 <= i < L: pump[i:j] = np.minimum(pump[i:j], 0.35 + 0.65 * (np.arange(j - i) / n) ** 0.6)
            if k in (1, 3) and drum_on(x): add(clap, x, 0.42, 0.05)
            for h in range(2):
                xh = x + h * beat / 2
                if drum_on(xh): add(hat if h == 0 else ohat, xh, 0.11 if h == 0 else 0.13, 0.35 if h else -0.3)
        # bas 8-an
        for k in range(8):
            x = b0 + k * beat / 2
            if x < 0.2 or x >= T: continue
            f = hz(ch[0] - 24); d = beat / 2 * 0.92; u = tt(d)
            s = sum(np.sin(2 * np.pi * f * h * u) / h for h in range(1, 6)) * np.exp(-u * 3) * np.minimum(1, u / 0.005)
            add(lp(s, 900), x, 0.3 if x >= drop else 0.12)
        # arpeggio 16-an
        pola = [0, 1, 2, 1, 2, 0, 2, 1]
        for k in range(16):
            x = b0 + k * beat / 4
            if x < drop - bar or x >= T - 0.5: continue
            m = ch[pola[k % 8]] + 12 + (12 if k % 8 == 4 else 0); d = 0.16; u = tt(d)
            s = (2 * ((hz(m) * u) % 1) - 1) * np.exp(-u * 26)
            g = 0.075 if x >= drop else 0.04
            add(lp(s, 3200), x, g, -0.25); add(lp(s, 2200), x + beat * 0.75, g * 0.45, 0.45)
        # pad
        u = tt(bar + 0.3); env = np.minimum(1, u / 0.6) * np.minimum(1, (bar + 0.3 - u) / 0.5)
        for j, m in enumerate(ch):
            for det, pan in ((-0.09, -0.7), (0.0, 0.0), (0.11, 0.7)):
                f = hz(m + 12) * 2 ** (det / 12); s = 2 * ((f * u + j * 0.13) % 1) - 1
                add(lp(s, 1500) * env, b0, 0.02, pan)
    # riser pembuka
    t = tt(drop); r = hp(rng.standard_normal(len(t)), 800) * (t / drop) ** 2.2 * 0.25 + 0.12 * sweep(220, 880, drop) * (t / drop) ** 2
    add(r, 0.0, 1.0)
    # ekor: akord akhir
    u = tt(3.2); env = np.minimum(1, u / 0.05) * np.exp(-u * 1.1)
    for m in (57, 64, 69, 72): add(lp(2 * ((hz(m) * u) % 1) - 1, 2500) * env, stop, 0.05, 0)
    L_ *= pump; R_ *= pump
    return np.stack([L_, R_])

def vo_track():
    v = np.zeros(N)
    for a in D['adegan']:
        f = a.get('wav') or f"vo/{a['i']}.wav"; f = f if os.path.isabs(f) else os.path.join(PROJ, f)
        x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32)
        i = int(a['t0'] * SR); j = min(N, i + len(x)); v[i:j] += x[:j - i]
    # VO selalu dikeraskan: ucapan aktif ±-17 dBFS RMS (VO mentah Cartesia ±-33 LUFS terlalu pelan, kalah dari musik)
    akt = np.abs(v) > 1e-3
    if akt.any():
        rms = np.sqrt(np.mean(v[akt] ** 2)); v *= min(8.0, 10 ** (-17 / 20) / max(rms, 1e-6))
        v = np.clip(v, -0.98, 0.98)
    return v

def main():
    vo = vo_track()
    env = np.sqrt(lfilter([1 / 2400], [1, -1 + 1 / 2400], vo ** 2))     # RMS ~50 ms
    env = env / (np.percentile(env[env > 1e-4], 95) + 1e-9)
    duck = np.clip(env, 0, 1)
    from scipy.ndimage import maximum_filter1d
    tahan = maximum_filter1d(duck, size=int(0.6 * SR), origin=-int(0.25 * SR))  # tahan musik tetap rendah di jeda pendek antarkalimat
    g = lfilter([0.002], [1, -0.998], tahan)                                     # transisi halus (±10 ms)
    mus = musik(float(arg('bpm', 110))) if '--tanpa-musik' not in sys.argv else np.zeros((2, N))
    MUS = float(arg('musik', 0.32)); DUCK = float(arg('duck', 0.82))     # narator jelas: musik pelan, turun ±15 dB saat VO
    mus *= (MUS * (1 - DUCK * np.clip(g * 1.6, 0, 1)))[None, :]
    sfx = np.zeros((2, N)); B = sfx_bank()
    vol = {'menukik': .55, 'dentum': .7, 'kilau': .3, 'radar': .38, 'whoosh': .42, 'kibas': .32, 'hantam': .6, 'pop': .42, 'ding': .32,
           'jatuh': .3, 'dug': .55, 'air': .3, 'klik': .55, 'gempa': .85, 'garis': .4, 'roket': .3, 'ledak': .6, 'lambat': .5, 'jepret': .45, 'sabet': .6, 'krek': .7, 'gulir': .4, 'klakson': .5, 'terompet': .55, 'telolet': .42, 'rel': .34}
    cues = json.load(open(os.path.join(PROJ, 'sfx3d.json')))
    for c in cues:
        s = B.get(c['j']);
        if s is None: continue
        i = int(c['t'] * SR); j = min(N, i + len(s)); pan = (hash(c['j'] + str(c['t'])) % 100 / 100 - 0.5) * 0.5
        g_ = vol[c['j']] * c.get('v', 1)
        sfx[0, i:j] += s[:j - i] * g_ * np.sqrt(0.5 * (1 - pan)); sfx[1, i:j] += s[:j - i] * g_ * np.sqrt(0.5 * (1 + pan))
    if '--hanya-vo' in sys.argv:          # suara narator 100%, tanpa musik & efek
        mus *= 0; sfx *= 0
    elif '--tanpa-efek' in sys.argv: sfx *= 0
    sfx *= (1 - 0.45 * np.clip(g * 1.6, 0, 1))[None, :]                  # efek juga mengalah ke narator
    mix = mus + sfx * float(arg('efek', 0.7)) + np.stack([vo, vo]) * 1.0
    mix = mix[:, :int(T * SR)]
    fo = int(0.5 * SR); mix[:, -fo:] *= np.linspace(1, 0, fo)[None, :]
    tmp = os.path.join(PROJ, 'audio3d_raw.f32')
    (mix.T.astype(np.float32)).tofile(tmp)
    out = os.path.join(PROJ, 'audio3d.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', tmp,
                    '-af', 'alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', str(SR), out], check=True)
    os.remove(tmp)
    mode = 'hanya suara narator' if '--hanya-vo' in sys.argv else f'{len(cues)} efek' + (', tanpa musik' if '--tanpa-musik' in sys.argv else '')
    print('audio3d.wav siap:', out, f'{T:.1f} dtk, {mode}')

if __name__ == '__main__':
    main()
