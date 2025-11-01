#!/usr/bin/env python3
"""
Remote Monitor pentru GitHub Actions - Versiunea 2
Verifică heartbeat-urile din NTFY pentru a detecta dacă calculatorul este activ
"""

import os
import sys
import json
from datetime import datetime, timedelta
from dotenv import load_dotenv
import requests

# Încarcă variabilele din environment (GitHub Secrets)
load_dotenv()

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
            'text': message,
            'parse_mode': 'HTML'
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

def check_heartbeat_via_subscription():
    """
    Verifică ultimul heartbeat prin subscription SSE la NTFY
    Returnează (is_active, last_heartbeat_time, message)
    """
    if not ntfy_topic:
        return False, None, "NTFY_TOPIC nu este configurat"
    
    try:
        # Folosim SSE pentru a obține ultimele mesaje
        # NTFY permite subscription cu parametru 'since' pentru mesaje recente
        url = f"{ntfy_server}/{ntfy_topic}?since=5m"  # Mesaje din ultimele 5 minute
        
        heartbeat_found = False
        last_heartbeat_time = None
        
        try:
            response = requests.get(url, stream=True, timeout=10)
            
            if response.status_code == 200:
                # Parsează mesajele SSE
                for line in response.iter_lines():
                    if line:
                        line_str = line.decode('utf-8', errors='ignore')
                        
                        # Verifică dacă linia conține date despre heartbeat
                        if 'event: message' in line_str.lower() or 'data:' in line_str.lower():
                            heartbeat_found = True
                            # Încearcă să extragă timestamp din mesaj
                            if 'timestamp' in line_str.lower() or 'heartbeat' in line_str.lower():
                                # Mesaj heartbeat găsit
                                last_heartbeat_time = datetime.now()
                                break
                        
                        # Dacă găsim mesaj cu tag heartbeat sau emoji heartbeat
                        if 'heartbeat' in line_str.lower() or '💓' in line_str or 'HEARTBEAT' in line_str:
                            heartbeat_found = True
                            last_heartbeat_time = datetime.now()
                            break
                            
        except requests.exceptions.Timeout:
            # Timeout - înseamnă că nu există mesaje noi
            pass
        except Exception as e:
            return False, None, f"Eroare subscription: {e}"
        
        if heartbeat_found and last_heartbeat_time:
            time_diff = datetime.now() - last_heartbeat_time
            if time_diff.total_seconds() / 60 <= heartbeat_timeout:
                return True, last_heartbeat_time, f"Heartbeat primit recent ({int(time_diff.total_seconds() / 60)} minute)"
            else:
                return False, last_heartbeat_time, f"Heartbeat prea vechi ({int(time_diff.total_seconds() / 60)} minute)"
        else:
            return False, None, "Nu s-a gasit heartbeat recent"
            
    except Exception as e:
        return False, None, f"Eroare: {e}"

def check_computer_status():
    """Verifică statusul calculatorului verificând heartbeat-urile"""
    if not ntfy_topic:
        print("EROARE: NTFY_TOPIC nu este configurat!")
        return False, "NTFY_TOPIC lipsa"
    
    try:
        print(f"Verificare heartbeat-uri din topic: {ntfy_topic}")
        print(f"Timeout: {heartbeat_timeout} minute")
        print(f"Server: {ntfy_server}")
        
        # Verifică heartbeat-uri
        is_active, last_heartbeat, status_message = check_heartbeat_via_subscription()
        
        if is_active:
            print(f"✓ {status_message}")
            return True, status_message
        else:
            print(f"✗ {status_message}")
            
            # Trimite alertă dacă calculatorul pare inactiv
            alert_message = f"""
⚠️ Calculator Inactiv Detectat!

Status: {status_message}
Timp verificare: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Posibile cauze:
- Calculatorul este inchis
- Scriptul heartbeat_sender.py nu ruleaza
- Conexiunea la internet este pierduta
- Laptopul a fost furat/deconectat

Verifica imediat statusul calculatorului!
            """
            
            send_ntfy("⚠️ Calculator Inactiv", alert_message.strip())
            send_telegram(alert_message.strip())
            
            return False, status_message
            
    except Exception as e:
        error_msg = f"Eroare verificare: {e}"
        print(f"✗ {error_msg}")
        return False, error_msg

if __name__ == "__main__":
    print("=" * 60)
    print("Computer Monitor - Remote Check (GitHub Actions)")
    print("=" * 60)
    
    is_active, status_message = check_computer_status()
    
    if is_active:
        print(f"\n✓ Calculator ACTIV")
        sys.exit(0)
    else:
        print(f"\n✗ Calculator INACTIV: {status_message}")
        sys.exit(1)

