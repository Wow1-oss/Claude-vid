# Innisfree Vitamin C UGC v1: editing summary

**Output:** `innisfree_vitamin_c_ugc_v1.mp4`. 27.53s, 1080×1920, 30 fps, H.264 High + AAC 44.1 kHz stereo, -14.0 LUFS integrated, -3.1 dBTP true peak.
QA (`look.py`): all gates pass. No frozen frames (longest still 0.07s), no blank frames, audio present.

## Source analysis
| File | Content | Used |
|---|---|---|
| Skincare_serum_video_production.mp4 (C) | 0–6s: dropper and capsules onto back of hand, then spreading. 6–10s: model holding bottle, bedroom | 0.0–3.0 (hook), 3.4–5.7 (texture). **6–10s rejected: garbled label ("GREYME ENGHTENING")** |
| Model_applying_skincare_serum.mp4 (A) | 0–3s: opening dropper, label sharp. 3–6s: dispensing into palm. 6–10s: applying to cheek | 0.4–1.93, 3.0–4.97, 6.0–9.6 |
| Skincare_UGC_video_production_sc.mp4 (B) | 0–3s: profile, natural finish. 3–6s: gentle touch. 6–10s: bottle beside face, label correct | 0–2.93, 3.0–5.93, 6.0–10.0 |
| IMG_1783.heic | Real photo of bottle + carton | Product discovery (2.9s) + clean end card |
| B992AE33.png | Product character sheet | Reference only (label/size check) |
| 85C15920 / A032719F / F43F9FBF.png, IMG_1849.jpg | Storyboard frames | Reference only, not inserted |
| IMG_1842–1845 | Campaign guidelines | Reference only (32 women aged 20–49, P&K Skin Research Center; no competitor products) |

- All three clips carry a natural female voice-over with no music bed. Mouth crops confirm the model's lips stay closed, so there is no lip-sync. That VO is used (see `voiceover_script.md`).
- The source clips themselves were not modified; all work is on copies in `prep/`.

## Timeline
| Time | Shot | Overlay |
|---|---|---|
| 0.00–3.00 | Serum and capsules dropping on hand, digital push-in 1.08→1.20 | "Eh, nampak tak benda halus ni?" |
| 3.00–5.90 | Real product photo, label close-up, slow push-in | Product name, then "±90,000 Vitamin C capsules" |
| 5.90–7.43 | Dropper drawn out of bottle (label visible) | 90,000 card holds, then exits |
| 7.43–9.40 | Dispensing into palm | "Lightweight • Cepat meresap" |
| 9.40–11.70 | Spreading on hand, absorbs | (same) |
| 11.70–15.30 | Applying to cheek, close-up | "Dark spots & uneven skin tone" |
| 15.30–18.23 | Natural finish, profile | "Diuji pada kulit sensitif" |
| 18.23–21.17 | Gentle touch, front | "Dark spot nampak lebih pudar dalam 7 hari*" + disclaimer |
| 21.17–25.17 | Model holding product beside face | claim → "Nak try? Check beg kuning" |
| 25.17–27.53 | Clean product end card (bottle + carton) | CTA holds |

All cuts are hard cuts. Motion is limited to slow push-ins of at most 1.2× (the footage is upscaled from 720p).

## Look
- **Grade:** grade: light white-balance correction to cool the warm cast (strongest on the sunlit hand macro), saturation reduced slightly, gentle contrast. No smoothing, whitening or beauty filter; pores, pigmentation and fine lines are kept.
- **Type:** DM Sans 600/700, sentence case, charcoal #303030 on ivory #FAF8F3 pills, orange #ED702B for keywords and numbers, dusty pink #D9AFB8 dot separator. At most two lines on screen at once.
- **Motion:** text rises about 26px with a 12-frame fade, then exits in 8 frames. The 90,000 number settles from 1.12× scale. No bounce, no overshoot.
- **Safe zones:** all text sits between y 204 and y 1500, clear of the top bar, the bottom 20% and the right-side buttons. Text never covers faces or product labels.

## Audio
- **VO:** the source voice-over, lightly denoised and placed line by line. It was loudness-normalized once in the final mix.
- **Music:** a soft lo-fi keys bed (88 bpm, Fmaj7–Em7–Dm7–Cmaj7) synthesized in `build.py`, so there are no third-party rights. It sits about 20 dB under the VO and ducks under speech.
- **SFX:** synced to on-screen actions.
  - Drip: drop lands at 0.68s, palm dispense at about 8.0s.
  - Dropper click: about 6.45s.
  - Soft spreading texture: hand at about 9.7s, cheek at about 12.1s.
  - Gentle chime: "kulit sensitif" at about 16.2s.
  - Soft swish: into the product photo and the end card.
- **Removed:** all source audio except the chosen VO lines.

## Compliance
- Hook is on screen from 0.12s.
- Only the real packaging photo and AI frames with a correct label are used. The garbled-label shot was rejected.
- No competitor products, prices, discounts or before/after comparisons.
- The 7-day claim is attributed both in the VO ("Menurut Innisfree") and on screen, with the clinical disclaimer at 31px on a dark plate.
- The testimonial line "Saya tes pada kulit sensitif" was cut.
- No yellow-bag graphic; the CTA is text only.
- An AI disclosure, "Kandungan dijana AI", is on screen throughout. Also switch on TikTok's AI-generated content label when posting.

## Project files (editable)
- `index.html`: HyperFrames composition (all overlays, timing, push-ins).
- `build.py`: builds `footage.mp4` from the source clips, then assembles the VO, music and SFX.
- `mix.sh`: final audio mix (two-pass loudnorm to -14 LUFS).
- `timeline.json`: segment and VO map.

To rebuild:
```
python3 build.py
./mix.sh
npx hyperframes render --output work/render.mp4 --sdr
```
Then mux `work/render.mp4` with `audio/mix.wav` (the command is in the summary above).
