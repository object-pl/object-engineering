# Registers the morning review in Windows Task Scheduler: daily at the chosen
# hour, and at logon for days when the machine was off at that hour
# (guide chapter 3). Run once in a normal, non-elevated PowerShell:
#   powershell -ExecutionPolicy Bypass -File register-morning-review.ps1
#
# A second start on the same day does nothing: the morning review stops when
# today's decision document already exists.

$ErrorActionPreference = "Stop"

$TaskName    = "Morning review"
$Hour        = "<08:00>"
$Claude      = (Get-Command claude).Source
$Settings    = Join-Path $env:USERPROFILE ".claude\morning-review.settings.json"
$DecisionLog = Join-Path $env:USERPROFILE "Documents\decision-log"
$LogFile     = Join-Path $DecisionLog "morning-review.log"

New-Item -ItemType Directory -Force -Path $DecisionLog | Out-Null

# claude -p runs headless; --agent picks ~/.claude/agents/morning-review.md;
# --settings adds the read-only permission set; dontAsk refuses every tool that
# is not on its allow list instead of waiting for a prompt nobody answers.
$Arguments = @(
  "-p", "`"Run the morning review.`"",
  "--agent", "morning-review",
  "--settings", "`"$Settings`"",
  "--permission-mode", "dontAsk"
) -join " "

$Action = New-ScheduledTaskAction `
  -Execute "cmd.exe" `
  -Argument "/c `"`"$Claude`" $Arguments >> `"$LogFile`" 2>&1`"" `
  -WorkingDirectory $env:USERPROFILE

$Daily = New-ScheduledTaskTrigger -Daily -At $Hour
$Logon = New-ScheduledTaskTrigger -AtLogOn -User "$env:USERDOMAIN\$env:USERNAME"
# Two minutes after logon the network and the MCP logins are usually up.
$Logon.Delay = "PT2M"

$TaskSettings = New-ScheduledTaskSettingsSet `
  -StartWhenAvailable `
  -AllowStartIfOnBatteries `
  -DontStopIfGoingOnBatteries `
  -ExecutionTimeLimit (New-TimeSpan -Hours 1) `
  -MultipleInstances IgnoreNew

$Principal = New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\$env:USERNAME" -LogonType Interactive -RunLevel Limited

Register-ScheduledTask -TaskName $TaskName `
  -Action $Action -Trigger @($Daily, $Logon) `
  -Settings $TaskSettings -Principal $Principal `
  -Description "Builds the day's decision document. Reads the sources, writes local files only." `
  -Force

Write-Host "Registered '$TaskName': daily at $Hour and at logon. Log: $LogFile"
