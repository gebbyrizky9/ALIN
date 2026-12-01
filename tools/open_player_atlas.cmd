@echo off
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0open_player_atlas.ps1"
if errorlevel 1 pause
