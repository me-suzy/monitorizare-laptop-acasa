# 🧪 Test Heartbeat - Ghid

## Test Local Rapid

1. **Rulează heartbeat sender:**
   ```bash
   python heartbeat_sender.py
   ```

2. **Verifică pe NTFY:**
   - Deschide: https://ntfy.sh/topicul-tau-ntfy-aici-0000
   - Ar trebui să vezi mesaje "HEARTBEAT" la fiecare 5 minute

3. **Test verificare heartbeat (simulare GitHub Actions):**
   ```bash
   python remote_monitor_github_v2.py
   ```

## Test Complet

### Scenariul 1: Calculator Activ

1. Rulează `heartbeat_sender.py`
2. Așteaptă 5 minute (sau modifică interval-ul în `.env`)
3. Rulează `remote_monitor_github_v2.py`
4. **Rezultat așteptat:** "✓ Calculator ACTIV"

### Scenariul 2: Calculator Inactiv

1. **NU** rulează `heartbeat_sender.py`
2. Așteaptă 15+ minute (timeout)
3. Rulează `remote_monitor_github_v2.py`
4. **Rezultat așteptat:** "✗ Calculator INACTIV"
5. **Plus:** Notificare pe Telegram

## Verificare GitHub Actions

1. Mergi pe: https://github.com/me-suzy/monitorizare-laptop-acasa/actions
2. Click pe workflow "Computer Monitor - Remote Check"
3. Click "Run workflow" pentru test manual
4. Verifică log-urile să vezi dacă detectează heartbeat-urile

## Troubleshooting

**Heartbeat-urile nu sunt detectate:**
- Verifică că `heartbeat_sender.py` rulează
- Verifică că topic-ul NTFY este corect în `.env`
- Verifică pe https://ntfy.sh/topicul-tau-ntfy-aici-0000 dacă vezi mesajele

**GitHub Actions nu detectează heartbeat-uri:**
- Verifică că topic-ul este configurat în Secrets
- Verifică log-urile din Actions pentru erori
- Verifică că timeout-ul nu este prea mic

