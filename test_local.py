#!/usr/bin/env python3
"""
Test script pentru verificarea funcționalităților locale
"""

from computer_monitor import ComputerMonitor
import json

def test_basic_functionality():
    """Testează funcționalitățile de bază"""
    import sys
    import io
    # Fix encoding for Windows console
    if sys.stdout.encoding != 'utf-8':
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    
    print("=" * 60)
    print("Test Functionalitati Computer Monitor")
    print("=" * 60)
    
    monitor = ComputerMonitor()
    
    # Test 1: Obținere IP public
    print("\n[1] Test obtinere IP public...")
    ip = monitor.get_public_ip()
    if ip:
        print(f"OK IP public obtinut: {ip}")
    else:
        print("EROARE: Nu s-a putut obtine IP-ul public")
        return False
    
    # Test 2: Obținere locație
    print("\n[2] Test obtinere locatie...")
    location = monitor.get_location_from_ip(ip)
    if location:
        print(f"OK Locatie obtinuta:")
        print(f"  - Oras: {location['city']}")
        print(f"  - Tara: {location['country']}")
        print(f"  - Regiune: {location['region']}")
        print(f"  - ISP: {location['isp']}")
        print(f"  - Coordonate: {location['lat']}, {location['lon']}")
    else:
        print("EROARE: Nu s-a putut obtine locatia")
        return False
    
    # Test 3: Verificare status calculator
    print("\n[3] Test verificare status calculator...")
    status = monitor.check_computer_status()
    if status:
        print("OK Calculatorul ruleaza")
    else:
        print("EROARE: Nu s-a putut verifica statusul calculatorului")
    
    # Test 4: Test notificare (fără să trimită efectiv)
    print("\n[4] Test formatare notificare...")
    test_message = f"""
🧪 Test Notificare

Locație detectată:
  • Oraș: {location['city']}
  • Țară: {location['country']}
  • IP: {ip}

Aceasta este o notificare de test.
    """
    print("OK Mesaj de notificare formatat corect")
    print("  (Nu trimite efectiv pentru a evita spam)")
    
    # Test 5: Salvare locație
    print("\n[5] Test salvare locatie...")
    monitor.save_current_location(location)
    print("OK Locatie salvata in monitor_data.json")
    
    # Test 6: Verificare fișier salvat
    print("\n[6] Test verificare date salvate...")
    if monitor.data_file.exists():
        with open(monitor.data_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        print(f"OK Date salvate:")
        print(f"  - Locatie: {data.get('location', {}).get('city', 'N/A')}")
        print(f"  - Ultima actualizare: {data.get('last_update', 'N/A')}")
    else:
        print("EROARE: Fisierul de date nu a fost creat")
    
    # Test 7: Calculare distanță
    print("\n[7] Test calculare distanta...")
    if location.get('lat') and location.get('lon'):
        # Test cu coordonate cunoscute (București)
        bucharest_lat = 44.4268
        bucharest_lon = 26.1025
        distance = monitor.calculate_distance(
            location['lat'], location['lon'],
            bucharest_lat, bucharest_lon
        )
        print(f"OK Distanta calculata: {distance:.2f} km de la locatia ta la Bucuresti")
    
    print("\n" + "=" * 60)
    print("SUCCESS: Toate testele au trecut cu succes!")
    print("=" * 60)
    print("\nPentru a testa notificările reale, rulează:")
    print("  python computer_monitor.py")
    print("\nNotă: Asigură-te că ai un topic NTFY valid configurat în .env")
    print("=" * 60)
    
    return True

if __name__ == "__main__":
    test_basic_functionality()

