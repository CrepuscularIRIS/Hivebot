@echo off
setlocal
title Hivebot - install
echo Hivebot / Windows 11 x64 / Ubuntu-24.04 / WSL2 + WSLg
echo Keep this window open. First build may take a while.
"%SystemRoot%\System32\wsl.exe" -d Ubuntu-24.04 --cd "%~dp0." --exec /bin/bash ./integrations/windows/checkout.sh install
if not "%ERRORLEVEL%"=="0" goto failed
if not "install"=="start" pause
exit /b 0
:failed
echo Setup or launch stopped. See the first error above.
echo Missing WSL? In Administrator PowerShell: wsl --install -d Ubuntu-24.04
echo Restart if requested, complete Ubuntu's first login, then retry.
pause
exit /b 1
