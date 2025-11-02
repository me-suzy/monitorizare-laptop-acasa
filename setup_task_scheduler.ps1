# PowerShell script pentru configurarea Task Scheduler
# Ruleaza heartbeat_sender.py zilnic de la 08:00

$ErrorActionPreference = "Stop"

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Configurare Task Scheduler - Heartbeat Sender" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# Căile către fișiere
$scriptPath = "G:\ComputerMonitor\start_heartbeat_scheduled.bat"
$workingDir = "G:\ComputerMonitor"
$pythonScript = "G:\ComputerMonitor\heartbeat_sender.py"

# Verifică dacă fișierele există
if (-not (Test-Path $scriptPath)) {
    Write-Host "EROARE: Nu se gaseste $scriptPath" -ForegroundColor Red
    exit 1
}

if (-not (Test-Path $pythonScript)) {
    Write-Host "EROARE: Nu se gaseste $pythonScript" -ForegroundColor Red
    exit 1
}

# Numele task-ului
$taskName = "ComputerMonitor_HeartbeatSender"

Write-Host "Verificare daca task-ul exista deja..." -ForegroundColor Yellow
try {
    $existingTask = Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue
    if ($existingTask) {
        Write-Host "Task-ul exista deja. Il elimin..." -ForegroundColor Yellow
        Unregister-ScheduledTask -TaskName $taskName -Confirm:$false
    }
} catch {
    # Task-ul nu există, continuăm
}

Write-Host "Creare task scheduler..." -ForegroundColor Green

# Acțiunea (Action) - rulează scriptul batch
$action = New-ScheduledTaskAction -Execute "cmd.exe" -Argument "/c `"$scriptPath`"" -WorkingDirectory $workingDir

# Trigger - zilnic de la 08:00
$trigger = New-ScheduledTaskTrigger -Daily -At "08:00"

# Setări
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -RunOnlyIfNetworkAvailable -DontStopOnIdleEnd

# Principiu - rulează ca utilizatorul curent
$principal = New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\$env:USERNAME" -LogonType Interactive -RunLevel Highest

# Descriere
$description = "Porneste heartbeat_sender.py pentru monitorizarea calculatorului. Ruleaza zilnic de la 08:00."

# Creează task-ul
try {
    Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Description $description -Force | Out-Null
    
    Write-Host ""
    Write-Host "Task Scheduler configurat cu succes!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Detalii:" -ForegroundColor Cyan
    Write-Host "  - Nume task: $taskName" -ForegroundColor White
    Write-Host "  - Ruleaza: Zilnic de la 08:00" -ForegroundColor White
    Write-Host "  - Script: $scriptPath" -ForegroundColor White
    Write-Host ""
    Write-Host "Pentru a verifica task-ul, ruleaza:" -ForegroundColor Yellow
    Write-Host "  Get-ScheduledTask -TaskName '$taskName' | Format-List" -ForegroundColor White
    Write-Host ""
    Write-Host "Pentru a testa task-ul manual:" -ForegroundColor Yellow
    Write-Host "  Start-ScheduledTask -TaskName '$taskName'" -ForegroundColor White
    Write-Host ""
    Write-Host "Pentru a dezactiva task-ul:" -ForegroundColor Yellow
    Write-Host "  Disable-ScheduledTask -TaskName '$taskName'" -ForegroundColor White
    Write-Host ""
    Write-Host "Pentru a sterge task-ul:" -ForegroundColor Yellow
    Write-Host "  Unregister-ScheduledTask -TaskName '$taskName' -Confirm:`$false" -ForegroundColor White
    
} catch {
    Write-Host ""
    Write-Host "EROARE la crearea task-ului:" -ForegroundColor Red
    Write-Host $_.Exception.Message -ForegroundColor Red
    Write-Host ""
    Write-Host "Incearca sa rulezi PowerShell ca Administrator!" -ForegroundColor Yellow
    exit 1
}

Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Configurare finalizata!" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
