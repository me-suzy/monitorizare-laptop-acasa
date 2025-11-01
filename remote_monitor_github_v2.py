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
        # Format: ?since=5m (ultimele 5 minute) sau ?since=all (toate)
        url = f"{ntfy_server}/{ntfy_topic}?since={heartbeat_timeout + 5}m"  # Mesaje din ultimele X+5 minute
        
        heartbeat_found = False
        last_heartbeat_time = None
        last_message_time = None
        
        try:
            # Subscribe la topic și primește mesaje prin SSE
            response = requests.get(url, stream=True, timeout=15, headers={'Accept': 'text/event-stream'})
            
            if response.status_code == 200:
                # Parsează mesajele SSE (Server-Sent Events)
                # Format SSE:
                # event: message
                # id: [message_id]
                # data: [message_content]
                # timestamp: [timestamp]
                
                current_event = {}
                for line in response.iter_lines(decode_unicode=True):
                    if not line:
                        # Linie goală = sfârșitul unui mesaj SSE
                        if current_event.get('data'):
                            # Verifică dacă este heartbeat
                            data = current_event.get('data', '')
                            if 'HEARTBEAT' in data.upper() or 'heartbeat' in data.lower():
                                heartbeat_found = True
                                # Încearcă să extragă timestamp din header
                                if 'X-Timestamp' in current_event:
                                    try:
                                        ts = int(current_event['X-Timestamp'])
                                        last_heartbeat_time = datetime.fromtimestamp(ts)
                                    except:
                                        last_heartbeat_time = datetime.now()
                                else:
                                    last_heartbeat_time = datetime.now()
                                last_message_time = last_heartbeat_time
                                break
                        current_event = {}
                        continue
                    
                    # Parsează linia SSE
                    if ':' in line:
                        key, value = line.split(':', 1)
                        key = key.strip().lower()
                        value = value.strip()
                        
                        if key == 'id':
                            current_event['id'] = value
                        elif key == 'event':
                            current_event['event'] = value
                        elif key == 'data':
                            current_event['data'] = value
                        elif key == 'x-timestamp':
                            current_event['X-Timestamp'] = value
                        elif 'heartbeat' in key or 'tag' in key:
                            # Tag sau header legat de heartbeat
                            if 'heartbeat' in value.lower():
                                heartbeat_found = True
                                last_heartbeat_time = datetime.now()
                                
                    # Timeout logic - dacă am primit mesaje dar nu heartbeat
                    # sau dacă nu primim nimic într-un timp rezonabil
                    # (implementat prin timeout-ul requests)
                    
        except requests.exceptions.Timeout:
            # Timeout - verifică dacă am primit ceva înainte
            pass
        except Exception as e:
            return False, None, f"Eroare subscription: {e}"
        
        # Dacă am găsit heartbeat, verifică dacă este recent
        if heartbeat_found and last_heartbeat_time:
            time_diff = datetime.now() - last_heartbeat_time
            minutes_diff = time_diff.total_seconds() / 60
            
            if minutes_diff <= heartbeat_timeout:
                return True, last_heartbeat_time, f"Heartbeat primit recent ({int(minutes_diff)} minute)"
            else:
                return False, last_heartbeat_time, f"Heartbeat prea vechi ({int(minutes_diff)} minute)"
        else:
            # Nu am găsit heartbeat recent
            # Verifică dacă am primit orice mesaj (poate topic-ul este gol)
            return False, None, "Nu s-a gasit heartbeat recent in topic"
            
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

