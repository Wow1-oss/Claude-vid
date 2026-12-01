#!/usr/bin/env bash
# CMA AI Video Studio — setup untuk macOS (Apple Silicon / Intel)
# Jalankan dari folder projek:  bash scripts/setup-mac.sh
# Script ini TIDAK memasang Homebrew secara automatik dan akan minta pengesahan sebelum install.
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$PROJECT_ROOT"

echo "=== CMA AI Video Studio — Setup macOS ==="
echo "Folder projek: $PROJECT_ROOT"
echo "Mesin       : $(uname -m), macOS $(sw_vers -productVersion)"
echo

if ! command -v brew >/dev/null 2>&1; then
  echo "Homebrew tiada. Pasang dahulu mengikut panduan rasmi: https://brew.sh"
  echo "Kemudian jalankan script ini semula."
  exit 1
fi

PACKAGES=(node ffmpeg python git uv)
echo "Pakej Homebrew yang akan dipasang (jika belum ada): ${PACKAGES[*]}"
read -r -p "Teruskan? (y/N) " ans
[[ "$ans" =~ ^[Yy]$ ]] || { echo "Dibatalkan."; exit 0; }

for p in "${PACKAGES[@]}"; do
  if brew list --formula "$p" >/dev/null 2>&1; then
    echo "  sudah ada: $p"
  else
    brew install "$p"
  fi
done

echo
echo "Mencipta struktur folder..."
mkdir -p input output drafts assets/fonts assets/music assets/sfx assets/logos \
         transcripts templates/ai-film templates/talking-head templates/ads templates/corporate-event \
         reports config

if [[ ! -f .gitattributes ]]; then
  cat > .gitattributes <<'EOF'
* text=auto eol=lf
*.ps1 text eol=crlf
*.mp4 binary
*.mov binary
*.wav binary
*.mp3 binary
EOF
fi

echo
echo "Menyediakan Python venv + faster-whisper..."
if [[ ! -d .venv ]]; then
  python3 -m venv .venv
fi
# shellcheck disable=SC1091
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install faster-whisper

echo
echo "Menjalankan doctor..."
python scripts/doctor.py || true

cat <<'EOF'

Langkah seterusnya (manual — sahkan dengan docs rasmi dahulu):
  1. Pasang agent: Claude Code atau Codex CLI.
  2. Remotion:   npx create-video@latest   kemudian   npx remotion skills add
  3. Setiap kali buka terminal baharu:   source .venv/bin/activate
EOF
