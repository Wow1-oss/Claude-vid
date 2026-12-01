#!/usr/bin/env python3
"""silence.py — kesan senyap dan CADANGKAN EDL (bahagian yang disimpan). Tidak memotong apa-apa.

    python3 scripts/silence.py input/job/footage/kelas.mp4 --job job-id
    python3 scripts/silence.py FILE --job job-id --noise -35dB --min-silence 0.6 --pad 0.15

Output: drafts/<job>/edl_suggested_vNN.json — semak dan ubah sebelum cut.py.
Peraturan: cadangan sahaja; manusia sahkan supaya kandungan penting tidak hilang.
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

import _common as c


def detect(src: Path, noise: str, min_sil: float) -> list[tuple[float, float]]:
    r = c.run(c.ffmpeg_base()[:-2] + ["-loglevel", "info", "-i", str(src), "-vn",
              "-af", f"silencedetect=noise={noise}:d={min_sil}", "-f", "null", "-"])
    starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", r.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    sil = []
    for i, s in enumerate(starts):
        e = ends[i] if i < len(ends) else None
        sil.append((max(0.0, s), e))
    return sil


def keep_segments(duration: float, silences, pad: float, min_keep: float) -> list[tuple[float, float]]:
    keeps, cur = [], 0.0
    for s, e in silences:
        e = duration if e is None else e
        if s - cur > 0:
            keeps.append((cur, min(duration, s + pad)))
        cur = max(cur, e - pad)
    if duration - cur > 0:
        keeps.append((cur, duration))
    merged: list[list[float]] = []
    for s, e in keeps:
        if merged and s <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], e)
        else:
            merged.append([s, e])
    return [(round(s, 3), round(e, 3)) for s, e in merged if e - s >= min_keep]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--job", required=True)
    ap.add_argument("--noise", default="-35dB")
    ap.add_argument("--min-silence", type=float, default=0.6)
    ap.add_argument("--pad", type=float, default=0.15, help="ruang nafas di kiri/kanan setiap cut")
    ap.add_argument("--min-keep", type=float, default=0.4)
    a = ap.parse_args()

    src = Path(a.file)
    info = c.probe(src)
    sil = detect(src, a.noise, a.min_silence)
    keeps = keep_segments(info["duration"], sil, a.pad, a.min_keep)
    kept = sum(e - s for s, e in keeps)
    edl = {
        "job_id": a.job,
        "status": "suggested — perlu semakan manusia",
        "params": {"noise": a.noise, "min_silence": a.min_silence, "pad": a.pad},
        "source_duration": info["duration"],
        "silences": [{"start": s, "end": e} for s, e in sil],
        "clips": [{"src": c.rel(src), "in": s, "out": e} for s, e in keeps],
    }
    out = c.next_version(c.DRAFTS_DIR / a.job, "edl_suggested", ".json")
    c.write_json(c.guard_output(out), edl)
    print(f"[silence] {len(sil)} senyap dikesan; simpan {len(keeps)} klip, "
          f"{kept:.1f}s daripada {info['duration']:.1f}s. EDL: {c.rel(out)}")
    return 0


if __name__ == "__main__":
    c.main_guard(main)
