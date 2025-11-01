# 🚀 Setup GitHub - Repository Privat cu Actions

## Pasul 1: Creează Repository Privat

1. **Mergi pe GitHub.com** și loghează-te
2. **Click pe "+" (sus dreapta)** → "New repository"
3. **Completează:**
   - Repository name: `computer-monitor` (sau alt nume)
   - Description: "Monitorizează calculatorul - locație și status"
   - **Visibility: PRIVATE** ⭐ (IMPORTANT!)
   - **NU bifa** "Add a README file" (o avem deja)
4. **Click "Create repository"**

## Pasul 2: Configurează GitHub Secrets

După ce ai creat repository-ul:

1. **Mergi la Settings** → **Secrets and variables** → **Actions**
2. **Click "New repository secret"** și adaugă:

### Secret 1: NTFY_TOPIC
- Name: `NTFY_TOPIC`
- Value: `topicul-tau-ntfy-aici-0000` (sau topic-ul tău)

### Secret 2: TELEGRAM_BOT_TOKEN
- Name: `TELEGRAM_BOT_TOKEN`
- Value: `TOKENUL_TAU_TELEGRAM`

### Secret 3: TELEGRAM_CHAT_ID
- Name: `TELEGRAM_CHAT_ID`
- Value: `CHAT_ID_UL_TAU`

### Secret 4 (Opțional): NTFY_SERVER
- Name: `NTFY_SERVER`
- Value: `https://ntfy.sh`

### Secret 5 (Opțional): HEARTBEAT_TIMEOUT_MINUTES
- Name: `HEARTBEAT_TIMEOUT_MINUTES`
- Value: `15`

## Pasul 3: Upload Codul

### Metoda A - Git Command Line

```bash
cd G:\ComputerMonitor

# Initializează git (dacă nu e deja)
git init

# Adaugă toate fișierele
git add .

# Commit
git commit -m "Initial commit - Computer Monitor"

# Adaugă remote
git remote add origin https://github.com/TU_USERNAME/computer-monitor.git

# Push (înlocuiește TU_USERNAME cu username-ul tău GitHub)
git branch -M main
git push -u origin main
```

### Metoda B - GitHub Desktop

1. **Instalează GitHub Desktop** (dacă nu ai)
2. **File** → **Add Local Repository**
3. Selectează folderul `G:\ComputerMonitor`
4. **Commit** toate schimbările
5. **Publish repository** (selectează PRIVATE!)

## Pasul 4: Verifică GitHub Actions

1. **Mergi la repository-ul tău pe GitHub**
2. **Click pe tab-ul "Actions"**
3. **Ar trebui să vezi workflow-ul "Computer Monitor - Remote Check"**
4. **Click pe workflow** → **Run workflow** (pentru primul test)

## Cum Funcționează

- ⏰ **GitHub Actions rulează automat la fiecare 10 minute**
- 🔍 **Verifică statusul calculatorului prin NTFY**
- 📱 **Trimite notificări pe Telegram dacă calculatorul este inactiv**
- 🔒 **Repository-ul este PRIVAT** - doar tu poți vedea codul

## ⚠️ Important

1. **Nu comite fișierul `.env`** - este deja în `.gitignore`
2. **Toate datele sensibile sunt în GitHub Secrets**
3. **Repository-ul este PRIVAT** - doar tu ai acces

## 🔄 Pentru Monitorizare Completă

Pentru ca GitHub Actions să detecteze corect când calculatorul este inactiv:

1. **Rulează `computer_monitor.py` pe calculatorul tău local:**
   ```bash
   python computer_monitor.py
   ```

2. **Aplicația va trimite heartbeat-uri periodice prin NTFY**

3. **GitHub Actions verifică dacă heartbeat-urile sunt actualizate**

## 📊 Verificare Status

- **GitHub Actions tab** → vezi istoricul verificărilor
- **Dacă calculatorul este inactiv** → vei primi notificare pe Telegram
- **Actions rulează automat** → nu trebuie să faci nimic

## 🛠️ Troubleshooting

**Actions nu rulează?**
- Verifică că workflow-ul este în `.github/workflows/monitor.yml`
- Verifică că ai făcut commit și push

**Nu primești notificări?**
- Verifică GitHub Secrets (sunt corect configurate?)
- Verifică log-urile din Actions tab

**Repository nu este privat?**
- Mergi la Settings → Change repository visibility → Make private

