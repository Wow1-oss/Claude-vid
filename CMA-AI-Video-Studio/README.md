# CMA AI Video Studio — Mula Di Sini

Sistem editing video berasaskan AI yang jalan di **MacBook** dan **laptop Windows**.
Ikut 4 langkah di bawah. Masa setup lebih kurang 15–30 minit (bergantung pada internet).

---

## Sebelum mula — semak laptop anda

- **RAM:** minimum 8 GB (16 GB lebih baik)
- **Storan kosong:** minimum 30 GB
- **OS:** macOS 13 ke atas, atau Windows 10/11
- **Internet:** perlu semasa setup sahaja

Laptop tanpa GPU khas pun boleh guna, cuma render dan transkripsi akan lebih perlahan.

---

## Langkah 1 — Letak folder di tempat yang betul

Extract zip ini, kemudian pindahkan folder `CMA-AI-Video-Studio` ke:

- **Mac:** folder Home anda → `/Users/<nama>/CMA-AI-Video-Studio`
- **Windows:** `C:\Users\<nama>\CMA-AI-Video-Studio`

⚠️ **Jangan** letak dalam OneDrive, Desktop yang di-sync, atau folder yang namanya ada space.

---

## Langkah 2 — Jalankan setup

### 🍎 Mac

1. Pasang **Homebrew** dahulu jika belum ada: https://brew.sh (ikut arahan di laman itu).
2. Buka aplikasi **Terminal**.
3. Taip arahan ini, tekan Enter selepas setiap baris:

   ```bash
   cd ~/CMA-AI-Video-Studio
   bash scripts/setup-mac.sh
   ```

4. Bila ditanya `Teruskan? (y/N)`, taip `y` dan Enter.

### 🪟 Windows

1. Tekan butang **Start**, taip `PowerShell`, buka **Windows PowerShell** (bukan Command Prompt).
2. Taip arahan ini, tekan Enter selepas setiap baris:

   ```powershell
   Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
   cd $HOME\CMA-AI-Video-Studio
   .\scripts\setup-windows.ps1
   ```

   Baris pertama hanya perlu sekali. Jika ditanya, taip `Y`.
3. Bila ditanya `Teruskan? (y/N)`, taip `y` dan Enter.
4. Jika `winget` minta anda terima terma pakej, baca dan terima jika setuju.
5. Jika skrip gagal kerana tool "tidak dijumpai" selepas install, **tutup PowerShell, buka semula**, dan jalankan langkah 2 sekali lagi.

---

## Langkah 3 — Semak keputusan

Di hujung setup, anda akan nampak laporan **Doctor** seperti ini:

```text
Tier          : B
Final encoder : h264_nvenc
Whisper       : faster-whisper / cuda / float16 / model large-v3
Status: SEDIA
```

- **`Status: SEDIA`** → setup berjaya. Teruskan ke Langkah 4.
- **`BELUM SEDIA`** → baca senarai yang bertanda `--` dan bahagian **Amaran**, pasang yang tiada, kemudian semak semula:
  - Mac: `python3 scripts/doctor.py`
  - Windows: `python scripts\doctor.py`

**Maksud Tier:**

| Tier | Laptop anda | Kelajuan |
|---|---|---|
| A | Mac Apple Silicon (M1–M4) | Laju |
| B | Windows + GPU NVIDIA | Paling laju untuk transkripsi |
| C | Windows biasa (Intel/AMD) | Sederhana |
| D | Tanpa hardware encoder | Perlahan, tapi berfungsi |

---

## Langkah 4 — Pasang AI agent dan mula guna

1. Pasang **satu** AI agent, ikut panduan rasmi:
   - Claude Code: https://docs.anthropic.com/en/docs/claude-code
   - atau Codex CLI: https://github.com/openai/codex
2. Buka agent di dalam folder `CMA-AI-Video-Studio`.
3. Buka fail `CMA_AI_Video_Studio_Universal_Plan.md`, salin **Master Prompt** dalam **seksyen 16**, dan tampal kepada agent.
4. Agent akan bantu siapkan Remotion, skills dan templates secara berperingkat, dan akan minta kebenaran anda sebelum install apa-apa.

---

## Setiap kali guna semula

Aktifkan Python environment dahulu:

- **Mac:** `source .venv/bin/activate`
- **Windows:** `.\.venv\Scripts\Activate.ps1`

---

## Masalah biasa

| Masalah | Penyelesaian |
|---|---|
| Windows: "running scripts is disabled" | Jalankan `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| Windows: `winget` tidak dijumpai | Pasang **App Installer** dari Microsoft Store |
| Windows: `python` buka Microsoft Store | Tutup & buka semula PowerShell selepas setup; atau guna `py` |
| Mac: `brew: command not found` | Pasang Homebrew dari https://brew.sh |
| Render sangat perlahan (Windows) | Pasang charger, set Power Mode = *Best performance* |
| Storan hampir penuh | Kosongkan sekurang-kurangnya 30 GB |

---

## Isi pakej ini

```text
CMA-AI-Video-Studio/
├── README.md                              ← fail ini
├── CMA_AI_Video_Studio_Universal_Plan.md  ← pelan penuh (untuk agent AI)
└── scripts/
    ├── setup-mac.sh                       ← setup Mac
    ├── setup-windows.ps1                  ← setup Windows
    └── doctor.py                          ← semak laptop & pilih setting
```

**Privasi:** semua video diproses di laptop anda sendiri. Tiada footage dimuat naik ke internet tanpa kebenaran anda.
