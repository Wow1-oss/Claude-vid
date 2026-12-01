# Testing Plan

## Tahap 1 — Ujian unit (setiap perubahan kod, < 1 s)

```bash
python3 -m unittest discover -s tests -v       # Windows: python -m unittest discover -s tests -v
```
Meliputi: saiz frame, pemilihan/fallback encoder, validator manifest, `input/` dilindungi, versioning fail, reflow subtitle (had aksara, tiada cue sisa pendek, masa berterusan, UTF-8), pemetaan SRT ke rough cut.

## Tahap 2 — POC 30 saat hujung-ke-hujung (setiap device, ~1–2 min)

```bash
python3 scripts/poc.py                          # Windows: python scripts\poc.py
```
Menjana media ujian sintetik (sama di semua device, tanpa footage pelanggan):
talking-head 1080p30 dengan jeda senyap, ditambah klip "AI" 720p25 tanpa audio.
Kemudian: silence → EDL → cut → subtitle → draft 3 aspect → QC → final 9:16 1080p → QC.

Subtitle ujian ditulis ikut masa footage asal, kemudian dipetakan ke rough cut oleh `cut.py --subs`.

**Lulus jika:** exit code 0 dan tiada FAIL. Satu WARN dijangka, dan membuktikan QC berfungsi:
senyap 8.3–11.6 s, iaitu klip B-roll "AI" yang tiada audio.

Keputusan: `reports/benchmark-<tier>-<os>-<tarikh>.json`.

### Keputusan rujukan (sesi awan Linux, Tier D, libx264, 15.7 GB RAM)

| Langkah | Masa |
|---|---|
| cut (8 klip → 1080p master) | ~17 s |
| render draft 540p × 3 aspect + subtitle | ~24 s |
| render final 1080×1920 + loudnorm 2-pass | ~19–21 s |
| QC × 4 | ~6 s |

## Tahap 3 — Ujian negatif (sudah dijalankan, ulang bila `qc.py` berubah)

| Senario | Jangkaan | Keputusan |
|---|---|---|
| Black 1 s di tengah | FAIL black_frames | ✅ |
| Audio +12 dB (clipping) | FAIL loudness + true_peak | ✅ |
| Fail asal diubah 1 bait | FAIL originals_unchanged | ✅ |
| Tiada render log | FAIL render_log | ✅ |
| `render.py --stage final` tanpa `--approved-by` | Ditolak (exit 2) | ✅ |
| Tulis ke `input/` | Ditolak | ✅ |
| Path dengan `: , [ ] ;` dan space dalam penapis subtitle | Subtitle muncul | ✅ |

## Tahap 4 — Matriks device (Fasa 1, belum dijalankan)

| Device | Tier | doctor | unit | poc | Catatan |
|---|---|---|---|---|---|
| MacBook Apple Silicon | A | ☐ | ☐ | ☐ | Sahkan `h264_videotoolbox` lulus QC |
| Windows + NVIDIA | B | ☐ | ☐ | ☐ | Sahkan `h264_nvenc`; transkripsi CUDA atau fallback CPU |
| Windows Intel/AMD | C | ☐ | ☐ | ☐ | Sahkan `h264_qsv` / `h264_amf` |
| Awan Linux (sesi ini) | D | ✅ | ✅ | ✅ | libx264 |

**Argumen encoder hardware (`videotoolbox`, `nvenc`, `qsv`, `amf`) belum diuji pada hardware sebenar.** Jika encoder gagal semasa render, `render.py` fallback ke libx264 dan merekodnya dalam log.

## Tahap 5 — Benchmark seksyen 14 (dengan sampel sebenar)

Perlukan sampel yang sama untuk semua device: audio BM 5 minit (dengan transkrip manual untuk WER), rakaman 10 minit, dan klip 60 s.
Dijalankan selepas faster-whisper dipasang dan sampel disediakan oleh pengguna.
