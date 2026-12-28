# Only this disposable fixture voluntarily drops from the hosted runner's
# elevated integrity level. Never change the desktop, driver or DS Bot.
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
[Console]::Error.WriteLine('PASS dedicated WinForms fixture running at Medium integrity')
& "$PSScriptRoot\window-fixture.ps1"
