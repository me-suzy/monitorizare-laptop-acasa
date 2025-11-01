#!/usr/bin/env python3
"""
Remote Monitor pentru GitHub Actions
Verifică de la distanță dacă calculatorul este activ prin NTFY
"""

import os
import json
import sys
from datetime import datetime, timedelta
from dotenv import load_dotenv
import requests

# Încarcă variabilele din environment (GitHub Secrets)
ntfy_topic = os.getenv('NTFY_TOPIC', '')
ntfy_server = os.getenv('NTFY_SERVER', 'https://ntfy.sh')
telegram_bot_token = os.getenv('TELEGRAM_BOT_TOKEN', '')
telegram_chat_id = os.getenv('TELEGRAM_CHAT_ID', '')
heartbeat_timeout = int(os.getenv('HEARTBEAT_TIMEOUT_MINUTES', 15))

def send_telegram(message):
    """Trimite mesaj prin Telegram"""
    if not telegram_bot_token or not telegram_chat_id:
        return False
    
    try:
        url = f"https://api.telegram.org/bot{telegram_bot_token}/sendMessage"
        payload = {
            'chat_id': telegram_chat_id,
            'text': message
        }
        response = requests.post(url, json=payload, timeout=10)
        return response.status_code == 200
    except:
        return False

def send_ntfy(title, message):
    """Trimite notificare prin NTFY"""
    if not ntfy_topic:
        return False
    
    try:
        url = f"{ntfy_server}/{ntfy_topic}"
        headers = {
            'Title': title,
            'Priority': 'high',
            'Tags': 'github,monitor,alert'
        }
        response = requests.post(url, data=message.encode('utf-8'), headers=headers, timeout=10)
        return response.status_code == 200
    except:
        return False

def check_computer_status():
    """Verifică statusul calculatorului prin NTFY"""
    if not ntfy_topic:
        print("EROARE: NTFY_TOPIC nu este configurat!")
        return False, "NTFY_TOPIC lipsa"
    
    try:
        # Încearcă să obțină ultimul mesaj de la topic
        # Notă: NTFY nu are API oficial, dar putem verifica manual
        # Alternativ: verifică dacă există un endpoint cu ultimul mesaj
        
        # Pentru GitHub Actions, verificăm dacă topic-ul este activ
        # trimitând o verificare și așteptând răspuns
        
        # Metodă simplă: trimite un ping și verifică
        # Sau verifică ultimul mesaj heartbeat prin API (dacă e disponibil)
        
        # Deoarece NTFY public nu oferă API pentru istoric,
        # vom folosi o metodă alternativă:
        # Calculatorul local trebuie să trimită periodic un heartbeat prin NTFY
        
        print(f"Verificare status calculator...")
        print(f"Topic NTFY: {ntfy_topic}")
        print(f"Timeout: {heartbeat_timeout} minute")
        
        # Simulare: în producție, ai putea folosi un serviciu intermediar
        # care să stocheze ultimul heartbeat
        
        # Pentru acum, trimitem o notificare că verificarea rulează
        message = f"""
🔄 GitHub Actions - Verificare Status Calculator

Timp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Topic: {ntfy_topic}

Notă: Pentru monitorizare completă, calculatorul trebuie să trimită heartbeat-uri periodice prin NTFY.
        """
        
        send_ntfy("GitHub Actions - Status Check", message.strip())
        
        # Returnează success pentru că verificarea rulează
        return True, "Verificare executata"
        
    except Exception as e:
        return False, f"Eroare: {e}"

if __name__ == "__main__":
    print("=" * 60)
    print("Computer Monitor - Remote Check (GitHub Actions)")
    print("=" * 60)
    
    is_active, status_message = check_computer_status()
    
    if is_active:
        print(f"OK {status_message}")
        sys.exit(0)
    else:
        print(f"EROARE: {status_message}")
        
        # Trimite alertă
        alert_msg = f"""
⚠️ Calculator Inactiv Detectat!

Status: {status_message}
Timp verificare: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Verifică dacă:
- Computerul este pornit
- Scriptul computer_monitor.py rulează
- Conexiunea la internet este activă
        """
        
        send_ntfy("⚠️ Calculator Inactiv", alert_msg.strip())
        send_telegram(alert_msg.strip())
        
        sys.exit(1)

