# Only inspect an error dialog from our isolated CI Electron process.
param([int]$TestProcess)
if ($env:GITHUB_ACTIONS -ne 'true') { exit 1 }
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
$e = [Windows.Automation.AutomationElement]
$filter = New-Object Windows.Automation.PropertyCondition($e::ProcessIdProperty,$TestProcess)
$windows = $e::RootElement.FindAll([Windows.Automation.TreeScope]::Children,$filter)
foreach ($w in $windows) {
    Write-Output ("CI Electron window class: " + $w.Current.ClassName)
    if ($w.Current.ClassName -ne '#32770') { continue }
    foreach ($item in $w.FindAll([Windows.Automation.TreeScope]::Descendants,[Windows.Automation.Condition]::TrueCondition)) {
        $label = $item.Current.Name
        if ($label -match 'error|exception|failed|module|missing' -and $label -notmatch '://|token|secret') {
            Write-Output $label.Substring(0,[Math]::Min($label.Length,800))
        }
    }
}
