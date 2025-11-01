@echo off
echo ================================================
echo Setup Telegram - Quick Configuration
echo ================================================
echo.
echo Pasul 1: Creeaza bot la @BotFather
echo Pasul 2: Obtine Chat ID de la @userinfobot
echo.
echo Apoi introdu datele de mai jos:
echo.

set /p BOT_TOKEN="Bot Token: "
set /p CHAT_ID="Chat ID: "

echo.
echo Configurare in .env...

cd /d %~dp0

REM Citeste .env si actualizeaza
powershell -Command "$content = Get-Content .env -Raw; $content = $content -replace 'TELEGRAM_BOT_TOKEN=.*', 'TELEGRAM_BOT_TOKEN=%BOT_TOKEN%'; $content = $content -replace 'TELEGRAM_CHAT_ID=.*', 'TELEGRAM_CHAT_ID=%CHAT_ID%'; if ($content -notmatch 'TELEGRAM_BOT_TOKEN=') { $content += \"`nTELEGRAM_BOT_TOKEN=%BOT_TOKEN%`n\" }; if ($content -notmatch 'TELEGRAM_CHAT_ID=') { $content += \"TELEGRAM_CHAT_ID=%CHAT_ID%`n\" }; Set-Content .env $content"

echo.
echo Configurare completata!
echo.
echo Testeaza acum cu:
echo   python telegram_notifier.py
echo.
pause

