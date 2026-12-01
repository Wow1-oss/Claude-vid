#!/usr/bin/env python3
"""qc.py — QC automatik (seksyen 11) untuk satu atau lebih output render.

    python3 scripts/qc.py drafts/job/job_9x16_draft_540p_v01.mp4 --job job-id
    python3 scripts/qc.py output/job/*.mp4 --job job-id

Semak: durasi vs sasaran, resolusi/aspect/fps vs render log, loudness (EBU R128 integrated +
true peak), black frames, senyap panjang, subtitle (overlap, tempoh, panjang baris, CPS),
footage asal tidak berubah (sha256), dan render log wujud (encoder + tier).
Output: reports/<job>/qc_<nama>.json + .md. Exit code 1 jika mana-mana FAIL.
Semakan manual yang masih wajib disenaraikan dalam laporan (ejaan BM, safe area, hak muzik).
"""
from __future__ import annotations

import argparse
import glob
import re
from pathlib import Path

import _common as c
import _subs

PASS, WARN, FAIL = "PASS", "WARN", "FAIL"
MANUAL_CHECKS = [
    "Ejaan BM, nama orang dan istilah dalam subtitle (proofread penuh)",
    "Tiada flash frame / cut janggal — semak contact sheet *_cuts.png dan tonton sekali penuh",
    "Safe area TikTok/Reels/Shorts: teks & logo tidak dilindungi UI",
    "Hak penggunaan muzik, SFX, imej dan persetujuan orang dalam video",
    "Audio sync (bibir vs suara) pada beberapa titik",
    "Character sheet dipatuhi (mod ai-film): identiti, kostum, ciri watak",
]


def check_subs(path: Path, duration: float, max_chars: int = 42) -> list[dict]:
    res = []
    cues = _subs.parse(path)
    if not cues:
        return [{"check": "subtitle", "status": FAIL, "detail": f"Tiada cue dalam {c.rel(path)}"}]
    issues_fail, issues_warn = [], []
    for i, q in enumerate(cues, 1):
        d = q["end"] - q["start"]
        text = " ".join(q["lines"])
        if d <= 0:
            issues_fail.append(f"#{i} tempoh <= 0")
        if i > 1 and q["start"] < cues[i - 2]["end"] - 0.001:
            issues_fail.append(f"#{i} bertindih dengan cue sebelum")
        if q["end"] > duration + 0.5:
            issues_fail.append(f"#{i} melepasi hujung video")
        if len(q["lines"]) > 2:
            issues_warn.append(f"#{i} lebih 2 baris")
        if any(len(l) > max_chars for l in q["lines"]):
            issues_warn.append(f"#{i} baris > {max_chars} aksara")
        if 0 < d < 0.7:
            issues_warn.append(f"#{i} terlalu singkat ({d:.2f}s)")
        if d > 7.0:
            issues_warn.append(f"#{i} terlalu lama ({d:.1f}s)")
        if d > 0 and len(text) / d > 20:
            issues_warn.append(f"#{i} terlalu laju ({len(text) / d:.0f} aksara/s)")
    status = FAIL if issues_fail else (WARN if issues_warn else PASS)
    res.append({"check": "subtitle_timing", "status": status, "detail":
                f"{len(cues)} cue; " + ("; ".join((issues_fail + issues_warn)[:12]) or "OK")})
    return res


def analyse(path: Path) -> dict:
    """One FFmpeg pass: EBU R128 (+true peak), blackdetect, silencedetect."""
    info = c.probe(path)
    graph, maps = [], []
    if info["video"]:
        graph.append("[0:v]blackdetect=d=0.1:pix_th=0.10[vo]")
        maps += ["-map", "[vo]"]
    if info["audio"]:
        graph.append("[0:a]ebur128=peak=true,silencedetect=n=-50dB:d=2[ao]")
        maps += ["-map", "[ao]"]
    r = c.run([c.tool("ffmpeg"), "-hide_banner", "-nostdin", "-i", str(path),
               "-filter_complex", ";".join(graph)] + maps + ["-f", "null", "-"])
    err = r.stderr
    out = {"probe": info, "black": [], "silence": [], "loudness": None}
    for m in re.finditer(r"black_start:([\d.]+) black_end:([\d.]+)", err):
        out["black"].append((float(m.group(1)), float(m.group(2))))
    starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", err)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    out["silence"] = [(s, ends[i] if i < len(ends) else info["duration"]) for i, s in enumerate(starts)]
    summary = err[err.rfind("Summary:"):] if "Summary:" in err else ""
    if summary:
        def num(pat):
            m = re.search(pat, summary, re.S)
            return float(m.group(1)) if m else None
        out["loudness"] = {"integrated_lufs": num(r"I:\s+(-?[\d.]+) LUFS"),
                           "lra_lu": num(r"LRA:\s+(-?[\d.]+) LU"),
                           "true_peak_dbtp": num(r"True peak:\s+Peak:\s+(-?[\d.inf]+) dBFS")}
    return out


def qc_file(path: Path, job: dict, args) -> dict:
    checks: list[dict] = []

    def add(name, status, detail):
        checks.append({"check": name, "status": status, "detail": detail})

    log_path = path.with_suffix(".log.json")
    rlog = c.read_json(log_path) if log_path.exists() else None
    if rlog:
        add("render_log", PASS, f"encoder={rlog.get('encoder')} tier={rlog.get('tier')} stage={rlog.get('stage')}")
    else:
        add("render_log", FAIL, "Tiada render log (.log.json) — encoder & tier mesti direkod")

    a = analyse(path)
    p = a["probe"]
    v = p["video"]
    dur = p["duration"]
    if not v:
        add("video_stream", FAIL, "Tiada video stream")
    else:
        if rlog and rlog.get("size"):
            ok = [v["width"], v["height"]] == rlog["size"]
            add("resolution", PASS if ok else FAIL, f"{v['width']}x{v['height']} (jangka {rlog['size'][0]}x{rlog['size'][1]})")
            aw, ah = c.ASPECTS[rlog["aspect"]]
            ratio_ok = abs(v["width"] / v["height"] - aw / ah) < 0.01
            add("aspect", PASS if ratio_ok else FAIL, f"{rlog['aspect']}")
        fps_ok = v["fps"] is not None and abs(v["fps"] - float(job["fps"])) < 0.02
        add("fps", PASS if fps_ok else FAIL, f"{v['fps']} (jangka {job['fps']})")
        if v.get("pix_fmt") not in ("yuv420p", "nv12"):
            add("pix_fmt", WARN, f"{v.get('pix_fmt')} — sesetengah platform/pemain perlukan yuv420p")

    target = args.expect_duration or job.get("duration_target_sec")
    if target:
        diff = dur - float(target)
        tol = args.duration_tolerance
        add("duration", PASS if abs(diff) <= tol else (WARN if abs(diff) <= tol * 3 else FAIL),
            f"{dur:.2f}s (sasaran {target}s ±{tol}s)")
    else:
        add("duration", PASS, f"{dur:.2f}s (tiada sasaran dalam job.json)")

    if p["audio"]:
        L = a["loudness"] or {}
        I, tp = L.get("integrated_lufs"), L.get("true_peak_dbtp")
        tgt = float(job.get("loudness_lufs", -14))
        if I is None:
            add("loudness", FAIL, "Gagal ukur loudness")
        else:
            d = abs(I - tgt)
            add("loudness", PASS if d <= 1.0 else (WARN if d <= 2.0 else FAIL),
                f"{I} LUFS (sasaran {tgt} ±1 LU), LRA {L.get('lra_lu')} LU")
        if tp is not None:
            add("true_peak", PASS if tp <= -1.0 else (WARN if tp <= 0 else FAIL),
                f"{tp} dBTP (had -1.0; >0 = clipping)")
        long_sil = [(s, e) for s, e in a["silence"] if e - s >= 2]
        add("silence", WARN if long_sil else PASS,
            ", ".join(f"{s:.1f}-{e:.1f}s" for s, e in long_sil[:8]) or "Tiada senyap >= 2s")
    else:
        add("audio_stream", WARN, "Tiada audio")

    edge = args.black_edge_allow
    bad_black = [(s, e) for s, e in a["black"] if not (s <= edge or e >= dur - edge)]
    add("black_frames", FAIL if bad_black else PASS,
        ", ".join(f"{s:.2f}-{e:.2f}s" for s, e in bad_black[:8]) or
        f"Tiada black frame tidak sengaja ({len(a['black'])} di tepi dibenarkan)")

    srt = args.subs or (rlog or {}).get("subtitles")
    if srt:
        aspect = (rlog or {}).get("aspect", "16:9")
        checks += check_subs(c.resolve(srt), dur, _subs.MAX_CHARS.get(aspect, 42))

    orig_path = c.REPORTS_DIR / job["job_id"] / "originals.json"
    if orig_path.exists():
        changed = []
        for f, meta in c.read_json(orig_path).items():
            fp = c.resolve(f)
            if not fp.exists():
                changed.append(f"{f} HILANG")
            elif c.sha256(fp) != meta["sha256"]:
                changed.append(f"{f} BERUBAH")
        add("originals_unchanged", FAIL if changed else PASS, "; ".join(changed) or "Semua sha256 sepadan")
    else:
        add("originals_unchanged", WARN, "Tiada rekod originals.json (cut.py/transcribe.py merekodnya)")

    overall = FAIL if any(x["status"] == FAIL for x in checks) else (
        WARN if any(x["status"] == WARN for x in checks) else PASS)
    return {"file": c.rel(path), "job_id": job["job_id"], "overall": overall,
            "final_approved_allowed": overall != FAIL, "duration": dur,
            "loudness": a["loudness"], "checks": checks, "manual_checks": MANUAL_CHECKS,
            "generated_at": c.now_iso()}


def to_md(rep: dict) -> str:
    icon = {PASS: "✅", WARN: "⚠️", FAIL: "❌"}
    lines = [f"# QC — {rep['file']}", "", f"**Keputusan:** {icon[rep['overall']]} {rep['overall']}", "",
             "| Semakan | Status | Butiran |", "|---|---|---|"]
    lines += [f"| {x['check']} | {icon[x['status']]} {x['status']} | {x['detail']} |" for x in rep["checks"]]
    lines += ["", "## Semakan manual (wajib sebelum final approved)", ""]
    lines += [f"- [ ] {m}" for m in rep["manual_checks"]]
    if rep["overall"] == FAIL:
        lines += ["", "> QC GAGAL — output ini TIDAK boleh dilabel final approved."]
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--job", required=True)
    ap.add_argument("--subs", help="semak fail .srt ini (default: dari render log)")
    ap.add_argument("--expect-duration", type=float)
    ap.add_argument("--duration-tolerance", type=float, default=1.0)
    ap.add_argument("--black-edge-allow", type=float, default=0.5,
                    help="black di N saat pertama/terakhir dibenarkan (fade in/out)")
    a = ap.parse_args()

    job = c.load_job(a.job)
    files = [Path(m) for f in a.files for m in (sorted(glob.glob(f)) or [f])]
    worst = PASS
    for f in files:
        if not f.exists():
            raise c.StudioError(f"Fail tiada: {f}")
        rep = qc_file(f, job, a)
        out = c.REPORTS_DIR / a.job / f"qc_{f.stem}.json"
        c.write_json(out, rep)
        out.with_suffix(".md").write_text(to_md(rep), encoding="utf-8")
        print(f"[qc] {rep['overall']:4s} {c.rel(f)} → {c.rel(out.with_suffix('.md'))}")
        for x in rep["checks"]:
            if x["status"] != PASS:
                print(f"       {x['status']}: {x['check']} — {x['detail']}")
        if rep["overall"] == FAIL or (rep["overall"] == WARN and worst == PASS):
            worst = rep["overall"]
    return 1 if worst == FAIL else 0


if __name__ == "__main__":
    c.main_guard(main)
