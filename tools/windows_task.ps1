param(
  [Parameter(Mandatory)][ValidateSet('Register','Start','Stop','Remove','Status')][string]$Action,
  [Parameter(Mandatory)][ValidatePattern('^HAO-Test-[A-Za-z0-9-]+$')][string]$TaskName,
  [Parameter(Mandatory)][string]$EnvFile,
  [ValidateSet('lan','https-staging')][string]$Profile='lan'
)
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
$python=Join-Path $root '.venv\Scripts\python.exe'
$envPath=(Resolve-Path -LiteralPath $EnvFile).Path
$values=@{}
Get-Content -LiteralPath $envPath | ForEach-Object { if ($_ -match '^([A-Z_]+)=(.*)$') {$values[$matches[1]]=$matches[2]} }
$run=$values['HAO_RUN_DIR']
if (-not [IO.Path]::IsPathRooted($run)) {throw 'Absolute private run directory required'}
switch ($Action) {
  Register {
    if (Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue) {throw 'Task already exists; do not overwrite'}
    & $python -B "$root\tools\run_service.py" --env $envPath --profile $Profile --check
    if ($LASTEXITCODE -ne 0) {throw 'Configuration check failed'}
    $who=[Security.Principal.WindowsIdentity]::GetCurrent().Name
    $command=New-ScheduledTaskAction -Execute $python -WorkingDirectory $root -Argument "-B `"$root\tools\supervise_service.py`" --env `"$envPath`" --profile $Profile"
    $trigger=New-ScheduledTaskTrigger -AtLogOn -User $who
    $principal=New-ScheduledTaskPrincipal -UserId $who -LogonType Interactive -RunLevel Limited
    $settings=New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1) -ExecutionTimeLimit ([TimeSpan]::Zero) -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
    Register-ScheduledTask -TaskName $TaskName -Action $command -Trigger $trigger -Principal $principal -Settings $settings | Select-Object TaskName,State
  }
  Start { Enable-ScheduledTask -TaskName $TaskName | Out-Null; Start-ScheduledTask -TaskName $TaskName }
  Stop {
    # Disable first so a pending failure restart cannot undo an intentional stop.
    Disable-ScheduledTask -TaskName $TaskName | Out-Null
    New-Item -ItemType Directory -Force -Path $run | Out-Null
    New-Item -ItemType File -Force -Path (Join-Path $run 'supervisor.stop') | Out-Null
    New-Item -ItemType File -Force -Path (Join-Path $run 'stop.request') | Out-Null
    $deadline=(Get-Date).AddSeconds(90)
    do {
      Start-Sleep -Milliseconds 500
      $running=(Get-ScheduledTask -TaskName $TaskName).State -eq 'Running'
    } while ($running -and (Get-Date) -lt $deadline)
    if ($running) {throw 'Graceful stop timed out; inspect private logs, no forced kill performed'}
  }
  Remove {
    $task=Get-ScheduledTask -TaskName $TaskName
    if ($task.State -eq 'Running') {throw 'Stop task first'}
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
  }
  Status {Get-ScheduledTask -TaskName $TaskName | Select-Object TaskName,State;Get-ScheduledTaskInfo -TaskName $TaskName | Select-Object LastRunTime,LastTaskResult,NextRunTime}
}
