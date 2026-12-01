---
name: cma-video-editor
description: CMA AI Video Studio — cross-platform (macOS/Windows/Linux) AI video editing pipeline using FFmpeg, faster-whisper and (phase 2) Remotion. Use for AI-generated video assembly (Kling/Seedance/Veo/Sora), talking-head / class recording edits with BM Malaysia subtitles, ads in 9:16, 1:1, 16:9, and corporate / event / convocation videos. Triggers include "CMA AI Video Studio", "cma-video-editor", "edit video", "rough cut", "subtitle BM", "video konvokesyen".
---

# CMA Video Editor

Kit berada dalam `CMA-AI-Video-Studio/` di root repo. Jalankan semua arahan **dari folder itu**.
Arahan penuh untuk agent: `CMA-AI-Video-Studio/AGENTS.md`. Baca fail itu dahulu.
Terangkan kepada pengguna dalam Bahasa Melayu Malaysia. Kod dan nama teknikal kekal dalam English.

## Langkah 0 — Kenal pasti mesin
1. Jika `config/machine.json` tiada atau berusia lebih 30 hari, jalankan `python3 scripts/doctor.py` (Windows: `python`).
2. Baca `config/machine.json`. Guna `ffmpeg.final_encoder`, `ffmpeg.draft_encoder` dan tetapan `whisper` daripadanya. Scripts sudah melakukannya, jadi jangan hardcode encoder atau device.
3. Jika `tier` = "D", maklumkan pengguna bahawa render dan transkripsi akan lebih perlahan. Cadangkan draft 540p dan model whisper lebih kecil.
4. Panggil scripts melalui `python` (Windows) atau `python3` (macOS/Linux), atau `uv run`.

## Aliran kerja asas
```
new_job.py → probe.py → [transcribe.py] → silence.py (cadangan EDL) → MANUSIA sahkan EDL
→ cut.py --subs → render.py --stage draft → qc.py → MANUSIA luluskan draft
→ render.py --stage final --approved-by "Nama" → qc.py
```
Resipi setiap mod: `templates/{ai-film,talking-head,ads,corporate-event}/README.md`.

## Peraturan wajib
- Jangan ubah `input/` (scripts menolak penulisan ke situ; sha256 disemak oleh QC).
- Jangan isi `--approved-by` sendiri. Hanya manusia yang meluluskan.
- Cut talking-head: cadangkan sahaja, dan tunjuk senarai cut sebelum membuang kandungan.
- Jangan pasang pakej pihak ketiga, jalankan arahan destructive, atau hantar media ke API luar tanpa kebenaran.
- QC FAIL → jangan label output sebagai final approved. Senarai semakan manual: `docs/QC_CHECKLIST.md`.
- Selepas ubah kod: `python3 -m unittest discover -s tests` dan `python3 scripts/poc.py`.
