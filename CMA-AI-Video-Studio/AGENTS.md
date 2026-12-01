# AGENTS.md — CMA AI Video Studio

Arahan untuk semua AI agent (Codex, Claude Code). Terangkan kepada pengguna dalam **Bahasa Melayu Malaysia**. Kod dan nama teknikal dalam English.

## Langkah 0 — selalu dahulu
1. Jika `config/machine.json` tiada atau berusia lebih 30 hari: `python3 scripts/doctor.py` (Windows: `python scripts\doctor.py`).
2. Baca `config/machine.json`. Encoder dan whisper datang dari situ. **Jangan hardcode** `h264_videotoolbox`, `cuda` atau seumpamanya.
3. Tier D: beritahu pengguna render akan perlahan, guna draft 540p dan model whisper kecil.

## Pipeline (scripts/)
| Script | Tugas |
|---|---|
| `new_job.py` | Cipta `input/<job>/` + `job.json` (schema: `schemas/job.schema.json`) |
| `probe.py` | Metadata + amaran konsistensi klip |
| `transcribe.py` | faster-whisper tempatan → `.json` + `.srt` (perlu semakan manusia) |
| `silence.py` | **Cadang** EDL berdasarkan senyap, tanpa memotong apa-apa |
| `cut.py` | EDL → rough cut frame-accurate + contact sheet di setiap cut |
| `render.py` | Draft/final setiap aspect, subtitle font dibundel, loudnorm, render log |
| `qc.py` | QC automatik → `reports/<job>/qc_*.md`; exit 1 jika FAIL |
| `poc.py` | Ujian hujung-ke-hujung + benchmark device |

Workflow setiap mod: `templates/<mode>/README.md`. QC: `docs/QC_CHECKLIST.md`. Audit tools: `docs/AUDIT.md`.

## Peraturan wajib
- **Jangan ubah `input/`.** Scripts menolak penulisan ke situ; `qc.py` menyemak sha256 footage asal.
- Draft → **kelulusan manusia** → final (`render.py --stage final --approved-by "Nama"`). Jangan isi `--approved-by` sendiri.
- Cut talking-head: **cadangkan** sahaja. Tunjuk senarai cut kepada manusia sebelum buang kandungan.
- Jangan pasang pakej pihak ketiga, jalankan arahan destructive, atau hantar media ke API luar tanpa kebenaran.
- QC FAIL → jangan label output sebagai final approved.
- Kod baharu ikut seksyen 6 pelan: `pathlib`, `subprocess.run([...])` tanpa shell, UTF-8, tiada `rm/cp/sed` dalam pipeline, path dalam penapis FFmpeg melalui `_common.ffmpeg_filter_path()`.
- Selepas ubah kod: `python3 -m unittest discover -s tests` dan `python3 scripts/poc.py`.
