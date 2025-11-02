@echo off
REM Script pentru configurarea Task Scheduler folosind schtasks.exe
REM Ruleaza heartbeat_sender.py zilnic de la 08:00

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

REM Creeaza task-ul nou
schtasks /Create /TN "%TASK_NAME%" ^
    /TR "cmd.exe /c \"%SCRIPT_PATH%\"" ^
    /SC DAILY ^
    /ST 08:00 ^
    /RL HIGHEST ^
    /F ^
    /RU "%USERDOMAIN%\%USERNAME%"

if %errorlevel% equ 0 (
    echo.
    echo ✓ Task Scheduler configurat cu succes!
    echo.
    echo Detalii:
    echo   - Nume task: %TASK_NAME%
    echo   - Ruleaza: Zilnic de la 08:00
    echo   - Script: %SCRIPT_PATH%
    echo.
    echo Pentru a verifica task-ul, ruleaza:
    echo   schtasks /Query /TN "%TASK_NAME%" /V /FO LIST
    echo.
    echo Pentru a testa task-ul manual:
    echo   schtasks /Run /TN "%TASK_NAME%"
    echo.
    echo Pentru a dezactiva task-ul:
    echo   schtasks /Change /TN "%TASK_NAME%" /DISABLE
    echo.
    echo Pentru a sterge task-ul:
    echo   schtasks /Delete /TN "%TASK_NAME%" /F
    echo.
) else (
    echo.
    echo EROARE la crearea task-ului!
    echo Incearca sa rulezi acest script ca Administrator.
    echo.
    pause
    exit /b 1
)

echo ============================================================
echo Configurare finalizata!
echo ============================================================
echo.
pause

