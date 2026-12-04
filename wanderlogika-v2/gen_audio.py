"""Generate subtle SFX + warm minimal music bed (no external assets)."""
import numpy as np, soundfile as sf, os
SR = 44100
rng = np.random.default_rng(7)
os.makedirs("audio", exist_ok=True)

def env(n, a=0.005, r=0.1):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / r)
    return e

def lp(x, k):  # simple one-pole lowpass
    y = np.zeros_like(x); s = 0.0
    for i, v in enumerate(x):
        s += k * (v - s); y[i] = s
    return y

def save(name, x, peak=0.7):
    x = x / (np.abs(x).max() + 1e-9) * peak
    sf.write(f"audio/{name}.wav", x.astype(np.float32), SR)

# pen scribble: bandpassed noise with jittery strokes
n = int(0.45 * SR); t = np.arange(n) / SR
noise = rng.standard_normal(n)
hp = noise - lp(noise, 0.25)
strokes = 0.5 + 0.5 * np.sin(2 * np.pi * 11 * t + 2 * np.sin(2 * np.pi * 3 * t))
save("scribble", lp(hp, 0.5) * strokes ** 2 * np.minimum(1, t / 0.03) * np.exp(-np.maximum(0, t - 0.3) / 0.05), 0.5)

# soft whoosh: noise swept lowpass, swell
n = int(0.5 * SR); t = np.arange(n) / SR
noise = rng.standard_normal(n)
y = np.zeros(n); s = 0.0
for i in range(n):
    k = 0.02 + 0.25 * np.sin(np.pi * t[i] / 0.5) ** 2
    s += k * (noise[i] - s); y[i] = s
save("whoosh", y * np.sin(np.pi * t / 0.5) ** 2, 0.55)

# paper slide: short brighter noise swell
n = int(0.28 * SR); t = np.arange(n) / SR
noise = rng.standard_normal(n); hp = noise - lp(noise, 0.12)
save("paper", lp(hp, 0.6) * np.sin(np.pi * t / 0.28) ** 1.5, 0.45)

# soft tick / pop (wood-like)
n = int(0.12 * SR); t = np.arange(n) / SR
tick = (np.sin(2 * np.pi * 1650 * t) * 0.6 + np.sin(2 * np.pi * 820 * t)) * env(n, 0.001, 0.018)
save("tick", tick, 0.5)

# chime for end card (soft bell triad)
n = int(1.4 * SR); t = np.arange(n) / SR
ch = sum(np.sin(2 * np.pi * f * t + 0.2 * np.sin(2 * np.pi * f * 2.01 * t)) * env(n, 0.004, 0.55) * a
         for f, a in [(1046.5, 1), (1318.5, .7), (1568, .55)])
save("chime", ch, 0.45)

# music: 84 bpm warm pad + soft plucks, Fmaj7 - Am7 - Dm9 - Cmaj7, 11.5 s
DUR = 11.5; n = int(DUR * SR); t = np.arange(n) / SR
bpm = 84; beat = 60 / bpm; bar = 4 * beat
chords = [[174.6, 220.0, 261.6, 329.6], [220.0, 261.6, 329.6, 392.0],
          [146.8, 174.6, 220.0, 329.6], [130.8, 196.0, 246.9, 329.6]]
music = np.zeros(n)
for ci in range(int(DUR / bar) + 2):
    ch = chords[ci % 4]; st = ci * bar
    i0 = int(st * SR); i1 = min(n, int((st + bar + 0.4) * SR))
    if i0 >= n: break
    tt = np.arange(i1 - i0) / SR
    pad_env = np.minimum(1, tt / 0.6) * np.minimum(1, np.maximum(0, (bar + 0.4 - tt)) / 0.5)
    for f in ch:
        music[i0:i1] += 0.06 * pad_env * (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * f * 2 * tt + 0.5))
    # plucks on beats 1 and 3, arpeggiated
    for k, f in enumerate([ch[0] * 2, ch[2] * 2, ch[1] * 2, ch[3] * 2]):
        ps = st + k * beat
        j0 = int(ps * SR)
        if j0 >= n: continue
        m = min(n - j0, int(1.2 * SR)); tp = np.arange(m) / SR
        music[j0:j0 + m] += 0.09 * np.sin(2 * np.pi * f * tp) * np.exp(-tp / 0.35) * np.minimum(1, tp / 0.004)
    # bass
    m = min(n - i0, int(bar * SR)); tb = np.arange(m) / SR
    music[i0:i0 + m] += 0.10 * np.sin(2 * np.pi * ch[0] / 2 * tb) * np.exp(-tb / 1.2) * np.minimum(1, tb / 0.01)
music = lp(music, 0.35)
# fade out at end (loop-friendly)
fo = int(0.35 * SR); music[-fo:] *= np.linspace(1, 0, fo)
music[:int(0.15 * SR)] *= np.linspace(0, 1, int(0.15 * SR))
# silence beat before punch "lain cerita tau" (P ~ 8.70s): dip 0.35s before
P = 8.70
g = np.ones(n)
a0, a1 = int((P - 0.38) * SR), int((P - 0.30) * SR)
g[a0:a1] = np.linspace(1, 0.25, a1 - a0); g[a1:int(P * SR)] = 0.25
save("music", music * g, 0.6)
print("ok")
