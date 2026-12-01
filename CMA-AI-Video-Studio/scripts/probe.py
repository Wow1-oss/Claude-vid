#!/usr/bin/env python3
"""probe.py — ffprobe → JSON ringkas untuk satu atau lebih fail media.

    python3 scripts/probe.py input/job/footage/*.mp4            # cetak JSON
    python3 scripts/probe.py FILE... --out reports/job/probe.json
    python3 scripts/probe.py FILE... --check-consistency        # flag fps/resolusi tak sepadan
"""
from __future__ import annotations

import argparse
import glob
from pathlib import Path

import _common as c


def expand(patterns: list[str]) -> list[Path]:
    out: list[Path] = []
    for p in patterns:  # Windows shells do not expand globs, so do it here
        matches = sorted(glob.glob(p)) or [p]
        out.extend(Path(m) for m in matches)
    return out


def consistency(items: list[dict]) -> list[str]:
    """Warnings when clips do not share fps / resolution / audio (AI clips often differ)."""
    warn = []
    vids = [i for i in items if i.get("video")]
    for key in ("fps", "width", "height"):
        vals = {i["video"][key] for i in vids}
        if len(vals) > 1:
            warn.append(f"{key} tidak sepadan antara klip: {sorted(vals, key=str)}")
    if any(not i.get("audio") for i in items):
        warn.append("Ada klip tanpa audio: " + ", ".join(i["path"] for i in items if not i.get("audio")))
    for i in vids:
        if i["video"].get("field_order") not in (None, "progressive", "unknown"):
            warn.append(f"Interlaced: {i['path']} ({i['video']['field_order']}) — pertimbang deinterlace")
        if i["video"].get("rotation"):
            warn.append(f"Rotation metadata {i['video']['rotation']}°: {i['path']}")
    return warn


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--out", help="tulis JSON ke fail ini")
    ap.add_argument("--check-consistency", action="store_true")
    a = ap.parse_args()

    items = []
    for f in expand(a.files):
        if not f.exists():
            raise c.StudioError(f"Fail tiada: {f}")
        items.append(c.probe(f))
    result = {"generated_at": c.now_iso(), "files": items}
    if a.check_consistency or len(items) > 1:
        result["warnings"] = consistency(items)
    if a.out:
        c.write_json(c.guard_output(Path(a.out)), result)
        print(f"Ditulis: {a.out}")
    else:
        import json
        print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    c.main_guard(main)
