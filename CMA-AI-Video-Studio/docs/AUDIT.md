# Audit cadangan — CMA AI Video Studio

**Tarikh audit:** 1 Disember 2026
**Kaedah:** npm registry, PyPI, halaman GitHub, dokumentasi rasmi, dan kod sumber `ffmpeg-skill` (tarball npm, dibaca tanpa dijalankan).
**Label:** **VERIFIED** (disahkan dari sumber rasmi atau diuji), **UNVERIFIED** (tidak dapat disahkan dari sesi ini), **NOT RECOMMENDED** (tidak disyorkan untuk sistem ini).

## Ringkasan keputusan

| Komponen | Status | Keputusan |
|---|---|---|
| FFmpeg + FFprobe | VERIFIED (diuji, 6.1.1) | **Teras.** Semua cut/render/QC guna FFmpeg terus |
| Python 3.10+ (stdlib sahaja) | VERIFIED (diuji, 3.13) | **Teras.** Tiada dependency Python untuk pipeline asas |
| faster-whisper 1.2.1 | VERIFIED (PyPI, Python ≥3.9, MIT) | **Teras untuk transkripsi.** Belum dipasang, tunggu kelulusan |
| Claude Code | VERIFIED (docs rasmi) | Agent utama. Windows native disokong |
| Codex CLI 0.172.0 | VERIFIED (npm), status Windows UNVERIFIED | Alternatif, pilih satu agent sahaja |
| Remotion 4.0.548 | Pakej VERIFIED, arahan skills UNVERIFIED | **Fasa 2**, selepas semak lesen |
| whisper.cpp | VERIFIED (MIT, Mac + Windows) | Opsyenal, hanya jika benchmark Tier A lebih laju |
| `kajisho5/ffmpeg-skill` | Kod dibaca: tempatan sahaja, MIT | **Tidak perlu untuk Fasa 1.** Arahan MCP dalam pelan SALAH (lihat bawah) |
| `KyaniteLabs/kinocut` | VERIFIED (Apache-2.0, tempatan) | Bertindih dengan pipeline. Calon benchmark Fasa 3 |
| `nateherkai/herk-edit-kit` | VERIFIED wujud | NOT RECOMMENDED untuk teras: guna API awan secara opsyenal, bertindih |
| `browser-use/video-use` | VERIFIED wujud | **NOT RECOMMENDED:** audio dihantar ke ElevenLabs (awan), langgar prinsip "proses lokal" |
| ID winget (5 pakej) | VERIFIED (microsoft/winget-pkgs) | Betul seperti dalam `setup-windows.ps1` |
| Formula Homebrew | UNVERIFIED (formulae.brew.sh disekat dari sesi ini) | Formula standard; sahkan dengan `brew info <nama>` |

## Butiran

### Agent

**Claude Code: VERIFIED** (code.claude.com/docs/en/setup)
- Keperluan: macOS 13+, Windows 10 1809+, 4 GB+ RAM. **Windows native disokong; WSL tidak wajib.**
- Git for Windows disyorkan. Tanpanya, Claude Code guna PowerShell; dengannya, tool Bash tersedia.
- Install: macOS `curl -fsSL https://claude.ai/install.sh | bash` atau `brew install --cask claude-code`. Windows PowerShell `irm https://claude.ai/install.ps1 | iex` atau `winget install Anthropic.ClaudeCode`.
- Perlukan pelan berbayar (Pro/Max/Team/Enterprise) atau akaun Console.
- **Pembetulan pelan, seksyen 3:** "perlu Git for Windows" sepatutnya berbunyi "disyorkan".

**Codex CLI: VERIFIED sebahagian**
- `npm install -g @openai/codex` (versi 0.172.0 di npm). Ada juga installer Windows native (`install.ps1`).
- Sama ada Windows native kini disyorkan berbanding WSL: UNVERIFIED (README tidak menyatakannya dengan jelas).

### Transkripsi

**faster-whisper: VERIFIED** (PyPI 1.2.1, MIT)
- CPU berfungsi di semua OS. Model dimuat turun sekali dari Hugging Face, dan audio tidak dihantar ke mana-mana.
- **GPU NVIDIA (Tier B):** perlukan **cuBLAS untuk CUDA 12 + cuDNN 9**. Pakej pip `nvidia-cublas-cu12` / `nvidia-cudnn-cu12` adalah **Linux sahaja**. Di Windows, guna arkib Purfview `whisper-standalone-win` (seperti dirujuk oleh README faster-whisper) atau pasang CUDA/cuDNN daripada NVIDIA.
- **Pembaikan:** `doctor.py` memilih `cuda` sebaik GPU NVIDIA dikesan, walaupun cuDNN belum dipasang. `transcribe.py` kini fallback ke CPU int8 secara automatik dan merekod `device_used`.

**whisper.cpp: VERIFIED** (MIT, macOS Intel/Arm + Windows MSVC/MinGW). Ia CLI, bukan MCP. Gunakan hanya jika benchmark Tier A (Metal) jelas lebih laju.

### Motion graphics

**Remotion**
- `create-video` 4.0.548 dan `@remotion/cli` 4.0.548: VERIFIED di npm (repo `remotion-dev/remotion`).
- `npx create-video@latest`: VERIFIED (pakej ada `bin`).
- `npx remotion skills add`: **UNVERIFIED.** remotion.dev disekat dari sesi ini. Semak di https://www.remotion.dev/docs/ai/coding-agents sebelum menjalankannya.
- **Lesen: UNVERIFIED dan PENTING.** Remotion bukan open source sepenuhnya. Syarikat melebihi saiz tertentu perlu membeli company license. Semak https://www.remotion.dev/license sebelum guna untuk kerja pelanggan.
- **Nota repo:** repo `Claude-vid` sudah ada dependency `hyperframes` (renderer HTML lain). Jangan guna kedua-duanya. Pilih satu untuk motion graphics (seksyen 16, perkara 4: minimumkan plugin bertindih).

### MCP / skills pihak ketiga

**`kajisho5/ffmpeg-skill`**: kod sumber npm 4.38.2 dibaca.
- MIT, tempatan sahaja: skrip menolak input/output URL. Python stdlib, FFmpeg 6.1+.
- **Arahan dalam pelan seksyen 4.6 SALAH.** `npx -y ffmpeg-skill` tanpa argumen **memasang skill ke `~/.claude/skills/ffmpeg-skill`**, bukan memulakan server MCP. Arahan MCP sebenar: `npx -y ffmpeg-skill@4.38.2 mcp`.
- `npx ffmpeg-skill setup` boleh menjalankan `brew`/`apt-get` untuk memasang FFmpeg sendiri.
- Risiko: **320 versi diterbitkan dalam 3 bulan**, oleh seorang maintainer. Jika digunakan, **pin versi** dan jangan guna `@latest`.
- Keputusan: tidak perlu untuk Fasa 1, kerana pipeline sendiri sudah meliputi probe/cut/render/QC. Benchmark dalam Fasa 3.

**`KyaniteLabs/kinocut`**: Apache-2.0, Python 3.11+, MCP + CLI, tempatan, macOS/Linux/Windows. Ia bertindih dengan pipeline. Jika MCP diperlukan dalam Fasa 3, bandingkan dengan ffmpeg-skill.

**`nateherkai/herk-edit-kit`**: 15 skills + templates HyperFrames, Node 22+. Integrasi awan (ElevenLabs Scribe, Kie.ai) adalah opsyenal. Boleh dijadikan rujukan idea template, tetapi jangan pasang sebagai teras.

**`browser-use/video-use`**: perlukan `ELEVENLABS_API_KEY`, iaitu audio dihantar ke awan. Install guna `brew` sahaja, dan sokongan Windows tidak dinyatakan. **NOT RECOMMENDED.**

### Pemasangan

**winget: VERIFIED.** `OpenJS.NodeJS.LTS`, `Gyan.FFmpeg`, `Python.Python.3.12`, `Git.Git` dan `astral-sh.uv` semuanya wujud dalam microsoft/winget-pkgs. `Gyan.FFmpeg` ialah full build (ada libass untuk subtitle). Jangan tukar ke `Essentials` tanpa semak penapis `subtitles`.

**Homebrew: UNVERIFIED** dari sesi ini. `node`, `ffmpeg`, `git` dan `uv` ialah formula standard. `python` ialah alias kepada `python@3.x`. Sahkan dengan `brew info`.

## Pembetulan yang telah dibuat pada kod asal

1. `doctor.py`: laptop 16 GB melaporkan ~15.7 GB dan tersalah dapat model `small`. Ambang ditukar ke ≥15 GB → `medium`, ≥7 GB → `small`.
2. `transcribe.py`: fallback CUDA → CPU (lihat atas).
3. Escaping path FFmpeg untuk Windows (`C:` dalam penapis `subtitles`/`drawtext`) telah diuji dengan path yang mengandungi `: , [ ] ;` dan space.

## Pemasangan minimum yang disyorkan (kedua-dua OS)

1. Satu agent: Claude Code.
2. FFmpeg (full build, dengan libass), Python 3.12, Node.js LTS, Git, uv: melalui `setup-mac.sh` / `setup-windows.ps1`.
3. `faster-whisper` dalam `.venv`.
4. Remotion **atau** HyperFrames (pilih satu), hanya dalam Fasa 2 selepas semak lesen.
5. Tiada MCP dalam Fasa 1.
