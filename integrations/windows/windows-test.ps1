# Exercise cmd.exe quoting, distro, Linux entrypoint and exit status, without WSL or elevation.
$ErrorActionPreference = 'Stop'
$dir = Join-Path $env:RUNNER_TEMP ("Hivebot kit & test " + [guid]::NewGuid())
New-Item -ItemType Directory -Path $dir | Out-Null
try {
    Expand-Archive -LiteralPath downloads/Hivebot-Windows-Local.zip -DestinationPath $dir
    $cases = @{'Install-Hivebot'='install'; 'Start-Hivebot'='start'; Preview='preview'; 'Open-Link'='link'
        Doctor='doctor'; Update='update'; Rollback='rollback'; 'Change-Keys'='keys'}
    Copy-Item -LiteralPath Install-Hivebot.cmd -Destination (Join-Path $dir 'RepoInstall.cmd')
    Copy-Item -LiteralPath Start-Hivebot.cmd -Destination (Join-Path $dir 'RepoStart.cmd')
    Copy-Item -LiteralPath Open-Link.cmd -Destination (Join-Path $dir 'RepoLink.cmd')
    $cases['RepoLink']='link'
    $cases['RepoInstall']='install'
    $cases['RepoStart']='start'
    $runs=0
    $env:HIVE_MOCK_PATH = "$dir\."
    $env:HIVE_CALLED = Join-Path $dir 'called.txt'
    @'
@echo off
if not "%~1 %~2 %~3"=="-d Ubuntu-24.04 --cd" exit /b 2
if not "%~4"=="%HIVE_MOCK_PATH%" exit /b 3
if not "%~5 %~6 %~7"=="--exec /bin/bash ./integrations/windows/%HIVE_SCRIPT%" exit /b 4
echo %~8>"%HIVE_CALLED%"
exit /b %HIVE_MOCK_RESULT%
'@ | Set-Content (Join-Path $dir 'fake.cmd') -Encoding Ascii
    foreach ($name in $cases.Keys) {
        $env:HIVE_SCRIPT = if ($name.StartsWith('Repo')) {'checkout.sh'} else {'setup.sh'}
        $entry = Join-Path $dir "$name.cmd"
        $text = [IO.File]::ReadAllText($entry)
        $wsl = '"%SystemRoot%\System32\wsl.exe"'
        if (!$text.Contains($wsl)) { throw "Unexpected command in $name" }
        $text = $text.Replace($wsl, 'call "%~dp0fake.cmd"').Replace('pause','ver >nul')
        [IO.File]::WriteAllText($entry, $text, [Text.Encoding]::ASCII)
        foreach ($code in @(0,1)) {
            $env:HIVE_MOCK_RESULT = "$code"
            & $entry
            if ($LASTEXITCODE -ne $code -or (Get-Content -LiteralPath $env:HIVE_CALLED) -ne $cases[$name]) {
                throw "Wrong arguments or status in $name"
            }
            Remove-Item -LiteralPath $env:HIVE_CALLED
            $runs++
            Write-Output "PASS $name -> $env:HIVE_SCRIPT / status $code"
        }
    }
    if ($runs -ne 22) { throw "Expected 22 launcher cases, got $runs" }
    Write-Output 'PASS 11 Windows launchers x 2 statuses. Mock WSL only.'
    exit 0
} finally {
    Remove-Item -LiteralPath $dir -Force -Recurse
}
