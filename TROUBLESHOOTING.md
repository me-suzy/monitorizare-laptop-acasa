# Troubleshooting GitHub Actions Workflow

## Probleme comune

### 1. Workflow-ul eșuează cu "File not found"

**Symptom:** `last_heartbeat.json nu există`

**Cauze posibile:**
- Fișierul nu a fost commit-at în repository
- `heartbeat_sender.py` nu rulează local
- Laptopul este oprit sau fără internet

**Soluție:**
1. Verifică că `last_heartbeat.json` este în repository:
   ```bash
   git ls-files | grep last_heartbeat
   ```

2. Dacă lipsește, adaugă-l:
   ```bash
   git add last_heartbeat.json
   git commit -m "Add last_heartbeat.json to repository"
   git push
   ```

3. Asigură-te că `heartbeat_sender.py` rulează local și trimite heartbeat-uri

### 2. Workflow-ul eșuează cu "NTFY_TOPIC nu este configurat"

**Soluție:**
- Verifică că ai configurat GitHub Secrets:
  - `NTFY_TOPIC`
  - `NTFY_SERVER` (opțional, default: https://ntfy.sh)
  - `TELEGRAM_BOT_TOKEN`
  - `TELEGRAM_CHAT_ID`
  - `HEARTBEAT_TIMEOUT_MINUTES` (opțional, default: 15)

### 3. Workflow-ul eșuează dar calculatorul este activ

**Verifică:**
1. `heartbeat_sender.py` rulează local?
2. `last_heartbeat.json` este actualizat recent?
3. Timestamp-ul din `last_heartbeat.json` este recent (în ultimele 15 minute)?

### 4. Nu primești notificări

**Verifică:**
1. Telegram bot token și chat ID sunt corecte în GitHub Secrets?
2. NTFY topic este corect?
3. Workflow-ul rulează (verifică în Actions tab)?

## Debug workflow

Pentru a vedea exact ce se întâmplă în workflow:

1. Deschide repository-ul pe GitHub
2. Mergi la tab-ul "Actions"
3. Click pe workflow run-ul eșuat
4. Click pe job-ul "monitor"
5. Verifică log-urile pentru erori

## Testare locală

Poți testa scriptul local pentru a simula GitHub Actions:

```bash
# Setează variabilele de environment
export NTFY_TOPIC="your_topic"
export TELEGRAM_BOT_TOKEN="your_token"
export TELEGRAM_CHAT_ID="your_chat_id"

# Rulează scriptul
python remote_monitor_github_v3.py
```

## Verificare manuală

1. **Verifică că `last_heartbeat.json` există în repository:**
   ```bash
   git ls-files last_heartbeat.json
   ```

2. **Verifică conținutul fișierului:**
   ```bash
   cat last_heartbeat.json
   ```

3. **Verifică timestamp-ul:**
   - Timestamp-ul trebuie să fie recent (în ultimele 15 minute)
   - Dacă este vechi, `heartbeat_sender.py` nu rulează sau nu se conectează

4. **Verifică Task Scheduler:**
   ```cmd
   schtasks /Query /TN "ComputerMonitor_HeartbeatSender" /V /FO LIST
   ```

