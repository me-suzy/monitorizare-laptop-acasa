# 📤 Deploy pe GitHub - Ghid Rapid

## Comenzi Rapide

```bash
cd G:\ComputerMonitor

# 1. Initializează git (dacă nu e deja)
git init

# 2. Adaugă toate fișierele
git add .

# 3. Commit
git commit -m "Initial commit - Computer Monitor"

# 4. Adaugă remote (înlocuiește TU_USERNAME)
git remote add origin https://github.com/TU_USERNAME/computer-monitor.git

# 5. Push
git branch -M main
git push -u origin main
```

## ⚙️ Configurare GitHub Secrets

După push, configurează Secrets în GitHub:
1. Settings → Secrets and variables → Actions
2. Adaugă: `NTFY_TOPIC`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`

Vezi `GITHUB_SETUP.md` pentru detalii complete.

