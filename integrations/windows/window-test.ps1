# A real Win32 handle in the Windows runner. Never enumerate or copy other windows.
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\window.ps1"
$form = New-Object Windows.Forms.Form
$form.Text = 'Hivebot synthetic native test'
$form.BackColor = [Drawing.Color]::Lime
try {
    $form.Show()
    $form.Refresh()
    $hwnd = $form.Handle
    $image = [HiveWindow]::Preview($hwnd,$PID)
    try {
        $color = $image.GetPixel([int]($image.Width/2),[int]($image.Height/2))
        if ($color.ToArgb() -ne $form.BackColor.ToArgb()) { throw 'Missing synthetic window marker' }
        Write-Output "PASS Win32 PrintWindow and marker $($image.Width)x$($image.Height)"
    } finally { $image.Dispose() }
    function Assert-Refused([uint32]$owner) {
        try { $unexpected = [HiveWindow]::Preview($hwnd,$owner) }
        catch [System.Management.Automation.MethodInvocationException] { return }
        $unexpected.Dispose()
        throw 'Unexpected native capture'
    }
    Assert-Refused 0
    $form.Close()
    Assert-Refused $PID
    Write-Output 'PASS wrong owner and closed handle refused'
} finally { $form.Dispose() }
