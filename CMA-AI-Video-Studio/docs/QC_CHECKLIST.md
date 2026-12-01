# QC Checklist

Jalankan `qc.py` pada **setiap** output. Jika ada mana-mana ❌ FAIL, output itu **tidak boleh** dilabel final approved.

```bash
python3 scripts/qc.py output/<job>/*.mp4 --job <job>      # Windows: python scripts\qc.py ...
```

## A. Automatik (`qc.py`)

| Semakan | Lulus | Amaran | Gagal |
|---|---|---|---|
| Render log | `.log.json` ada encoder + tier | — | Tiada log |
| Resolusi / aspect | Sama dengan render log | — | Berbeza |
| FPS | Sama dengan `job.json` (±0.02) | — | Berbeza |
| Durasi | ±1 s dari sasaran | ±3 s | Lebih jauh |
| Loudness | ±1 LU dari sasaran (default -14 LUFS) | ±2 LU | Lebih jauh |
| True peak | ≤ -1.0 dBTP | -1.0 hingga 0 | > 0 (clipping) |
| Black frame | Hanya dalam 0.5 s pertama/terakhir | — | Di tengah video |
| Senyap | Tiada senyap ≥ 2 s | Ada | — |
| Subtitle | — | Baris terlalu panjang untuk aspect (9:16: 26, 1:1: 32, 16:9: 42 aksara), lebih 2 baris, < 0.7 s, > 7 s, > 20 aksara/s | Bertindih, tempoh ≤ 0, melepasi hujung video |
| Footage asal | sha256 sama seperti kali pertama digunakan | Tiada rekod | Berubah / hilang |

## B. Manual (wajib sebelum final)

- [ ] Tonton draft sekali penuh, dengan audio
- [ ] Contact sheet `*_cuts.png`: tiada flash frame atau cut janggal
- [ ] Ejaan BM, nama orang, jawatan dan istilah dalam subtitle serta lower thirds
- [ ] Safe area 9:16: teks dan logo tidak dilindungi UI TikTok/Reels/Shorts (bawah ~20%, kanan ~15%)
- [ ] Audio sync pada 3 titik (awal, tengah, akhir)
- [ ] Hak muzik, SFX dan imej, serta persetujuan orang dalam video
- [ ] Mod ai-film: character sheet dipatuhi (identiti, kostum, ciri)
- [ ] Mod corporate/event: ejaan nama dan gelaran disemak dua kali
- [ ] Kelulusan direkod: `render.py --stage final --approved-by "Nama"`

## C. Ujian cross-platform (seksyen 11)

Projek yang sama dirender di Mac dan Windows mesti lulus QC yang sama:
durasi ±1 frame, resolusi sama, loudness ±1 LU. Gunakan `poc.py` di kedua-dua mesin dan bandingkan fail `reports/benchmark-*.json`.
