# Dedicated synthetic window on an ephemeral Windows runner. Only this
# process's handle is passed to the CUA probe. No desktop input injection.
$ErrorActionPreference = 'Stop'
if ($env:HIVE_TEST_ENVIRONMENT -ne 'interactive-fixture' -and
    ($env:GITHUB_ACTIONS -ne 'true' -or $env:HIVE_TEST_ENVIRONMENT -ne 'github-hosted')) { throw 'Fixture only' }
Add-Type -AssemblyName System.Windows.Forms
$form = [System.Windows.Forms.Form]::new()
$form.Text = 'Hivebot driver fixture'
$form.StartPosition = 'Manual'
$form.Location = [Drawing.Point]::new(8,8)
$form.TopMost = $true
$form.ClientSize = [Drawing.Size]::new(360,210)
$button = [System.Windows.Forms.Button]::new()
$button.Dock = 'Fill'
$button.Text = 'Start'
$paint = $null
if ($env:HIVE_PREVIEW_MARKER -and $env:GITHUB_ACTIONS -eq 'true' -and $env:HIVE_TEST_ENVIRONMENT -eq 'github-hosted') {
    # The preview replay checks this very same window before and after handoff.
    $form.Text = "Hivebot preview $PID"
    if ($env:HIVE_POINT_FIXTURE -eq '1') { $form.ClientSize = [Drawing.Size]::new(810,210) }
    $button.FlatStyle = 'Flat'
    $button.BackColor = [Drawing.Color]::Red
    $button.FlatAppearance.MouseOverBackColor = [Drawing.Color]::Red
    $paint = [Windows.Forms.Timer]::new()
    $paint.Interval = 150
    $paint.Add_Tick({
        if ([IO.File]::Exists($env:HIVE_PREVIEW_MARKER)) {
            $paint.Stop()
            $button.BackColor = [Drawing.Color]::Blue
            $button.FlatAppearance.MouseOverBackColor = [Drawing.Color]::Blue
            $button.Refresh()
        }
    })
    $paint.Start()
}
$button.Add_Click({
    $button.Text = 'Verified'
    [Console]::WriteLine('FIXTURE_CLICKED')
    [Console]::Out.Flush()
})
$form.Controls.Add($button)
$form.Add_Shown({
    [Console]::WriteLine("FIXTURE_READY $PID $($form.Handle.ToInt64())")
    [Console]::Out.Flush()
})
$timer = [Windows.Forms.Timer]::new()
# Group provisioning and Electron cold start both occur after the test process opens.
$timer.Interval = if ($env:HIVE_TEST_ENVIRONMENT -eq 'github-hosted') { 120000 } else { 45000 }
$timer.Add_Tick({ $form.Close() })
$timer.Start()
try { [Windows.Forms.Application]::Run($form) }
finally { if ($paint) { $paint.Dispose() }; $timer.Dispose(); $form.Dispose() }
