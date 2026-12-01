#!/usr/bin/env python3
"""cut.py — bina rough cut daripada EDL (trim + concat), frame-accurate.

    python3 scripts/cut.py drafts/job/edl_suggested_v01.json --job job-id
    python3 scripts/cut.py EDL --job job-id --resolution 720p --fit pad

EDL (schemas/edl.schema.json):
    {"clips": [{"src": "input/job/footage/a.mp4", "in": 1.2, "out": 5.0}, ...]}

Setiap klip di-encode semula ke master yang seragam (saiz, fps, 48 kHz stereo; audio
senyap ditambah jika klip tiada audio), dengan fade audio 15 ms di tepi untuk elak "klik".
Kemudian disambung tanpa encode semula. Output ke drafts/<job>/, TIDAK sekali-kali ke input/.
Juga hasilkan contact sheet (frame sebelum/selepas setiap cut) untuk semak flash frames.
"""
from __future__ import annotations

import argparse
import shutil
import time
from pathlib import Path

import _common as c
import _subs

MEZZ_ARGS = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p",
             "-g", "30"]  # high-quality intermediate; final quality is decided in render.py
FADE = 0.015


def master_size(first: dict, resolution: str | None) -> tuple[int, int]:
    v = first["video"]
    w, h = v["width"], v["height"]
    if resolution:
        short = c.RESOLUTIONS[resolution]
        scale = short / min(w, h)
        w, h = round(w * scale), round(h * scale)
    return w - (w % 2), h - (h % 2)


def contact_sheet(video: Path, cut_times: list[float], fps: float, out: Path, log: list) -> Path | None:
    if not cut_times:
        return None
    tmp = out.parent / ".contact"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    n = 0
    for k, t in enumerate(cut_times, 1):
        # last frame before the cut / first frame after it, labelled with the output time
        for label, tt in (("sebelum", max(0.0, t - 1.0 / fps)), ("selepas", t + 0.5 / fps)):
            n += 1
            text = f"cut {k} {label} {t:.3f}s".replace(":", "\\:")
            c.run(c.ffmpeg_base() + ["-ss", f"{tt:.4f}", "-i", str(video), "-frames:v", "1",
                  "-vf", f"scale=320:-2,drawtext=text='{text}':x=6:y=6:fontsize=16:"
                  "fontcolor=white:box=1:boxcolor=black@0.6" + _fontfile(),
                  str(tmp / f"f_{n:04d}.png")], log=log)
    c.run(c.ffmpeg_base() + ["-framerate", "1", "-i", str(tmp / "f_%04d.png"),
          "-vf", f"tile=2x{len(cut_times)}:padding=4:color=white", "-frames:v", "1", str(out)], log=log)
    shutil.rmtree(tmp, ignore_errors=True)
    return out


def _fontfile() -> str:
    fonts = sorted(c.FONTS_DIR.glob("*.otf")) + sorted(c.FONTS_DIR.glob("*.ttf"))
    return f":fontfile={c.ffmpeg_filter_path(fonts[0])}" if fonts else ""


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("edl")
    ap.add_argument("--job", required=True)
    ap.add_argument("--resolution", help="saiz master (sisi pendek), cth 1080p. Default: saiz klip pertama")
    ap.add_argument("--fps", type=float, help="default: fps job.json, atau klip pertama")
    ap.add_argument("--fit", default="pad", choices=["crop", "pad", "blur"],
                    help="cara klip lain dimuatkan ke saiz master")
    ap.add_argument("--no-contact-sheet", action="store_true")
    ap.add_argument("--subs", help="SRT bermasa ikut footage asal → dipetakan ke masa rough cut")
    ap.add_argument("--subs-src", help="fail sumber SRT itu (default: jika semua klip dari satu sumber)")
    a = ap.parse_args()

    edl = c.read_json(Path(a.edl))
    clips = edl.get("clips") or []
    if not clips:
        raise c.StudioError("EDL tiada klip.")
    srcs = []
    for i, cl in enumerate(clips):
        p = c.resolve(cl["src"])
        if not p.exists():
            raise c.StudioError(f"Klip {i}: fail tiada {cl['src']}")
        if float(cl["out"]) <= float(cl["in"]):
            raise c.StudioError(f"Klip {i}: out ({cl['out']}) mesti > in ({cl['in']})")
        srcs.append(p)
    c.record_originals(a.job, [p for p in dict.fromkeys(srcs) if c.is_inside(p, c.INPUT_DIR)])

    probes = {p: c.probe(p) for p in dict.fromkeys(srcs)}
    first = probes[srcs[0]]
    if not first["video"]:
        raise c.StudioError(f"Klip pertama tiada video: {first['path']}")
    job_fps = None
    try:
        job_fps = c.load_job(a.job).get("fps")
    except c.StudioError:
        pass
    fps = a.fps or job_fps or first["video"]["fps"] or 30
    w, h = master_size(first, a.resolution)

    out_dir = c.DRAFTS_DIR / a.job
    work = out_dir / ".work"
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    log: list = []
    t0 = time.perf_counter()
    seg_files, cut_times, spans, pos = [], [], [], 0.0
    for i, (cl, src) in enumerate(zip(clips, srcs)):
        t_in, t_out = float(cl["in"]), float(cl["out"])
        dur = t_out - t_in
        info = probes[src]
        seg = work / f"seg_{i:04d}.mp4"
        vf = f"{c.fit_filter(w, h, a.fit)},fps={fps}"
        afade = (f"aresample=48000,aformat=channel_layouts=stereo,"
                 f"afade=t=in:d={FADE},afade=t=out:st={max(0.0, dur - FADE):.4f}:d={FADE}")
        cmd = c.ffmpeg_base() + ["-ss", f"{t_in:.4f}", "-t", f"{dur:.4f}", "-i", str(src)]
        if info["audio"]:
            cmd += ["-filter_complex", f"[0:v]{vf}[v];[0:a]{afade}[a]", "-map", "[v]", "-map", "[a]"]
        else:
            cmd += ["-f", "lavfi", "-t", f"{dur:.4f}", "-i", "anullsrc=r=48000:cl=stereo",
                    "-filter_complex", f"[0:v]{vf}[v]", "-map", "[v]", "-map", "1:a"]
        cmd += MEZZ_ARGS + c.AUDIO_ARGS + ["-t", f"{dur:.4f}", str(seg)]
        c.run(cmd, log=log)
        seg_files.append(seg)
        actual = c.probe(seg)["duration"]
        spans.append({"src": src, "in": t_in, "out": t_out, "pos": pos, "dur": actual})
        pos += actual
        if i < len(clips) - 1:
            cut_times.append(pos)

    lst = work / "concat.txt"
    lst.write_text("".join(f"file '{p.resolve().as_posix()}'\n" for p in seg_files), encoding="utf-8")
    out = c.guard_output(c.next_version(out_dir, f"{a.job}_roughcut", ".mp4"))
    c.run(c.ffmpeg_base() + ["-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
          "-movflags", "+faststart", str(out)], log=log)
    sheet = None
    if not a.no_contact_sheet:
        sheet = contact_sheet(out, cut_times, fps, out.with_name(out.stem + "_cuts.png"), log)
    shutil.rmtree(work, ignore_errors=True)

    subs_out = None
    if a.subs:
        if a.subs_src:
            ssrc = Path(a.subs_src).resolve()
        elif len(set(srcs)) == 1:
            ssrc = srcs[0].resolve()
        else:
            raise c.StudioError("EDL ada beberapa sumber: nyatakan --subs-src (fail yang ditranskrip).")
        mine = [s for s in spans if s["src"].resolve() == ssrc]
        cues = _subs.remap(_subs.parse(Path(a.subs)), mine)
        subs_out = _subs.write(cues, out.with_suffix(".srt"))
        print(f"[cut] subtitle dipetakan ke rough cut: {c.rel(subs_out)} ({len(cues)} cue)")

    dt = time.perf_counter() - t0
    info = c.probe(out)
    c.write_json(out.with_suffix(".log.json"), {
        "job_id": a.job, "edl": c.rel(Path(a.edl)), "output": c.rel(out), "master": {"w": w, "h": h, "fps": fps},
        "fit": a.fit, "clips": len(clips), "cut_times": [round(t, 3) for t in cut_times],
        "duration": info["duration"], "seconds": round(dt, 2), "contact_sheet": c.rel(sheet) if sheet else None,
        "subtitles": c.rel(subs_out) if subs_out else None,
        "commands": log, "generated_at": c.now_iso(),
    })
    print(f"[cut] {len(clips)} klip → {c.rel(out)} ({info['duration']:.2f}s, {w}x{h}@{fps}) dalam {dt:.1f}s")
    if sheet:
        print(f"[cut] contact sheet: {c.rel(sheet)}")
    return 0


if __name__ == "__main__":
    c.main_guard(main)
