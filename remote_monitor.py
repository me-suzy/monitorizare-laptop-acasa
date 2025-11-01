#!/usr/bin/env python3
"""
Remote Monitor - Verifică de la distanță dacă calculatorul este activ
Folosește NTFY pentru a verifica dacă computerul trimite heartbeat-uri
"""

import os
import json
import time
from datetime import datetime, timedelta
from pathlib import Path
from dotenv import load_dotenv
import requests

load_dotenv()

class RemoteMonitor:
    def __init__(self):
        self.ntfy_topic = os.getenv('NTFY_TOPIC', 'computer-monitor')
        self.ntfy_server = os.getenv('NTFY_SERVER', 'https://ntfy.sh')
        self.heartbeat_timeout_minutes = int(os.getenv('HEARTBEAT_TIMEOUT_MINUTES', 15))
        
    def check_computer_status(self):
        """Verifică ultimul heartbeat prin NTFY"""
        try:
            # Folosește API-ul NTFY pentru a verifica ultimul mesaj
            # Notă: NTFY nu are API oficial pentru asta, dar putem folosi server-ul nostru
            
            # Alternativă: verifică fișierul local dacă rulează pe același computer
            data_file = Path('monitor_data.json')
            
            if not data_file.exists():
                return False, "Fișier de date nu există"
            
            with open(data_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            last_update_str = data.get('last_update', '')
            if not last_update_str:
                return False, "Nu există dată de actualizare"
            
            last_update = datetime.fromisoformat(last_update_str)
            time_since_update = datetime.now() - last_update
            timeout = timedelta(minutes=self.heartbeat_timeout_minutes)
            
            if time_since_update > timeout:
                return False, f"Ultimul heartbeat acum {time_since_update.total_seconds() / 60:.1f} minute"
            
            return True, f"Calculator activ (ultimul heartbeat acum {time_since_update.total_seconds() / 60:.1f} minute)"
            
        except Exception as e:
            return False, f"Eroare: {e}"
    
    def send_alert(self, message):
        """Trimite alertă către același topic NTFY"""
        try:
            url = f"{self.ntfy_server}/{self.ntfy_topic}"
            headers = {
                'Title': '⚠️ Computer Inactiv',
                'Priority': 'high',
                'Tags': 'alert,offline'
            }
            response = requests.post(url, data=message.encode('utf-8'), headers=headers, timeout=10)
            return response.status_code == 200
        except:
            return False
    
    def monitor(self):
        """Monitorizează statusul calculatorului"""
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Verificare status calculator...")
        
        is_active, status_message = self.check_computer_status()
        
        if is_active:
            print(f"✓ {status_message}")
        else:
            print(f"✗ {status_message}")
            alert = f"""
⚠️ Computer-ul pare să fie inactiv!

Status: {status_message}
Timp verificare: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Verifică dacă:
- Computerul este pornit
- Scriptul de monitorizare rulează
- Conexiunea la internet este activă
            """
            self.send_alert(alert.strip())

if __name__ == "__main__":
    import sys
    import schedule
    
    monitor = RemoteMonitor()
    
    if len(sys.argv) > 1 and sys.argv[1] == 'once':
        # Verificare unică
        monitor.monitor()
    else:
        # Monitorizare continuă (verifică la fiecare 10 minute)
        print("🖥️  Remote Monitor - Monitorizare Continuă")
        print("Rulează cu argumentul 'once' pentru verificare unică")
        print("-" * 60)
        
        schedule.every(10).minutes.do(monitor.monitor)
        
        # Prima verificare
        monitor.monitor()
        
        try:
            while True:
                schedule.run_pending()
                time.sleep(60)
        except KeyboardInterrupt:
            print("\n⏹️  Monitorizarea a fost oprită")

