"""Unit tests (stdlib only). Run from the project root on any OS:

    python3 -m unittest discover -s tests -v      # Windows: python -m unittest discover -s tests -v
"""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import _common as c  # noqa: E402
import _subs  # noqa: E402


class FrameSize(unittest.TestCase):
    def test_sizes(self):
        self.assertEqual(c.frame_size("9:16", "1080p"), (1080, 1920))
        self.assertEqual(c.frame_size("16:9", "540p"), (960, 540))
        self.assertEqual(c.frame_size("1:1", "720p"), (720, 720))
        self.assertEqual(c.frame_size("4:5", "1080p"), (1080, 1350))

    def test_even(self):
        for a in c.ASPECTS:
            for r in c.RESOLUTIONS:
                w, h = c.frame_size(a, r)
                self.assertEqual((w % 2, h % 2), (0, 0), (a, r))

    def test_bad(self):
        with self.assertRaises(c.StudioError):
            c.frame_size("2:1", "1080p")


class Encoders(unittest.TestCase):
    def machine(self, enc, verified):
        return {"ffmpeg": {"final_encoder": enc, "draft_encoder": enc, "verified_encoders": verified}}

    def test_unverified_falls_back(self):
        enc, _ = c.encoder_args(self.machine("h264_nvenc", ["libx264"]), "final", 1080)
        self.assertEqual(enc, "libx264")

    def test_override_wins(self):
        enc, args = c.encoder_args(self.machine("h264_videotoolbox", ["libx264", "h264_videotoolbox"]),
                                   "final", 1080, override="libx264")
        self.assertEqual(enc, "libx264")
        self.assertIn("-crf", args)

    def test_each_family_has_pix_fmt(self):
        for enc in ("libx264", "h264_videotoolbox", "h264_nvenc", "h264_qsv", "h264_amf"):
            e, args = c.encoder_args(self.machine(enc, ["libx264", enc]), "draft", 540)
            self.assertEqual(e, enc)
            self.assertIn("-pix_fmt", args)
            self.assertIn("+faststart", args)


class Jobs(unittest.TestCase):
    def test_valid(self):
        job = {"job_id": "abc-001", "mode": "ads", "language": "ms-MY", "formats": ["9:16"],
               "draft_resolution": "540p", "final_resolution": "1080p", "fps": 30}
        self.assertEqual(c.validate_job(job), [])

    def test_invalid(self):
        errs = c.validate_job({"job_id": "Bad ID", "mode": "x", "formats": ["2:1"], "fps": 0})
        self.assertGreaterEqual(len(errs), 4)


class Paths(unittest.TestCase):
    def test_guard_input(self):
        with self.assertRaises(c.StudioError):
            c.guard_output(c.INPUT_DIR / "any-job" / "out.mp4")

    def test_filter_path_quotes(self):
        q = c.ffmpeg_filter_path(Path(tempfile.gettempdir()) / "a b,c")
        self.assertTrue(q.startswith("'") and q.endswith("'"))
        self.assertNotIn("\\\\", q.replace("\\:", ""))  # only ':' escaped inside quotes

    def test_next_version(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            first = c.next_version(d, "x", ".mp4")
            first.write_bytes(b"")
            self.assertEqual(first.name, "x_v01.mp4")
            self.assertEqual(c.next_version(d, "x", ".mp4").name, "x_v02.mp4")


class Subs(unittest.TestCase):
    CUE = [{"start": 0.0, "end": 4.0,
            "lines": ["Ujian sari kata BM — ayat ke-1. Pembelajaran digital untuk semua."]}]

    def test_limits_respected(self):
        for aspect, mx in _subs.MAX_CHARS.items():
            for q in _subs.reflow(self.CUE, mx):
                self.assertLessEqual(len(q["lines"]), 2, aspect)
                self.assertTrue(all(len(x) <= mx for x in q["lines"]), aspect)

    def test_no_tiny_leftover(self):
        out = _subs.reflow(self.CUE, _subs.MAX_CHARS["9:16"])
        self.assertTrue(all(q["end"] - q["start"] >= 1.0 for q in out), out)

    def test_timing_continuous(self):
        out = _subs.reflow(self.CUE, 20)
        self.assertAlmostEqual(out[0]["start"], 0.0)
        self.assertAlmostEqual(out[-1]["end"], 4.0, places=2)
        for a, b in zip(out, out[1:]):
            self.assertAlmostEqual(a["end"], b["start"], places=2)

    def test_roundtrip_utf8(self):
        with tempfile.TemporaryDirectory() as d:
            p = _subs.write([{"start": 1.5, "end": 3.25, "lines": ["Selamat datang — ‘Bijak’ ✓"]}],
                            Path(d) / "a.srt")
            back = _subs.parse(p)
            self.assertEqual(back[0]["lines"], ["Selamat datang — ‘Bijak’ ✓"])
            self.assertAlmostEqual(back[0]["end"], 3.25)

    def test_remap_onto_roughcut(self):
        cues = [{"start": 1.0, "end": 3.0, "lines": ["A"]},   # inside clip 1
                {"start": 4.5, "end": 6.5, "lines": ["B"]},   # crosses removed 5-7 s
                {"start": 7.5, "end": 8.5, "lines": ["C"]}]   # inside clip 2
        spans = [{"in": 0.0, "out": 5.0, "pos": 0.0, "dur": 5.0},
                 {"in": 7.0, "out": 10.0, "pos": 5.0, "dur": 3.0}]
        out = _subs.remap(cues, spans)
        self.assertEqual([(q["start"], q["end"], q["lines"][0]) for q in out],
                         [(1.0, 3.0, "A"), (4.5, 5.0, "B"), (5.5, 6.5, "C")])


if __name__ == "__main__":
    unittest.main()
