# Template: Corporate / event / konvokesyen — Workflow D

```bash
python3 scripts/new_job.py konvo-2026 --mode corporate-event --formats 16:9 9:16 --loudness -16
python3 scripts/probe.py input/konvo-2026/footage/*.mp4 --check-consistency
```

1. Susun klip ikut agenda acara (namakan fail ikut masa/urutan).
2. Highlights: AGENT cadangkan shot terbaik (wajah jelas, momen penting) sebagai EDL. Manusia luluskan.
3. Lower thirds (nama + jawatan): **semak ejaan dua kali** dengan senarai rasmi penganjur.
4. Dua output jika diminta: versi penuh (16:9, -16 LUFS) dan highlight (9:16, -14 LUFS, job berasingan).
5. Semak persetujuan penggunaan imej, terutamanya kanak-kanak dan tetamu.

Lower thirds animasi, intro/outro: **Fasa 2**.
