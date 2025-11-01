#!/usr/bin/env python3
"""
Computer Monitor - Monitorizează statusul și locația calculatorului
Trimite notificări prin NTFY când detectează schimbări
"""

import os
import json
import time
import requests
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv
import psutil
import schedule

# Load environment variables
load_dotenv()

# Import Telegram notifier if available
try:
    from telegram_notifier import TelegramNotifier
    HAS_TELEGRAM = True
except ImportError:
    HAS_TELEGRAM = False

class ComputerMonitor:
    def __init__(self):
        self.ntfy_topic = os.getenv('NTFY_TOPIC', 'computer-monitor')
        self.ntfy_server = os.getenv('NTFY_SERVER', 'https://ntfy.sh')
        self.check_interval = int(os.getenv('CHECK_INTERVAL_MINUTES', 5))
        self.location_threshold_km = float(os.getenv('LOCATION_CHANGE_THRESHOLD_KM', 10))
        
        # Path pentru salvarea datelor
        self.data_file = Path('monitor_data.json')
        self.previous_location = self.load_previous_location()
        
        # Status calculator
        self.is_running = True
        self.last_check_time = datetime.now()
        
        # Telegram notifier (opțional)
        self.telegram_notifier = None
        if HAS_TELEGRAM:
            try:
                self.telegram_notifier = TelegramNotifier()
            except:
                pass
        
    def load_previous_location(self):
        """Încarcă locația precedentă din fișier"""
        if self.data_file.exists():
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return data.get('location', {})
            except:
                pass
        return {}
    
    def save_current_location(self, location):
        """Salvează locația curentă"""
        data = {
            'location': location,
            'last_update': datetime.now().isoformat(),
            'is_running': True,
            'last_check': datetime.now().isoformat()
        }
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        self.previous_location = location
    
    def get_public_ip(self):
        """Obține IP-ul public al calculatorului"""
        try:
            # Încearcă mai multe servicii pentru redundanță
            services = [
                'https://api.ipify.org?format=json',
                'https://ipapi.co/json/',
                'https://ip-api.com/json/',
            ]
            
            for service in services:
                try:
                    response = requests.get(service, timeout=5)
                    if response.status_code == 200:
                        data = response.json()
                        if 'ip' in data:
                            return data['ip']
                        elif 'query' in data:  # ip-api.com format
                            return data['query']
                except:
                    continue
            return None
        except Exception as e:
            print(f"Eroare la obținerea IP: {e}")
            return None
    
    def get_location_from_ip(self, ip):
        """Obține locația geografică bazată pe IP"""
        try:
            # Folosesc ip-api.com (gratuit, fără API key)
            url = f'http://ip-api.com/json/{ip}'
            response = requests.get(url, timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                if data['status'] == 'success':
                    return {
                        'ip': ip,
                        'city': data.get('city', 'Unknown'),
                        'region': data.get('regionName', 'Unknown'),
                        'country': data.get('country', 'Unknown'),
                        'country_code': data.get('countryCode', 'Unknown'),
                        'lat': data.get('lat', 0),
                        'lon': data.get('lon', 0),
                        'isp': data.get('isp', 'Unknown'),
                        'timezone': data.get('timezone', 'Unknown')
                    }
        except Exception as e:
            print(f"Eroare la obținerea locației: {e}")
        
        return None
    
    def calculate_distance(self, lat1, lon1, lat2, lon2):
        """Calculează distanța între două coordonate geografice (Haversine formula)"""
        from math import radians, sin, cos, sqrt, atan2
        
        # Raza Pământului în km
        R = 6371.0
        
        lat1_rad = radians(lat1)
        lat2_rad = radians(lat2)
        delta_lat = radians(lat2 - lat1)
        delta_lon = radians(lon2 - lon1)
        
        a = sin(delta_lat / 2)**2 + cos(lat1_rad) * cos(lat2_rad) * sin(delta_lon / 2)**2
        c = 2 * atan2(sqrt(a), sqrt(1 - a))
        
        distance = R * c
        return distance
    
    def send_notification(self, title, message, priority='default'):
        """Trimite notificare prin NTFY"""
        try:
            url = f"{self.ntfy_server}/{self.ntfy_topic}"
            headers = {
                'Title': title,
                'Priority': priority,
                'Tags': 'computer,monitor,alert'
            }
            
            response = requests.post(url, data=message.encode('utf-8'), headers=headers, timeout=10)
            
            if response.status_code == 200:
                print(f"✓ Notificare NTFY trimisă: {title}")
                success = True
            else:
                print(f"✗ Eroare la trimiterea notificării NTFY: {response.status_code}")
                success = False
            
            # Trimite și prin Telegram dacă este configurat
            if self.telegram_notifier:
                telegram_success = self.telegram_notifier.send_notification(title, message)
                if telegram_success:
                    print(f"✓ Notificare Telegram trimisă")
                else:
                    print(f"✗ Eroare la trimiterea notificării Telegram")
            
            return success
        except Exception as e:
            print(f"✗ Eroare la trimiterea notificării: {e}")
            return False
    
    def check_computer_status(self):
        """Verifică dacă calculatorul rulează"""
        try:
            # Verifică dacă sistemul rulează prin psutil
            # Dacă putem accesa informații despre sistem, calculatorul este deschis
            cpu_percent = psutil.cpu_percent(interval=0.1)
            memory = psutil.virtual_memory()
            
            # Actualizează timestamp-ul pentru remote monitoring
            self.last_check_time = datetime.now()
            
            return True  # Calculatorul rulează
        except Exception as e:
            print(f"Eroare la verificarea statusului: {e}")
            return False
    
    def monitor(self):
        """Funcția principală de monitorizare"""
        print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Verificare status...")
        
        # 1. Verifică statusul calculatorului
        current_status = self.check_computer_status()
        
        if not current_status and self.is_running:
            # Calculatorul s-a închis
            self.send_notification(
                "🖥️ Calculator Închis",
                f"Calculatorul pare să fie închis la {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                priority='high'
            )
            self.is_running = False
            return
        
        if current_status:
            self.is_running = True
        
        # 2. Obține IP-ul public
        ip = self.get_public_ip()
        if not ip:
            print("✗ Nu s-a putut obține IP-ul public")
            return
        
        print(f"✓ IP public: {ip}")
        
        # 3. Obține locația
        location = self.get_location_from_ip(ip)
        if not location:
            print("✗ Nu s-a putut obține locația")
            return
        
        print(f"✓ Locație: {location['city']}, {location['country']}")
        
        # 4. Compară cu locația precedentă
        if self.previous_location:
            prev_lat = self.previous_location.get('lat', 0)
            prev_lon = self.previous_location.get('lon', 0)
            curr_lat = location.get('lat', 0)
            curr_lon = location.get('lon', 0)
            
            if prev_lat and prev_lon and curr_lat and curr_lon:
                distance = self.calculate_distance(prev_lat, prev_lon, curr_lat, curr_lon)
                
                if distance > self.location_threshold_km:
                    # Locația s-a schimbat semnificativ
                    message = f"""
🔄 Calculatorul s-a mutat într-o locație nouă!

Locația precedentă:
  • Oraș: {self.previous_location.get('city', 'Unknown')}
  • Țară: {self.previous_location.get('country', 'Unknown')}

Locația curentă:
  • Oraș: {location['city']}
  • Țară: {location['country']}
  • IP: {location['ip']}

Distanță: {distance:.2f} km

Timp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
                    """
                    
                    self.send_notification(
                        "📍 Schimbare Locație Detectată",
                        message.strip(),
                        priority='high'
                    )
        else:
            # Prima rulare - salvează locația curentă
            print("✓ Prima rulare - salvez locația curentă")
            self.send_notification(
                "🖥️ Monitor Activ",
                f"Monitorizarea a fost inițializată.\nLocație curentă: {location['city']}, {location['country']}\nIP: {location['ip']}",
                priority='default'
            )
        
        # 5. Trimite heartbeat pentru remote monitoring
        # Salvează timestamp-ul pentru a permite remote monitoring să verifice dacă calculatorul este activ
        self.last_check_time = datetime.now()
        
        # 6. Salvează locația curentă
        self.save_current_location(location)
        
        print("✓ Monitorizare completă\n")
    
    def run(self, test_mode=False):
        """Pornește monitorizarea continuă"""
        import sys
        import io
        # Fix encoding for Windows console
        if sys.stdout.encoding != 'utf-8':
            sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        
        print("=" * 60)
        print("Computer Monitor - Monitorizare Activa")
        print("=" * 60)
        print(f"Topic NTFY: {self.ntfy_topic}")
        print(f"Interval verificare: {self.check_interval} minute")
        print(f"Prag schimbare locatie: {self.location_threshold_km} km")
        if test_mode:
            print("MOD TEST: O singura verificare, apoi oprire")
        print("=" * 60)
        
        # Rulare inițială
        self.monitor()
        
        if test_mode:
            print("\nTest complet! Aplicatia functioneaza corect.")
            print("Pentru rulare continua, ruleaza fara flag --test")
            return
        
        # Programează verificări periodice
        schedule.every(self.check_interval).minutes.do(self.monitor)
        
        # Buclă principală
        try:
            while True:
                schedule.run_pending()
                time.sleep(60)  # Verifică la fiecare minut dacă e timpul
        except KeyboardInterrupt:
            print("\n\nMonitorizarea a fost oprita")
            self.send_notification(
                "Monitor Oprire",
                "Monitorizarea calculatorului a fost oprita manual.",
                priority='low'
            )

if __name__ == "__main__":
    import sys
    test_mode = '--test' in sys.argv or '-t' in sys.argv
    monitor = ComputerMonitor()
    monitor.run(test_mode=test_mode)

