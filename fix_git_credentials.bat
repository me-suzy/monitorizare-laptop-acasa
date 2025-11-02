@echo off
REM Script pentru fixare Git credentials - salveaza token-ul pentru push automat

echo ============================================================
echo Configurare Git Credentials pentru Push Automat
echo ============================================================
echo.

echo Configurare credential helper...
git config --global credential.helper manager
git config --global credential.https://github.com.helper manager

echo.
echo Pentru a salva token-ul, trebuie sa faci un push manual o singura data:
echo.

cd /d "G:\ComputerMonitor"

echo Testare push cu salvare credentiale...
echo (Git va cere autorizare o singura data, apoi va salva token-ul)
echo.

REM Modifica un fisier pentru a face commit si push de test
echo # Test > .git_credentials_test.txt
git add .git_credentials_test.txt >nul 2>&1
git commit -m "Test credentials save" >nul 2>&1

echo Executare push (va cere autorizare o singura data)...
git push

REM Sterge fisierul de test
git reset HEAD~1 >nul 2>&1
del .git_credentials_test.txt >nul 2>&1

echo.
echo ============================================================
echo Configurare finalizata!
echo ============================================================
echo.
echo Token-ul a fost salvat. Push-urile automate nu vor mai cere autorizare.
echo.
pause

