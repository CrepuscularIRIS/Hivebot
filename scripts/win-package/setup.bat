@echo off
rem setup.bat - one-click: official DS-Bot installer + DSH SuperAgent overlay for DS-Bot 0.4.7
rem (Chinese instructions: see README.md. English prompts kept for cmd encoding safety.)
setlocal
echo ============================================
echo  DS-Bot 0.4.7 + DSH SuperAgent - one-click setup
echo ============================================
echo.

if not exist "DS-Bot-0.4.7-win-x64.exe" ( echo [ERROR] DS-Bot-0.4.7-win-x64.exe not found - run this file from the unzipped folder & goto :fail )
if not exist "install.ps1" ( echo [ERROR] install.ps1 not found - run this file from the unzipped folder & goto :fail )

set "APIKEY="
set /p APIKEY=LiteLLM ApiKey (press Enter to keep the saved one): 
if "%APIKEY%"=="" set "APIKEY=%DSH_LITELLM_API_KEY%"

echo.
echo [1/2] Running the official DS-Bot installer (follow the wizard)...
"DS-Bot-0.4.7-win-x64.exe"
if errorlevel 1 ( echo [ERROR] official installer failed & goto :fail )

echo.
echo If DS-Bot auto-started, fully QUIT it now (tray icon - Exit),
echo then press any key to continue . . .
pause >nul

echo.
echo [2/2] Installing the DSH SuperAgent overlay...
powershell -NoProfile -ExecutionPolicy Bypass -File install.ps1 -ApiKey "%APIKEY%"
if errorlevel 1 ( goto :fail )

echo.
echo DONE. Start DS-Bot, then pick your LiteLLM model for Chief (group "LiteLLM (local)").
echo To undo: run uninstall.ps1 in this folder.
pause
exit /b 0

:fail
echo Setup FAILED. Fix the error above and re-run setup.bat (safe to retry).
pause
exit /b 1
