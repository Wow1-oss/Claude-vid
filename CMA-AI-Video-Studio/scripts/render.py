#!/usr/bin/env python3
"""render.py — render draft/final untuk setiap aspect ratio, encoder dari machine.json.

    # Draft (resolusi rendah, laju) untuk semua format dalam job.json:
    python3 scripts/render.py drafts/job/job_roughcut_v01.mp4 --job job-id --stage draft --subs transcripts/job/a.srt

    # Final — hanya selepas manusia luluskan draft:
    python3 scripts/render.py drafts/job/job_roughcut_v01.mp4 --job job-id --stage final --approved-by "Nama"

Pilihan: --aspect 9:16 (ulang untuk lebih), --fit crop|pad|blur, --no-loudnorm, --encoder libx264.
Draft → drafts/<job>/, final → output/<job>/. Setiap render ada .log.json (encoder, tier, arahan, masa).
Loudness: draft 1-pass, final 2-pass EBU R128 ke sasaran job.json (default -14 LUFS, -1.5 dBTP).
"""
from __future__ import annotations

import argparse
import json
import re
import time
from pathlib import Path

import _common as c
import _subs

# Subtitle style per aspect (libass units: SRT PlayResY = 288). Vertical keeps captions above
# the TikTok/Reels/Shorts UI at the bottom; margins keep them inside the safe area.
SUB_STYLE = {
    "9:16": {"FontSize": 9, "MarginV": 62, "MarginL": 20, "MarginR": 20},
    "4:5": {"FontSize": 12, "MarginV": 34, "MarginL": 20, "MarginR": 20},
    "1:1": {"FontSize": 13, "MarginV": 28, "MarginL": 20, "MarginR": 20},
    "16:9": {"FontSize": 18, "MarginV": 18, "MarginL": 30, "MarginR": 30},
}


def subtitle_filter(srt: Path, aspect: str, font_name: str) -> str:
    st = {"FontName": font_name, "Bold": 1, "PrimaryColour": "&H00FFFFFF", "OutlineColour": "&H00000000",
          "BackColour": "&H80000000", "BorderStyle": 1, "Outline": 2, "Shadow": 0, "Alignment": 2,
          **SUB_STYLE[aspect]}
    style = ",".join(f"{k}={v}" for k, v in st.items())
    return (f"subtitles=filename={c.ffmpeg_filter_path(srt)}:charenc=UTF-8"
            f":fontsdir={c.ffmpeg_filter_path(c.FONTS_DIR)}:force_style='{style}'")


def bundled_font_family() -> str:
    """Family name of the first bundled font (subtitles must not depend on system fonts)."""
    fonts = sorted(c.FONTS_DIR.glob("*.otf")) + sorted(c.FONTS_DIR.glob("*.ttf"))
    if not fonts:
        raise c.StudioError("Tiada font dalam assets/fonts/. Subtitle mesti guna font dibundel (seksyen 6).")
    return re.split(r"[-_]", fonts[0].stem)[0]  # Inter-Bold.otf -> Inter


def loudnorm_measure(src: Path, target: float, tp: float, log: list) -> dict | None:
    r = c.run(c.ffmpeg_base()[:-2] + ["-loglevel", "info", "-i", str(src), "-vn", "-af",
              f"loudnorm=I={target}:TP={tp}:LRA=11:print_format=json", "-f", "null", "-"], log=log)
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S)
    return json.loads(m.group(0)) if m else None


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input")
    ap.add_argument("--job", required=True)
    ap.add_argument("--stage", choices=["draft", "final"], default="draft")
    ap.add_argument("--aspect", action="append", help="default: semua formats dalam job.json")
    ap.add_argument("--fit", default="crop", choices=["crop", "pad", "blur"])
    ap.add_argument("--subs", help="fail .srt untuk dibakar (burn-in)")
    ap.add_argument("--no-loudnorm", action="store_true")
    ap.add_argument("--encoder", help="paksa encoder (cth libx264); menang atas machine.json")
    ap.add_argument("--approved-by", help="WAJIB untuk --stage final jika requires_approval")
    a = ap.parse_args()

    machine = c.load_machine()
    job = c.load_job(a.job)
    src = Path(a.input)
    if not src.exists():
        raise c.StudioError(f"Fail tiada: {src}")
    if a.stage == "final" and job.get("requires_approval", True) and not a.approved_by:
        raise c.StudioError("Render final perlu kelulusan manusia: semak draft dahulu, kemudian "
                            "jalankan semula dengan --approved-by \"Nama\".")
    srt = Path(a.subs) if a.subs else None
    if srt and not srt.exists():
        raise c.StudioError(f"Subtitle tiada: {srt}")

    aspects = a.aspect or job["formats"]
    res = job["final_resolution"] if a.stage == "final" else job["draft_resolution"]
    fps = job["fps"]
    target = float(job.get("loudness_lufs", -14))
    tp = float(job.get("true_peak_db", -1.5))
    out_dir = (c.OUTPUT_DIR if a.stage == "final" else c.DRAFTS_DIR) / a.job
    src_info = c.probe(src)
    font = bundled_font_family() if srt else None

    log: list = []
    measured = None
    if not a.no_loudnorm and src_info["audio"] and a.stage == "final":
        measured = loudnorm_measure(src, target, tp, log)
    if not a.no_loudnorm and src_info["audio"]:
        ln = f"loudnorm=I={target}:TP={tp}:LRA=11"
        if measured:
            ln += (f":measured_I={measured['input_i']}:measured_TP={measured['input_tp']}"
                   f":measured_LRA={measured['input_lra']}:measured_thresh={measured['input_thresh']}"
                   f":offset={measured['target_offset']}:linear=true")
        af = f"{ln},aresample=48000"
    else:
        af = "aresample=48000"

    outputs = []
    for aspect in aspects:
        w, h = c.frame_size(aspect, res)
        enc, vargs = c.encoder_args(machine, a.stage, h, a.encoder or job.get("encoder_override"))
        vf = f"{c.fit_filter(w, h, a.fit)},fps={fps}"
        stem = f"{a.job}_{aspect.replace(':', 'x')}_{a.stage}_{res}"
        out = c.guard_output(c.next_version(out_dir, stem, ".mp4"))
        srt_used = None
        if srt:  # re-flow lines for this frame width (9:16 fits ~26 chars, 16:9 ~42)
            srt_used = _subs.reflow_file(srt, out.with_suffix(".srt"), aspect)
            vf += "," + subtitle_filter(srt_used, aspect, font)
        def build(vargs: list[str]) -> list[str]:
            cmd = c.ffmpeg_base() + ["-i", str(src), "-filter_complex", f"[0:v]{vf}[v]", "-map", "[v]"]
            if src_info["audio"]:
                cmd += ["-map", "0:a:0", "-af", af] + c.AUDIO_ARGS
            return cmd + vargs + [str(out)]

        t0 = time.perf_counter()
        step_log: list = []
        try:
            c.run(build(vargs), log=step_log)
        except c.StudioError:
            if enc == "libx264":
                raise
            # Hardware encoder failed at runtime: fall back to libx264 and record it in the log.
            print(f"[render] {enc} gagal; fallback ke libx264")
            step_log.append({"fallback_from": enc})
            enc, vargs = c.encoder_args(machine, a.stage, h, "libx264")
            c.run(build(vargs), log=step_log)
        dt = time.perf_counter() - t0
        info = c.probe(out)
        c.write_json(out.with_suffix(".log.json"), {
            "job_id": a.job, "stage": a.stage, "input": c.rel(src), "output": c.rel(out),
            "aspect": aspect, "resolution": res, "size": [w, h], "fps": fps, "fit": a.fit,
            "encoder": enc, "tier": machine.get("tier"), "machine": c.env_info(machine),
            "subtitles": c.rel(srt_used) if srt_used else None,
            "subtitles_source": c.rel(srt) if srt else None, "subtitle_font": font,
            "loudnorm": None if a.no_loudnorm else {"target_lufs": target, "true_peak": tp,
                                                    "two_pass": bool(measured), "measured": measured},
            "approved_by": a.approved_by, "seconds": round(dt, 2),
            "realtime_factor": round(dt / max(info["duration"], 0.01), 3),
            "duration": info["duration"], "size_bytes": info["size_bytes"],
            "commands": log + step_log, "generated_at": c.now_iso(),
        })
        outputs.append(out)
        print(f"[render] {aspect} {a.stage} {w}x{h} {enc} → {c.rel(out)} ({dt:.1f}s)")
    return 0


if __name__ == "__main__":
    c.main_guard(main)
