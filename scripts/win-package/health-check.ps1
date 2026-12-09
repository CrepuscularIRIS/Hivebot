[CmdletBinding()]
param([string]$DataRoot = (Join-Path $env:USERPROFILE '.ds-bot'), [string]$InstallDir = '')
. (Join-Path $PSScriptRoot 'hivebot-common.ps1')

$record = Join-Path $DataRoot 'profiles\ds-bot\.hivebot-install.json'
if (!(Test-Path -LiteralPath $record)) { Fail '未找到 Hivebot 安装记录。请核对数据目录并运行 setup.bat。' }
$meta = Get-Content -Raw -Encoding UTF8 -LiteralPath $record | ConvertFrom-Json
$dir = Find-DsBotDir $InstallDir
$current = Get-AppVersion $dir
if (!$current -or $current -ne $meta.dsBotVersion) {
    Fail "磁盘上的 DS-Bot 版本 '$current' 与接入记录 '$($meta.dsBotVersion)' 不符或无法读取。请核对安装目录和自动更新状态。"
}
Write-Host "安装基座 $($meta.dsBotVersion)，插件摘要 $($meta.pluginDigest)"
$portFile = Join-Path $env:APPDATA 'DS Bot\host-port.json'
if (!(Test-Path -LiteralPath $portFile)) { Fail '没有引擎端口记录。请先启动 DS-Bot 并进入 Chief 页面。' }
$portNumber = [int]((Get-Content -LiteralPath $portFile -Raw -Encoding UTF8 | ConvertFrom-Json).port)
if ($portNumber -lt 1 -or $portNumber -gt 65535) { Fail '引擎端口记录无效。请完全退出并重新打开 DS-Bot。' }
try {
    $state = Invoke-RestMethod -Uri "http://127.0.0.1:$portNumber/orchestrator/api/state" -Headers @{'x-orchestrator-request'='1'} -TimeoutSec 8
} catch { Fail '插件状态接口无法访问。请确认 DS-Bot 已启动；若重开仍失败，退出后重跑 setup.bat。' }
$master = $state.permissions.sessions | Where-Object { $_.role -eq 'master' -and $_.sessionId -eq $state.masterId } | Select-Object -First 1
if ($state.health.runtime.state -ne 'ready' -or !$state.masterId -or !$master) { Fail '插件尚未绑定 Chief。请选择模型，等 Chief 开场后重试。' }
Write-Host "Chief 权限 $($master.sandbox) / $($master.approval)"
if ($master.sandbox -ne $state.permissions.default.sandbox -or $master.approval -ne $state.permissions.default.approval -or $master.sandbox -ne 'workspace-write' -or $master.approval -ne 'ask') {
    Fail 'Chief 当前权限与验收基线 workspace-write / ask 不符。请核对 profile 和原生审批设置。'
}
Write-Host 'RESULT: SuperAgent ready'
