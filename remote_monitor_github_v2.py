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
            # NTFY returnează mesaje în format SSE
            response = requests.get(url, stream=True, timeout=10, headers={'Accept': 'text/event-stream'})
            
            if response.status_code == 200:
                # Parsează mesajele SSE (Server-Sent Events)
                # Format NTFY SSE:
                # event: message
                # id: [message_id]  
                # data: [message_content]
                # [empty line]
                
                current_event = {}
                lines_read = 0
                max_lines = 100  # Limitează numărul de linii pentru a evita loop infinit
                
                for line_bytes in response.iter_lines():
                    if lines_read >= max_lines:
                        break
                    lines_read += 1
                    
                    try:
                        line = line_bytes.decode('utf-8', errors='ignore') if isinstance(line_bytes, bytes) else line_bytes
                    except:
                        continue
                    
                    if not line.strip():
                        # Linie goală = sfârșitul unui mesaj SSE complet
                        if current_event.get('data'):
                            data = current_event.get('data', '')
                            # Verifică dacă este heartbeat
                            if 'HEARTBEAT' in data.upper() or 'heartbeat' in data.lower() or 'ONLINE' in data.upper():
                                heartbeat_found = True
                                # Încearcă să extragă timestamp
                                if 'x-timestamp' in current_event:
                                    try:
                                        ts = int(current_event['x-timestamp'])
                                        last_heartbeat_time = datetime.fromtimestamp(ts)
                                    except:
                                        last_heartbeat_time = datetime.now()
                                else:
                                    # Dacă nu avem timestamp, folosim acum
                                    last_heartbeat_time = datetime.now()
                                break
                        current_event = {}
                        continue
                    
                    # Parsează linia SSE
                    if ':' in line:
                        key, value = line.split(':', 1)
                        key = key.strip().lower()
                        value = value.strip()
                        
                        # Salvează în event dict
                        if key == 'id':
                            current_event['id'] = value
                        elif key == 'event':
                            current_event['event'] = value
                        elif key == 'data':
                            # Data poate continua pe mai multe linii
                            if 'data' not in current_event:
                                current_event['data'] = value
                            else:
                                current_event['data'] += '\n' + value
                        elif key == 'x-timestamp' or key.startswith('x-'):
                            current_event[key] = value
                        elif 'tag' in key and 'heartbeat' in value.lower():
                            # Tag heartbeat găsit
                            heartbeat_found = True
                            last_heartbeat_time = datetime.now()
                            break
                    
        except requests.exceptions.Timeout:
            # Timeout - înseamnă că nu există mesaje noi în intervalul specificat
            # Dacă topic-ul este gol sau nu are mesaje recente, timeout-ul este normal
            pass
        except Exception as e:
            return False, None, f"Eroare subscription: {str(e)[:100]}"
        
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
            print(f"OK {status_message}")
            return True, status_message
        else:
            print(f"EROARE {status_message}")
            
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
        print(f"EROARE {error_msg}")
        return False, error_msg

if __name__ == "__main__":
    import sys
    import io
    # Fix encoding for Windows console
    if sys.stdout.encoding != 'utf-8':
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    
    print("=" * 60)
    print("Computer Monitor - Remote Check (GitHub Actions)")
    print("=" * 60)
    
    is_active, status_message = check_computer_status()
    
    if is_active:
        print(f"\nOK Calculator ACTIV")
        sys.exit(0)
    else:
        print(f"\nEROARE Calculator INACTIV: {status_message}")
        sys.exit(1)

