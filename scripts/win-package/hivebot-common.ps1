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
        if (Test-Path -LiteralPath (P @($c, 'resources', 'app', 'package.json'))) {
            return (Resolve-Path -LiteralPath $c).Path
        }
    }
    return $null
}

# 跑 patch-merge.mjs 要有 Node 和 DS-Bot 自带的 yaml 库：
#   -NodeExe 指了可执行文件就用它（目标机自己装了 Node 时的退路，也是 Linux 等价测试的入口）；
#   否则在 Windows 上用 DS Bot.exe——设 ELECTRON_RUN_AS_NODE=1 它就是 Node（DS-Bot 自己也是这样跑引擎的）。
# 找不到时 $script:Runner 留空：调用方只在「现有配置需要合并」时才报错停下，不覆盖任何文件。
# 结果：$script:Runner、$script:RunnerAsNode、$script:DsBotDir、$script:AppDir（传给 patch-merge 的 <app-dir>，找不到 DS-Bot 时是 '-'）
function Resolve-Runner([string]$NodeExe, [string]$InstallDir) {
    $script:Runner = ''
    $script:RunnerAsNode = $false
    $script:NodeOut = ''
    $script:NodeErr = ''
    $script:DsBotDir = Find-DsBotDir $InstallDir
    $script:AppDir = '-'
    if ($null -ne $script:DsBotDir) { $script:AppDir = P @($script:DsBotDir, 'resources', 'app') }
    if ($NodeExe -ne '') {
        if (-not (Test-Path -LiteralPath $NodeExe)) { Fail "参数 -NodeExe 指的文件不存在：$NodeExe" 2 }
        $script:Runner = (Resolve-Path -LiteralPath $NodeExe).Path
    } elseif ($env:OS -eq 'Windows_NT' -and $null -ne $script:DsBotDir) {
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
