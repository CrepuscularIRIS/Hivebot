[CmdletBinding()]
param([string]$BaseUrl, [string]$Model, [switch]$UseSavedKey, [switch]$SilentBaseInstall)
. (Join-Path $PSScriptRoot 'hivebot-common.ps1')

$release = '0.4.7'
$dir = Find-DsBotDir ''
if ($dir) {
    $version = Get-AppVersion $dir
    if ($version -ne $release) { Fail "本增强包适配 DS-Bot $release；当前安装的是 $version。请先备份数据并核对版本。" 2 }
} else {
    $name = "DS-Bot-$release-win-x64.exe"
    $file = Join-Path $PSScriptRoot $name
    if (!(Test-Path -LiteralPath $file -PathType Leaf)) {
        Fail "请从 https://github.com/Fei-Craft/DS-Bot/releases/tag/v$release 下载 $name，放在 setup.bat 旁边再运行。" 2
    }
    if ((Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash -ne 'd07bc29336b4a44bc8578b01f1bf83d5cf8cac7ef3b362c44f97e4d880076e0e') {
        Fail '官方安装器的 SHA-256 与基线不符。请核对下载的版本。' 2
    }
    $options = @{ FilePath = $file; PassThru = $true }
    if ($SilentBaseInstall) { $options.ArgumentList = '/S' }
    $wizard = Start-Process @options
    $wizard.WaitForExit()
    if ($wizard.ExitCode -ne 0) { Fail "DS-Bot 安装向导已退出，退出码 $($wizard.ExitCode)。" }
    $dir = Find-DsBotDir ''
    if (!$dir) { Fail '未找到已安装的 DS-Bot。请先完成官方安装向导，再重试。' 2 }
    if ((Get-AppVersion $dir) -ne $release) { Fail '安装后的 DS-Bot 版本与增强包不符。' 2 }
}
if (Get-Process -Name 'DS Bot' -ErrorAction SilentlyContinue) {
    Read-Host '请从系统托盘完全退出 DS-Bot，然后按回车' | Out-Null
    Assert-DsBotNotRunning
}
if (!$BaseUrl) { $BaseUrl = Read-Host '模型网关地址（含 /v1，本机 127.0.0.1:4001 按回车）' }
if (!$BaseUrl) { $BaseUrl = 'http://127.0.0.1:4001/v1' }
$uri = $null
if (![Uri]::TryCreate($BaseUrl, [UriKind]::Absolute, [ref]$uri) -or $uri.Scheme -notin @('http','https') -or $uri.UserInfo -or $uri.Query -or $uri.Fragment) {
    Fail '请提供 http 或 https 网关地址，例如 https://gateway.example/v1；key 在下一步单独输入。' 2
}
if (!$Model) { $Model = Read-Host '模型 ID（回车采用 glm-5.3-flash）' }
if (!$Model) { $Model = 'glm-5.3-flash' }
$key = ''
if (!$UseSavedKey) {
    $secret = Read-Host '网关 key（隐藏输入；已保存可按回车）' -AsSecureString
    if ($secret.Length) { $key = [System.Net.NetworkCredential]::new('', $secret).Password }
}
if (!$key -and ![Environment]::GetEnvironmentVariable('DSH_LITELLM_API_KEY','User')) {
    Fail '尚未保存网关 key。请重新运行 setup.bat 并在提示时输入。' 2
}
$global:LASTEXITCODE = 0
& (Join-Path $PSScriptRoot 'install.ps1') -InstallDir $dir -BaseUrl $BaseUrl -Model $Model -ApiKey $key
exit $LASTEXITCODE
