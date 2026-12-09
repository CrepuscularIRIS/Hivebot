# uninstall.ps1 —— 撤销 install.ps1 做的接入（语义与 Linux 的 scripts/dsbot-provision/uninstall.sh 相同）。
# 只动安装器写过的东西：
#   profile\cordis.patch.yml      只摘安装器写的键；接入前就有的值按备份放回；接入后你在 DS-Bot 设置界面里改的其它条目照留
#   profile\package.json           去掉 dsh.profile.bundles 里的 dsh-superagent
#   profile\node_modules\dsh-superagent、接入前的备份 cordis.patch.yml.pre-hivebot、安装记录 profile\.hivebot-install.json
#   可选：SuperAgent 状态目录（-PurgeState）、用户环境变量 DSH_LITELLM_API_KEY（-PurgeKey）
# 不碰 DS-Bot 本体、会话、记忆。
#
# 用法（在解压后的目录里）：
#   powershell -ExecutionPolicy Bypass -File uninstall.ps1
#   powershell -ExecutionPolicy Bypass -File uninstall.ps1 -PurgeState     # 连状态目录（watch 记账 / ticket / 评估库）一起删
#   powershell -ExecutionPolicy Bypass -File uninstall.ps1 -PurgeKey       # 连用户环境变量 DSH_LITELLM_API_KEY 一起删
#   -DataRoot / -InstallDir / -NodeExe 的含义同 install.ps1
#
# 先从托盘图标完全退出 DS-Bot 再跑。
# 退出码：0 成功；1 DS-Bot 在运行 / 没有可撤销的东西；2 需要 DS-Bot 的安装目录（或 Node）而没找到——什么都没改。
[CmdletBinding()]
param(
    [string]$DataRoot = (Join-Path $env:USERPROFILE '.ds-bot'),
    [string]$InstallDir = '',
    [string]$NodeExe = '',
    [switch]$PurgeState,
    [switch]$PurgeKey
)
. (Join-Path $PSScriptRoot 'hivebot-common.ps1')

Assert-DsBotNotRunning
$DataRoot   = [System.IO.Path]::GetFullPath($DataRoot)
$ProfileDir = P @($DataRoot, 'profiles', 'ds-bot')
if (-not (Test-Path -LiteralPath $ProfileDir)) { Fail "nothing to undo: $ProfileDir 不存在" }
$Merge     = P @($PSScriptRoot, 'patch-merge.mjs')
if (-not (Test-Path -LiteralPath $Merge)) { Fail "缺文件: $Merge（请在解压后的完整目录里运行）" }
Resolve-Runner $NodeExe $InstallDir
$PluginDst  = P @($ProfileDir, 'node_modules', 'dsh-superagent')
$PkgPath    = P @($ProfileDir, 'package.json')
$Patch      = P @($ProfileDir, 'cordis.patch.yml')
$Backup     = P @($ProfileDir, 'cordis.patch.yml.pre-hivebot')
$TmpOut     = $Patch + '.hivebot-remove'
$TmpPkg     = $PkgPath + '.hivebot-tmp'
$NewLine = [Environment]::NewLine
$Sep = [System.IO.Path]::DirectorySeparatorChar

# DS-Bot 已经卸载、机器上也没有 Node 时的退路：用 PowerShell 自己改 JSON（排版和 DS-Bot 写的略有差别，不影响读取）
function Remove-BundleByPowerShell([string]$Path) {
    $m = [System.IO.File]::ReadAllText($Path) | ConvertFrom-Json
    $changed = $false
    if ($null -ne $m.dsh -and $null -ne $m.dsh.profile -and $null -ne $m.dsh.profile.bundles) {
        $kept = @($m.dsh.profile.bundles | Where-Object { $_ -ne 'dsh-superagent' })
        if ($kept.Count -ne @($m.dsh.profile.bundles).Count) { $m.dsh.profile.bundles = $kept; $changed = $true }
    }
    if ($null -ne $m.dependencies -and $null -ne $m.dependencies.PSObject.Properties['dsh-superagent']) {
        $m.dependencies.PSObject.Properties.Remove('dsh-superagent')
        $changed = $true
    }
    if (-not $changed) { return 'was-not-registered' }
    [System.IO.File]::WriteAllText($Path, ($m | ConvertTo-Json -Depth 20) + "`n")
    return 'unregistered'
}

try {
    foreach ($stale in @($TmpOut, $TmpPkg, ($PluginDst + '.new'), ($PluginDst + '.old'))) {
        Remove-Item -LiteralPath $stale -Recurse -Force -ErrorAction SilentlyContinue
    }
    # ---- 1) 先算结果，不落盘：patch 摘除后的样子、package.json 去掉注册后的样子、状态目录在哪 ----
    $PatchState = 'foreign'
    $StateDir = ''
    $Unrestored = ''
    $Entries = ''
    if ((Test-Path -LiteralPath $Patch) -and (Select-String -LiteralPath $Patch -SimpleMatch 'hivebot-provision' -Quiet)) {
        Require-Runner '摘掉 cordis.patch.yml 里安装器写的条目'
        $rc = Invoke-Node @($Merge, 'remove', $Patch, $Backup, $TmpOut, $AppDir)
        if ($rc -ne 0 -or -not (Test-Path -LiteralPath $TmpOut)) {
            Fail ('没法只摘安装器写的条目——什么都没动，cordis.patch.yml 原样。patch-merge.mjs 的输出：' + $NewLine + $NodeOut + $NodeErr) 2
        }
        $PatchState = Get-Token $NodeOut 'state'
        $Entries    = Get-Token $NodeOut 'entries'
        $StateDir   = Get-Field $NodeOut 'statedir'
        $Unrestored = Get-Field $NodeOut 'unrestored'
    }
    if ($StateDir -eq '') { $StateDir = P @($DataRoot, 'superagent-state') }
    $BundleState = 'was-not-registered'
    if (Test-Path -LiteralPath $PkgPath) {
        Copy-Item -LiteralPath $PkgPath -Destination $TmpPkg
        if ($Runner -ne '') {
            $rc = Invoke-Node @($Merge, 'bundle-remove', $TmpPkg)
            if ($rc -ne 0) { Fail ('去掉 bundle 注册没做成——什么都没动。patch-merge.mjs 的输出：' + $NewLine + $NodeOut + $NodeErr) 2 }
            $BundleState = Get-Token $NodeOut 'bundle'
        } else {
            $BundleState = Remove-BundleByPowerShell $TmpPkg
        }
    }

    # ---- 2) 换入 ----
    $KeepBackup = $false
    $HadBackup = Test-Path -LiteralPath $Backup
    switch ($PatchState) {
        'empty' {
            if ($HadBackup) {
                Remove-Item -LiteralPath $TmpOut -Force
                Move-Item -LiteralPath $Backup -Destination $Patch -Force
                Write-Host "  patch:   restored $Patch from cordis.patch.yml.pre-hivebot（逐字节回到接入前）"
            } else {
                Move-Item -LiteralPath $TmpOut -Destination $Patch -Force
                Write-Host "  patch:   removed the hivebot entries from $Patch"
            }
        }
        'kept' {
            Move-Item -LiteralPath $TmpOut -Destination $Patch -Force
            Write-Host "  patch:   removed the hivebot entries from $Patch（其余 $Entries 条设置原样保留）"
            if ($Unrestored -ne '') { $KeepBackup = $true }
        }
        'absent' {
            Move-Item -LiteralPath $TmpOut -Destination $Patch -Force
            Write-Host "  patch:   没找到安装器写的条目，只去掉了标记——$Patch"
            if ($Unrestored -ne '') { $KeepBackup = $true }
        }
        default {
            Remove-Item -LiteralPath $TmpOut -Force -ErrorAction SilentlyContinue
            if ($HadBackup) { Write-Host "  patch:   $Patch 不是安装器写的，原样保留（接入前的备份也留着：$Backup）" }
            else { Write-Host "  patch:   $Patch 不是安装器写的，原样保留" }
        }
    }
    if ($HadBackup -and $PatchState -ne 'foreign') {
        if ($KeepBackup) {
            [Console]::Error.WriteLine("  patch:   注意——接入前的备份里还有东西不在当前文件里，没自动放回：$Unrestored")
            [Console]::Error.WriteLine("            备份保留在 $Backup，要的话手工并回 $Patch（下次接入时它会改名留档，不会被覆盖）。")
        } else {
            Remove-Item -LiteralPath $Backup -Force -ErrorAction SilentlyContinue
        }
    }
    if ($BundleState -eq 'unregistered') {
        Move-Item -LiteralPath $TmpPkg -Destination $PkgPath -Force
        Write-Host '  bundle:  unregistered dsh-superagent'
    } else {
        Write-Host '  bundle:  was not registered'
    }
    if (Test-Path -LiteralPath $PluginDst) {
        Remove-Item -LiteralPath $PluginDst -Recurse -Force
        Write-Host "  plugin:  removed $PluginDst"
    }
    # 安装记录（install.ps1 写的「装的时候是哪个版本」）一并删掉——撤销后 profile 回到接入前的样子。
    $RecordPath = P @($ProfileDir, '.hivebot-install.json')
    if (Test-Path -LiteralPath $RecordPath) {
        Remove-Item -LiteralPath $RecordPath -Force
        Write-Host "  record:  removed $RecordPath"
    }
    # node_modules 空了也删掉，回到 DS-Bot 首启骨架的样子（首启后的骨架里没有 node_modules）
    $ModulesDir = Split-Path -Parent $PluginDst
    if ((Test-Path -LiteralPath $ModulesDir) -and $null -eq (Get-ChildItem -LiteralPath $ModulesDir -Force | Select-Object -First 1)) {
        Remove-Item -LiteralPath $ModulesDir -Force
    }

    # ---- 3) 状态目录（默认保留）---- -PurgeState 只删状态目录本身：路径看着不像状态目录（空、盘符根、home，或任何把 profile
    #      包在里面的上级目录）就拒绝——宁可让你手动删。
    $StateDirNative = $StateDir.Replace('/', $Sep)
    if ($PurgeState) {
        $full = [System.IO.Path]::GetFullPath($StateDirNative)
        $root = [System.IO.Path]::GetPathRoot([System.IO.Path]::GetFullPath($ProfileDir))
        $encloses = $ProfileDir.StartsWith($full.TrimEnd('\', '/') + $Sep)
        if ($StateDir -eq '' -or $full -eq $root -or $full -eq $DataRoot -or $encloses) {
            [Console]::Error.WriteLine("  state:   REFUSED —— 「$StateDir」不像 SuperAgent 状态目录，没删；要删请手动处理")
        } else {
            if (Test-Path -LiteralPath $full) { Remove-Item -LiteralPath $full -Recurse -Force }
            foreach ($extra in @(($full + '.lock'), ($full + '.lock.owner'))) {
                if (Test-Path -LiteralPath $extra) { Remove-Item -LiteralPath $extra -Force }
            }
            Write-Host "  state:   purged $full"
        }
    } elseif (Test-Path -LiteralPath $StateDirNative) {
        Write-Host "  state:   kept $StateDirNative（加 -PurgeState 一并删除）"
    }
    # ---- 4) key（默认保留：可能还有别的程序在用这个网关）----
    if ($PurgeKey) {
        if ($env:OS -eq 'Windows_NT') {
            [Environment]::SetEnvironmentVariable('DSH_LITELLM_API_KEY', $null, 'User')
            Write-Host '  key:     removed the user environment variable DSH_LITELLM_API_KEY'
        } else {
            Remove-Item Env:DSH_LITELLM_API_KEY -ErrorAction SilentlyContinue
            Write-Host '  key:     removed DSH_LITELLM_API_KEY from this process'
        }
    } elseif ($env:OS -eq 'Windows_NT' -and [Environment]::GetEnvironmentVariable('DSH_LITELLM_API_KEY', 'User')) {
        Write-Host '  key:     kept the user environment variable DSH_LITELLM_API_KEY（加 -PurgeKey 一并删除）'
    }
} finally {
    foreach ($tmp in @($TmpOut, $TmpPkg)) {
        Remove-Item -LiteralPath $tmp -Recurse -Force -ErrorAction SilentlyContinue
    }
}

Write-Host ''
Write-Host "undone: $DataRoot"
Write-Host 'next: 重新启动 DS-Bot 即回到未接入状态。'
