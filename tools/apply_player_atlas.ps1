# Terapkan hasil editan sprite pemain ke game.
#
# Sumber yang dipakai dipilih otomatis:
#   - assets/player_atlas.png (satu lembar 128x32), atau
#   - assets/player_atlas1..8.png (satu file per frame) bila salah satunya
#     lebih baru dari atlas.
# Setelah build, player_atlas1..8.png selalu disegarkan dari atlas supaya
# kedua cara edit tetap sinkron.
#
# Pakai dari root repo:
#   powershell -ExecutionPolicy Bypass -File tools/apply_player_atlas.ps1
# atau klik dua kali tools/apply_player_atlas.cmd

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    throw "Python tidak ditemukan di PATH."
}
if (-not (Get-Command wasm-pack -ErrorAction SilentlyContinue)) {
    throw "wasm-pack tidak ditemukan di PATH. Jalankan: cargo install wasm-pack"
}

$atlas = Join-Path $root "assets\player_atlas.png"
$framePaths = 1..8 | ForEach-Object { Join-Path $root "assets\player_atlas$_.png" }
$allFrames = ($framePaths | Where-Object { Test-Path $_ }).Count -eq 8

$atlasTime = if (Test-Path $atlas) { (Get-Item $atlas).LastWriteTime } else { [datetime]::MinValue }
$newestFrame = if ($allFrames) {
    (Get-Item $framePaths | Measure-Object -Property LastWriteTime -Maximum).Maximum
} else {
    [datetime]::MinValue
}

if ($allFrames -and $newestFrame -gt $atlasTime) {
    Write-Host "[1/2] Frame player_atlas1..8.png lebih baru; menggabungkan 8 frame ..."
    python tools/build_player_sprite.py --from-frames assets --atlas assets/player_atlas.png
} else {
    Write-Host "[1/2] Membuat player_sprite.bin dari assets/player_atlas.png ..."
    python tools/build_player_sprite.py --from-atlas --src assets/player_atlas.png
}
if ($LASTEXITCODE -ne 0) { throw "Gagal membuat player_sprite.bin." }

Write-Host "[2/2] Menyegarkan player_atlas1..8.png dan build ulang WebAssembly ..."
python tools/build_player_sprite.py --from-atlas --src assets/player_atlas.png --split assets | Out-Null
if ($LASTEXITCODE -ne 0) { throw "Gagal menyegarkan file frame." }

# Tandai atlas sebagai file terbaru supaya run berikutnya memakai atlas,
# kecuali kamu memang mengedit salah satu file frame setelah ini.
(Get-Item $atlas).LastWriteTime = Get-Date

Push-Location game_wasm
try {
    wasm-pack build --target web --out-dir ../public/pkg
    if ($LASTEXITCODE -ne 0) { throw "Gagal build WASM." }
} finally {
    Pop-Location
}

Write-Host ""
Write-Host "Selesai. Refresh game di browser dengan Ctrl+F5." -ForegroundColor Green
