"""Generate the music bed and SFX for the cera-HA ad with numpy only.

Writes 44.1 kHz stereo 16-bit WAVs into ./audio. Loudness of the bed is
normalised to -18 LUFS afterwards with ffmpeg loudnorm (see build step).
"""
import wave
import numpy as np

SR = 44100
rng = np.random.default_rng(11)


def t(d):
    return np.arange(int(SR * d)) / SR


def lp(x, a):
    # one-pole low-pass, vectorised via cumulative filter (scipy-free)
    y = np.empty_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc += a * (v - acc)
        y[i] = acc
    return y


def norm(x, peak=0.9):
    return x / (np.abs(x).max() + 1e-9) * peak


def save(name, x, stereo_width=0.0):
    x = np.clip(x, -1, 1)
    left = x
    right = x
    if stereo_width:
        d = int(SR * 0.012)
        right = np.concatenate([np.zeros(d), x[:-d]]) * (1 - stereo_width) + x * stereo_width
    data = (np.stack([left, right], 1) * 32767).astype(np.int16)
    with wave.open(f"audio/{name}.wav", "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())


def noise(d):
    return rng.standard_normal(int(SR * d))


def mid(n):
    return 440 * 2 ** ((n - 69) / 12)


# ---------------- SFX ----------------
# pop: bubbly pitch-up blip
tt = t(0.14)
f = 520 + 900 * (tt / 0.14) ** 0.6
pop = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 30)
save("pop", norm(pop, 0.8))

# cap click: two short plastic transients
tt = t(0.09)
c1 = (np.sin(2 * np.pi * 3200 * tt) + 0.6 * noise(0.09)) * np.exp(-tt * 260)
click = c1.copy()
off = int(0.035 * SR)
click[off:] += 0.7 * c1[: len(click) - off]
save("click", norm(lp(click, 0.6), 0.8))

# squeeze: soft squishy low-passed noise with wobble
d = 0.55
tt = t(d)
sq = lp(noise(d), 0.06) * (np.sin(np.pi * tt / d) ** 1.5)
sq *= 1 + 0.5 * np.sin(2 * np.pi * 18 * tt)
sq += 0.25 * np.sin(2 * np.pi * np.cumsum(180 - 60 * tt / d) / SR) * np.sin(np.pi * tt / d)
save("squeeze", norm(sq, 0.6))

# swoosh: band-ish noise swell
d = 0.4
n = noise(d)
x = lp(n, 0.35) - lp(n, 0.03)
tt = t(d)
save("swoosh", norm(x * np.sin(np.pi * np.clip(tt / d, 0, 1)) ** 2, 0.6), 0.5)

# tick: bright short tick
tt = t(0.05)
save("tick", norm(np.sin(2 * np.pi * 2600 * tt) * np.exp(-tt * 160) + 0.4 * np.sin(2 * np.pi * 5200 * tt) * np.exp(-tt * 260), 0.65))

# sparkle: rising bell arpeggio with shimmer
tt = t(1.3)
sp = np.zeros(len(tt))
for i, fr in enumerate([1568, 2093, 2637, 3136, 4186]):
    dly = int(i * 0.06 * SR)
    seg = tt[: len(tt) - dly]
    sp[dly:] += np.sin(2 * np.pi * fr * seg) * np.exp(-seg * 4.5) * (0.9 - 0.1 * i)
sp += 0.05 * lp(noise(1.3), 0.5) * np.exp(-tt * 6)
save("sparkle", norm(sp, 0.55), 0.6)

# ---------------- MUSIC: light upbeat lo-fi pop, 104 bpm ----------------
BPM = 104
B = 60 / BPM
DUR = 10.0
N = int(SR * DUR)
m = np.zeros(N)
T = np.arange(N) / SR
# I - vi - IV - V in C, one chord per bar
chords = [[60, 64, 67, 71], [57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65]]
bar = 4 * B
for k in range(int(DUR / bar) + 1):
    c = chords[k % 4]
    # two keys stabs per bar (on 1 and the "and" of 2) -> bouncy
    for stab in (0, 1.5, 2.5):
        s0 = int((k * bar + stab * B) * SR)
        if s0 >= N:
            continue
        n = min(int(1.4 * B * SR), N - s0)
        tt = np.arange(n) / SR
        for p in c:
            fr = mid(p)
            tone = np.sin(2 * np.pi * fr * tt) + 0.3 * np.sin(2 * np.pi * 2 * fr * tt) + 0.08 * np.sin(2 * np.pi * 3 * fr * tt)
            m[s0 : s0 + n] += tone * np.exp(-tt * 3.2) * 0.05
    # bass on each beat
    for b in range(4):
        s0 = int((k * bar + b * B) * SR)
        if s0 >= N:
            continue
        n = min(int(0.9 * B * SR), N - s0)
        tt = np.arange(n) / SR
        fr = mid(c[0] - 24)
        m[s0 : s0 + n] += np.sin(2 * np.pi * fr * tt) * np.exp(-tt * 4) * 0.22

# drums
beats = int(DUR / B) + 1
for b in range(beats):
    s0 = int(b * B * SR)
    if b % 2 == 0:  # soft kick on 1 & 3
        n = min(int(0.25 * SR), N - s0)
        tt = np.arange(n) / SR
        f = 50 + 80 * np.exp(-tt * 30)
        m[s0 : s0 + n] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 14) * 0.5
    else:  # snap/clap on 2 & 4
        n = min(int(0.15 * SR), N - s0)
        tt = np.arange(n) / SR
        m[s0 : s0 + n] += lp(noise(n / SR), 0.5) * np.exp(-tt * 28) * 0.18
    for h in (0, 0.5):  # 8th hats
        s1 = int((b + h) * B * SR)
        n = min(int(0.05 * SR), N - s1)
        if n <= 0:
            continue
        tt = np.arange(n) / SR
        hn = noise(n / SR)
        m[s1 : s1 + n] += (hn - lp(hn, 0.4)) * np.exp(-tt * 90) * (0.07 if h else 0.05)

# lo-fi warmth: gentle low-pass, tiny vinyl crackle
m = lp(m, 0.35)
crackle = (rng.random(N) > 0.9993) * rng.standard_normal(N) * 0.08
m += crackle
save("music_raw", norm(m, 0.8), 0.4)
print("ok")
