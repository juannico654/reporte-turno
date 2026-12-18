$taskName = "ReporteTurno-Autorrelleno"
$workspace = Split-Path -Parent $MyInvocation.MyCommand.Path
$launcher = Join-Path $workspace "iniciar_diario.bat"

$existing = Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue
if ($existing) {
    Unregister-ScheduledTask -TaskName $taskName -Confirm:$false
}

$action = New-ScheduledTaskAction -Execute $launcher -WorkingDirectory $workspace
$trigger = New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME
$settings = New-ScheduledTaskSettingsSet `
    -StartWhenAvailable `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -ExecutionTimeLimit ([TimeSpan]::FromMinutes(10))

Register-ScheduledTask `
    -TaskName $taskName `
    -Action $action `
    -Trigger $trigger `
    -Settings $settings `
    -Description "Rellena una vez al dia el reporte de jornada laboral al iniciar sesion."

Write-Host "Tarea configurada: $taskName"
