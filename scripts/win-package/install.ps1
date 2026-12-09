# install.ps1 —— DS-Bot 0.4.7 的 SuperAgent 增强包安装器（Windows，PowerShell 5.1 及以上）
# 做四件事，语义与 Linux 的 scripts/dsbot-provision/provision.sh 相同：
#   1. 插件目录：overlay\dsh-superagent 整个换进 profile\node_modules\dsh-superagent（先拷到旁边、复检、最后才换入；文件没变就跳过）
#   2. 配置：cordis.patch.win.yml 渲染后，只把安装器管的键并进 profile\cordis.patch.yml（llm-pi-ai 的 providers.litellm、
#      agent-default-model 的 provider/model、dsh-superagent 的 stateDir/dataDir），你在 DS-Bot 设置界面里改的其它条目原样保留。
#      原文件第一次接入时备份为 cordis.patch.yml.pre-hivebot。合并脚本是与 Linux 同一份 patch-merge.mjs，用 DS-Bot 自带的
#      yaml 库——所以要有 DS-Bot 的安装目录（自动找；找不到时用 -InstallDir 或 -NodeExe 指定），找不到就停下，不覆盖配置。
#   3. profile 的 package.json：dsh.profile.bundles 注册 dsh-superagent（漏了插件静默不激活）
#   4. -ApiKey 写进用户环境变量 DSH_LITELLM_API_KEY（key 不落任何文件）
#   5. 安装记录 profile\.hivebot-install.json：装的时候 DS-Bot 是哪个版本、验证过没有、什么时候装的（排查时对照用）
# 版本门槛：先读 DS-Bot 的版本（安装目录里 resources\app\package.json）。不在验证过的清单里（同目录 verified-versions.txt，
#      与 Linux 安装器同一份）就停下、什么都不动——加 -AllowUnverified 才照装，并如实记成 unverified。
# DS-Bot 还没启动过（profile 不存在）时，按它 0.4.7 首启自己生成的骨架原样建好 profile，再装上面这些。
# 模板 cordis.patch.win.yml 里的占位符：__STATE_DIR__（<DataRoot>\superagent-state）、__DATA_DIR__（<DataRoot>）、
# __BASE_URL__（参数 -BaseUrl）、__MODEL_ID__（参数 -Model，模型清单里的 id 和默认模型都用它）。
#
# Chief 仍是 DS-Bot 原生主 bot；SuperAgent 只监听、记账，不替 Chief 派活，也不往 Chief 的对话里插话。
# 撤销接入：同目录的 uninstall.ps1。
#
# 用法（在解压后的目录里，右键「使用 PowerShell 运行」，或）：
#   powershell -ExecutionPolicy Bypass -File install.ps1 -ApiKey sk-xxx
#   powershell -ExecutionPolicy Bypass -File install.ps1 -ApiKey sk-xxx -BaseUrl http://192.168.1.5:4001/v1 -Model glm-5.3-flash
#   powershell -ExecutionPolicy Bypass -File install.ps1 -DataRoot D:\dsbot-data         # 数据目录挪过位置时
#   powershell -ExecutionPolicy Bypass -File install.ps1 -InstallDir 'D:\Apps\DS-Bot'    # DS-Bot 装在非默认位置、自动找不到时
#   powershell -ExecutionPolicy Bypass -File install.ps1 -NodeExe 'C:\Program Files\nodejs\node.exe'   # 或：用自己装的 Node 跑合并脚本
#   powershell -ExecutionPolicy Bypass -File install.ps1 -ApiKey sk-xxx -AllowUnverified      # DS-Bot 的版本没验证过时照装（默认停下）
#
# 幂等：重复运行收敛到同一状态。能失败的步骤都在旁边先做完，最后一步才换入；中途失败就重跑。
# DS-Bot 正在运行时拒绝执行（引擎启动时会把 profile 重新整理一遍，和这里对写会互相覆盖）——先从托盘图标完全退出。
# 退出码：0 成功；1 DS-Bot 在运行 / 文件缺失 / 拷贝不完整；2 需要 DS-Bot 的安装目录（或 Node）而没找到、或 DS-Bot 的版本没验证过
#      （加 -AllowUnverified 放行）——这两种都是什么都没改。
[CmdletBinding()]
param(
    [string]$ApiKey = '',
    [string]$BaseUrl = 'http://127.0.0.1:4001/v1',
    [string]$Model = 'glm-5.3-flash',
    [string]$DataRoot = (Join-Path $env:USERPROFILE '.ds-bot'),
    [string]$InstallDir = '',
    [string]$NodeExe = '',
    [switch]$AllowUnverified = $false
)
. (Join-Path $PSScriptRoot 'hivebot-common.ps1')

foreach ($pair in @(@('BaseUrl', $BaseUrl), @('Model', $Model))) {
    if ($pair[1] -match '[\s#"'']') { Fail "参数 -$($pair[0]) 里有空白、# 或引号，写进 YAML 会坏：$($pair[1])" 2 }
}
Assert-DsBotNotRunning
$OverlayDir = P @($PSScriptRoot, 'overlay')
$Overlay    = P @($OverlayDir, 'dsh-superagent')
$Template   = P @($PSScriptRoot, 'cordis.patch.win.yml')
$Merge      = P @($PSScriptRoot, 'patch-merge.mjs')
foreach ($f in @($Overlay, $Template, $Merge)) {
    if (-not (Test-Path -LiteralPath $f)) { Fail "缺文件: $f（请在解压后的完整目录里运行）" }
}
Resolve-Runner $NodeExe $InstallDir
if (-not (Test-Path -LiteralPath (P @($PSScriptRoot, 'verified-versions.txt')))) { Fail '缺文件: verified-versions.txt（请在解压后的完整目录里运行）' }
# 版本门槛（2026-12-08，已知缺陷 K-032）：这个 DS-Bot 版本没验证过就不装。放在动任何文件之前——走到 FAIL 那一步时数据目录原样。
$DsBotVersion = Get-AppVersion $AppDir
$VersionState = Assert-DsBotVersion $DsBotVersion ([bool]$AllowUnverified)
if ($DsBotVersion -eq '') { $DsBotVersion = 'unknown' }
$RecordSource = ''
if ($null -ne $DsBotDir) { $RecordSource = 'install-dir:' + $DsBotDir } elseif ($Runner -ne '') { $RecordSource = 'node-exe:' + $Runner }

$DataRoot   = [System.IO.Path]::GetFullPath($DataRoot)
$ProfileDir = P @($DataRoot, 'profiles', 'ds-bot')
$PluginDst  = P @($ProfileDir, 'node_modules', 'dsh-superagent')
$PkgPath    = P @($ProfileDir, 'package.json')
$Patch      = P @($ProfileDir, 'cordis.patch.yml')
$Backup     = P @($ProfileDir, 'cordis.patch.yml.pre-hivebot')
$StateDir   = (P @($DataRoot, 'superagent-state')).Replace('\', '/')
$NewDir      = $PluginDst + '.new'
$OldDir      = $PluginDst + '.old'
$TmpRendered = $Patch + '.hivebot-rendered'
$TmpMerged   = $Patch + '.hivebot-merged'
$TmpPkg      = $PkgPath + '.hivebot-tmp'
$TmpRecord   = P @($ProfileDir, '.hivebot-install.json.hivebot-tmp')
$NewLine = [Environment]::NewLine

# DS-Bot 0.4.7 首次启动时自己会在 profiles\ds-bot 下建这四个文件（2026-12-08 版本 0.4.7 实测，逐字照抄，只多注册一个 bundle）。
# DS-Bot 还没启动过就跑本脚本时先替它建好，之后它首启直接用这份 profile（增强包只配 0.4.7：换了版本，骨架可能不一样）。
function Write-Skeleton([string]$Dir, [string]$PkgFile) {
    $pkg = @'
{
  "name": "dsh-profile-ds-bot",
  "private": true,
  "dependencies": {},
  "dsh": {
    "profile": {
      "bundles": [
        "@deepseek-ai/dsh-base",
        "dsbot-engine",
        "@deepseek-ai/dsh-experimental-voice-input-bundle",
        "ds-bot",
        "dsh-superagent"
      ]
    }
  }
}
'@
    $root = @'
# dsh profile root — an empty entry list. The tree is composed as patches:
# each bundle in package.json's dsh.profile.bundles, then cordis.patch.yml, then any
# --patch overlays. Edit cordis.patch.yml, not this file.
[]
'@
    $workspace = @'
packages:
  - .

nodeLinker: hoisted
autoInstallPeers: false
'@
    New-Item -ItemType Directory -Force -Path $Dir | Out-Null
    [System.IO.File]::WriteAllText($PkgFile, (($pkg -replace "`r`n", "`n").TrimEnd("`r", "`n")) + "`n")
    foreach ($pair in @(@('cordis.yml', $root), @('pnpm-workspace.yaml', $workspace))) {
        $target = P @($Dir, $pair[0])
        if (-not (Test-Path -LiteralPath $target)) {
            [System.IO.File]::WriteAllText($target, (($pair[1] -replace "`r`n", "`n").TrimEnd("`r", "`n")) + "`n")
        }
    }
}

try {
    # 上次中途失败留下的临时目录 / 临时文件先清掉
    foreach ($stale in @($NewDir, $OldDir, $TmpRendered, $TmpMerged, $TmpPkg, $TmpRecord)) {
        Remove-Item -LiteralPath $stale -Recurse -Force -ErrorAction SilentlyContinue
    }

    # ---- 1) 插件：先拷到旁边并复检（入口、包内 bundle 层、skills、随包带的运行时依赖；再按内容摘要整体比一遍）----
    $OverlayDigest = Get-TreeDigest $Overlay
    $PluginState = 'up to date'
    if ((Get-TreeDigest $PluginDst) -ne $OverlayDigest) {
        New-Item -ItemType Directory -Force -Path (Split-Path -Parent $PluginDst) | Out-Null
        Copy-Item -LiteralPath $Overlay -Destination $NewDir -Recurse
        foreach ($f in @((P @('lib', 'index.js')), (P @('cordis.patch.yml')), (P @('skills', 'dsh-superagent-github', 'SKILL.md')),
                         (P @('node_modules', 'proper-lockfile', 'package.json')), (P @('node_modules', 'zod', 'package.json')))) {
            if (-not (Test-Path -LiteralPath (P @($NewDir, $f)))) { Fail "插件拷贝不完整，缺 $f（重跑本脚本即可修复）" }
        }
        if ((Get-TreeDigest $NewDir) -ne $OverlayDigest) { Fail '插件拷贝不完整：拷出来的文件和 overlay 对不上（重跑本脚本即可修复）' }
        $PluginState = 'installed'
    }

    # ---- 2) 配置：渲染模板；已有 cordis.patch.yml 时只并入安装器管的那三项 ----
    $yml = [System.IO.File]::ReadAllText($Template)
    $yml = $yml.Replace('__STATE_DIR__', $StateDir).Replace('__DATA_DIR__', $DataRoot.Replace('\', '/'))
    $yml = $yml.Replace('__BASE_URL__', $BaseUrl).Replace('__MODEL_ID__', $Model)
    [System.IO.File]::WriteAllText($TmpRendered, $yml)
    $HasMarker = $false
    if (Test-Path -LiteralPath $Patch) {
        $HasMarker = [bool](Select-String -LiteralPath $Patch -SimpleMatch 'hivebot-provision' -Quiet)
        Require-Runner '并入 cordis.patch.yml'
        $rc = Invoke-Node @($Merge, 'apply', $Patch, $TmpRendered, $TmpMerged, $AppDir)
        if ($rc -ne 0 -or -not (Test-Path -LiteralPath $TmpMerged)) {
            Fail ('并入 cordis.patch.yml 没做成——什么都没改。patch-merge.mjs 的输出：' + $NewLine + $NodeOut + $NodeErr) 2
        }
        $PatchState = Get-Token $NodeOut 'state'
    } else {
        Copy-Item -LiteralPath $TmpRendered -Destination $TmpMerged
        if (Test-Path -LiteralPath $PkgPath) { $PatchState = 'written' } else { $PatchState = 'new-profile' }
    }

    # ---- 3) bundle 注册：引擎只对 dsh.profile.bundles 列出的包应用包内补丁 ----
    if (Test-Path -LiteralPath $PkgPath) {
        Copy-Item -LiteralPath $PkgPath -Destination $TmpPkg
        Require-Runner '改写 profile 的 package.json'
        $rc = Invoke-Node @($Merge, 'bundle-add', $TmpPkg)
        if ($rc -ne 0) { Fail ('注册 bundle 没做成——什么都没改。patch-merge.mjs 的输出：' + $NewLine + $NodeOut + $NodeErr) 2 }
        $BundleState = Get-Token $NodeOut 'bundle'
    } else {
        Write-Skeleton $ProfileDir $TmpPkg
        $BundleState = 'added'
    }

    # ---- 4) 换入（能失败的步骤都在上面做完了）----
    if ($PluginState -eq 'installed') {
        if (Test-Path -LiteralPath $PluginDst) { Rename-Item -LiteralPath $PluginDst -NewName ((Split-Path -Leaf $PluginDst) + '.old') }
        Rename-Item -LiteralPath $NewDir -NewName (Split-Path -Leaf $PluginDst)
        if (Test-Path -LiteralPath $OldDir) { Remove-Item -LiteralPath $OldDir -Recurse -Force }
        Write-Host "  plugin:  installed dsh-superagent (overlay $OverlayDigest)"
    } else {
        Write-Host "  plugin:  up to date (overlay $OverlayDigest)"
    }
    $PatchSame = (Test-Path -LiteralPath $Patch) -and ((Get-FileHash -LiteralPath $Patch -Algorithm SHA256).Hash -eq (Get-FileHash -LiteralPath $TmpMerged -Algorithm SHA256).Hash)
    if ($PatchSame) {
        Write-Host '  patch:   up to date（安装器写的那三项没变，其余条目没动）'
    } else {
        # 现有文件没有标记 = 未接入状态下的最新原件（可能已经被你在 DS-Bot 里改过）：备份一份给 uninstall.ps1 按条目还原用；
        # 已有的旧备份不覆盖、改名留档（里面可能还有没放回的东西）。
        if ((Test-Path -LiteralPath $Patch) -and -not $HasMarker) {
            if (Test-Path -LiteralPath $Backup) {
                $stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
                Rename-Item -LiteralPath $Backup -NewName ((Split-Path -Leaf $Backup) + '.' + $stamp)
                Write-Host "  patch:   旧备份改名留档为 cordis.patch.yml.pre-hivebot.$stamp"
            }
            Copy-Item -LiteralPath $Patch -Destination $Backup
            Write-Host '  patch:   backed up the original to cordis.patch.yml.pre-hivebot'
        }
        Move-Item -LiteralPath $TmpMerged -Destination $Patch -Force
        switch ($PatchState) {
            'skeleton'    { Write-Host "  patch:   written $Patch（原来是首启的空骨架）" }
            'written'     { Write-Host "  patch:   written $Patch（原来没有这个文件）" }
            'new-profile' { Write-Host "  patch:   written $Patch（profile 是本脚本新建的）" }
            default    { Write-Host "  patch:   merged the 3 hivebot entries into $Patch（其余条目原样保留）" }
        }
    }
    $PkgSame = (Test-Path -LiteralPath $PkgPath) -and ((Get-FileHash -LiteralPath $PkgPath -Algorithm SHA256).Hash -eq (Get-FileHash -LiteralPath $TmpPkg -Algorithm SHA256).Hash)
    if ($PkgSame) {
        Write-Host '  bundle:  already registered'
    } else {
        Move-Item -LiteralPath $TmpPkg -Destination $PkgPath -Force
        Write-Host '  bundle:  registered dsh-superagent into dsh.profile.bundles'
    }

    # ---- 5) key：写进用户环境变量（DS-Bot 进程启动时自己读；key 不进任何文件）----
    $KeyName = 'DSH_LITELLM_API_KEY'
    if ($ApiKey -ne '') {
        if ($env:OS -eq 'Windows_NT') {
            [Environment]::SetEnvironmentVariable($KeyName, $ApiKey, 'User')
            Write-Host '  key:     已写入用户环境变量 DSH_LITELLM_API_KEY（之后新启动的 DS-Bot 能读到）'
        } else {
            Set-Item -Path ('Env:' + $KeyName) -Value $ApiKey
            Write-Host '  key:     已设进当前进程的环境变量（非 Windows 系统没有用户级环境变量）'
        }
    } elseif ($env:OS -eq 'Windows_NT') {
        if ([Environment]::GetEnvironmentVariable($KeyName, 'User')) {
            Write-Host '  key:     用户环境变量 DSH_LITELLM_API_KEY 已有值，沿用'
        } else {
            Write-Warning '未传 -ApiKey，用户环境变量里也没有 DSH_LITELLM_API_KEY：DS-Bot 界面里不会出现我们的模型。重跑本脚本时带上 -ApiKey。'
        }
    }

    Write-InstallRecord $ProfileDir $DsBotVersion $VersionState $OverlayDigest $RecordSource
} finally {
    foreach ($tmp in @($NewDir, $TmpRendered, $TmpMerged, $TmpPkg, $TmpRecord)) {
        Remove-Item -LiteralPath $tmp -Recurse -Force -ErrorAction SilentlyContinue
    }
}

Write-Host ''
Write-Host '安装完成。落盘位置：'
Write-Host "  插件:   $PluginDst"
Write-Host "  配置:   $Patch"
Write-Host "  状态:   $StateDir"
Write-Host "  记录:   $(P @($ProfileDir, '.hivebot-install.json'))（装的时候 DS-Bot 是哪个版本）"
if ($null -ne $DsBotDir) { Write-Host "  合并用: $DsBotDir（DS-Bot 自带的运行环境和 yaml 库）" }
Write-Host ''
Write-Host '下一步：'
Write-Host '  1. 启动 DS-Bot。第一次启动弹出「Help improve DS-Bot」时点 Continue（不想参与匿名统计就点 Turn all off）。'
Write-Host "  2. Chief 的第一句话下面点「$Model」（LiteLLM (local) 分组）给 Chief 选模型——选了它才能开口。"
Write-Host '     看不到这个分组 = DS-Bot 进程没读到 DSH_LITELLM_API_KEY，见 README.md「验证与排查」。'
Write-Host '  3. SuperAgent 只在旁边监听记账，Chief 仍是 DS-Bot 原生主 bot。撤销接入：同目录的 uninstall.ps1。'
