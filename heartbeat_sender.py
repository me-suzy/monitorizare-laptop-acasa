#!/usr/bin/env python3
"""
Heartbeat Sender - Trimite heartbeat-uri periodice prin NTFY
Rulează pe calculatorul local când este pornit
"""

import os
import time
import requests
from datetime import datetime
from dotenv import load_dotenv
import schedule

load_dotenv()

class HeartbeatSender:
    def __init__(self):
        self.ntfy_topic = os.getenv('NTFY_TOPIC', 'topicul-tau-ntfy-aici-0000')
        self.ntfy_server = os.getenv('NTFY_SERVER', 'https://ntfy.sh')
        self.interval_minutes = int(os.getenv('HEARTBEAT_INTERVAL_MINUTES', 5))
        self.git_enabled = os.getenv('HEARTBEAT_GIT_AUTO_COMMIT', 'true').lower() == 'true'
        
    def send_heartbeat(self):
        """Trimite heartbeat prin NTFY"""
        try:
            import sys
            import io
            # Fix encoding for Windows console
            if sys.stdout.encoding != 'utf-8':
                sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
            
            # Obține IP-ul public pentru context
            try:
                ip_response = requests.get('https://api.ipify.org?format=json', timeout=5)
                public_ip = ip_response.json().get('ip', 'Unknown')
            except:
                public_ip = 'Unknown'
            
            # Creează mesaj heartbeat (fără emoji în titlu pentru compatibilitate)
            timestamp = datetime.now().isoformat()
            message = f"""
HEARTBEAT

Timp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
IP: {public_ip}
Status: ONLINE

Timestamp: {timestamp}
"""
            
            url = f"{self.ntfy_server}/{self.ntfy_topic}"
            headers = {
                'Title': 'Heartbeat',
                'Priority': 'low',
                'Tags': 'heartbeat,monitor',
                'X-Tags': 'heartbeat'
            }
            
            response = requests.post(
                url,
                data=message.strip().encode('utf-8'),
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                try:
                    print(f"[{datetime.now().strftime('%H:%M:%S')}] OK Heartbeat trimis")
                except:
                    print(f"[{datetime.now().strftime('%H:%M:%S')}] OK Heartbeat trimis")
                
                # Salvează și timestamp-ul local pentru backup
                try:
                    import json
                    heartbeat_data = {
                        'timestamp': datetime.now().isoformat(),
                        'timestamp_unix': int(datetime.now().timestamp()),
                        'ip': public_ip,
                        'status': 'ONLINE'
                    }
                    with open('last_heartbeat.json', 'w', encoding='utf-8') as f:
                        json.dump(heartbeat_data, f, indent=2)
                    
                    # Face commit și push automat la repository
                    self.commit_and_push_heartbeat()
                except:
                    pass
                
                return True
            else:
                try:
                    print(f"[{datetime.now().strftime('%H:%M:%S')}] EROARE la trimitere heartbeat: {response.status_code}")
                except:
                    print(f"[{datetime.now().strftime('%H:%M:%S')}] EROARE la trimitere")
                return False
                
        except Exception as e:
            try:
                print(f"[{datetime.now().strftime('%H:%M:%S')}] EROARE: {e}")
            except:
                print(f"[{datetime.now().strftime('%H:%M:%S')}] EROARE la trimitere heartbeat")
            return False
    
    def get_remote_url_with_token(self):
        """Obține URL-ul remote cu token pentru push fără popup"""
        try:
            import subprocess
            result = subprocess.run(
                ['git', 'remote', 'get-url', 'origin'],
                capture_output=True,
                text=True,
                timeout=5,
                cwd=os.getcwd()
            )
            if result.returncode == 0:
                return result.stdout.strip()
        except:
            pass
        return None
    
    def commit_and_push_heartbeat(self):
        """Face commit și push automat pentru last_heartbeat.json"""
        if not self.git_enabled:
            return
        
        try:
            import subprocess
            
            # Verifică dacă suntem într-un repository git
            result = subprocess.run(
                ['git', 'rev-parse', '--is-inside-work-tree'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode != 0:
                # Nu suntem într-un repository git
                return
            
            # Verifică dacă fișierul a fost modificat
            result = subprocess.run(
                ['git', 'diff', '--quiet', 'last_heartbeat.json'],
                capture_output=True,
                timeout=5
            )
            
            if result.returncode == 0:
                # Nu sunt modificări
                return
            
            # Adaugă fișierul
            subprocess.run(
                ['git', 'add', 'last_heartbeat.json'],
                capture_output=True,
                timeout=5,
                cwd=os.getcwd()
            )
            
            # Commit
            commit_message = f"Heartbeat update {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            subprocess.run(
                ['git', 'commit', '-m', commit_message],
                capture_output=True,
                timeout=5,
                cwd=os.getcwd()
            )
            
            # Push folosind URL cu token pentru a evita popup-uri
            # Obținem URL-ul remote care conține deja token-ul
            remote_url = self.get_remote_url_with_token()
            
            if remote_url and 'ghp_' in remote_url:
                # Folosim URL-ul direct cu token pentru push - fără popup
                # Setăm environment variable pentru a evita interacțiunea
                env = os.environ.copy()
                # Dezactivăm credential helper interactiv și prompts
                env['GIT_TERMINAL_PROMPT'] = '0'
                env['GIT_ASKPASS'] = 'echo'
                env['SSH_ASKPASS'] = 'echo'
                # Dezactivăm credential manager interactiv
                env['GCM_INTERACTIVE'] = 'never'
                
                # Push folosind origin (care are deja token-ul în URL)
                # Nu va cere autorizare pentru că token-ul este în URL
                subprocess.Popen(
                    ['git', 'push', 'origin', 'main'],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    cwd=os.getcwd(),
                    env=env
                )
            else:
                # Fallback: push normal (poate cere autorizare)
                env = os.environ.copy()
                env['GIT_TERMINAL_PROMPT'] = '0'
                subprocess.Popen(
                    ['git', 'push'],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    cwd=os.getcwd(),
                    env=env
                )
            
        except Exception as e:
            # Nu afișăm eroare pentru git operations - nu este critic
            # dacă commit-ul eșuează, heartbeat-ul este încă trimis prin NTFY
            pass
    
    def run(self):
        """Pornește sender-ul de heartbeat-uri"""
        import sys
        import io
        if sys.stdout.encoding != 'utf-8':
            sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        
        print("=" * 60)
        print("Heartbeat Sender - Monitorizare Externa")
        print("=" * 60)
        print(f"Topic NTFY: {self.ntfy_topic}")
        print(f"Interval: {self.interval_minutes} minute")
        print("=" * 60)
        print("\nAcest script trimite heartbeat-uri periodice prin NTFY.")
        print("GitHub Actions va verifica aceste heartbeat-uri pentru a detecta")
        print("daca calculatorul este activ sau nu.")
        print("\nRuleaza acest script cand calculatorul este pornit.")
        print("Opreste scriptul cu Ctrl+C\n")
        
        # Prima trimitere imediat
        self.send_heartbeat()
        
        # Programează trimiterea periodică
        schedule.every(self.interval_minutes).minutes.do(self.send_heartbeat)
        
        try:
            while True:
                schedule.run_pending()
                time.sleep(60)  # Verifică la fiecare minut
        except KeyboardInterrupt:
            print("\n\n⏹️  Heartbeat sender oprit")
            # Trimite un mesaj final
            try:
                url = f"{self.ntfy_server}/{self.ntfy_topic}"
                requests.post(
                    url,
                    data=f"⚠️ Heartbeat sender oprit la {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}".encode('utf-8'),
                    headers={'Title': '⚠️ Heartbeat Oprire', 'Priority': 'default'},
                    timeout=10
                )
            except:
                pass

if __name__ == "__main__":
    sender = HeartbeatSender()
    sender.run()

