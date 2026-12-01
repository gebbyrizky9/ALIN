# Jalankan Vector Valley: build WASM bila perlu, nyalakan server SQLite,
# lalu buka http://127.0.0.1:3000 di browser.
#
# Pakai dari root repo:
#   powershell -ExecutionPolicy Bypass -File tools/run_game.ps1
# atau klik dua kali tools/run_game.cmd

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

if (Get-NetTCPConnection -LocalPort 3000 -State Listen -ErrorAction SilentlyContinue) {
    Write-Host "Server sudah jalan di http://127.0.0.1:3000 - membuka browser." -ForegroundColor Yellow
    Start-Process "http://127.0.0.1:3000"
    exit 0
}

$pkg = Join-Path $root "public\pkg\game_wasm_bg.wasm"
$src = Join-Path $root "game_wasm\src"
$needBuild = $true
if (Test-Path $pkg) {
    $newest = Get-ChildItem $src -Recurse -File -Include *.rs, *.bin |
        Sort-Object LastWriteTime -Descending | Select-Object -First 1
    $needBuild = $newest.LastWriteTime -gt (Get-Item $pkg).LastWriteTime
}

if ($needBuild) {
    Write-Host "[1/2] Build WASM ke public/pkg ..." -ForegroundColor Cyan
    Push-Location (Join-Path $root "game_wasm")
    try {
        wasm-pack build --target web --out-dir ../public/pkg
        if ($LASTEXITCODE -ne 0) { throw "Build WASM gagal." }
    } finally {
        Pop-Location
    }
} else {
    Write-Host "[1/2] WASM sudah terbaru, build dilewati." -ForegroundColor DarkGray
}

Write-Host "[2/2] Menjalankan server di http://127.0.0.1:3000 (Ctrl+C untuk stop)" -ForegroundColor Cyan

# Buka browser begitu server benar-benar siap menerima koneksi.
Start-Job -ScriptBlock {
    for ($i = 0; $i -lt 120; $i++) {
        Start-Sleep -Milliseconds 500
        if (Get-NetTCPConnection -LocalPort 3000 -State Listen -ErrorAction SilentlyContinue) {
            Start-Process "http://127.0.0.1:3000"
            break
        }
    }
} | Out-Null

Push-Location (Join-Path $root "server")
try {
    cargo run
} finally {
    Pop-Location
}
