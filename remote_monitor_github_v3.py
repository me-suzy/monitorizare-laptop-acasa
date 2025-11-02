#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Remote Monitor pentru GitHub Actions - Versiunea 3
Verifică heartbeat-urile din NTFY pentru a detecta dacă calculatorul este activ
Versiune simplificată și mai robustă
"""

import os
import sys
import io
from datetime import datetime, timedelta
from dotenv import load_dotenv
import requests

# Fix encoding pentru Windows console
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
    except:
        pass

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

def check_heartbeat_simple():
    """
    Verifică heartbeat-uri prin citirea fișierului last_heartbeat.json
    heartbeat_sender.py salvează timestamp-ul în acest fișier
    """
    if not ntfy_topic:
        return False, None, "NTFY_TOPIC nu este configurat"
    
    try:
        # Verifică fișierul last_heartbeat.json care este actualizat de heartbeat_sender.py
        heartbeat_file = 'last_heartbeat.json'
        
        # Debug: afișează calea absolută
        abs_path = os.path.abspath(heartbeat_file)
        print(f"Se cauta fișier: {abs_path}")
        
        if not os.path.exists(heartbeat_file):
            # Lista fișierele din directorul curent pentru debugging
            try:
                files_in_dir = os.listdir('.')
                print(f"Fișiere găsite în director: {files_in_dir}")
            except Exception as e:
                print(f"Nu s-au putut lista fișierele: {e}")
            
            return False, None, f"Fișier {heartbeat_file} nu există la {abs_path} - heartbeat_sender.py nu rulează sau nu a trimis niciodată heartbeat"
        
        try:
            import json
            with open(heartbeat_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if 'timestamp_unix' not in data:
                return False, None, "Fișier heartbeat invalid - lipsă timestamp_unix"
            
            last_time = datetime.fromtimestamp(data['timestamp_unix'])
            time_diff = datetime.now() - last_time
            minutes_diff = time_diff.total_seconds() / 60
            
            if minutes_diff <= heartbeat_timeout:
                ip = data.get('ip', 'Unknown')
                status = data.get('status', 'Unknown')
                return True, last_time, f"Heartbeat detectat recent ({int(minutes_diff)} min) - IP: {ip}, Status: {status}"
            else:
                return False, last_time, f"Heartbeat prea vechi ({int(minutes_diff)} min) - calculator posibil inactiv"
        
        except json.JSONDecodeError:
            return False, None, f"Fișier {heartbeat_file} corupt sau invalid JSON"
        except Exception as e:
            return False, None, f"Eroare citire {heartbeat_file}: {str(e)[:150]}"
            
    except Exception as e:
        return False, None, f"Eroare: {str(e)[:150]}"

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
        is_active, last_heartbeat, status_message = check_heartbeat_simple()
        
        if is_active:
            print(f"OK {status_message}")
            return True, status_message
        else:
            print(f"EROARE {status_message}")
            
            # Trimite alertă dacă calculatorul pare inactiv
            alert_message = f"""
Calculator Inactiv Detectat!

Status: {status_message}
Timp verificare: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Posibile cauze:
- Calculatorul este inchis
- Scriptul heartbeat_sender.py nu ruleaza
- Conexiunea la internet este pierduta
- Laptopul a fost furat/deconectat

Verifica imediat statusul calculatorului!
            """
            
            send_ntfy("Calculator Inactiv", alert_message.strip())
            send_telegram(alert_message.strip())
            
            return False, status_message
            
    except Exception as e:
        error_msg = f"Eroare verificare: {e}"
        print(f"EROARE {error_msg}")
        return False, error_msg

if __name__ == "__main__":
    print("=" * 60)
    print("Computer Monitor - Remote Check (GitHub Actions)")
    print("=" * 60)
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Working directory: {os.getcwd()}")
    print(f"Files in directory: {os.listdir('.')}")
    print("=" * 60)
    
    try:
        is_active, status_message = check_computer_status()
        
        if is_active:
            print(f"\n✓ OK Calculator ACTIV")
            print(f"Status: {status_message}")
            sys.exit(0)
        else:
            print(f"\n⚠ EROARE Calculator INACTIV: {status_message}")
            # Nu facem exit(1) pentru a permite workflow-ului să continue
            # și să trimită notificări prin step-ul de notificare
            sys.exit(1)
    except Exception as e:
        import traceback
        error_msg = f"Eroare neașteptată: {str(e)}"
        print(f"\n❌ EROARE CRITICA: {error_msg}")
        print(traceback.format_exc())
        sys.exit(1)

