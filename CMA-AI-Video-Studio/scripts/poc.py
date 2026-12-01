#!/usr/bin/env python3
"""poc.py — POC 30 saat hujung-ke-hujung + benchmark, dengan media sintetik (tiada footage sebenar).

    python3 scripts/poc.py              # Mac:  python3   Windows: python
    python3 scripts/poc.py --keep       # simpan job poc untuk ditonton

Langkah: doctor → jana footage ujian (talking-head 1080p30 dengan jeda senyap + klip "AI"
720p25 tanpa audio) → silence.py (cadang EDL) → cut.py → subtitle ujian → render draft
3 aspect + subtitle → QC → render final 1080p 9:16 → QC.
Keputusan: reports/benchmark-<tier>-<tarikh>.json. Jalankan pada setiap device untuk banding.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import time
from datetime import date
from pathlib import Path

import _common as c

JOB = "poc-30s"
PY = sys.executable
SCRIPTS = c.ROOT / "scripts"


def step(name: str, args: list[str], timings: dict, allow_fail: bool = False) -> subprocess.CompletedProcess:
    print(f"\n=== {name} ===")
    t0 = time.perf_counter()
    r = subprocess.run([PY, *args], cwd=c.ROOT, text=True, encoding="utf-8", errors="replace")
    timings[name] = round(time.perf_counter() - t0, 2)
    if r.returncode != 0 and not allow_fail:
        raise c.StudioError(f"Langkah '{name}' gagal (exit {r.returncode})")
    return r


def make_footage(d: Path) -> tuple[Path, Path]:
    """Talking-head stand-in: 1080p30 + 'speech' bursts of 4.0 s separated by 1.0 s silence.
    AI clip stand-in: 720p25, no audio (tests fps/resolution normalisation + silent audio)."""
    d.mkdir(parents=True, exist_ok=True)
    th, ai = d / "talking_head.mp4", d / "ai_clip.mp4"
    speech = "0.25*sin(2*PI*220*t)*(0.6+0.4*sin(2*PI*3*t))*lt(mod(t,5),4.0)"
    c.run(c.ffmpeg_base() + ["-f", "lavfi", "-i", "testsrc2=size=1920x1080:rate=30:duration=31",
          "-f", "lavfi", "-i", f"aevalsrc='{speech}':s=48000:d=31",
          "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
          "-c:a", "aac", "-b:a", "128k", "-shortest", str(th)])
    c.run(c.ffmpeg_base() + ["-f", "lavfi", "-i", "mandelbrot=size=1280x720:rate=25",
          "-t", "4", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", str(ai)])
    return th, ai


def write_source_srt(path: Path) -> None:
    """Subtitles timed against the ORIGINAL footage (as transcribe.py would produce):
    one sentence per 'speech' burst at 0-4 s, 5-9 s, ... cut.py --subs remaps them."""
    import _subs
    cues = [{"start": k * 5 + 0.2, "end": k * 5 + 3.8,
             "lines": [f"Ujian sari kata BM — ayat ke-{k + 1}. Pembelajaran digital untuk semua."]}
            for k in range(6)]
    _subs.write(cues, path)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--keep", action="store_true", help="jangan padam job poc lama sebelum mula")
    a = ap.parse_args()

    timings: dict = {}
    if not a.keep:
        for base in (c.INPUT_DIR, c.DRAFTS_DIR, c.OUTPUT_DIR, c.REPORTS_DIR, c.TRANSCRIPTS_DIR):
            shutil.rmtree(base / JOB, ignore_errors=True)
    step("doctor", [str(SCRIPTS / "doctor.py")], timings)
    machine = c.load_machine(auto_doctor=False)
    if not (c.INPUT_DIR / JOB / "job.json").exists():
        step("new_job", [str(SCRIPTS / "new_job.py"), JOB, "--mode", "talking-head", "--formats",
                         "9:16", "1:1", "16:9", "--duration", "30", "--brand", "CMA POC"], timings)

    t0 = time.perf_counter()
    th, ai = make_footage(c.INPUT_DIR / JOB / "footage")
    timings["make_footage"] = round(time.perf_counter() - t0, 2)

    step("silence", [str(SCRIPTS / "silence.py"), str(th), "--job", JOB], timings)
    edl_path = sorted((c.DRAFTS_DIR / JOB).glob("edl_suggested_v*.json"))[-1]
    edl = c.read_json(edl_path)
    # Editor decision (normally a human): insert the AI clip as B-roll after the 2nd sentence.
    edl["clips"].insert(2, {"src": c.rel(ai), "in": 0.5, "out": 3.5})
    edl["status"] = "approved for POC"
    approved = c.write_json(c.DRAFTS_DIR / JOB / "edl_approved.json", edl)

    src_srt = c.TRANSCRIPTS_DIR / JOB / "talking_head.srt"
    write_source_srt(src_srt)
    step("cut", [str(SCRIPTS / "cut.py"), str(approved), "--job", JOB, "--resolution", "1080p",
                 "--subs", str(src_srt), "--subs-src", str(th)], timings)
    rough = sorted((c.DRAFTS_DIR / JOB).glob(f"{JOB}_roughcut_v*.mp4"))[-1]
    cut_log = c.read_json(rough.with_suffix(".log.json"))
    srt = rough.with_suffix(".srt")

    step("render_draft_3_aspects", [str(SCRIPTS / "render.py"), str(rough), "--job", JOB,
                                    "--stage", "draft", "--subs", str(srt)], timings)
    drafts = sorted((c.DRAFTS_DIR / JOB).glob(f"{JOB}_*_draft_*.mp4"))
    r_qc_d = step("qc_drafts", [str(SCRIPTS / "qc.py"), *map(str, drafts), "--job", JOB], timings, allow_fail=True)

    step("render_final_9x16", [str(SCRIPTS / "render.py"), str(rough), "--job", JOB, "--stage", "final",
                               "--aspect", "9:16", "--subs", str(srt), "--approved-by", "poc-benchmark (ujian automatik)"],
         timings)
    finals = sorted((c.OUTPUT_DIR / JOB).glob("*.mp4"))
    r_qc_f = step("qc_final", [str(SCRIPTS / "qc.py"), *map(str, finals), "--job", JOB], timings, allow_fail=True)

    qc = {p.name: c.read_json(p)["overall"] for p in sorted((c.REPORTS_DIR / JOB).glob("qc_*.json"))}
    render_logs = {p.name: {k: c.read_json(p).get(k) for k in ("encoder", "seconds", "realtime_factor", "size_bytes")}
                   for p in sorted([*(c.DRAFTS_DIR / JOB).glob(f"{JOB}_*_*_*.log.json"),
                                    *(c.OUTPUT_DIR / JOB).glob("*.log.json")])
                   if "roughcut" not in p.name}
    bench = {
        "generated_at": c.now_iso(), "tier": machine.get("tier"), "machine": {
            k: machine.get(k) for k in ("os", "os_version", "arch", "cpu", "ram_gb", "gpu", "ffmpeg", "whisper")},
        "roughcut_duration": cut_log["duration"], "timings_sec": timings, "renders": render_logs, "qc": qc,
        "passed": r_qc_d.returncode == 0 and r_qc_f.returncode == 0,
    }
    out = c.REPORTS_DIR / f"benchmark-{machine.get('tier')}-{machine.get('os')}-{date.today().isoformat()}.json"
    c.write_json(out, bench)
    print("\n=== KEPUTUSAN POC ===")
    print(json.dumps({"timings_sec": timings, "qc": qc, "passed": bench["passed"]}, indent=2, ensure_ascii=False))
    print(f"Benchmark: {c.rel(out)}")
    return 0 if bench["passed"] else 1


if __name__ == "__main__":
    c.main_guard(main)
