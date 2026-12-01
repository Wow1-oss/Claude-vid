#!/usr/bin/env python3
"""CMA AI Video Studio — doctor.py

Kesan OS, RAM, GPU dan tools, uji hardware encoder FFmpeg secara sebenar,
kemudian tulis config/machine.json untuk digunakan oleh agent dan scripts.

Jalan di macOS dan Windows (juga Linux). Hanya guna Python standard library.

    python3 scripts/doctor.py          # macOS
    python  scripts\\doctor.py         # Windows
    python3 scripts/doctor.py --json   # cetak JSON sahaja
"""
from __future__ import annotations

import argparse
import ctypes
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "config" / "machine.json"

REQUIRED_TOOLS = ["ffmpeg", "ffprobe", "node", "npm", "git"]
OPTIONAL_TOOLS = ["uv", "nvidia-smi", "claude", "codex"]

# Calon hardware encoder ikut keutamaan, mengikut OS
ENCODER_CANDIDATES = {
    "darwin": ["h264_videotoolbox"],
    "windows": ["h264_nvenc", "h264_qsv", "h264_amf"],
    "linux": ["h264_nvenc", "h264_qsv", "h264_vaapi"],
}


def run(cmd: list[str], timeout: int = 30) -> subprocess.CompletedProcess | None:
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                              encoding="utf-8", errors="replace")
    except (OSError, subprocess.TimeoutExpired):
        return None


def os_name() -> str:
    s = platform.system().lower()
    return {"darwin": "darwin", "windows": "windows"}.get(s, "linux")


def ram_gb() -> float | None:
    system = os_name()
    try:
        if system == "darwin":
            r = run(["sysctl", "-n", "hw.memsize"])
            return round(int(r.stdout.strip()) / 1024**3, 1) if r and r.returncode == 0 else None
        if system == "windows":
            class MEMORYSTATUSEX(ctypes.Structure):
                _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                            ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                            ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                            ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                            ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
            stat = MEMORYSTATUSEX()
            stat.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat))  # type: ignore[attr-defined]
            return round(stat.ullTotalPhys / 1024**3, 1)
        with open("/proc/meminfo", encoding="utf-8") as f:
            for line in f:
                if line.startswith("MemTotal:"):
                    return round(int(line.split()[1]) / 1024**2, 1)
    except Exception:
        return None
    return None


def cpu_name() -> str:
    system = os_name()
    if system == "darwin":
        r = run(["sysctl", "-n", "machdep.cpu.brand_string"])
        if r and r.returncode == 0:
            return r.stdout.strip()
    return platform.processor() or platform.machine()


def detect_gpu() -> dict:
    system = os_name()
    # NVIDIA (Windows/Linux)
    if shutil.which("nvidia-smi"):
        r = run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader,nounits"])
        if r and r.returncode == 0 and r.stdout.strip():
            name, mem = [x.strip() for x in r.stdout.strip().splitlines()[0].split(",")[:2]]
            return {"vendor": "nvidia", "name": name, "vram_gb": round(float(mem) / 1024, 1)}
    if system == "darwin":
        if platform.machine() == "arm64":
            return {"vendor": "apple", "name": cpu_name(), "vram_gb": None}
        return {"vendor": "intel-mac", "name": cpu_name(), "vram_gb": None}
    if system == "windows":
        ps = ["powershell", "-NoProfile", "-Command",
              "Get-CimInstance Win32_VideoController | Select-Object -ExpandProperty Name"]
        r = run(ps)
        names = [n.strip() for n in (r.stdout.splitlines() if r and r.returncode == 0 else []) if n.strip()]
        for n in names:
            low = n.lower()
            if "nvidia" in low:
                return {"vendor": "nvidia", "name": n, "vram_gb": None}
        for n in names:
            low = n.lower()
            if "amd" in low or "radeon" in low:
                return {"vendor": "amd", "name": n, "vram_gb": None}
            if "intel" in low:
                return {"vendor": "intel", "name": n, "vram_gb": None}
        return {"vendor": "unknown", "name": names[0] if names else None, "vram_gb": None}
    return {"vendor": "unknown", "name": None, "vram_gb": None}


def tool_versions() -> dict:
    out = {}
    for tool in REQUIRED_TOOLS + OPTIONAL_TOOLS:
        path = shutil.which(tool)
        if not path:
            out[tool] = None
            continue
        flag = "-version" if tool in ("ffmpeg", "ffprobe") else "--version"
        if tool == "nvidia-smi":
            out[tool] = {"path": path, "version": "present"}
            continue
        r = run([path, flag])
        first = (r.stdout or r.stderr).strip().splitlines()[0] if r and (r.stdout or r.stderr) else "?"
        out[tool] = {"path": path, "version": first[:120]}
    out["python"] = {"path": sys.executable, "version": platform.python_version()}
    return out


def encoder_works(encoder: str) -> bool:
    """Encode 1 saat testsrc. Senarai `-encoders` tidak cukup: nvenc tersenarai walaupun tiada GPU."""
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return False
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "test.mp4"
        cmd = [ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
               "-f", "lavfi", "-i", "testsrc2=size=640x360:rate=30:duration=1",
               "-c:v", encoder, "-pix_fmt", "yuv420p", str(out)]
        r = run(cmd, timeout=60)
        return bool(r and r.returncode == 0 and out.exists() and out.stat().st_size > 0)


def faster_whisper_installed() -> bool:
    try:
        import importlib.util
        return importlib.util.find_spec("faster_whisper") is not None
    except Exception:
        return False


def choose(system: str, ram: float | None, gpu: dict, verified: list[str]) -> dict:
    hw = [e for e in ENCODER_CANDIDATES.get(system, []) if e in verified]
    hw_encoder = hw[0] if hw else None

    if gpu["vendor"] == "apple" and hw_encoder:
        tier = "A"
    elif gpu["vendor"] == "nvidia" and hw_encoder == "h264_nvenc":
        tier = "B"
    elif hw_encoder:
        tier = "C"
    else:
        tier = "D"

    final_encoder = hw_encoder or "libx264"
    draft_encoder = hw_encoder or "libx264"

    r = ram or 8
    if gpu["vendor"] == "nvidia" and shutil.which("nvidia-smi"):
        vram = gpu.get("vram_gb") or 0
        whisper = {"engine": "faster-whisper", "device": "cuda", "compute_type": "float16",
                   "model": "large-v3" if vram >= 6 else "medium" if vram >= 4 else "small"}
    else:
        # 16 GB laptops report ~15.x GB usable, so the 16 GB tier starts at 15 (and 8 GB at 7).
        model = "medium" if r >= 15 else "small" if r >= 7 else "base"
        whisper = {"engine": "faster-whisper", "device": "cpu", "compute_type": "int8", "model": model}
        if gpu["vendor"] == "apple":
            whisper["alternative"] = "whisper.cpp (Metal) atau MLX — guna jika benchmark lebih laju"

    max_jobs = 1 if r < 12 else 2 if r < 24 else 3

    return {
        "tier": tier,
        "ffmpeg": {
            "final_encoder": final_encoder,
            "draft_encoder": draft_encoder,
            "draft_x264_preset": "veryfast",
            "final_x264_crf": 18,
            "verified_encoders": verified,
        },
        "whisper": whisper,
        "max_parallel_jobs": max_jobs,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Semak mesin dan tulis config/machine.json")
    ap.add_argument("--json", action="store_true", help="Cetak JSON sahaja")
    ap.add_argument("--no-write", action="store_true", help="Jangan tulis config/machine.json")
    args = ap.parse_args()

    system = os_name()
    tools = tool_versions()
    gpu = detect_gpu()
    ram = ram_gb()

    candidates = ["libx264"] + ENCODER_CANDIDATES.get(system, [])
    verified = [e for e in candidates if encoder_works(e)] if tools.get("ffmpeg") else []

    machine = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "os": system,
        "os_version": platform.platform(),
        "arch": platform.machine(),
        "cpu": cpu_name(),
        "ram_gb": ram,
        "gpu": gpu,
        "project_root": str(ROOT),
        "tools": tools,
        "faster_whisper_installed": faster_whisper_installed(),
        **choose(system, ram, gpu, verified),
    }

    missing = [t for t in REQUIRED_TOOLS if not tools.get(t)]
    warnings = []
    if missing:
        warnings.append(f"Tools wajib tiada dalam PATH: {', '.join(missing)}")
    if not machine["faster_whisper_installed"]:
        warnings.append("faster-whisper belum dipasang dalam Python ini (aktifkan .venv dahulu?)")
    if " " in str(ROOT):
        warnings.append("Path projek mengandungi space — disyorkan path pendek tanpa space")
    if system == "windows" and "onedrive" in str(ROOT).lower():
        warnings.append("Projek dalam folder OneDrive — fail video besar akan di-sync. Pindahkan keluar.")
    if ram is not None and ram < 8:
        warnings.append("RAM < 8 GB — hadkan kepada projek pendek dan whisper model 'base'")
    free_gb = round(shutil.disk_usage(ROOT).free / 1024**3, 1)
    machine["disk_free_gb"] = free_gb
    if free_gb < 30:
        warnings.append(f"Ruang storan kosong hanya {free_gb} GB — disyorkan sekurang-kurangnya 30 GB")
    machine["warnings"] = warnings
    machine["ready"] = not missing

    if not args.no_write:
        CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
        CONFIG_PATH.write_text(json.dumps(machine, indent=2, ensure_ascii=False), encoding="utf-8")

    if args.json:
        print(json.dumps(machine, indent=2, ensure_ascii=False))
        return 0 if machine["ready"] else 1

    ok = lambda b: "OK " if b else "-- "
    print("\n=== CMA AI Video Studio — Doctor ===\n")
    print(f"OS       : {machine['os_version']} ({machine['arch']})")
    print(f"CPU      : {machine['cpu']}")
    print(f"RAM      : {ram} GB")
    print(f"GPU      : {gpu.get('name')} [{gpu['vendor']}]")
    print(f"Storan   : {free_gb} GB kosong\n")
    print("Tools:")
    for t in REQUIRED_TOOLS + OPTIONAL_TOOLS:
        info = tools.get(t)
        tag = "wajib" if t in REQUIRED_TOOLS else "opsyenal"
        print(f"  {ok(bool(info))}{t:<11} ({tag}) {info['version'] if info else 'tiada'}")
    print(f"  {ok(machine['faster_whisper_installed'])}faster-whisper")
    print(f"\nEncoder diuji : {', '.join(verified) or 'tiada (ffmpeg tiada?)'}")
    print(f"Tier          : {machine['tier']}")
    print(f"Final encoder : {machine['ffmpeg']['final_encoder']}")
    w = machine["whisper"]
    print(f"Whisper       : {w['engine']} / {w['device']} / {w['compute_type']} / model {w['model']}")
    print(f"Parallel jobs : {machine['max_parallel_jobs']}")
    if warnings:
        print("\nAmaran:")
        for wmsg in warnings:
            print(f"  ! {wmsg}")
    if not args.no_write:
        print(f"\nDitulis ke: {CONFIG_PATH}")
    print("\nStatus:", "SEDIA" if machine["ready"] else "BELUM SEDIA — pasang tools yang tiada")
    return 0 if machine["ready"] else 1


if __name__ == "__main__":
    sys.exit(main())
