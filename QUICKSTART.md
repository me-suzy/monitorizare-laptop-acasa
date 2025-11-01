# 🚀 Quick Start Guide

## Pasul 1: Instalare dependențe

```bash
cd G:\ComputerMonitor
pip install -r requirements.txt
```

## Pasul 2: Configurare rapidă

```bash
python setup.py
```

Sau manual:
1. Copiază `config.example.env` în `.env`
2. Editează `.env` și completează `NTFY_TOPIC` cu un nume unic

## Pasul 3: Obține topic NTFY

1. Mergi pe https://ntfy.sh
2. Alege un nume unic pentru topic (ex: `monitor-laptop-2024-unique123`)
3. Notează numele topic-ului
4. Completează în `.env`: `NTFY_TOPIC=numele_topicului`

## Pasul 4: Testează NTFY

Testează că topic-ul funcționează:

```bash
curl -d "Test" https://ntfy.sh/numele_topicului
```

Ar trebui să vezi mesajul în browser pe https://ntfy.sh/numele_topicului

## Pasul 5: Pornește monitorizarea

```bash
python computer_monitor.py
```

## 📱 Telegram (Opțional)

1. **Creează bot:**
   - Mesajează [@BotFather](https://t.me/botfather)
   - `/newbot` → urmează instrucțiunile
   - Salvează token-ul

2. **Obține Chat ID:**
   - Mesajează [@userinfobot](https://t.me/userinfobot)
   - Copiază ID-ul tău

3. **Configurează:**
   - Adaugă în `.env`:
     ```
     TELEGRAM_BOT_TOKEN=token_botului
     TELEGRAM_CHAT_ID=id_ul_tau
     ```

## 🎯 Ce face aplicația?

- ✅ Verifică locația calculatorului la fiecare 5 minute (configurabil)
- ✅ Trimite notificare când locația se schimbă cu >10km (configurabil)
- ✅ Salvează istoricul locațiilor în `monitor_data.json`

## 🔍 Verificare remote (opțional)

Pentru a verifica de la distanță dacă calculatorul este activ:

```bash
python remote_monitor.py once
```

## ⚠️ Notă importantă

- Topic-ul NTFY este public dacă folosești ntfy.sh public
- Folosește un nume greu de ghicit pentru securitate
- Pentru producție, consideră folosirea unui server NTFY privat

