# CMA AI VIDEO STUDIO — UNIVERSAL MASTER PLAN (macOS + Windows)

**Versi:** 2.0 Universal  
**Tarikh rujukan:** 1 Disember 2026  
**Tujuan:** Dokumen handoff untuk sesiapa yang mahu deploy sistem video editing berasaskan AI agent, kod, Skills dan MCP, sama ada di **MacBook** atau **laptop Windows biasa**.  
**Status:** Pelan reka bentuk + setup scripts. Belum diuji end-to-end pada semua kombinasi hardware.  
**Bahasa:** Bahasa Melayu Malaysia. Kod dan nama teknikal dalam English.

> **Nota ketepatan:** Nama pakej `winget`/Homebrew, arahan CLI pihak ketiga, dan sokongan platform setiap agent (Claude Code, Codex) perlu disahkan dengan dokumentasi rasmi terkini sebelum execute. Jangan anggap contoh arahan MCP pihak ketiga sebagai arahan yang telah disahkan.

---

## 0. Apa yang berubah daripada versi 1 (Mac-only)

| Perkara | Versi 1 | Versi 2 Universal |
|---|---|---|
| Sasaran device | MacBook Air M2 | Mana-mana Mac (Apple Silicon/Intel) atau laptop Windows 10/11 |
| Installation | Homebrew sahaja | Homebrew (Mac) **dan** winget (Windows) |
| Scripts | Contoh bash | **Python** cross-platform; hanya setup ada dua versi |
| Encoder / transcription | Andaian Apple Silicon | Dipilih automatik oleh `doctor.py` ikut hardware |
| Seksyen 9 | Mac vs VPS | Pilih device ikut hardware tier |

**Prinsip utama:** satu codebase, satu SKILL.md, satu manifest. Yang berbeza antara OS hanya **cara install** dan **setting hardware**, dan kedua-duanya diurus oleh `setup-*` dan `doctor.py`.

---

## 1. Matlamat

Bina satu sistem editing video yang boleh digunakan berulang kali untuk:

1. **AI-generated video**: gabung klip Kling, Seedance, Veo, Sora; continuity, sound design, logo, subtitle, transitions.
2. **Talking-head / rakaman kelas**: transkripsi BM Malaysia, buang silence/filler/retake, hook, jump cuts, B-roll, captions.
3. **Iklan / marketing / social media**: video 9:16, 1:1, 16:9, motion graphics, CTA, brand templates, variasi kreatif.
4. **Corporate / event / konvokesyen**: highlights, lower thirds, intro/outro, montage, muzik dan export pelbagai format.

**Kriteria kejayaan:** input footage + brief → analisis → rough cut → draft preview → human approval → final render + QC report + source project; tanpa overwrite footage asal. **Hasil yang sama sepatutnya boleh dicapai di Mac dan Windows**; cuma kelajuan berbeza ikut hardware.

---

## 2. Keputusan architecture

```text
INPUT: raw video / AI clips / audio / images / logo / brief / character sheet
                           |
                           v
          AI AGENT (MASTER ORCHESTRATOR)
     Claude Code  atau  Codex CLI  (pilih satu)
                           |
                  doctor.py → config/machine.json
           (OS, GPU, RAM, encoder, whisper model)
                           |
          +----------------+----------------+
          |                |                |
      FFmpeg/ffprobe   Whisper         Remotion/React
      trim/crop/audio  transcript      motion graphics
      concat/transcode subtitles       brand templates
          |                |                |
          +----------------+----------------+
                           |
                    QC + DRAFT RENDER
                           |
                    HUMAN APPROVAL
                           |
                    FINAL EXPORT
                MP4 + project + QC report
```

**Pembahagian kerja:**
- **AI agent (Claude Code / Codex)**: inspect media, planning, panggil scripts, bina templates, orchestration, testing, reporting. Agent **mesti baca `config/machine.json`** sebelum pilih encoder atau model.
- **FFmpeg + FFprobe**: metadata, cut, crop, scale, concat, encode, normalize audio, silence/black-frame detection.
- **faster-whisper / whisper.cpp / MLX Whisper**: speech-to-text dan timestamp. Engine dipilih ikut hardware (lihat seksyen 5). Subtitle BM tetap perlu proofreading.
- **Remotion**: typography, motion graphics, overlays, data-driven animation, branded scenes. Jalan di Mac dan Windows (guna headless Chrome).
- **QC scripts (Python)**: duration, resolution, aspect ratio, fps, loudness, subtitle timing, missing assets, black frames.
- **DaVinci Resolve (opsyenal)**: ada versi Mac dan Windows.
- **MCP (opsyenal)**: tidak wajib jika agent boleh jalankan FFmpeg terus.

**Prinsip efisiensi:** jangan render semua footage melalui Remotion. FFmpeg untuk operasi biasa, Remotion hanya untuk komposisi grafik. Render preview resolusi rendah dahulu. Stream copy tidak semestinya frame-accurate.

---

## 3. Stack — status cross-platform

| Layer | Pilihan | macOS | Windows | Tindakan |
|---|---|---|---|---|
| Agent | Claude Code | Ya | Ya (perlu Git for Windows) | Sahkan keperluan Windows dalam docs rasmi |
| Agent | Codex CLI | Ya | Semak: sebelum ini WSL disyorkan | Sahkan status native Windows terkini |
| Video | FFmpeg + FFprobe | Ya | Ya | Stable core |
| Motion graphics | Remotion | Ya | Ya | Rujuk docs agent skills rasmi |
| Speech-to-text | faster-whisper | Ya (CPU) | Ya (CPU / NVIDIA CUDA) | Default universal |
| Speech-to-text | whisper.cpp / MLX | Ya (Metal, laju di Apple Silicon) | whisper.cpp sahaja | Opsyenal, ikut benchmark |
| Runtime | Python 3.11+ , Node.js LTS | Ya | Ya | |
| MCP video | `kajisho5/ffmpeg-skill` | ? | ? | Audit dahulu; jangan install secara andaian |
| Extra | herk-edit-kit, kinocut, video-use | ? | ? | Opsyenal, selepas baseline stabil |
| Manual NLE | DaVinci Resolve | Ya | Ya | Opsyenal |

**Rujukan untuk disemak:**
- https://www.remotion.dev/docs/ai/coding-agents
- https://docs.anthropic.com/en/docs/claude-code (keperluan sistem, termasuk Windows)
- https://github.com/openai/codex
- https://github.com/SYSTRAN/faster-whisper
- https://github.com/ggml-org/whisper.cpp
- https://github.com/kajisho5/ffmpeg-skill · https://github.com/nateherkai/herk-edit-kit · https://github.com/KyaniteLabs/kinocut · https://github.com/browser-use/video-use

**Minimum install set:** satu agent + FFmpeg + Node.js + Python + faster-whisper + Remotion. Tambah MCP hanya selepas terbukti memberi nilai.

---

## 4. Installation — pilih ikut OS

### 4.0 Keperluan minimum (kedua-dua OS)

| | Minimum | Disyorkan |
|---|---|---|
| RAM | 8 GB (guna whisper `base`/`small`) | 16 GB atau lebih |
| Storan kosong | 30 GB | 100 GB+ SSD (video cepat penuh) |
| OS | macOS 13+ / Windows 10 22H2+ atau Windows 11 | Terkini |
| GPU | Tidak wajib | Apple Silicon, atau NVIDIA (RTX) untuk Windows |
| Internet | Untuk install dan download model sahaja | |

Pemprosesan video dan transkripsi berlaku **secara lokal**. Footage pelanggan tidak dimuat naik ke mana-mana tanpa izin.

### 4.1 macOS (Apple Silicon atau Intel)

Prasyarat: Homebrew dipasang melalui panduan rasmi https://brew.sh.

```bash
# Cara mudah: jalankan setup script (ia akan tanya pengesahan sebelum install)
bash scripts/setup-mac.sh

# Atau manual:
brew install node ffmpeg python git uv
mkdir -p ~/CMA-AI-Video-Studio && cd ~/CMA-AI-Video-Studio
python3 -m venv .venv
source .venv/bin/activate
pip install faster-whisper
python3 scripts/doctor.py
```

### 4.2 Windows 10/11 (laptop biasa)

Prasyarat: `winget` (App Installer) — sudah ada dalam Windows 11 dan kebanyakan Windows 10 terkini. Buka **PowerShell** (bukan Command Prompt).

```powershell
# Benarkan script tempatan untuk user semasa sahaja (sekali)
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned

# Cara mudah: jalankan setup script (ia akan tanya pengesahan sebelum install)
.\scripts\setup-windows.ps1

# Atau manual (sahkan ID pakej dengan `winget search <nama>` dahulu):
winget install --id OpenJS.NodeJS.LTS -e
winget install --id Gyan.FFmpeg -e
winget install --id Python.Python.3.12 -e
winget install --id Git.Git -e
winget install --id astral-sh.uv -e
# Tutup dan buka semula PowerShell supaya PATH dikemas kini

mkdir $HOME\CMA-AI-Video-Studio; cd $HOME\CMA-AI-Video-Studio
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install faster-whisper
python scripts\doctor.py
```

**Nota Windows penting:**
- Letak projek di path **pendek tanpa space**, contoh `C:\Users\<nama>\CMA-AI-Video-Studio`. Elak OneDrive/Desktop yang di-sync — fail video besar akan cuba di-upload.
- **Windows Defender** mengimbas setiap fail yang ditulis semasa render dan boleh memperlahankan render dengan ketara. Pengguna boleh, atas keputusan sendiri, tambah folder projek sebagai exclusion. Jangan buat secara automatik.
- Pasang **NVIDIA driver terkini** jika ada GPU NVIDIA, supaya `h264_nvenc` dan CUDA berfungsi.
- Laptop Windows: **pasang charger dan set Power Mode = Best performance** semasa render.

### 4.3 Agent (pilih satu)

```bash
# Claude Code — rujuk docs rasmi untuk arahan install semasa bagi OS anda
# Codex CLI
npm install -g @openai/codex
codex login
```

Sahkan arahan rasmi terkini sebelum run. Di Windows, semak sama ada Codex disyorkan native atau melalui WSL.

### 4.4 Remotion (sama untuk kedua-dua OS)

```bash
cd CMA-AI-Video-Studio
# Sahkan syntax create-video mengikut docs semasa
npx create-video@latest
# Sahkan syntax skill installer mengikut docs semasa
npx remotion skills add
npm run dev
```

### 4.5 Sahkan setup — `doctor.py`

Selepas install, **wajib** jalankan:

```bash
python scripts/doctor.py          # Windows
python3 scripts/doctor.py         # macOS
```

Ia akan:
1. Kesan OS, CPU, RAM, GPU (Apple Silicon / NVIDIA / Intel / AMD).
2. Semak `ffmpeg`, `ffprobe`, `node`, `npm`, `git`, `python` ada dalam PATH.
3. **Uji sebenar** setiap hardware encoder dengan encode klip 1 saat (bukan sekadar semak senarai).
4. Pilih encoder dan model whisper yang sesuai.
5. Tulis `config/machine.json` untuk dibaca oleh agent dan scripts.

### 4.6 MCP FFmpeg — JANGAN AUTO-RUN TANPA VERIFIKASI

```bash
# CONTOH SAHAJA — BELUM DISAHKAN bahawa package/entrypoint ini sah
claude mcp add ffmpeg-skill -- npx -y ffmpeg-skill
codex mcp add ffmpeg-skill -- npx -y ffmpeg-skill
```

Audit README, nama pakej sebenar, source, lockfile, install scripts, license dan data exposure dahulu. FFmpeg terus sudah mencukupi untuk Fasa 1.

---

## 5. Hardware tier (diisi automatik oleh `doctor.py`)

| Tier | Contoh device | Encoder final | Encoder draft | Transcription | Jangkaan |
|---|---|---|---|---|---|
| **A — Apple Silicon** | MacBook Air/Pro M1–M4 | `h264_videotoolbox` / `hevc_videotoolbox` | `h264_videotoolbox` | faster-whisper CPU int8 (default); whisper.cpp/MLX jika benchmark lebih baik | Laju, senyap |
| **B — Windows + NVIDIA** | Laptop gaming / RTX | `h264_nvenc` | `h264_nvenc` | faster-whisper **CUDA** float16, model `large-v3` / `medium` | Paling laju untuk transkripsi |
| **C — Windows Intel/AMD iGPU** | Laptop pejabat biasa | `h264_qsv` (Intel) / `h264_amf` (AMD) | sama | faster-whisper CPU int8, model `small` | Sederhana |
| **D — Fallback CPU** | Mana-mana | `libx264 -preset medium` | `libx264 -preset veryfast` | faster-whisper CPU int8, model `base`/`small` | Perlahan tetapi berfungsi |

**Pilihan model whisper ikut RAM (CPU):** < 8 GB → `base`; 8–15 GB → `small`; ≥ 16 GB → `medium`. Dengan NVIDIA ≥ 6 GB VRAM → `large-v3`.

**Peraturan kualiti:** hardware encoder bagus untuk kelajuan, tetapi untuk **final delivery yang kualiti kritikal**, `libx264 -crf 18` boleh dipilih secara manual walaupun lebih perlahan. Rekod pilihan dalam render log.

**Contoh `config/machine.json`:**

```json
{
  "os": "windows",
  "arch": "AMD64",
  "ram_gb": 16,
  "gpu": {"vendor": "nvidia", "name": "NVIDIA GeForce RTX 4060 Laptop GPU", "vram_gb": 8},
  "tier": "B",
  "ffmpeg": {
    "final_encoder": "h264_nvenc",
    "draft_encoder": "h264_nvenc",
    "verified_encoders": ["libx264", "h264_nvenc"]
  },
  "whisper": {"engine": "faster-whisper", "device": "cuda", "compute_type": "float16", "model": "large-v3"},
  "max_parallel_jobs": 2
}
```

---

## 6. Peraturan kod cross-platform (wajib untuk semua scripts)

1. **Semua scripts dalam Python (atau Node)**, bukan bash/PowerShell. Hanya `setup-mac.sh` dan `setup-windows.ps1` yang khusus OS.
2. Guna `pathlib.Path` untuk semua path. Jangan hardcode `/` atau `\`.
3. Panggil FFmpeg dengan **senarai argumen** (`subprocess.run([...])`), bukan string shell. Ini elak masalah quote dan space.
4. Jangan guna `rm`, `cp`, `mv`, `grep`, `sed` dalam pipeline. Guna `shutil`, `pathlib`, `re`.
5. Semua fail teks dalam **UTF-8** (`encoding="utf-8"`) — penting untuk subtitle BM dan nama dengan aksara khas.
6. Subtitle dibakar (burn-in) mesti guna **font yang dibundel dalam `assets/fonts/`**, bukan font sistem, supaya rupa sama di Mac dan Windows.
7. Encoder dan model whisper **dibaca dari `config/machine.json`**, jangan hardcode `h264_videotoolbox` atau `cuda`.
8. Tambah `.gitattributes`:
   ```text
   * text=auto eol=lf
   *.ps1 text eol=crlf
   *.mp4 binary
   *.mov binary
   *.wav binary
   ```
9. Arahan dalam README/SKILL.md tunjukkan **kedua-dua** bentuk (`python3` Mac / `python` Windows), atau guna `uv run` yang sama di kedua-dua OS.

---

## 7. Struktur fail

```text
CMA-AI-Video-Studio/
├── AGENTS.md                 # Arahan untuk Codex
├── CLAUDE.md                 # Arahan untuk Claude Code (boleh rujuk AGENTS.md)
├── .gitattributes
├── .agents/skills/cma-video-editor/SKILL.md
├── .claude/skills/cma-video-editor/SKILL.md   # salinan / symlink untuk Claude Code
├── config/
│   └── machine.json          # dijana oleh doctor.py — JANGAN commit
├── scripts/
│   ├── setup-mac.sh
│   ├── setup-windows.ps1
│   ├── doctor.py
│   ├── probe.py              # ffprobe → JSON
│   ├── transcribe.py         # baca machine.json untuk engine/model
│   ├── cut.py                # trim/concat ikut EDL
│   ├── render.py             # pilih encoder ikut machine.json
│   └── qc.py                 # QC report
├── input/<job-id>/{brief.md, footage/, audio/, images/, brand/, character-sheet/}
├── assets/{fonts/, music/, sfx/, logos/}
├── templates/{ai-film/, talking-head/, ads/, corporate-event/}
├── transcripts/  drafts/  reports/  output/
├── src/                      # Remotion compositions
├── package.json
├── pyproject.toml
└── README.md
```

**Job manifest:**

```json
{
  "job_id": "bijak-ai-promo-001",
  "mode": "ads",
  "language": "ms-MY",
  "duration_target_sec": 30,
  "formats": ["9:16", "1:1", "16:9"],
  "draft_resolution": "540p",
  "final_resolution": "1080p",
  "fps": 30,
  "brand": "Bijak AI",
  "requires_approval": true,
  "preserve_originals": true,
  "encoder_override": null
}
```

`encoder_override` membolehkan pengguna paksa encoder tertentu (contoh `libx264` untuk kualiti maksimum); jika `null`, guna `config/machine.json`.

---

## 8. SKILL.md — bahagian wajib untuk universal

Tambah langkah ini di **awal** setiap workflow dalam `cma-video-editor/SKILL.md`:

```markdown
## Langkah 0 — Kenal pasti mesin
1. Jika `config/machine.json` tiada atau berusia lebih 30 hari, jalankan `scripts/doctor.py`.
2. Baca `config/machine.json`. Guna `ffmpeg.final_encoder`, `ffmpeg.draft_encoder` dan
   tetapan `whisper` daripadanya. Jangan hardcode encoder atau device.
3. Jika `tier` = "D", maklumkan pengguna bahawa render dan transkripsi akan lebih perlahan,
   dan cadangkan draft 540p serta model whisper lebih kecil.
4. Semua path guna format OS semasa; panggil scripts melalui `python` (Windows) atau `python3` (macOS),
   atau `uv run` jika tersedia.
```

---

## 9. Empat workflow utama

*(Sama untuk semua OS.)*

### A. AI-generated video (Kling / Seedance / Veo / Sora)
1. Terima scenes, storyboard dan approved character sheet.
2. **Follow character sheet** — jangan ubah identiti, kostum atau ciri watak tanpa approval.
3. Analisis metadata dan continuity; flag scene bermasalah (fps/resolusi tak sepadan).
4. Susun scenes ikut storyline dan timing.
5. Trim, transition, sound design, muzik berlesen dan logo.
6. Render preview, semak continuity, approve, export final.

### B. Talking-head / rakaman kelas
1. Transcribe dan hasilkan timestamps.
2. Detect silence/filler/retake; **cadangkan** cuts, jangan padam kandungan penting secara automatik.
3. Bina rough cut dan pilih hook.
4. Subtitle BM Malaysia, B-roll, jump cuts, punch-in sederhana.
5. Audio normalize, preview, semak subtitle, approve, final.

### C. Ads / motion graphics
1. Terima brief, produk, sasaran audiens, CTA dan brand kit.
2. Bina variasi hook, script dan storyboard.
3. Remotion template untuk kinetic typography, overlays, logo, CTA.
4. Render pelbagai aspect ratio dengan safe-area checks.
5. Batch variants dengan penamaan fail dan versi untuk A/B testing.

### D. Corporate / event / konvokesyen
1. Import footage dan susun ikut agenda acara.
2. Kenal pasti highlights dan shot terbaik.
3. Lower thirds, nama, logo, intro/outro, muzik.
4. Full-length + highlight jika diminta.
5. Semak ejaan nama, persetujuan penggunaan imej, QC.

---

## 10. Performance & quality optimisations

| Teknik | Implementasi |
|---|---|
| Hardware-aware encoding | Encoder dipilih oleh `doctor.py`, diuji sebenar |
| Transcript-first | Pilih cut berdasarkan ayat, bukan hanya silence |
| Reusable templates | Komponen grafik, CTA dan branding disimpan semula |
| Low-res preview | Draft 540p sebelum final 1080p |
| Smart encoding | Stream copy jika sesuai; re-encode bila perlu |
| Asset caching | Elak render semula elemen tidak berubah |
| Parallel jobs | `max_parallel_jobs` dalam machine.json ikut RAM (8 GB → 1, 16 GB → 2, 32 GB+ → 3) |
| Contact sheet around cuts | Semak frame sebelum/selepas cut untuk flash frames |
| Automated QC | Black/silence detection, loudness, subtitle, dimensions, duration |
| Human approval | Wajib sebelum final untuk kerja pelanggan |

**Elak dakwaan palsu:** tiada jaminan "X kali lebih laju". Ukur dengan benchmark sampel yang sama pada setiap device.

---

## 11. QC acceptance criteria

- Semua footage asal kekal tidak berubah.
- Hak penggunaan muzik/visual jelas.
- Durasi, fps, resolusi dan aspect ratio ikut brief.
- Subtitle tidak terpotong, ejaan BM betul, timing munasabah, font sama seperti template.
- Tiada flash frame, black frame tidak sengaja, audio clipping atau cut janggal.
- Audio sync dan loudness konsisten (sasaran contoh: -14 LUFS untuk social).
- Safe areas TikTok/Reels/Shorts diperiksa.
- Setiap output ada versioning, job manifest, render log (termasuk **encoder dan tier yang digunakan**) dan QC report.
- **Ujian cross-platform:** projek yang sama dirender di Mac dan Windows mesti lulus QC yang sama (durasi ±1 frame, resolusi, loudness ±1 LU).
- Jika QC gagal: jangan label output sebagai final approved.

---

## 12. Pilih device ikut hardware (menggantikan "Mac vs VPS")

| Situasi | Cadangan |
|---|---|
| Ada MacBook Apple Silicon | Guna terus. Tier A. |
| Laptop Windows dengan NVIDIA RTX | Guna terus. Tier B, paling laju untuk transkripsi. |
| Laptop Windows pejabat biasa (Intel/AMD, 8–16 GB) | Boleh guna. Tier C/D. Guna draft 540p, whisper `small`, satu job pada satu masa. |
| Laptop sangat lemah (< 8 GB RAM, HDD) | Boleh untuk projek pendek sahaja. Pertimbang worker lebih kuat. |
| Pasukan dengan beberapa device | Mana-mana device boleh jadi worker; `machine.json` setiap worker beritahu kemampuannya. |

### Hybrid (fasa lanjut)

```text
Telegram / Form / Folder watcher
            |
        VPS controller
     queue + job status
            |
   Worker (Mac ATAU Windows, bila online)
  FFmpeg + Whisper + Remotion + machine.json
            |
    Preview + approval
            |
    Final output + notify
```

Controller boleh hantar job berat (transkripsi panjang) ke worker tier tertinggi yang online. VPS kecil untuk queue dan notifikasi sahaja, bukan render berat.

**Keselamatan:** jangan dedahkan worker secara terbuka; guna authentication, least privilege, signed job requests, backup. Jangan upload video pelanggan ke API luar tanpa persetujuan.

---

## 13. Roadmap implementasi

### Fasa 1 — Minimum viable editor (kedua-dua OS)
- [ ] Jalankan `setup-mac.sh` / `setup-windows.ps1`.
- [ ] Jalankan `doctor.py`, simpan `machine.json`.
- [ ] Bina skeleton projek, AGENTS.md / CLAUDE.md, `.gitattributes`.
- [ ] Test satu video 30 saat: input → draft → QC → output, **di sekurang-kurangnya satu Mac dan satu Windows**.
- [ ] Catat masa dan kegagalan sebenar setiap tier.

### Fasa 2 — Universal skills
- [ ] Bina `cma-video-editor/SKILL.md` dengan Langkah 0 (machine detection).
- [ ] Implement empat modes dan templates.
- [ ] Auto captions dengan font dibundel, contact sheets, batch export.
- [ ] Approval checkpoint dan reporting.

### Fasa 3 — MCP + automation
- [ ] Benchmark FFmpeg direct vs MCP.
- [ ] Audit dan install MCP hanya jika berbaloi.
- [ ] Job queue, folder watcher, Telegram notification.
- [ ] VPS controller + worker Mac/Windows.

---

## 14. Benchmark cadangan (setiap tier)

Guna **sampel yang sama** untuk semua device:

| Ujian | Sampel | Ukur |
|---|---|---|
| Transkripsi | Audio BM Malaysia 5 minit | Masa, Word Error Rate (bandingkan dengan transkrip manual) |
| Rough cut talking-head | Rakaman 10 minit | Masa sehingga draft, bilangan pembetulan manusia |
| Render draft | 60 saat, 540p | Masa render, saiz fail |
| Render final | 60 saat, 1080p | Masa, VMAF/visual check, saiz fail |
| Remotion ads | 3 variasi × 3 aspect ratio | Masa batch render |
| QC | Semua output di atas | Lulus/gagal |

Simpan keputusan dalam `reports/benchmark-<tier>-<tarikh>.json` supaya boleh dibandingkan antara device.

---

## 15. Arahan untuk Claude / agent — audit dahulu

1. Semak ketepatan semua URL, repository, nama pakej (Homebrew **dan** winget), CLI command dan keserasian semasa.
2. Bezakan Claude Code vs Claude Cowork dari segi akses terminal, Skills dan MCP; sahkan sokongan Windows setiap agent.
3. Nilai sama ada `ffmpeg-skill`, Herk Edit Kit, Kinocut dan video-use relevan, redundant, dan cross-platform.
4. Cadangkan minimum install set dan versi dependency yang serasi untuk **kedua-dua OS**.
5. **Minta pengesahan OS dan hardware pengguna**, atau jalankan `doctor.py`, sebelum cadang setting.
6. Semua kod baharu mesti ikut peraturan cross-platform (seksyen 6).
7. Beri exact installation commands hanya selepas mengesahkan docs dan entrypoints.
8. Elak vendor lock-in, API subscription tidak perlu, dan pemprosesan cloud tanpa izin.

---

## 16. Master prompt untuk Claude

```text
Saya mahu bina CMA AI Video Studio berdasarkan Universal Master Plan ini.
Sistem mesti berfungsi di macOS DAN Windows.

Tugas anda:
1. Tanya OS dan hardware saya, atau jalankan scripts/doctor.py dan baca config/machine.json.
2. Audit cadangan (repositories, skills, MCP, arahan install Homebrew/winget). Label VERIFIED,
   UNVERIFIED atau NOT RECOMMENDED.
3. Cadangkan setup paling efisien untuk tier hardware saya.
4. Minimumkan plugins bertindih. Utamakan FFmpeg direct + Remotion + faster-whisper.
5. Hasilkan AGENTS.md/CLAUDE.md, SKILL.md, scripts Python cross-platform, manifest schema,
   templates, QC checklist dan testing plan.
6. Jangan run pemasangan pihak ketiga, destructive commands atau external uploads tanpa approval.
7. Implement bertahap: POC 30 saat → empat editing modes → automation.
8. Gunakan Bahasa Melayu Malaysia untuk penjelasan. Kod dan nama teknikal boleh dalam English.

Sasaran: satu reusable production pipeline yang menghasilkan output sama di Mac dan Windows,
dan boleh diuji secara objektif.
```

---

## 17. Keputusan ringkas

**Recommended core (semua OS):** Claude Code atau Codex CLI + FFmpeg/FFprobe + faster-whisper + Remotion + custom CMA Skill + QC scripts Python + `doctor.py`.  
**Khusus OS:** hanya `setup-mac.sh` / `setup-windows.ps1`, dan encoder/model yang dipilih oleh `doctor.py`.  
**Optional selepas testing:** whisper.cpp/MLX, FFmpeg MCP, third-party editing skills, DaVinci Resolve, Telegram/VPS automation.  
**Prinsip:** satu codebase, keselamatan, repeatability, kualiti dan kelajuan sebenar lebih penting daripada bilangan plugins.
