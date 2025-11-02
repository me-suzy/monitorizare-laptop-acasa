# Configurare Git Credentials pentru Push Automat

## Problema

GitHub cere autorizare la fiecare push automat din `heartbeat_sender.py`.

## Soluție

Trebuie să salvezi token-ul GitHub în Git Credential Manager.

## Metoda 1: Script automat (Recomandat)

1. **Rulează scriptul:**
   ```cmd
   cd G:\ComputerMonitor
   fix_git_credentials.bat
   ```

2. **Când Git cere autorizare:**
   - Introdu token-ul tău GitHub o singură dată
   - Git va salva automat token-ul pentru viitoarele push-uri

## Metoda 2: Manual

### Pasul 1: Configurează credential helper

```cmd
git config --global credential.helper manager
git config --global credential.https://github.com.helper manager
```

### Pasul 2: Face un push manual pentru a salva token-ul

```cmd
cd G:\ComputerMonitor
git push
```

Când Git cere autorizare, introduce token-ul tău GitHub. După prima dată, Git va salva automat token-ul.

## Metoda 3: Personal Access Token în URL (Permanente)

Dacă metodele de mai sus nu funcționează, poți folosi token-ul direct în URL (deja configurat, dar poate necesita actualizare):

```cmd
cd G:\ComputerMonitor
git remote set-url origin https://ghp_YOUR_TOKEN@github.com/me-suzy/monitorizare-laptop-acasa.git
```

**Notă:** Înlocuiește `YOUR_TOKEN` cu token-ul tău GitHub.

## Verificare

După configurare, testează:

```cmd
cd G:\ComputerMonitor
# Modifică last_heartbeat.json
git add last_heartbeat.json
git commit -m "Test"
git push
```

Dacă push-ul funcționează fără să ceară autorizare, configurarea este corectă.

## Troubleshooting

### Credential Manager nu funcționează

Dacă `credential.helper manager` nu funcționează pe Windows, încearcă:

```cmd
git config --global credential.helper wincred
```

Sau pentru Git 2.29+:

```cmd
git config --global credential.helper manager-core
```

### Token expirat

Dacă token-ul expiră, trebuie să-l regenerezi:

1. Mergi pe GitHub → Settings → Developer settings → Personal access tokens
2. Generează un token nou
3. Actualizează URL-ul remote:
   ```cmd
   git remote set-url origin https://ghp_NEW_TOKEN@github.com/me-suzy/monitorizare-laptop-acasa.git
   ```

### Testare pentru Task Scheduler

Pentru a testa dacă funcționează în Task Scheduler:

1. Opțiunea 1: Rulează manual `heartbeat_sender.py` și verifică dacă push-urile funcționează
2. Opțiunea 2: Creează un task de test în Task Scheduler care face push

