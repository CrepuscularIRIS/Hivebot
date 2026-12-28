# Windows-only, user-operated companion. No IPC, file, key or desktop capture.
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
Add-Type -ReferencedAssemblies System.Drawing -TypeDefinition @'
using System;
using System.Drawing;
using System.Runtime.InteropServices;

public static class HiveWindow {
    [StructLayout(LayoutKind.Sequential)]
    struct Rect { public int Left, Top, Right, Bottom; }
    [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr h);
    [DllImport("user32.dll")] static extern bool IsIconic(IntPtr h);
    [DllImport("user32.dll")] static extern bool IsHungAppWindow(IntPtr h);
    [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
    [DllImport("user32.dll")] static extern bool GetWindowRect(IntPtr h, out Rect r);
    [DllImport("user32.dll")] static extern bool PrintWindow(IntPtr h, IntPtr dc, uint flags);

    static bool Valid(IntPtr h, uint owner) {
        uint pid;
        return h != IntPtr.Zero && IsWindowVisible(h) && !IsIconic(h) &&
            !IsHungAppWindow(h) && GetWindowThreadProcessId(h, out pid) != 0 && owner == pid;
    }

    public static Bitmap Preview(IntPtr h, uint owner) {
        Rect rect;
        if (!Valid(h, owner) || !GetWindowRect(h, out rect)) throw new InvalidOperationException();
        int w = rect.Right - rect.Left, height = rect.Bottom - rect.Top;
        if (w < 1 || height < 1 || w > 8192 || height > 8192 || (long)w * height > 20000000)
            throw new InvalidOperationException();
        Bitmap image = new Bitmap(w, height, System.Drawing.Imaging.PixelFormat.Format24bppRgb);
        try {
            using (Graphics g = Graphics.FromImage(image)) {
                IntPtr dc = g.GetHdc();
                try {
                    if (!PrintWindow(h, dc, 2)) throw new InvalidOperationException();
                } finally { g.ReleaseHdc(dc); }
            }
            if (!Valid(h, owner)) throw new InvalidOperationException();
            return image;
        } catch { image.Dispose(); throw; }
    }
}
'@
# Tests dot-source this file and exercise only the synthetic window they created.
if ($MyInvocation.InvocationName -eq '.') { return }

$form = New-Object Windows.Forms.Form
$form.Text = 'Hivebot | Windows window to chat'
$form.ClientSize = New-Object Drawing.Size(700,490)
$form.FormBorderStyle = 'FixedDialog'
$form.MaximizeBox = $false
$form.StartPosition = 'CenterScreen'
$list = New-Object Windows.Forms.ComboBox
$list.SetBounds(12,12,550,28)
$list.DropDownStyle = 'DropDownList'
$list.DisplayMember = 'Title'
$view = New-Object Windows.Forms.PictureBox
$view.SetBounds(12,50,676,380)
$view.SizeMode = 'Zoom'
$view.BackColor = [Drawing.Color]::Black
$preview = New-Object Windows.Forms.Button
$preview.SetBounds(570,10,118,28)
$preview.Text = 'Preview'
$copy = New-Object Windows.Forms.Button
$copy.SetBounds(12,444,470,32)
$copy.Text = 'Copy this preview to clipboard, then paste in Hivebot (Ctrl+V)'
$copy.Enabled = $false
$cancel = New-Object Windows.Forms.Button
$cancel.SetBounds(500,444,188,32)
$cancel.Text = 'Cancel'
$cancel.DialogResult = 'Cancel'
$form.CancelButton = $cancel
$form.Controls.AddRange(@($list,$preview,$view,$copy,$cancel))
foreach ($item in (Get-Process | Where-Object { $_.MainWindowHandle -ne 0 -and $_.MainWindowTitle -and $_.Id -ne $PID })) {
    [void]$list.Items.Add([pscustomobject]@{Title=$item.MainWindowTitle; Handle=$item.MainWindowHandle; Owner=$item.Id})
}
function Clear-HivePreview {
    $copy.Enabled = $false
    if ($view.Image) { $view.Image.Dispose(); $view.Image = $null }
}
$list.Add_SelectedIndexChanged({ Clear-HivePreview })
$preview.Add_Click({
    Clear-HivePreview
    $target = $list.SelectedItem
    if (!$target) { return }
    try {
        $view.Image = [HiveWindow]::Preview($target.Handle, $target.Owner)
        $copy.Enabled = $true
    } catch {
        [void][Windows.Forms.MessageBox]::Show('Restore the window or reopen the picker. Protected windows may be unavailable.')
    }
})
$copy.Add_Click({
    if (!$view.Image) { return }
    try {
        [Windows.Forms.Clipboard]::SetImage($view.Image)
        $form.Close()
    } catch { [void][Windows.Forms.MessageBox]::Show('Clipboard busy. Try again.') }
})
try { [void]$form.ShowDialog() } finally { Clear-HivePreview; $form.Dispose() }
