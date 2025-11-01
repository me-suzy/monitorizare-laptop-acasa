#!/usr/bin/env python3
"""
Script pentru testarea notificărilor - simulează schimbări de locație
"""

from computer_monitor import ComputerMonitor
import json
from pathlib import Path

def test_location_change_notification():
    """Testează notificarea de schimbare locație"""
    print("=" * 60)
    print("Test Notificare Schimbare Locatie")
    print("=" * 60)
    
    monitor = ComputerMonitor()
    
    # 1. Obține locația actuală
    print("\n[1] Obtinere locatie actuala...")
    ip = monitor.get_public_ip()
    location = monitor.get_location_from_ip(ip)
    
    if location:
        print(f"OK Locatie actuala: {location['city']}, {location['country']}")
        print(f"   Coordonate: {location['lat']}, {location['lon']}")
    
    # 2. Simulează o locație diferită (ex: București)
    print("\n[2] Simulare schimbare locatie la Bucuresti...")
    fake_location = {
        'ip': '185.123.45.67',  # IP fictiv
        'city': 'București',
        'region': 'București',
        'country': 'Romania',
        'country_code': 'RO',
        'lat': 44.4268,  # Coordonate București
        'lon': 26.1025,
        'isp': 'Test ISP',
        'timezone': 'Europe/Bucharest'
    }
    
    # Salvează locația falsă ca fiind "precedentă"
    monitor.previous_location = location
    monitor.save_current_location(location)  # Salvează locația reală mai întâi
    
    # Acum simulează că locația s-a schimbat
    distance = monitor.calculate_distance(
        location['lat'], location['lon'],
        fake_location['lat'], fake_location['lon']
    )
    
    print(f"   Distanta calculata: {distance:.2f} km")
    
    if distance > monitor.location_threshold_km:
        message = f"""
🔄 Calculatorul s-a mutat într-o locație nouă!

Locația precedentă:
  • Oraș: {location['city']}
  • Țară: {location['country']}

Locația curentă:
  • Oraș: {fake_location['city']}
  • Țară: {fake_location['country']}
  • IP: {fake_location['ip']}

Distanță: {distance:.2f} km

⚠️ Aceasta este o simulare pentru test!
        """
        
        print("\n[3] Trimitere notificare...")
        success = monitor.send_notification(
            "📍 Schimbare Locație Detectată (SIMULARE)",
            message.strip(),
            priority='high'
        )
        
        if success:
            print("OK Notificare trimisa!")
            print("\nVerifica pe https://ntfy.sh/topicul-tau-ntfy-aici-0000")
        else:
            print("EROARE: Notificarea nu a fost trimisa")
    else:
        print(f"   Distanta ({distance:.2f} km) este mai mica decat pragul ({monitor.location_threshold_km} km)")
        print("   Nu se trimite notificare")

def test_computer_closed_notification():
    """Testează notificarea când calculatorul este închis"""
    print("\n" + "=" * 60)
    print("Test Notificare Calculator Inchis")
    print("=" * 60)
    
    monitor = ComputerMonitor()
    
    message = """
🖥️ ⚠️ Calculator Inactiv

Calculatorul pare să fie închis sau nu mai răspunde.

Timp ultimul check: [timp]
Timeout: 15 minute

Verifică dacă:
- Computerul este pornit
- Scriptul de monitorizare rulează
- Conexiunea la internet este activă

Aceasta este o simulare pentru test.
    """
    
    print("\nTrimitere notificare simulata...")
    success = monitor.send_notification(
        "🖥️ Calculator Inactiv (SIMULARE)",
        message.strip(),
        priority='high'
    )
    
    if success:
        print("OK Notificare trimisa!")
        print("\nVerifica pe https://ntfy.sh/topicul-tau-ntfy-aici-0000")
    else:
        print("EROARE: Notificarea nu a fost trimisa")

if __name__ == "__main__":
    print("\nCe tip de notificare vrei sa testezi?")
    print("1. Schimbare locatie")
    print("2. Calculator inchis")
    print("3. Ambele")
    
    choice = input("\nAlege (1/2/3): ").strip()
    
    if choice == '1':
        test_location_change_notification()
    elif choice == '2':
        test_computer_closed_notification()
    elif choice == '3':
        test_location_change_notification()
        test_computer_closed_notification()
    else:
        print("Alegere invalida")

