#!/usr/bin/env python3
"""new_job.py — cipta folder job + job.json (manifest) yang sah.

    python3 scripts/new_job.py bijak-ai-promo-001 --mode ads --formats 9:16 1:1 16:9 --duration 30 --brand "Bijak AI"
    python3 scripts/new_job.py kelas-ai-minggu3 --mode talking-head --formats 16:9 9:16

Struktur: input/<job>/{brief.md, footage/, audio/, images/, brand/, character-sheet/, job.json}
Letak footage asal dalam footage/ — scripts tidak akan menulis ke input/.
"""
from __future__ import annotations

import argparse

import _common as c

BRIEF = """# Brief — {job_id}

- **Mod:** {mode}
- **Jenama / klien:** {brand}
- **Sasaran audiens:**
- **Mesej utama / CTA:**
- **Durasi sasaran:** {duration}
- **Format:** {formats}
- **Muzik (berlesen? sumber?):**
- **Nama & ejaan khas (untuk subtitle):**
- **Nota character sheet (mod ai-film):**
- **Tarikh akhir:**
"""


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("job_id")
    ap.add_argument("--mode", required=True, choices=c.JOB_MODES)
    ap.add_argument("--formats", nargs="+", default=["16:9"])
    ap.add_argument("--duration", type=float, help="durasi sasaran (saat)")
    ap.add_argument("--fps", type=float, default=30)
    ap.add_argument("--language", default="ms-MY")
    ap.add_argument("--brand")
    ap.add_argument("--draft-resolution", default="540p")
    ap.add_argument("--final-resolution", default="1080p")
    ap.add_argument("--loudness", type=float, default=-14, help="LUFS sasaran")
    ap.add_argument("--encoder-override")
    ap.add_argument("--no-approval", action="store_true", help="hanya untuk ujian dalaman")
    a = ap.parse_args()

    job = {
        "job_id": a.job_id, "mode": a.mode, "language": a.language,
        "duration_target_sec": a.duration, "formats": a.formats,
        "draft_resolution": a.draft_resolution, "final_resolution": a.final_resolution,
        "fps": a.fps, "brand": a.brand, "loudness_lufs": a.loudness, "true_peak_db": -1.5,
        "requires_approval": not a.no_approval, "preserve_originals": True,
        "encoder_override": a.encoder_override, "created_at": c.now_iso(),
    }
    errs = c.validate_job(job)
    if errs:
        raise c.StudioError("Manifest tidak sah:\n  - " + "\n  - ".join(errs))
    d = c.job_dir(a.job_id)
    if (d / "job.json").exists():
        raise c.StudioError(f"Job sudah wujud: {c.rel(d / 'job.json')} (tidak ditimpa)")
    for sub in ("footage", "audio", "images", "brand", "character-sheet"):
        (d / sub).mkdir(parents=True, exist_ok=True)
    c.write_json(d / "job.json", job)
    brief = d / "brief.md"
    if not brief.exists():
        brief.write_text(BRIEF.format(job_id=a.job_id, mode=a.mode, brand=a.brand or "",
                                      duration=f"{a.duration}s" if a.duration else "",
                                      formats=", ".join(a.formats)), encoding="utf-8")
    print(f"[new_job] {c.rel(d)}/ dicipta. Isi brief.md dan letak footage dalam footage/.")
    return 0


if __name__ == "__main__":
    c.main_guard(main)
