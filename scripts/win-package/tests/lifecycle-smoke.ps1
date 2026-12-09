# On Windows, quit DS Bot and pass the extracted overlay directory. The test uses a new temp profile.
param([Parameter(Mandatory=$true)][string]$Package)
$ErrorActionPreference = 'Stop'
$Package = (Resolve-Path $Package).Path
$root = Join-Path $env:TEMP ('Hivebot acceptance ' + [guid]::NewGuid())
$profileDir = Join-Path $root 'profiles\ds-bot'
$patch = Join-Path $profileDir 'cordis.patch.yml'
$manifest = Join-Path $profileDir 'package.json'
$record = Join-Path $profileDir '.hivebot-install.json'
Write-Output "Test profile: $root"
New-Item -ItemType Directory -Path $profileDir -Force | Out-Null
[IO.File]::WriteAllText($patch, "# original comment`r`n[]`r`n")
[IO.File]::WriteAllText($manifest, "{`"private`":true,`"dsh`":{`"profile`":{`"bundles`":[`"ds-bot`"]}}}")
$initial = (Get-FileHash $patch).Hash
function Run-Step([string]$script, [string[]]$extra) {
    & powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $Package $script) -DataRoot $root @extra | Out-Host
    if ($LASTEXITCODE -ne 0) { throw "$script failed ($LASTEXITCODE)" }
}
Run-Step 'install.ps1'
$first = Get-Content $record -Raw | ConvertFrom-Json
if ($first.dsBotVersion -ne '0.4.7' -or $first.versionState -ne 'verified') { throw 'Version mismatch' }
Run-Step 'install.ps1'
$again = Get-Content $record -Raw | ConvertFrom-Json
if ($first.pluginDigest -ne $again.pluginDigest -or $first.installedAt -ne $again.installedAt) { throw 'Reinstall changed digest or original time' }
$pkg = Get-Content $manifest -Raw | ConvertFrom-Json
if (@($pkg.dsh.profile.bundles | Where-Object {$_ -eq 'dsh-superagent'}).Count -ne 1) { throw 'Duplicate or missing bundle' }
Run-Step 'uninstall.ps1'
if ((Get-FileHash $patch).Hash -ne $initial) { throw 'Original configuration was not restored byte for byte' }
if ((Test-Path $record) -or (Test-Path (Join-Path $profileDir 'node_modules\dsh-superagent'))) { throw 'Overlay still installed' }
$pkg = Get-Content $manifest -Raw | ConvertFrom-Json
if (($pkg.dsh.profile.bundles -join ',') -ne 'ds-bot') { throw 'Native bundle list changed' }
Write-Output "PASS install, reinstall, uninstall; config SHA256 $initial"
