# Template: Iklan / motion graphics — Workflow C

```bash
python3 scripts/new_job.py promo-001 --mode ads --formats 9:16 1:1 16:9 --duration 30 --brand "Nama Jenama"
```

1. Isi `input/promo-001/brief.md`: produk, audiens, CTA, brand kit.
2. AGENT: cadangkan 3 variasi hook + skrip + storyboard. Tunggu pilihan manusia.
3. Rough cut dengan `cut.py`. Render semua aspect sekali gus dengan `render.py` (default: semua `formats` dalam job).
4. Penamaan variasi untuk A/B: guna job berasingan, contohnya `promo-001-hook-a` dan `promo-001-hook-b`.
5. Safe area 9:16: CTA dan logo mesti di luar ~20% bawah dan ~15% kanan.

Kinetic typography, overlay logo dan CTA animasi: **Fasa 2**. Komposisi grafik dibina dalam `src/` (Remotion) dan
dirender sebagai klip, kemudian disusun oleh `cut.py` seperti klip biasa.
