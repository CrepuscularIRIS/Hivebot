# hivebot-common.ps1 —— install.ps1 与 uninstall.ps1 共用的函数（不要单独运行）。
# 路径一律用 P 拼段（不用写死的反斜杠）：同一份脚本在 Linux 的 pwsh 里也能跑，用来做等价测试。
$ErrorActionPreference = 'Stop'

function Fail([string]$Message, [int]$Code = 1) {
    [Console]::Error.WriteLine('FAIL: ' + $Message)
    exit $Code
}

# 逐段拼路径：P @($a, 'profiles', 'ds-bot')
function P([string[]]$Parts) {
    $r = $Parts[0]
    for ($i = 1; $i -lt $Parts.Count; $i++) { $r = Join-Path $r $Parts[$i] }
    return $r
}

# patch-merge.mjs 的输出里，同一行带多个字段时取一个字段（state=merged entries=4 → merged）
function Get-Token([string]$Text, [string]$Name) {
    foreach ($line in (($Text -replace "`r", '') -split "`n")) {
        foreach ($tok in ($line -split ' ')) {
            if ($tok.StartsWith($Name + '=')) { return $tok.Substring($Name.Length + 1) }
        }
    }
    return ''
}

# 独占一行的字段（statedir=… / unrestored=…，值里可能有空格）
function Get-Field([string]$Text, [string]$Name) {
    foreach ($line in (($Text -replace "`r", '') -split "`n")) {
        if ($line.StartsWith($Name + '=')) { return $line.Substring($Name.Length + 1) }
    }
    return ''
}

function Assert-DsBotNotRunning {
    if (Get-Process -Name 'DS Bot' -ErrorAction SilentlyContinue) {
        Fail 'DS-Bot 正在运行——请先从托盘图标完全退出（Exit），再重跑本脚本。'
    }
}

# DS-Bot 的安装目录（里面有 resources\app）：先看调用方给的，再查「卸载程序」注册表项，最后试默认位置。
function Find-DsBotDir([string]$Hint) {
    $cands = @()
    if ($Hint -ne '') { $cands += $Hint }
    if ($env:OS -eq 'Windows_NT') {
        $keys = @('HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*',
                  'HKLM:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*',
                  'HKLM:\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\*')
        foreach ($key in $keys) {
            $items = @(Get-ItemProperty -Path $key -ErrorAction SilentlyContinue | Where-Object { $_.DisplayName -like 'DS Bot*' })
            foreach ($it in $items) {
                if ($it.InstallLocation) { $cands += $it.InstallLocation }
                if ($it.DisplayIcon) { $cands += (Split-Path -Parent ($it.DisplayIcon -replace ',.*$', '')) }
            }
        }
        if ($env:LOCALAPPDATA) {
            $cands += (P @($env:LOCALAPPDATA, 'Programs', 'DS Bot'))
            $cands += (P @($env:LOCALAPPDATA, 'Programs', 'ds-bot'))
        }
        if ($env:ProgramFiles) { $cands += (P @($env:ProgramFiles, 'DS Bot')) }
    }
    foreach ($c in $cands) {
        if ($null -eq $c -or $c -eq '') { continue }
        if ((Test-Path -LiteralPath (P @($c, 'resources', 'app', 'package.json'))) -or
            ((Test-Path -LiteralPath (P @($c, 'resources', 'app.asar'))) -and (Test-Path -LiteralPath (P @($c, 'DS Bot.exe'))))) {
            return (Resolve-Path -LiteralPath $c).Path
        }
    }
    return $null
}

# 跑 patch-merge.mjs 要有 Node 和 DS-Bot 自带的 yaml 库：
#   -NodeExe 指了可执行文件就用它（目标机自己装了 Node 时的退路，也是 Linux 等价测试的入口）；
#   Windows 优先使用 primary-runtime 自带的 node.exe。旧布局可用 DS Bot.exe 的 Node 模式。
# 找不到时 $script:Runner 留空：调用方只在「现有配置需要合并」时才报错停下，不覆盖任何文件。
# 结果：$script:Runner、$script:RunnerAsNode、$script:DsBotDir、$script:AppDir（传给 patch-merge 的 <app-dir>，找不到 DS-Bot 时是 '-'）
function Resolve-Runner([string]$NodeExe, [string]$InstallDir) {
    $script:Runner = ''
    $script:RunnerAsNode = $false
    $script:NodeOut = ''
    $script:NodeErr = ''
    $script:DsBotDir = Find-DsBotDir $InstallDir
    $script:AppDir = '-'
    if ($null -ne $script:DsBotDir) {
        $unpacked = P @($script:DsBotDir, 'resources', 'app')
        if (Test-Path -LiteralPath (Join-Path $unpacked 'package.json')) { $script:AppDir = $unpacked }
    }
    if ($NodeExe -ne '') {
        if (-not (Test-Path -LiteralPath $NodeExe)) { Fail "参数 -NodeExe 指的文件不存在：$NodeExe" 2 }
        $script:Runner = (Resolve-Path -LiteralPath $NodeExe).Path
    } elseif ($env:OS -eq 'Windows_NT' -and $null -ne $script:DsBotDir) {
        $node = P @($script:DsBotDir, 'resources', 'primary-runtime', 'dependencies', 'node', 'bin', 'node.exe')
        if (Test-Path -LiteralPath $node) { $script:Runner = $node; return }
        $exe = P @($script:DsBotDir, 'DS Bot.exe')
        if (Test-Path -LiteralPath $exe) { $script:Runner = $exe; $script:RunnerAsNode = $true }
    }
}

function Require-Runner([string]$What) {
    if ($script:Runner -ne '') { return }
    $where = ''
    if ($null -ne $script:DsBotDir) { $where = "（找到了 DS-Bot 的安装目录 $($script:DsBotDir)，但没有 DS Bot.exe）" }
    Fail ("需要 DS-Bot 自带的运行环境来$What，没找到$where。" +           '请把 DS-Bot 的安装目录传给 -InstallDir（里面要有 resources\app），或者装了 Node 的话用 -NodeExe 指定 node.exe。什么都没改。') 2
}

# 跑一段 Node，标准输出 / 标准错误进 $script:NodeOut / $script:NodeErr，返回退出码。
# 参数逐个加引号再拼：Start-Process 在 PowerShell 5.1 里不会替你处理带空格的路径。
function Invoke-Node([string[]]$Arguments) {
    if ($script:Runner -eq '') { throw 'Invoke-Node: 没有可用的运行环境（先过 Require-Runner）' }
    $quoted = ($Arguments | ForEach-Object { '"' + $_ + '"' }) -join ' '
    $o = [System.IO.Path]::GetTempFileName()
    $e = [System.IO.Path]::GetTempFileName()
    $prev = $env:ELECTRON_RUN_AS_NODE
    if ($script:RunnerAsNode) { $env:ELECTRON_RUN_AS_NODE = '1' }
    $code = -1
    try {
        $proc = Start-Process -FilePath $script:Runner -ArgumentList $quoted -WorkingDirectory $PSScriptRoot -Wait -PassThru -NoNewWindow -RedirectStandardOutput $o -RedirectStandardError $e
        $code = $proc.ExitCode
        $script:NodeOut = [System.IO.File]::ReadAllText($o)
        $script:NodeErr = [System.IO.File]::ReadAllText($e)
    } finally {
        if ($script:RunnerAsNode) {
            if ($null -eq $prev) { Remove-Item Env:ELECTRON_RUN_AS_NODE -ErrorAction SilentlyContinue }
            else { $env:ELECTRON_RUN_AS_NODE = $prev }
        }
        Remove-Item -LiteralPath $o, $e -Force -ErrorAction SilentlyContinue
    }
    return $code
}

# 一个目录的内容摘要（相对路径 + 每个文件的 sha256，再整体哈希，取前 16 位）：判断「已装的插件文件还是不是这份 overlay」
function Get-TreeDigest([string]$Dir) {
    if (-not (Test-Path -LiteralPath $Dir)) { return '' }
    $root = (Get-Item -LiteralPath $Dir).FullName.TrimEnd('\', '/')
    $lines = @(Get-ChildItem -LiteralPath $Dir -Recurse -File -Force | ForEach-Object {
        $_.FullName.Substring($root.Length).Replace('\', '/') + '  ' + (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash
    } | Sort-Object)
    $sha = [System.Security.Cryptography.SHA256]::Create()
    $hex = ([System.BitConverter]::ToString($sha.ComputeHash([System.Text.Encoding]::UTF8.GetBytes(($lines -join "`n")))) -replace '-', '')
    $sha.Dispose()
    return $hex.Substring(0, 16).ToLowerInvariant()
}

# ---- 版本门槛与安装记录（2026-12-08，已知缺陷 K-032）：与 Linux 安装器（scripts/dsbot-provision/）同一套语义 ----
# 验证过的 DS-Bot 版本清单：增强包根目录的 verified-versions.txt（打包时带过来的同一份文件，每行一个，# 开头是注释）。
$script:VerifiedFile = P @($PSScriptRoot, 'verified-versions.txt')
function Get-VerifiedList {
    if (-not (Test-Path -LiteralPath $script:VerifiedFile)) { return @() }
    return @(Get-Content -LiteralPath $script:VerifiedFile -Encoding UTF8 | ForEach-Object { $_.Trim() } | Where-Object { $_ -ne '' -and -not $_.StartsWith('#') })
}

# DS-Bot 的版本：<安装目录>\resources\app\package.json 顶层的 version（文件里 "version" 只出现这一次）。读不到回空串。
function Get-AppVersion([string]$Dir) {
    if (!$Dir) { return '' }
    $pkg = P @($Dir, 'resources', 'app', 'package.json')
    if (-not (Test-Path -LiteralPath $pkg)) {
        $exe = P @($Dir, 'DS Bot.exe')
        if (Test-Path -LiteralPath $exe) { return (Get-Item -LiteralPath $exe).VersionInfo.FileVersion }
        return ''
    }
    $m = [regex]::Match([System.IO.File]::ReadAllText($pkg), '"version"\s*:\s*"([^"]*)"')
    if ($m.Success) { return $m.Groups[1].Value }
    return ''
}

# Assert-DsBotVersion <版本> <是否放行>：验证过回 'verified'；没验证过且放行回 'unverified'；没验证过又没放行就退出 2——
# 调用方把它放在动任何文件之前，所以走到退出那一步时数据目录原样。
function Assert-DsBotVersion([string]$Version, [bool]$AllowUnverified) {
    $list = @(Get-VerifiedList)
    $shown = '（读不到清单）'
    if ($list.Count -gt 0) { $shown = ($list -join '、') }
    if ($Version -eq '') {
        Write-Host '  version: 没读到 DS-Bot 的版本（没找到 DS-Bot 的安装目录；带 -InstallDir 可以核对）——这次不核对'
        return 'unknown'
    }
    if ($list -contains $Version) {
        Write-Host "  version: DS-Bot $Version（验证过）"
        return 'verified'
    }
    if ($AllowUnverified) {
        Write-Host "  version: DS-Bot $Version（没验证过；-AllowUnverified 放行——装完先试着用，不对就换回验证过的版本）"
        return 'unverified'
    }
    [Console]::Error.WriteLine("FAIL: DS-Bot $Version 还没验证过（验证过：$shown）——什么都没动。")
    [Console]::Error.WriteLine('  -> 想继续试：加 -AllowUnverified 重跑；装完先试着用，不对就换回验证过的版本。')
    [Console]::Error.WriteLine('  -> 想稳妥：换用验证过的 DS-Bot（下载地址和核对命令见同目录 README.md）。')
    exit 2
}

# Write-InstallRecord <profile 目录> <版本> <状态> <插件摘要> <来源>：装的时候 DS-Bot 是哪个版本。
# 键与 Linux 的 install-record.mjs 一致；第一次装的时间沿用旧记录里的。写不成只警告——到这一步东西都已经装好了。
function Write-InstallRecord([string]$ProfileDir, [string]$Version, [string]$State, [string]$Digest, [string]$Source) {
    $path = P @($ProfileDir, '.hivebot-install.json')
    $tmp = $path + '.hivebot-tmp'
    $first = ''
    if (Test-Path -LiteralPath $path) {
        try {
            $old = [System.IO.File]::ReadAllText($path) | ConvertFrom-Json
            if ($old.installedAt) { $first = [string]$old.installedAt }
        } catch { }
    }
    $now = (Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ')
    $installedAt = $now
    if ($first -ne '') { $installedAt = $first }
    $platform = 'other'
    if ($env:OS -eq 'Windows_NT') { $platform = 'windows' }
    $record = [ordered]@{
        dsBotVersion = $Version; versionState = $State
        installedAt = $installedAt; updatedAt = $now
        pluginDigest = $Digest; source = $Source; platform = $platform
    }
    try {
        [System.IO.File]::WriteAllText($tmp, (($record | ConvertTo-Json) + "`n"))
        Move-Item -LiteralPath $tmp -Destination $path -Force
        Write-Host "  record:  wrote $path"
    } catch {
        Remove-Item -LiteralPath $tmp -Force -ErrorAction SilentlyContinue
        [Console]::Error.WriteLine("  record:  WARN 没写成 $path（不影响安装）")
    }
}
