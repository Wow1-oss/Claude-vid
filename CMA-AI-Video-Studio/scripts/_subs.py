"""SRT helpers: parse, write, wrap and re-flow subtitles for each aspect ratio.

Max characters per line depends on frame width: a 42-char line fits 16:9 but wraps to 3-4
lines in 9:16. `reflow()` re-wraps each cue to the aspect's limit and splits cues that would
need more than two lines into consecutive cues, timed in proportion to their text length.
"""
from __future__ import annotations

import re
from pathlib import Path

MAX_CHARS = {"16:9": 42, "1:1": 32, "4:5": 30, "9:16": 26}
MAX_LINES = 2
_TS = re.compile(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)")


def parse(path: Path) -> list[dict]:
    cues = []
    text = Path(path).read_text(encoding="utf-8-sig").replace("\r\n", "\n").strip()
    for block in re.split(r"\n\s*\n", text):
        lines = block.strip().splitlines()
        for i, ln in enumerate(lines):
            m = _TS.search(ln)
            if m:
                g = list(map(int, m.groups()))
                cues.append({"start": g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000,
                             "end": g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000,
                             "lines": [x for x in lines[i + 1:] if x.strip()]})
                break
    return cues


def ts(t: float) -> str:
    ms = int(round(max(0.0, t) * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def write(cues: list[dict], path: Path) -> Path:
    out = []
    for i, q in enumerate(cues, 1):
        out += [str(i), f"{ts(q['start'])} --> {ts(q['end'])}", *q["lines"], ""]
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text("\n".join(out), encoding="utf-8")
    return Path(path)


def wrap(text: str, width: int) -> list[str]:
    """Greedy word wrap; a single word longer than `width` stays on its own line."""
    lines, cur = [], ""
    for w in text.split():
        if cur and len(cur) + 1 + len(w) > width:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    if cur:
        lines.append(cur)
    return lines


def balance(lines: list[str]) -> list[str]:
    """Two lines of similar length read better than one long + one short."""
    if len(lines) != 2:
        return lines
    words = " ".join(lines).split()
    best, best_diff = lines, abs(len(lines[0]) - len(lines[1]))
    width = max(len(x) for x in lines)
    for k in range(1, len(words)):
        a, b = " ".join(words[:k]), " ".join(words[k:])
        if len(a) <= width and len(b) <= width and abs(len(a) - len(b)) < best_diff:
            best, best_diff = [a, b], abs(len(a) - len(b))
    return best


def even_groups(text: str, max_chars: int, max_lines: int, n: int) -> list[list[str]]:
    """Split text into the fewest cues (>= n) of similar length, each fitting max_lines.

    Avoids a long cue followed by a 0.3 s leftover ("untuk semua.") that nobody can read.
    Prefers breaking after punctuation when it costs little balance.
    """
    words = text.split()
    while True:
        target = len(text) / n
        groups, cur = [], []
        for i, w in enumerate(words):
            cur.append(w)
            remaining_groups = n - len(groups) - 1
            cur_len = len(" ".join(cur))
            punct = w[-1] in ".,;:!?—"
            if remaining_groups > 0 and i < len(words) - 1 and (
                    cur_len >= target or (punct and cur_len >= 0.75 * target)):
                groups.append(cur)
                cur = []
        if cur:
            groups.append(cur)
        wrapped = [wrap(" ".join(g), max_chars) for g in groups]
        if all(len(x) <= max_lines for x in wrapped) or n > len(words):
            return wrapped
        n += 1


def reflow(cues: list[dict], max_chars: int, max_lines: int = MAX_LINES) -> list[dict]:
    out = []
    for q in cues:
        text = " ".join(" ".join(q["lines"]).split())
        lines = wrap(text, max_chars)
        if len(lines) <= max_lines:
            out.append({**q, "lines": balance(lines)})
            continue
        groups = even_groups(text, max_chars, max_lines, -(-len(lines) // max_lines))
        total = sum(len(" ".join(g)) for g in groups)
        t, dur = q["start"], q["end"] - q["start"]
        for g in groups:
            share = dur * len(" ".join(g)) / total
            out.append({"start": round(t, 3), "end": round(t + share, 3), "lines": balance(g)})
            t += share
    return out


def reflow_file(src: Path, dst: Path, aspect: str) -> Path:
    return write(reflow(parse(src), MAX_CHARS.get(aspect, 42)), dst)


def remap(cues: list[dict], spans: list[dict], min_dur: float = 0.3) -> list[dict]:
    """Move cues timed against a source file onto the rough-cut timeline.

    `spans`: [{"in": s, "out": e, "pos": start_in_output, "dur": actual_duration}] for every EDL
    clip cut from that source, in output order. A cue spanning a removed section is split; pieces
    shorter than `min_dur` are dropped.
    """
    out = []
    for sp in spans:
        for q in cues:
            s, e = max(q["start"], sp["in"]), min(q["end"], sp["out"])
            if e - s < min_dur:
                continue
            ns = sp["pos"] + (s - sp["in"])
            ne = min(sp["pos"] + (e - sp["in"]), sp["pos"] + sp["dur"])
            out.append({"start": round(ns, 3), "end": round(ne, 3), "lines": q["lines"]})
    out.sort(key=lambda q: q["start"])
    for a, b in zip(out, out[1:]):  # never overlap after remapping
        a["end"] = min(a["end"], b["start"])
    return [q for q in out if q["end"] - q["start"] >= min_dur]
