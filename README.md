# 🖥️ Computer Monitor

Aplicație Python pentru monitorizarea în timp real a calculatorului - detectează schimbările de locație și statusul calculatorului, trimite notificări prin NTFY.

## ✨ Funcționalități

- ✅ Monitorizează locația calculatorului (bazată pe IP)
- ✅ Detectează schimbări de locație
- ✅ Verifică statusul calculatorului (deschis/închis)
- ✅ Trimite notificări prin NTFY
- ✅ Suport pentru integrare Telegram prin NTFY
- ✅ Salvează istoricul locațiilor

## 🚀 Instalare

1. **Clonează sau copiază proiectul**
```bash
cd G:\ComputerMonitor
```

2. **Instalează dependențele**
```bash
pip install -r requirements.txt
```

3. **Configurează NTFY**

   a. Creează un topic NTFY:
   - Mergi pe https://ntfy.sh
   - Alege un nume unic pentru topic (ex: `monitor-laptop-2024`)
   - Notează numele topic-ului

   b. Pentru integrare Telegram (opțional):
   - Creează un bot Telegram folosind [@BotFather](https://t.me/botfather)
   - Obține token-ul botului
   - Obține chat ID-ul tău (poți folosi [@userinfobot](https://t.me/userinfobot))
   - Configurează NTFY să trimită notificări către Telegram

4. **Configurează aplicația**
```bash
# Copiază fișierul de configurare
copy config.example.env .env

# Editează .env și completează:
# - NTFY_TOPIC=your_topic_name
# - NTFY_SERVER=https://ntfy.sh (sau alt server NTFY)
```

## 📖 Utilizare

### Rulare normală
```bash
python computer_monitor.py
```

Aplicația va:
- Verifica locația la fiecare X minute (configurat în `.env`)
- Trimite notificare când locația se schimbă cu mai mult de X km
- Salva locația curentă în `monitor_data.json`

### Rulare în background (Windows)

Creează un fișier `start_monitor.bat`:
```batch
@echo off
cd /d G:\ComputerMonitor
python computer_monitor.py
pause
```

Pentru a rula automat la pornirea calculatorului:
1. Creează un task în Task Scheduler
2. Setează trigger: "At startup"
3. Action: rulare `start_monitor.bat`

### Rulare ca serviciu Windows (avansat)

Poți folosi NSSM (Non-Sucking Service Manager) pentru a rula aplicația ca serviciu Windows.

## 📱 Configurare NTFY + Telegram

1. **Creează bot Telegram:**
   - Mesajează [@BotFather](https://t.me/botfather)
   - `/newbot` și urmează instrucțiunile
   - Salvează token-ul

2. **Obține Chat ID:**
   - Mesajează [@userinfobot](https://t.me/userinfobot)
   - Copiază ID-ul tău

3. **Configurează NTFY pentru Telegram:**
   - NTFY nu are integrare directă cu Telegram
   - Poți folosi un webhook sau script intermediar
   - Sau folosește API-ul Telegram direct (vezi `telegram_notifier.py`)

## 🔔 Tipuri de notificări

1. **Schimbare locație** - Când calculatorul se mută într-o locație nouă (distanță > prag setat)
2. **Monitor activ** - Când monitorizarea pornește
3. **Monitor oprire** - Când monitorizarea se oprește manual
4. **Calculator închis** - Când scriptul detectează că calculatorul se închide

## ⚙️ Configurare

Variabile în `.env`:

- `NTFY_TOPIC` - Numele topic-ului NTFY
- `NTFY_SERVER` - Server NTFY (implicit: https://ntfy.sh)
- `CHECK_INTERVAL_MINUTES` - Interval verificare (minute)
- `LOCATION_CHANGE_THRESHOLD_KM` - Prag distanță pentru alertă (km)

## 📊 Date salvate

Aplicația salvează în `monitor_data.json`:
- Locația curentă (oraș, țară, coordonate)
- IP-ul curent
- Data ultimei verificări

## 🔒 Securitate

- Nu partaja topic-ul NTFY public
- Folosește un nume de topic unic și greu de ghicit
- Nu comite fișierul `.env` în git

## 🐛 Troubleshooting

**Notificările nu se trimit:**
- Verifică că topic-ul NTFY este corect
- Verifică conexiunea la internet
- Testează topic-ul manual: `curl -d "Test" https://ntfy.sh/your_topic`

**Locația este incorectă:**
- IP-ul public poate fi al providerului de internet
- La VPN activ, locația va fi cea a serverului VPN

**Calculatorul apare ca "închis":**
- Verifică că scriptul rulează continuu
- Pentru monitorizare de la distanță, folosește `remote_monitor.py`

## 📝 Licență

MIT License

