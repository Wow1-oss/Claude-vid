# Template: AI-generated film (Kling / Seedance / Veo / Sora) — Workflow A

```bash
python3 scripts/new_job.py filem-001 --mode ai-film --formats 16:9 9:16 --fps 24
# scenes → input/filem-001/footage/ (namakan ikut urutan: s01_..., s02_...)
# character sheet → input/filem-001/character-sheet/
python3 scripts/probe.py input/filem-001/footage/*.mp4 --check-consistency
```

1. `probe.py --check-consistency` memberi amaran jika fps/resolusi tidak sepadan, ada klip tanpa audio, atau ada rotation.
   `cut.py` menormalkan semuanya (saiz master, fps job, audio 48 kHz, dan senyap ditambah jika klip tiada audio).
2. **Character sheet:** semak setiap scene terhadap sheet. Flag scene yang identiti, kostum atau cirinya berubah. Jangan buang atau ganti tanpa kelulusan.
3. EDL ikut storyboard: buang frame awal/akhir yang "morph" (biasanya 0.2–0.5 s pertama klip AI).
4. `cut.py EDL --job filem-001 --fit pad` → semak contact sheet untuk lompatan continuity.
5. Muzik/SFX berlesen sahaja (`assets/music`, `assets/sfx`). Logo di `assets/logos`.
6. Draft → semakan manusia → final.

Transitions, sound design berlapis dan title card: **Fasa 2 (Remotion/HyperFrames)**.
