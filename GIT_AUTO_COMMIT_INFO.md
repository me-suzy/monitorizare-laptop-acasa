# Git Auto-Commit pentru Heartbeat

## Ce face

`heartbeat_sender.py` face automat commit și push pentru `last_heartbeat.json` după fiecare heartbeat.

## Funcționalitate

1. **La fiecare heartbeat:**
   - Salvează `last_heartbeat.json` local
   - Verifică dacă fișierul a fost modificat
   - Face `git add last_heartbeat.json`
   - Face `git commit` cu mesaj automat
   - Face `git push` în background (non-blocking)

2. **Verificări de siguranță:**
   - Verifică dacă suntem într-un repository git
   - Verifică dacă există modificări înainte de commit
   - Nu blochează trimiterea heartbeat-ului dacă git eșuează

## Configurare

În `.env`, poți dezactiva auto-commit dacă este necesar:
```
HEARTBEAT_GIT_AUTO_COMMIT=false
```

Default: `true` (activat)

## Important

- Push-ul se face în background, deci nu blochează trimiterea heartbeat-urilor
- Dacă git eșuează (ex: nu există credențiale), heartbeat-ul este încă trimis prin NTFY
- Git trebuie să fie instalat și configurat (credențiale salvate)

## Verificare

Pentru a verifica dacă funcționează:

1. Rulează manual `heartbeat_sender.py`
2. Așteaptă un heartbeat (5 minute)
3. Verifică repository-ul: ar trebui să vezi un nou commit cu "Heartbeat update..."

## Troubleshooting

Dacă auto-commit nu funcționează:

1. Verifică că Git este instalat:
   ```cmd
   git --version
   ```

2. Verifică credențialele Git:
   ```cmd
   git config --global user.name
   git config --global user.email
   ```

3. Testează manual:
   ```cmd
   cd G:\ComputerMonitor
   git add last_heartbeat.json
   git commit -m "Test"
   git push
   ```

4. Dacă primești erori de autentificare:
   - Configurați credențialele Git
   - Sau folosiți SSH keys în loc de HTTPS

