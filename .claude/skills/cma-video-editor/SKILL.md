---
name: cma-video-editor
description: CMA AI Video Studio — cross-platform (macOS/Windows/Linux) AI video editing pipeline using FFmpeg, faster-whisper and Remotion. Use for AI-generated video assembly (Kling/Seedance/Veo/Sora), talking-head / class recording edits with BM Malaysia subtitles, ads / motion graphics in 9:16, 1:1, 16:9, and corporate / event / convocation videos. Triggers include "CMA AI Video Studio", "cma-video-editor", "edit video", "rough cut", "subtitle BM", "video konvokesyen".
---

# CMA Video Editor

The full kit lives in `CMA-AI-Video-Studio/` at the repo root. The master plan is
`CMA-AI-Video-Studio/CMA_AI_Video_Studio_Universal_Plan.md`. Read the sections you need
before you start: 7 for file structure, 9 for workflows, 10 for optimisations and 11 for QC.

Explain things to the user in Bahasa Melayu Malaysia. Code and technical names stay in English.

## Langkah 0 — Kenal pasti mesin
1. Jika `CMA-AI-Video-Studio/config/machine.json` tiada atau berusia lebih 30 hari, jalankan
   `python3 CMA-AI-Video-Studio/scripts/doctor.py` (Windows: `python`).
2. Baca `config/machine.json`. Guna `ffmpeg.final_encoder`, `ffmpeg.draft_encoder` dan tetapan
   `whisper` daripadanya. Jangan hardcode encoder atau device.
3. Jika `tier` = "D", maklumkan pengguna bahawa render dan transkripsi akan lebih perlahan, dan
   cadangkan draft 540p serta model whisper lebih kecil.
4. Semua path guna format OS semasa; panggil scripts melalui `python` (Windows) atau `python3`
   (macOS/Linux), atau `uv run` jika tersedia.

## Peraturan wajib
- Jangan overwrite footage asal (`input/`). Semua output masuk ke `drafts/` atau `output/`.
- Render draft resolusi rendah dahulu → minta human approval → baru final render.
- Guna FFmpeg untuk operasi biasa; Remotion hanya untuk komposisi grafik.
- Jangan jalankan pemasangan pihak ketiga, destructive commands atau external uploads tanpa approval.
- Setiap output perlu job manifest, render log (encoder + tier) dan QC report (seksyen 11).
- Jika QC gagal, jangan label output sebagai final approved.

## Workflow
Ikut seksyen 9 dalam pelan: A (AI-generated video), B (talking-head), C (ads / motion graphics),
D (corporate / event). Untuk bina sistem dari awal, ikut Master Prompt dalam seksyen 16 dan
roadmap dalam seksyen 13.
