@echo off
REM Script care cere permisiuni de administrator si apoi configureaza Task Scheduler

REM Verifica daca ruleaza ca administrator
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo Ruleaza scriptul ca Administrator...
    REM Re-ruleaza scriptul ca administrator
    powershell -Command "Start-Process '%~f0' -Verb RunAs"
    exit /b
)

REM Aici avem permisiuni de administrator
echo ============================================================
echo Configurare Task Scheduler - Heartbeat Sender
echo ============================================================
echo.

set TASK_NAME=ComputerMonitor_HeartbeatSender
set SCRIPT_PATH=G:\ComputerMonitor\start_heartbeat_scheduled.bat
set WORKING_DIR=G:\ComputerMonitor

REM Verifica daca task-ul exista deja si il sterge
echo Verificare daca task-ul exista deja...
schtasks /Query /TN "%TASK_NAME%" >nul 2>&1
if %errorlevel% equ 0 (
    echo Task-ul exista deja. Il elimin...
    schtasks /Delete /TN "%TASK_NAME%" /F >nul 2>&1
)

echo Creare task scheduler...
echo.

REM Creeaza task-ul nou - zilnic de la 08:00
schtasks /Create /TN "%TASK_NAME%" ^
    /TR "cmd.exe /c \"%SCRIPT_PATH%\"" ^
    /SC DAILY ^
    /ST 08:00 ^
    /RL HIGHEST ^
    /F ^
    /RU "%USERDOMAIN%\%USERNAME%"

if %errorlevel% equ 0 (
    echo.
    echo ============================================================
    echo Task Scheduler configurat cu succes!
    echo ============================================================
    echo.
    echo Detalii:
    echo   - Nume task: %TASK_NAME%
    echo   - Ruleaza: Zilnic de la 08:00
    echo   - Script: %SCRIPT_PATH%
    echo.
    echo Task-ul va porni automat zilnic de la 08:00
    echo Heartbeat sender va rula continuu si va trimite
    echo heartbeat-uri la NTFY la fiecare 5 minute.
    echo.
) else (
    echo.
    echo EROARE la crearea task-ului!
    echo Verifica permisiunile si incearca din nou.
    echo.
    pause
    exit /b 1
)

echo.
pause

