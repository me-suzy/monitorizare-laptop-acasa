# 📱 Tipuri de Notificări

## 1. 🔄 Schimbare Locație

**Când apare:** Când calculatorul se mută într-o locație nouă (distanță > 10 km față de locația precedentă)

**Exemplu de notificare:**
```
📍 Schimbare Locație Detectată

🔄 Calculatorul s-a mutat într-o locație nouă!

Locația precedentă:
  • Oraș: Iași
  • Țară: Romania

Locația curentă:
  • Oraș: București
  • Țară: Romania
  • IP: 185.123.45.67

Distanță: 326.30 km

Timp: 2025-11-01 23:30:00
```

**Unde vezi notificarea:**
- Pe https://ntfy.sh/topicul-tau-ntfy-aici-0000 (în browser)
- Pe telefon (dacă ai instalat aplicația NTFY)
- Pe Telegram (dacă ai configurat)

---

## 2. 🖥️ Calculator Închis / Inactiv

**Când apare:** 
- Când scriptul detectează că calculatorul s-a închis (în modul actual, dacă scriptul nu mai rulează, nu poate trimite notificări)
- **Soluție:** Folosește `remote_monitor.py` pentru a verifica de la distanță

**Exemplu de notificare:**
```
🖥️ Calculator Închis

Calculatorul pare să fie închis la 2025-11-01 23:30:00
```

**Pentru monitorizare reală de la distanță:**
```bash
python remote_monitor.py once
```

---

## 3. 🖥️ Monitor Activ (Prima Pornire)

**Când apare:** La prima rulare a aplicației

**Exemplu:**
```
🖥️ Monitor Activ

Monitorizarea a fost inițializată.
Locație curentă: Iași, Romania
IP: 203.0.113.10
```

---

## 4. ⏹️ Monitor Oprire

**Când apare:** Când oprești aplicația manual (Ctrl+C)

**Exemplu:**
```
⏹️ Monitor Oprire

Monitorizarea calculatorului a fost oprită manual.
```

---

## 🔍 Cum Să Verifici Notificările

### În Browser:
1. Deschide: https://ntfy.sh/topicul-tau-ntfy-aici-0000
2. Vei vedea toate notificările în timp real
3. Poți activa notificări desktop din browser

### Pe Telefon:
1. Instalează aplicația NTFY: https://ntfy.sh/app
2. Abonează-te la topic: `topicul-tau-ntfy-aici-0000`
3. Vei primi notificări push

### Pe Telegram:
1. Configurează bot Telegram în `.env`
2. Vei primi notificări direct în Telegram

---

## ⚠️ Limitări Actuale

1. **Calculator închis:** Dacă laptopul se închide complet, scriptul nu mai rulează, deci nu poate trimite notificare. Pentru asta, folosește `remote_monitor.py` pe un alt computer/server.

2. **Detectare locație:** Locația este bazată pe IP-ul public, care poate fi:
   - Locația providerului de internet (nu exact locația ta)
   - Locația serverului VPN (dacă folosești VPN)

3. **Sensibilitate:** Schimbarea locației este detectată doar dacă distanța este > 10 km (configurabil în `.env`)

---

## 🚀 Testează Notificările

Pentru a simula notificări și a vedea cum arată:

```bash
# Test schimbare locație
python test_notifications.py
```

Sau manual:
```python
from computer_monitor import ComputerMonitor
m = ComputerMonitor()
m.send_notification("Test", "Mesaj de test")
```

