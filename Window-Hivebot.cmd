@echo off
setlocal
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -STA -File "%~dp0integrations\windows\window.ps1"
if errorlevel 1 (
  echo Native window preview unavailable. Check your Windows PowerShell policy.
  pause
  exit /b 1
)
