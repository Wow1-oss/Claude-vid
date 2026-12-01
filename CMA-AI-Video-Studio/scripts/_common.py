"""Shared helpers for CMA AI Video Studio scripts.

Cross-platform rules (plan section 6): pathlib only, FFmpeg called with argument
lists (never a shell string), UTF-8 for all text, encoder/whisper settings read
from config/machine.json, no hardcoded device.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "config" / "machine.json"
INPUT_DIR = ROOT / "input"
DRAFTS_DIR = ROOT / "drafts"
OUTPUT_DIR = ROOT / "output"
REPORTS_DIR = ROOT / "reports"
TRANSCRIPTS_DIR = ROOT / "transcripts"
FONTS_DIR = ROOT / "assets" / "fonts"
SCHEMAS_DIR = ROOT / "schemas"

MACHINE_MAX_AGE_DAYS = 30

ASPECTS = {
    "16:9": (16, 9),
    "9:16": (9, 16),
    "1:1": (1, 1),
    "4:5": (4, 5),
}
# Short side in pixels for each named resolution.
RESOLUTIONS = {"360p": 360, "540p": 540, "720p": 720, "1080p": 1080, "1440p": 1440, "2160p": 2160}


class StudioError(RuntimeError):
    """A user-facing error: printed without a traceback."""


# --------------------------------------------------------------------------- io

def read_json(path: Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(path: Path, data) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def sha256(path: Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def rel(path: Path) -> str:
    """Path relative to project root when possible, with forward slashes (portable in JSON)."""
    p = Path(path).resolve()
    try:
        return p.relative_to(ROOT).as_posix()
    except ValueError:
        return p.as_posix()


def resolve(path: str | Path) -> Path:
    """Resolve a path given relative to the project root (as stored in manifests/EDLs)."""
    p = Path(path)
    return p if p.is_absolute() else (ROOT / p)


def is_inside(path: Path, parent: Path) -> bool:
    try:
        Path(path).resolve().relative_to(Path(parent).resolve())
        return True
    except ValueError:
        return False


def guard_output(path: Path) -> Path:
    """Refuse to write into input/ (originals must never be overwritten)."""
    path = Path(path)
    if is_inside(path, INPUT_DIR):
        raise StudioError(f"Enggan menulis ke dalam input/: {path}. Footage asal mesti kekal.")
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def next_version(directory: Path, stem: str, suffix: str) -> Path:
    """drafts/job/stem_v01.mp4, _v02 ... never overwrite an earlier version."""
    directory.mkdir(parents=True, exist_ok=True)
    n = 1
    pat = re.compile(re.escape(stem) + r"_v(\d+)" + re.escape(suffix) + "$")
    for f in directory.iterdir():
        m = pat.match(f.name)
        if m:
            n = max(n, int(m.group(1)) + 1)
    return directory / f"{stem}_v{n:02d}{suffix}"


# ------------------------------------------------------------------ machine

def load_machine(auto_doctor: bool = True) -> dict:
    """Langkah 0: read config/machine.json, running doctor.py if missing or stale."""
    stale = True
    if CONFIG_PATH.exists():
        age_days = (time.time() - CONFIG_PATH.stat().st_mtime) / 86400
        stale = age_days > MACHINE_MAX_AGE_DAYS
    if stale and auto_doctor:
        print("[studio] config/machine.json tiada atau lapuk; menjalankan doctor.py ...", file=sys.stderr)
        subprocess.run([sys.executable, str(ROOT / "scripts" / "doctor.py")], check=False,
                       stdout=subprocess.DEVNULL)
    if not CONFIG_PATH.exists():
        raise StudioError("config/machine.json tiada. Jalankan scripts/doctor.py dahulu.")
    return read_json(CONFIG_PATH)


def tool(name: str) -> str:
    path = shutil.which(name)
    if not path:
        raise StudioError(f"'{name}' tiada dalam PATH. Jalankan setup script dan doctor.py.")
    return path


# ------------------------------------------------------------------ ffmpeg

def run(cmd: list[str], log: list | None = None, check: bool = True,
        capture: bool = True) -> subprocess.CompletedProcess:
    """Run a command given as an argument list. Records it in `log` if given."""
    t0 = time.perf_counter()
    r = subprocess.run(cmd, capture_output=capture, text=True, encoding="utf-8", errors="replace")
    dt = round(time.perf_counter() - t0, 3)
    if log is not None:
        log.append({"cmd": cmd, "returncode": r.returncode, "seconds": dt})
    if check and r.returncode != 0:
        tail = (r.stderr or "")[-2500:]
        raise StudioError(f"Arahan gagal ({r.returncode}): {' '.join(cmd[:6])} ...\n{tail}")
    return r


def ffmpeg_base() -> list[str]:
    return [tool("ffmpeg"), "-hide_banner", "-nostdin", "-y", "-loglevel", "error"]


def probe(path: Path) -> dict:
    """ffprobe summary as a dict (see probe.py for the CLI)."""
    r = run([tool("ffprobe"), "-v", "error", "-print_format", "json",
             "-show_format", "-show_streams", str(path)])
    data = json.loads(r.stdout or "{}")
    fmt = data.get("format", {})
    v = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"
              and not s.get("disposition", {}).get("attached_pic")), None)
    a = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), None)

    def fps_of(s):
        for key in ("avg_frame_rate", "r_frame_rate"):
            val = (s or {}).get(key, "0/0")
            try:
                n, d = val.split("/")
                if float(d):
                    return round(float(n) / float(d), 3)
            except (ValueError, ZeroDivisionError):
                pass
        return None

    out = {
        "path": rel(path),
        "size_bytes": int(fmt.get("size", 0) or 0),
        "duration": float(fmt.get("duration", 0) or 0),
        "container": fmt.get("format_name"),
        "video": None,
        "audio": None,
    }
    if v:
        w, h = int(v.get("width", 0)), int(v.get("height", 0))
        rot = 0
        for sd in v.get("side_data_list", []) or []:
            if "rotation" in sd:
                rot = int(sd["rotation"])
        rot = int(v.get("tags", {}).get("rotate", rot) or 0)
        if abs(rot) % 180 == 90:
            w, h = h, w
        out["video"] = {
            "codec": v.get("codec_name"), "width": w, "height": h, "rotation": rot,
            "fps": fps_of(v), "pix_fmt": v.get("pix_fmt"),
            "duration": float(v.get("duration", 0) or 0) or None,
            "frames": int(v["nb_frames"]) if str(v.get("nb_frames", "")).isdigit() else None,
            "field_order": v.get("field_order"),
        }
    if a:
        out["audio"] = {
            "codec": a.get("codec_name"), "sample_rate": int(a.get("sample_rate", 0) or 0),
            "channels": a.get("channels"), "duration": float(a.get("duration", 0) or 0) or None,
        }
    return out


def frame_size(aspect: str, resolution: str) -> tuple[int, int]:
    """Output width/height for an aspect ratio and a short-side resolution, even numbers."""
    if aspect not in ASPECTS:
        raise StudioError(f"Aspect tidak dikenali: {aspect} (pilih {', '.join(ASPECTS)})")
    if resolution not in RESOLUTIONS:
        raise StudioError(f"Resolusi tidak dikenali: {resolution} (pilih {', '.join(RESOLUTIONS)})")
    aw, ah = ASPECTS[aspect]
    short = RESOLUTIONS[resolution]
    if aw >= ah:
        h = short
        w = round(short * aw / ah)
    else:
        w = short
        h = round(short * ah / aw)
    return w - (w % 2), h - (h % 2)


def fit_filter(w: int, h: int, fit: str = "crop") -> str:
    """Scale to WxH: 'crop' fills the frame (centre crop), 'pad' letterboxes, 'blur' pads with a blurred copy."""
    if fit == "crop":
        return (f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,"
                f"crop={w}:{h},setsar=1")
    if fit == "pad":
        return (f"scale={w}:{h}:force_original_aspect_ratio=decrease:flags=lanczos,"
                f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=black,setsar=1")
    if fit == "blur":
        return (f"split=2[bg][fg];[bg]scale={w}:{h}:force_original_aspect_ratio=increase,"
                f"crop={w}:{h},boxblur=20:2[bgb];[fg]scale={w}:{h}:force_original_aspect_ratio=decrease"
                f":flags=lanczos[fgs];[bgb][fgs]overlay=(W-w)/2:(H-h)/2,setsar=1")
    raise StudioError(f"fit tidak dikenali: {fit} (crop|pad|blur)")


def encoder_args(machine: dict, stage: str, height: int, override: str | None = None) -> tuple[str, list[str]]:
    """Video encoder arguments for stage 'draft' or 'final', read from machine.json.

    `override` (job manifest `encoder_override`) wins, e.g. 'libx264' for max quality.
    Returns (encoder_name, args).
    """
    ff = machine.get("ffmpeg", {})
    enc = override or ff.get(f"{stage}_encoder") or "libx264"
    verified = set(ff.get("verified_encoders", ["libx264"]))
    if enc != "libx264" and enc not in verified and not override:
        enc = "libx264"
    if enc == "h264_vaapi":  # needs device + hwupload plumbing; keep the pipeline portable
        enc = "libx264"
    final = stage == "final"
    # Bitrate ceilings for encoders that work best in bitrate mode (scaled by height).
    mbps = max(2, round((height / 1080) ** 2 * (12 if final else 4)))
    if enc == "libx264":
        preset = "medium" if final else ff.get("draft_x264_preset", "veryfast")
        crf = str(ff.get("final_x264_crf", 18) if final else 23)
        args = ["-c:v", "libx264", "-preset", preset, "-crf", crf, "-pix_fmt", "yuv420p"]
    elif enc.endswith("_videotoolbox"):
        args = ["-c:v", enc, "-b:v", f"{mbps}M", "-maxrate", f"{int(mbps * 1.5)}M",
                "-allow_sw", "1", "-pix_fmt", "yuv420p"]
    elif enc.endswith("_nvenc"):
        args = ["-c:v", enc, "-preset", "p5" if final else "p3", "-tune", "hq", "-rc", "vbr",
                "-cq", "19" if final else "25", "-b:v", "0", "-maxrate", f"{mbps * 2}M",
                "-pix_fmt", "yuv420p"]
    elif enc.endswith("_qsv"):
        args = ["-c:v", enc, "-preset", "slow" if final else "veryfast",
                "-global_quality", "21" if final else "27", "-pix_fmt", "nv12"]
    elif enc.endswith("_amf"):
        args = ["-c:v", enc, "-quality", "quality" if final else "speed", "-rc", "cqp",
                "-qp_i", "20" if final else "26", "-qp_p", "22" if final else "28",
                "-pix_fmt", "yuv420p"]
    else:
        args = ["-c:v", enc, "-b:v", f"{mbps}M", "-pix_fmt", "yuv420p"]
    return enc, args + ["-movflags", "+faststart"]


AUDIO_ARGS = ["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]


def ffmpeg_filter_path(path: Path) -> str:
    """Quote a path for a filter option (subtitles filename=, fontsdir=, drawtext fontfile=).

    Two escaping levels apply inside a filtergraph: single quotes protect the graph level
    (',', ';', '[', ']' and spaces), and inside them the option level still needs ':' and
    '\\' escaped — e.g. Windows "C:/Users/..." becomes 'C\\:/Users/...'. Forward slashes
    work on every OS. A path containing a single quote cannot be expressed: rename it.
    """
    s = Path(path).resolve().as_posix()
    if "'" in s:
        raise StudioError(f"Path mengandungi tanda petik (') — namakan semula folder/fail: {s}")
    return "'" + s.replace("\\", "\\\\").replace(":", "\\:") + "'"


def main_guard(fn):
    """Run a CLI main(), turning StudioError into a clean message + exit code 2."""
    try:
        sys.exit(fn() or 0)
    except StudioError as e:
        print(f"RALAT: {e}", file=sys.stderr)
        sys.exit(2)
    except KeyboardInterrupt:
        sys.exit(130)


# ------------------------------------------------------------------ jobs

JOB_MODES = ("ai-film", "talking-head", "ads", "corporate-event")


def job_dir(job_id: str) -> Path:
    return INPUT_DIR / job_id


def load_job(job_id: str) -> dict:
    path = job_dir(job_id) / "job.json"
    if not path.exists():
        raise StudioError(f"Job '{job_id}' tiada: {rel(path)}. Cipta dengan scripts/new_job.py.")
    job = read_json(path)
    errors = validate_job(job)
    if errors:
        raise StudioError("job.json tidak sah:\n  - " + "\n  - ".join(errors))
    return job


def validate_job(job: dict) -> list[str]:
    """Minimal validator for schemas/job.schema.json (stdlib only, no jsonschema dependency)."""
    errs = []
    req = ["job_id", "mode", "language", "formats", "draft_resolution", "final_resolution", "fps"]
    for k in req:
        if k not in job:
            errs.append(f"'{k}' wajib")
    if job.get("mode") not in JOB_MODES:
        errs.append(f"mode mesti salah satu: {', '.join(JOB_MODES)}")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,63}", str(job.get("job_id", ""))):
        errs.append("job_id: huruf kecil, nombor dan '-' sahaja (2-64 aksara)")
    for f in job.get("formats", []):
        if f not in ASPECTS:
            errs.append(f"format tidak dikenali: {f}")
    for k in ("draft_resolution", "final_resolution"):
        if k in job and job[k] not in RESOLUTIONS:
            errs.append(f"{k} tidak dikenali: {job[k]}")
    if "fps" in job and not (isinstance(job["fps"], (int, float)) and 1 <= job["fps"] <= 120):
        errs.append("fps mesti nombor 1-120")
    return errs


def record_originals(job_id: str, files: list[Path]) -> Path:
    """Store sha256 of each source file the first time it is used (QC checks they never change)."""
    path = REPORTS_DIR / job_id / "originals.json"
    data = read_json(path) if path.exists() else {}
    changed = False
    for f in files:
        key = rel(f)
        if key not in data and Path(f).exists():
            data[key] = {"sha256": sha256(f), "size": Path(f).stat().st_size, "recorded_at": now_iso()}
            changed = True
    if changed:
        write_json(path, data)
    return path


def env_info(machine: dict) -> dict:
    return {"tier": machine.get("tier"), "os": machine.get("os"), "arch": machine.get("arch"),
            "python": sys.version.split()[0], "cwd": os.getcwd()}
