@echo off
setlocal
cd /d "%~dp0"
set "pyexe=py"
where py.exe >nul 2>&1
if errorlevel 1 set "pyexe=python"
echo Hivebot Native - Windows x64 - DS Bot 0.4.15
echo [I] Install / repair CU  [S] Start     [P] Preview
echo [T] Use existing team  [D] CU + models    [R] Rollback
echo [G] Set up or select Hive Lab - Pstack    [C] Test CU window
echo [V] Test optional WSL2 isolated desktops
echo [B] Bot practice window (no automatic click)    [Q] Quit
choice /c ISPTDRGCVBQ /n /m "Choose: "
if errorlevel 11 exit /b 0
if errorlevel 10 (set "action=practice") else if errorlevel 9 (set "action=verify-desks") else if errorlevel 8 (set "action=test-window") else if errorlevel 7 (set "action=project") else if errorlevel 6 (set "action=rollback") else if errorlevel 5 (set "action=doctor") else if errorlevel 4 (set "action=team") else if errorlevel 3 (set "action=preview") else if errorlevel 2 (set "action=start") else (set "action=install")
"%pyexe%" -X utf8 -IB "integrations\windows-native\native.py" %action%
if errorlevel 1 (
  echo Check Python 3.11+, Node.js 24 x64, Git and the message above.
  pause
  exit /b 1
)
if /i "%action%"=="start" exit /b 0
if /i "%action%"=="preview" exit /b 0
pause
