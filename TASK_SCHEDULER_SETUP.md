# Configurare Task Scheduler pentru Heartbeat Sender

## Instrucțiuni rapide

1. **Rulează scriptul de configurare:**
   - Click dublu pe `setup_task_admin.bat`
   - Sau click dreapta → "Run as administrator"
   - Scriptul va cere permisiuni de administrator (UAC prompt)

2. **Verifică configurarea:**
   - Deschide Task Scheduler (caută "Task Scheduler" în Start Menu)
   - Găsește task-ul: `ComputerMonitor_HeartbeatSender`
   - Verifică că este activat și programat zilnic la 08:00

## Detalii

- **Nume task:** `ComputerMonitor_HeartbeatSender`
- **Programare:** Zilnic de la 08:00 AM
- **Script:** `start_heartbeat_scheduled.bat` → `heartbeat_sender.py`
- **Funcție:** Pornește automat `heartbeat_sender.py` care trimite heartbeat-uri la NTFY

## Comenzi utile (din PowerShell sau CMD)

### Verifică task-ul:
```cmd
schtasks /Query /TN "ComputerMonitor_HeartbeatSender" /V /FO LIST
```

### Testează task-ul manual (rulează acum):
```cmd
schtasks /Run /TN "ComputerMonitor_HeartbeatSender"
```

### Dezactivează task-ul (temporar):
```cmd
schtasks /Change /TN "ComputerMonitor_HeartbeatSender" /DISABLE
```

### Activează task-ul:
```cmd
schtasks /Change /TN "ComputerMonitor_HeartbeatSender" /ENABLE
```

### Șterge task-ul:
```cmd
schtasks /Delete /TN "ComputerMonitor_HeartbeatSender" /F
```

## Notă importantă

Task-ul pornește `heartbeat_sender.py` la 08:00, dar scriptul rulează continuu (până când oprești laptopul sau închizi scriptul).

Dacă oprești laptopul sau închizi scriptul, GitHub Actions va detecta că nu mai există heartbeat-uri recente și va trimite alerte.

