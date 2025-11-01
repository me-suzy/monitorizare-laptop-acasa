#!/usr/bin/env python3
"""
Script de diagnosticare pentru configurarea Telegram
"""

import os
import requests
from dotenv import load_dotenv

load_dotenv()

def test_telegram_config():
    """Testează configurarea Telegram"""
    print("=" * 60)
    print("Diagnosticare Configurare Telegram")
    print("=" * 60)
    
    token = os.getenv('TELEGRAM_BOT_TOKEN', '').strip()
    chat_id = os.getenv('TELEGRAM_CHAT_ID', '').strip()
    
    # Verificare token
    print("\n[1] Verificare Token...")
    if not token:
        print("EROARE: TELEGRAM_BOT_TOKEN nu este setat in .env")
        return False
    
    if token == 'your_telegram_bot_token':
        print("EROARE: Token-ul nu a fost inlocuit - foloseste valoarea placeholder")
        return False
    
    print(f"OK Token gasit: {token[:15]}...{token[-5:]}")
    print(f"   Lungime: {len(token)} caractere")
    
    # Verificare chat ID
    print("\n[2] Verificare Chat ID...")
    if not chat_id:
        print("EROARE: TELEGRAM_CHAT_ID nu este setat in .env")
        return False
    
    if chat_id == 'your_telegram_chat_id':
        print("EROARE: Chat ID-ul nu a fost inlocuit - foloseste valoarea placeholder")
        return False
    
    try:
        chat_id_int = int(chat_id)
        print(f"OK Chat ID gasit: {chat_id_int}")
    except:
        print(f"EROARE: Chat ID nu este un numar valid: {chat_id}")
        return False
    
    # Test API bot
    print("\n[3] Test API Bot...")
    url = f"https://api.telegram.org/bot{token}/getMe"
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if data.get('ok'):
                bot_info = data.get('result', {})
                print(f"OK Bot valid!")
                print(f"   Nume: {bot_info.get('first_name', 'N/A')}")
                print(f"   Username: @{bot_info.get('username', 'N/A')}")
            else:
                print(f"EROARE: {data.get('description', 'Unknown error')}")
                return False
        else:
            print(f"EROARE HTTP: {response.status_code}")
            try:
                error_data = response.json()
                print(f"   Mesaj: {error_data.get('description', 'Unknown')}")
                if response.status_code == 401:
                    print("\n   SOLUTIE:")
                    print("   1. Verifica ca token-ul este corect copiat")
                    print("   2. Mergi la @BotFather si copiaza token-ul din nou")
                    print("   3. Asigura-te ca nu ai spatii in token")
            except:
                print(f"   Response: {response.text[:200]}")
            return False
    except Exception as e:
        print(f"EROARE la conectare: {e}")
        return False
    
    # Test trimitere mesaj
    print("\n[4] Test Trimitere Mesaj...")
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        'chat_id': chat_id_int,
        'text': '🧪 Test - Daca vezi acest mesaj, configurarea este corecta! ✅'
    }
    
    try:
        response = requests.post(url, json=payload, timeout=10)
        if response.status_code == 200:
            print("OK Mesaj trimis cu succes!")
            print("   Verifica Telegram-ul - ar trebui sa vezi mesajul de test")
            return True
        else:
            error_data = response.json()
            error_code = error_data.get('error_code')
            error_desc = error_data.get('description', '')
            
            print(f"EROARE: {error_code} - {error_desc}")
            
            if error_code == 400:
                print("\n   SOLUTIE:")
                print("   - Mesajeaza botul tau cu /start inainte")
                print(f"   - Bot: @computer_monitor_2024_bot")
            elif error_code == 403:
                print("\n   SOLUTIE:")
                print("   - Utilizatorul a blocat botul")
                print("   - Deblocheaza botul in Telegram")
            elif error_code == 401:
                print("\n   SOLUTIE:")
                print("   - Token-ul este invalid")
                print("   - Mergi la @BotFather si copiaza token-ul din nou")
            
            return False
    except Exception as e:
        print(f"EROARE la trimitere mesaj: {e}")
        return False

if __name__ == "__main__":
    test_telegram_config()

