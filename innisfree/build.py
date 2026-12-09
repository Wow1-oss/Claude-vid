#!/usr/bin/env python3
"""Innisfree Vitamin C UGC v1 — footage concat, VO assembly, music + SFX synthesis.
Run from innisfree/:  python3 build.py
Inputs: src_drive/ (originals, untouched), prep/{A,B,C}.mp4 (graded 1080x1920@30, bt709).
Outputs: footage.mp4, audio/vo.wav, audio/music.wav, audio/sfx.wav, timeline.json
"""
import json, subprocess, numpy as np, soundfile as sf, os

FPS = 30
SR = 44100
os.makedirs("audio", exist_ok=True)
os.makedirs("work", exist_ok=True)

# ---------------- visual segments (source, in-point s, frames) ----------------
# A = Model_applying_skincare_serum, B = Skincare_UGC_video_production_sc, C = Skincare_serum_video_production
# P1/P2 = crops of the real product photo IMG_1783.heic
SEG = [
    ("S1", "C", 0.00, 90),    # hook: dropper releases serum + capsules on hand
    ("S2", "P1", 0, 87),      # real product photo, label close (hosts name + 90,000)
    ("S3", "A", 0.40, 46),    # dropper drawn out of bottle, label visible
    ("S4", "A", 3.00, 59),    # dispensing into palm
    ("S5", "C", 3.40, 69),    # spreading on hand, absorbs
    ("S6", "A", 6.00, 108),   # applying to cheek close-up
    ("S7", "B", 0.00, 88),    # natural finish, profile by window
    ("S8", "B", 3.00, 88),    # gentle touch, front
    ("S9", "B", 6.00, 120),   # holding product beside face
    ("S10", "P2", 0, 72),     # clean product composition (bottle + box)
]
SRC = {"A": "prep/A.mp4", "B": "prep/B.mp4", "C": "prep/C.mp4"}
TAG = ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]

def run(cmd):
    subprocess.run(cmd, check=True)

# product photo -> two 1080x1920 stills (light grade to match footage)
PHOTO = "analysis/IMG_1783.jpg"  # converted from src_drive/IMG_1783.heic (2268x4032)
PG = "colorbalance=rm=-0.03:bm=0.03:gm=0.005,eq=contrast=1.04:saturation=0.95:brightness=0.01"
crops = {"P1": "crop=1500:2667:60:500", "P2": "crop=2268:4032:0:0"}
for k, c in crops.items():
    run(["ffmpeg", "-v", "error", "-y", "-i", PHOTO, "-vf", f"{c},scale=1080:1920:flags=lanczos,{PG}",
         "-frames:v", "1", f"work/{k}.png"])
# P2 end card: drop the product 200px lower so the CTA sits on clean blurred background above the box.
# Top 200px = blurred extension of the photo's own (already out-of-focus) background, feathered seam.
run(["ffmpeg", "-v", "error", "-y", "-i", "work/P2.png", "-filter_complex",
     "[0]split[a][b];[a]gblur=sigma=28[bg];[b]format=rgba,geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='if(lt(Y,260),255*Y/260,255)'[fg];"
     "[bg][fg]overlay=0:200,format=rgb24", "-frames:v", "1", "work/P2s.png"])
os.replace("work/P2s.png", "work/P2.png")

parts, t, timeline = [], 0, []
for name, src, tin, nf in SEG:
    out = f"work/{name}.mp4"
    dur = nf / FPS
    if src.startswith("P"):
        run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-i", f"work/{src}.png",
             "-frames:v", str(nf), "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", *TAG, out])
    else:
        sf_ = round(tin * FPS)
        run(["ffmpeg", "-v", "error", "-y", "-i", SRC[src], "-vf",
             f"trim=start_frame={sf_}:end_frame={sf_ + nf},setpts=PTS-STARTPTS",
             "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", *TAG, out])
    parts.append(out)
    timeline.append({"seg": name, "src": src, "in": tin, "start": round(t / FPS, 4), "end": round((t + nf) / FPS, 4)})
    t += nf
TOTAL = t / FPS
with open("work/concat.txt", "w") as f:
    f.writelines(f"file '{os.path.basename(p)}'\n" for p in parts)
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "work/concat.txt",
     "-c:v", "libx264", "-crf", "15", "-pix_fmt", "yuv420p", "-r", str(FPS), "-g", "15", *TAG,
     "-bsf:v", "h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1",
     "footage.mp4"])

# ---------------- VO: lines lifted from the uploaded footage's own voice-over ----------------
# (file, in, out, place-at). "Saya tes pada kulit sensitif" (B 0.0-2.0) is deliberately NOT used:
# it is a first-person testimonial. The sensitive-skin claim stays as on-screen text only.
VO = [
    # v2: stutter "vi-" at 6.13-6.31 (kapsul vi- vitamin C) spliced out -> two pieces, tight 10ms fades at the splice
    ("src_drive/Skincare_serum_video_production.mp4", 0.00, 6.13, 0.00),   # Eh korang nampak tak... 90,000 kapsul
    ("src_drive/Skincare_serum_video_production.mp4", 6.31, 7.36, 6.13),   # vitamin C tau
    ("src_drive/Model_applying_skincare_serum.mp4", 6.20, 8.62, 8.00),     # Texture pun lightweight, cepat meresap
    ("src_drive/Model_applying_skincare_serum.mp4", 0.00, 4.56, 11.70),    # Dia bantu pudarkan dark spot ... lebih sekata
    ("src_drive/Skincare_UGC_video_production_sc.mp4", 3.32, 7.72, 17.40), # Menurut Innisfree, dark spot ... tujuh hari
    ("src_drive/Skincare_UGC_video_production_sc.mp4", 8.70, 9.58, 23.30), # Korang nak cuba?
]
N = int(round(TOTAL * SR))
vo = np.zeros(N)
def load(f, a, b):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-to", str(b), "-i", f, "-ac", "1", "-ar", str(SR),
                          "-af", "highpass=f=80,afftdn=nf=-35", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).astype(float)
    fi = int((0.006 if a > 0 else 0.012) * SR)
    fo = int((0.010 if (f, b) == ("src_drive/Skincare_serum_video_production.mp4", 6.13) else 0.04) * SR)
    x[:fi] *= np.linspace(0, 1, fi); x[-fo:] *= np.linspace(1, 0, fo)
    return x
for f, a, b, at in VO:
    x = load(f, a, b); i = int(at * SR); vo[i:i + len(x)] += x[: N - i]
sf.write("audio/vo.wav", vo.astype(np.float32), SR)

# ---------------- music: soft lo-fi keys, generated here (no third-party rights) ----------------
rng = np.random.default_rng(7)
tt = np.arange(N) / SR
BPM = 88; beat = 60 / BPM; bar = 4 * beat
def note(f, d, amp=0.2, att=0.01, rel=0.6, kind="ep"):
    n = int(d * SR); x = np.arange(n) / SR
    if kind == "ep":   # electric-piano-ish: sine + soft 2nd partial + tremolo
        y = np.sin(2*np.pi*f*x) + 0.25*np.sin(2*np.pi*2*f*x)*np.exp(-x*3) + 0.08*np.sin(2*np.pi*3*f*x)*np.exp(-x*6)
        env = np.minimum(1, x/att) * np.exp(-x*1.6)
    elif kind == "pad":
        y = sum(np.sin(2*np.pi*f*(1+dt)*x) for dt in (-0.003, 0, 0.004)) / 3
        env = np.minimum(1, x/0.6) * np.minimum(1, (d - x)/rel).clip(0, 1)
    else:              # bass
        y = np.sin(2*np.pi*f*x) + 0.15*np.sin(2*np.pi*2*f*x)
        env = np.minimum(1, x/0.02) * np.exp(-x*1.2)
    return amp * y * env
def add(buf, sig, t0):
    i = int(t0 * SR)
    if i >= len(buf): return
    buf[i:i+len(sig)] += sig[:len(buf)-i]
mus = np.zeros(N)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
prog = [[53, 57, 60, 64], [52, 55, 59, 62], [50, 53, 57, 60], [48, 52, 55, 59]]  # Fmaj7 Em7 Dm7 Cmaj7
bass = [41, 40, 38, 36]
nbars = int(np.ceil(TOTAL / bar)) + 1
for b in range(nbars):
    t0 = b * bar; ch = prog[b % 4]
    for k, m in enumerate(ch):   # gentle strum
        add(mus, note(hz(m), bar + 0.5, 0.07, kind="pad"), t0)
        add(mus, note(hz(m + 12), 1.6, 0.05), t0 + k * 0.03)
        add(mus, note(hz(m + 12), 1.2, 0.035), t0 + 2 * beat + 0.5 * beat + k * 0.02)
    add(mus, note(hz(bass[b % 4]), 1.8, 0.16, kind="bass"), t0)
    add(mus, note(hz(bass[b % 4]), 1.0, 0.1, kind="bass"), t0 + 2.5 * beat)
    for s in range(8):           # soft shaker / brushed hat on 8ths
        if b == 0 and s < 4: continue
        n = int(0.06 * SR); hh = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 70)
        hh = np.diff(np.concatenate([[0], hh]))   # crude highpass
        add(mus, hh * (0.035 if s % 2 else 0.02), t0 + s * beat / 2)
    for s in (0, 2.5) if b > 0 else ():          # soft kick
        n = int(0.25 * SR); x = np.arange(n) / SR
        add(mus, 0.22 * np.sin(2*np.pi*(50 + 60*np.exp(-x*30))*x) * np.exp(-x*12), t0 + s * beat)
    for s in (1, 3) if b > 0 else ():            # rim/snap, very soft
        n = int(0.08 * SR); x = np.arange(n) / SR
        add(mus, 0.05 * rng.standard_normal(n) * np.exp(-x * 60), t0 + s * beat)
# simple lowpass smoothing + stereo-less; fade in 0.4s, fade out last 0.6s
k = np.ones(6) / 6; mus = np.convolve(mus, k, mode="same")
mus[: int(0.4*SR)] *= np.linspace(0, 1, int(0.4*SR))
fo = int(0.6 * SR); mus[-fo:] *= np.linspace(1, 0, fo)
mus /= np.abs(mus).max() + 1e-9; mus *= 0.5
sf.write("audio/music.wav", mus.astype(np.float32), SR)

# ---------------- SFX (synced to on-screen actions) ----------------
def drip(f0=1400, f1=420, d=0.09, amp=0.5):
    n = int(d * SR); x = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-x * 45); ph = 2 * np.pi * np.cumsum(f) / SR
    return amp * np.sin(ph) * np.minimum(1, x / 0.003) * np.exp(-x * 38)
def click(amp=0.35):
    n = int(0.035 * SR); x = np.arange(n) / SR
    return amp * (np.sin(2*np.pi*2600*x) * 0.6 + rng.standard_normal(n) * 0.4) * np.exp(-x * 160)
def swish(d=0.45, amp=0.18):
    n = int(d * SR); x = np.arange(n) / SR
    y = rng.standard_normal(n); y = np.convolve(y, np.ones(18)/18, mode="same")
    return amp * y * np.sin(np.pi * x / d) ** 2
def squish(d=0.5, amp=0.12):   # soft wet spread
    n = int(d * SR); x = np.arange(n) / SR
    y = rng.standard_normal(n); y = np.convolve(y, np.ones(40)/40, mode="same")
    return amp * y * (0.6 + 0.4*np.sin(2*np.pi*7*x)) * np.sin(np.pi * x / d)
def chime(amp=0.12):
    out = np.zeros(int(1.2*SR))
    for i, f in enumerate((1568, 2093, 2637)):
        s = note(f, 1.0, 1, att=0.003) * amp; out[int(i*0.06*SR):int(i*0.06*SR)+len(s)] += s[:len(out)-int(i*0.06*SR)]
    return out
seg = {s["seg"]: s for s in timeline}
sfx = np.zeros(N)
add(sfx, drip(), seg["S1"]["start"] + 0.68)          # drop lands on hand
add(sfx, drip(1700, 600, 0.07, 0.3), seg["S1"]["start"] + 1.35)
add(sfx, swish(0.4, 0.12), seg["S2"]["start"] - 0.2)  # gentle into product reveal
add(sfx, click(0.3), seg["S3"]["start"] + 0.55)      # dropper lifts out of bottle
add(sfx, drip(1300, 500, 0.08, 0.35), seg["S4"]["start"] + 0.55)  # serum into palm
add(sfx, squish(0.6, 0.1), seg["S5"]["start"] + 0.3) # spreading on hand
add(sfx, squish(0.5, 0.07), seg["S6"]["start"] + 0.4) # pressing on cheek
add(sfx, chime(0.08), seg["S7"]["start"] + 0.9)      # "Diuji pada kulit sensitif"
add(sfx, swish(0.4, 0.1), seg["S10"]["start"] - 0.2)
add(sfx, click(0.22), seg["S10"]["start"] + 0.05)
sf.write("audio/sfx.wav", sfx.astype(np.float32), SR)

json.dump({"fps": FPS, "total": TOTAL, "segments": timeline,
           "vo": [{"file": f, "in": a, "out": b, "at": at, "end": round(at + b - a, 3)} for f, a, b, at in VO]},
          open("timeline.json", "w"), indent=1)
print("TOTAL", TOTAL); [print(s) for s in timeline]
