# Buka assets/player_atlas.png di LibreSprite untuk diedit.
#
# Jalankan dari root repo:
#   powershell -ExecutionPolicy Bypass -File tools/open_player_atlas.ps1

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$atlas = Join-Path $root "assets\player_atlas.png"

$candidates = @()
if ($env:ProgramFiles) { $candidates += (Join-Path $env:ProgramFiles "LibreSprite\libresprite.exe") }
if (${env:ProgramFiles(x86)}) { $candidates += (Join-Path ${env:ProgramFiles(x86)} "LibreSprite\libresprite.exe") }
if ($env:LOCALAPPDATA) { $candidates += (Join-Path $env:LOCALAPPDATA "Programs\LibreSprite\libresprite.exe") }
$candidates = $candidates | Where-Object { Test-Path $_ }

$exe = $candidates | Select-Object -First 1
if (-not $exe) {
    throw "LibreSprite tidak ditemukan. Install dari https://libresprite.github.io/ lalu coba lagi."
}
if (-not (Test-Path $atlas)) {
    throw "Atlas tidak ditemukan: $atlas. Jalankan dulu: python tools/build_player_sprite.py"
}

Start-Process -FilePath $exe -ArgumentList ('"' + $atlas + '"')
Write-Host "LibreSprite dibuka dengan $atlas"
