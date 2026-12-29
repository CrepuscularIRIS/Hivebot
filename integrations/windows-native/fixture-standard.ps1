# Lower the disposable test process before creating any child window. Never
# change desktop policy, app code, the CUA driver, or any other process.
param([switch]$Replay, [switch]$GroupReplay, [switch]$ChineseReplay, [switch]$PointReplay)
$ErrorActionPreference = 'Stop'
if ($env:GITHUB_ACTIONS -ne 'true' -or $env:HIVE_TEST_ENVIRONMENT -ne 'github-hosted') { throw 'Hosted test only' }
$groups = whoami.exe /groups /fo csv /nh
if ($groups -match 'S-1-16-12288\b') {
    Add-Type -TypeDefinition @'
using System;
using System.ComponentModel;
using System.Runtime.InteropServices;
using System.Security.Principal;

public static class StandardWindowFixture {
    [StructLayout(LayoutKind.Sequential)]
    struct Label { public IntPtr Sid; public uint Attributes; }

    [DllImport("advapi32.dll", SetLastError=true)]
    static extern bool SetTokenInformation(IntPtr token, int kind, ref Label info, int size);

    public static void LowerSelf() {
        using (var self = WindowsIdentity.GetCurrent(TokenAccessLevels.AdjustDefault | TokenAccessLevels.Query)) {
            var sid = new SecurityIdentifier("S-1-16-8192");
            var bytes = new byte[sid.BinaryLength];
            sid.GetBinaryForm(bytes, 0);
            var data = Marshal.AllocHGlobal(bytes.Length);
            try {
                Marshal.Copy(bytes, 0, data, bytes.Length);
                var label = new Label { Sid=data, Attributes=0x20 };
                if (!SetTokenInformation(self.Token, 25, ref label, Marshal.SizeOf(label)+bytes.Length))
                    throw new Win32Exception(Marshal.GetLastWin32Error());
            } finally { Marshal.FreeHGlobal(data); }
        }
    }
}
'@
    [StandardWindowFixture]::LowerSelf()
}
if (-not ((whoami.exe /groups /fo csv /nh) -match 'S-1-16-8192\b')) { throw 'Expected standard integrity for the fixture.' }
if ($PointReplay) {
    [Console]::Error.WriteLine('PASS point replay at Medium before spawning app and fixture')
    & python -X utf8 -IB "$PSScriptRoot\point_window_smoke.py" native-shots
    exit $LASTEXITCODE
}
if ($GroupReplay) {
    [Console]::Error.WriteLine('PASS group replay at Medium before spawning app and fixture')
    & python -X utf8 -IB "$PSScriptRoot\crew_smoke.py" native-shots
    exit $LASTEXITCODE
}
if ($ChineseReplay) {
    [Console]::Error.WriteLine('PASS Chinese replay at Medium before spawning app and fixture')
    & python -X utf8 -IB "$PSScriptRoot\control_smoke.py" native-shots/zh --zh
    exit $LASTEXITCODE
}
if ($Replay) {
    [Console]::Error.WriteLine('PASS test harness at Medium before spawning app and fixture')
    & python -X utf8 -IB "$PSScriptRoot\control_smoke.py" native-shots
    exit $LASTEXITCODE
}
[Console]::Error.WriteLine('PASS dedicated WinForms fixture running at Medium integrity')
& "$PSScriptRoot\window-fixture.ps1"
