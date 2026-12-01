#!/usr/bin/env python3
"""transcribe.py — speech-to-text tempatan dengan faster-whisper (tetapan dari machine.json).

    python3 scripts/transcribe.py input/job/footage/kelas.mp4 --job job-id
    python3 scripts/transcribe.py FILE --job job-id --model medium --language ms

Output: transcripts/<job>/<nama>.json (segmen + perkataan + timestamp) dan <nama>.srt.
Audio TIDAK dihantar ke mana-mana; model dimuat turun sekali dari Hugging Face sahaja.
Subtitle BM tetap WAJIB disemak manusia (ejaan, nama, istilah).
"""
from __future__ import annotations

import argparse
import time
from pathlib import Path

import _common as c
import _subs


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--job", required=True)
    ap.add_argument("--language", default="ms", help="kod bahasa Whisper (ms = Bahasa Melayu)")
    ap.add_argument("--model", help="override model dari machine.json")
    ap.add_argument("--max-seg", type=float, default=6.0, help="pecah segmen lebih panjang dari N saat")
    ap.add_argument("--initial-prompt", help="istilah/nama khas untuk bantu ejaan (cth nama syarikat)")
    a = ap.parse_args()

    machine = c.load_machine()
    w = machine.get("whisper", {})
    src = Path(a.file)
    if not src.exists():
        raise c.StudioError(f"Fail tiada: {src}")
    try:
        from faster_whisper import WhisperModel  # type: ignore
    except ImportError:
        raise c.StudioError("faster-whisper belum dipasang. Aktifkan .venv dan "
                            "`python -m pip install faster-whisper` (lihat README).")
    if c.is_inside(src, c.INPUT_DIR):
        c.record_originals(a.job, [src])

    model_name = a.model or w.get("model", "small")
    print(f"[transcribe] model={model_name} device={w.get('device', 'cpu')} "
          f"compute={w.get('compute_type', 'int8')} tier={machine.get('tier')}")
    t0 = time.perf_counter()
    device, compute = w.get("device", "cpu"), w.get("compute_type", "int8")

    def start(device: str, compute: str):
        model = WhisperModel(model_name, device=device, compute_type=compute)
        seg_iter, info = model.transcribe(str(src), language=a.language, word_timestamps=True,
                                          vad_filter=True, initial_prompt=a.initial_prompt,
                                          condition_on_previous_text=False)
        return list(seg_iter), info  # decoding is lazy: CUDA/cuDNN errors surface here

    try:
        seg_iter, info = start(device, compute)
    except (RuntimeError, OSError, ValueError) as e:
        if device == "cpu":
            raise
        # Typical on Windows: NVIDIA GPU present but cuBLAS / cuDNN 9 for CUDA 12 not installed.
        print(f"[transcribe] {device} gagal ({str(e)[:160]}). Fallback ke CPU int8. "
              "Untuk CUDA: pasang cuBLAS (CUDA 12) + cuDNN 9 — lihat docs/AUDIT.md.")
        device, compute = "cpu", "int8"
        seg_iter, info = start(device, compute)

    segments = []
    for s in seg_iter:
        words = [{"start": round(x.start, 3), "end": round(x.end, 3), "word": x.word,
                  "prob": round(x.probability, 3)} for x in (s.words or [])]
        # Split long segments on word boundaries so subtitles stay readable.
        chunk: list[dict] = []
        for wd in words or [{"start": s.start, "end": s.end, "word": s.text, "prob": 1.0}]:
            if chunk and wd["end"] - chunk[0]["start"] > a.max_seg:
                segments.append(_seg(chunk))
                chunk = []
            chunk.append(wd)
        if chunk:
            segments.append(_seg(chunk))
    dt = time.perf_counter() - t0

    out_dir = c.TRANSCRIPTS_DIR / a.job
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = src.stem
    data = {
        "source": c.rel(src), "language": info.language, "language_probability": info.language_probability,
        "duration": info.duration, "model": model_name, "whisper": {**w, "device_used": device,
                                                                     "compute_type_used": compute}, "tier": machine.get("tier"),
        "seconds": round(dt, 2), "realtime_factor": round(dt / max(info.duration, 0.01), 3),
        "generated_at": c.now_iso(), "needs_human_review": True, "segments": segments,
    }
    c.write_json(out_dir / f"{stem}.json", data)
    # Master SRT at 16:9 line length; render.py re-flows it per aspect ratio.
    cues = [{"start": s["start"], "end": s["end"], "lines": [s["text"]]} for s in segments]
    _subs.write(_subs.reflow(cues, _subs.MAX_CHARS["16:9"]), out_dir / f"{stem}.srt")
    low = sum(1 for s in segments for x in s["words"] if x["prob"] < 0.5)
    print(f"[transcribe] {len(segments)} segmen, {dt:.1f}s ({data['realtime_factor']}x realtime). "
          f"Perkataan keyakinan rendah: {low}. Output: {c.rel(out_dir)}/{stem}.srt")
    return 0


def _seg(words: list[dict]) -> dict:
    return {"start": words[0]["start"], "end": words[-1]["end"],
            "text": "".join(x["word"] for x in words).strip(), "words": words}


if __name__ == "__main__":
    c.main_guard(main)
