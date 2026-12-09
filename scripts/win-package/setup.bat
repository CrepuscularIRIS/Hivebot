@echo off
setlocal
pushd "%~dp0" || exit /b 1
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File ".\setup.ps1" %*
set "rc=%errorlevel%"
popd
if not defined HIVEBOT_NO_PAUSE pause
exit /b %rc%
