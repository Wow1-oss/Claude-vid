# Template: talking-head / rakaman kelas (Workflow B)

```bash
python3 scripts/new_job.py kelas-001 --mode talking-head --formats 16:9 9:16
# letak rakaman dalam input/kelas-001/footage/
python3 scripts/probe.py input/kelas-001/footage/*.mp4
python3 scripts/transcribe.py input/kelas-001/footage/rakaman.mp4 --job kelas-001 --initial-prompt "nama khas, istilah"
python3 scripts/silence.py input/kelas-001/footage/rakaman.mp4 --job kelas-001
# AGENT: baca transcript + EDL cadangan, buang filler/retake berdasarkan AYAT (bukan senyap sahaja),
#        pilih hook, simpan sebagai drafts/kelas-001/edl_approved.json. Tunjuk senarai cut kepada manusia.
python3 scripts/cut.py drafts/kelas-001/edl_approved.json --job kelas-001 --subs transcripts/kelas-001/rakaman.srt
# → drafts/kelas-001/kelas-001_roughcut_v01.srt (masa sudah ikut rough cut). PROOFREAD fail ini.
python3 scripts/render.py drafts/kelas-001/kelas-001_roughcut_v01.mp4 --job kelas-001 --stage draft --subs drafts/kelas-001/kelas-001_roughcut_v01.srt
python3 scripts/qc.py drafts/kelas-001/*_draft_*.mp4 --job kelas-001
```

**Penting:** subtitle mesti ikut masa ROUGH CUT. `cut.py --subs` memetakan SRT footage asal ke masa rough cut
(cue yang merentas bahagian dibuang akan dipecah atau dibuang). Jika EDL ada beberapa sumber, tambah `--subs-src FAIL`.

| Tetapan | Nilai |
|---|---|
| silence.py | `--noise -35dB --min-silence 0.6 --pad 0.15` (naikkan pad jika potongan terasa tergesa) |
| fit 9:16 | `crop` jika subjek di tengah; `blur` jika ada slaid/papan putih |
| Loudness | -14 LUFS (social), -16 LUFS (YouTube panjang / kelas) |
| Draft | 540p |
