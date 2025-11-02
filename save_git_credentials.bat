@echo off
REM Script simplu pentru a salva Git credentials o singura data

echo ============================================================
echo Salvare Git Credentials pentru Push Automat
echo ============================================================
echo.
echo Acest script va face un push de test pentru a salva
echo token-ul GitHub in Git Credential Manager.
echo.
echo Token-ul este deja in URL, dar Git trebuie sa-l salveze.
echo.
pause

cd /d "G:\ComputerMonitor"

echo.
echo Executare push de test...
echo (Token-ul va fi salvat automat dupa prima rulare)
echo.

git push

if %errorlevel% equ 0 (
    echo.
    echo ============================================================
    echo SUCCESS! Token-ul a fost salvat.
    echo ============================================================
    echo.
    echo Push-urile automate din heartbeat_sender.py nu vor mai
    echo cere autorizare.
    echo.
) else (
    echo.
    echo ============================================================
    echo EROARE la push
    echo ============================================================
    echo.
    echo Verifica:
    echo 1. Token-ul este valid si nu a expirat
    echo 2. Ai conexiune la internet
    echo 3. Repository-ul este accesibil
    echo.
)

pause

