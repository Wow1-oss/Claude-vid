# CMA AI Video Studio — setup untuk Windows 10/11
# Jalankan dari folder projek dalam PowerShell:
#   Set-ExecutionPolicy -Scope CurrentUser RemoteSigned   (sekali sahaja)
#   .\scripts\setup-windows.ps1
# Script ini akan minta pengesahan sebelum install. winget akan papar terma pakej untuk anda terima sendiri.

$ErrorActionPreference = "Stop"
$ProjectRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
Set-Location $ProjectRoot

Write-Host "=== CMA AI Video Studio - Setup Windows ===" -ForegroundColor Cyan
Write-Host "Folder projek: $ProjectRoot"
Write-Host "Windows      : $([System.Environment]::OSVersion.VersionString) ($env:PROCESSOR_ARCHITECTURE)"
Write-Host ""

# Amaran path
if ($ProjectRoot.Path -match " ") {
    Write-Warning "Path projek mengandungi space. Disyorkan path pendek, contoh C:\Users\<nama>\CMA-AI-Video-Studio"
}
if ($ProjectRoot.Path -match "OneDrive") {
    Write-Warning "Projek berada dalam OneDrive. Fail video besar akan di-sync. Disyorkan pindah keluar dari OneDrive."
}

if (-not (Get-Command winget -ErrorAction SilentlyContinue)) {
    Write-Host "winget tiada. Pasang 'App Installer' dari Microsoft Store, kemudian jalankan semula." -ForegroundColor Red
    exit 1
}

# ID pakej winget — sahkan dengan `winget search <nama>` jika ada perubahan
$Packages = @(
    @{ Id = "OpenJS.NodeJS.LTS";  Cmd = "node"   },
    @{ Id = "Gyan.FFmpeg";        Cmd = "ffmpeg" },
    @{ Id = "Python.Python.3.12"; Cmd = "python" },
    @{ Id = "Git.Git";            Cmd = "git"    },
    @{ Id = "astral-sh.uv";       Cmd = "uv"     }
)

Write-Host "Pakej winget yang akan dipasang (jika belum ada):"
$Packages | ForEach-Object { Write-Host "  - $($_.Id)" }
$ans = Read-Host "Teruskan? (y/N)"
if ($ans -notmatch '^[Yy]$') { Write-Host "Dibatalkan."; exit 0 }

foreach ($p in $Packages) {
    $existing = Get-Command $p.Cmd -ErrorAction SilentlyContinue
    # 'python' boleh jadi alias Microsoft Store yang kosong; anggap tiada jika di WindowsApps
    if ($existing -and $existing.Source -notmatch "WindowsApps") {
        Write-Host "  sudah ada: $($p.Cmd)"
    } else {
        winget install --id $p.Id --exact --source winget
    }
}

# Muat semula PATH dalam sesi ini supaya tools baharu dikenali
$env:Path = [System.Environment]::GetEnvironmentVariable("Path", "Machine") + ";" +
            [System.Environment]::GetEnvironmentVariable("Path", "User")

Write-Host ""
Write-Host "Mencipta struktur folder..."
$Dirs = @("input","output","drafts","assets\fonts","assets\music","assets\sfx","assets\logos",
          "transcripts","templates\ai-film","templates\talking-head","templates\ads",
          "templates\corporate-event","reports","config")
foreach ($d in $Dirs) { New-Item -ItemType Directory -Force -Path $d | Out-Null }

if (-not (Test-Path ".gitattributes")) {
    @(
        "* text=auto eol=lf",
        "*.ps1 text eol=crlf",
        "*.mp4 binary",
        "*.mov binary",
        "*.wav binary",
        "*.mp3 binary"
    ) | Set-Content -Encoding utf8 ".gitattributes"
}

Write-Host ""
Write-Host "Menyediakan Python venv + faster-whisper..."
$py = if (Get-Command py -ErrorAction SilentlyContinue) { "py" } else { "python" }
if (-not (Test-Path ".venv")) {
    if ($py -eq "py") { & py -3 -m venv .venv } else { & python -m venv .venv }
}
& .\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install faster-whisper

if (Get-Command nvidia-smi -ErrorAction SilentlyContinue) {
    Write-Host ""
    Write-Host "GPU NVIDIA dikesan. Untuk transkripsi CUDA, faster-whisper perlukan cuBLAS + cuDNN." -ForegroundColor Yellow
    Write-Host "Rujuk README faster-whisper (bahagian GPU) untuk versi yang serasi sebelum memasangnya."
}

Write-Host ""
Write-Host "Menjalankan doctor..."
python scripts\doctor.py

Write-Host ""
Write-Host "Langkah seterusnya (manual - sahkan dengan docs rasmi dahulu):" -ForegroundColor Cyan
Write-Host "  1. Pasang agent: Claude Code atau Codex CLI (semak sokongan Windows terkini)."
Write-Host "  2. Remotion:  npx create-video@latest   kemudian   npx remotion skills add"
Write-Host "  3. Setiap kali buka PowerShell baharu:  .\.venv\Scripts\Activate.ps1"
Write-Host "  4. (Pilihan anda sendiri) Tambah folder projek sebagai exclusion Windows Defender untuk render lebih laju."
