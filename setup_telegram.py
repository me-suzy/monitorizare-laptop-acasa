#!/usr/bin/env python3
"""
Script interactiv pentru configurare Telegram
"""

import os
from pathlib import Path
from dotenv import load_dotenv

def setup_telegram():
    """Configurează Telegram interactiv"""
    print("=" * 60)
    print("Setup Telegram pentru Computer Monitor")
    print("=" * 60)
    
    env_file = Path('.env')
    
    # Verifică dacă .env există
    if not env_file.exists():
        print("\nEROARE: Fisierul .env nu exista!")
        print("Ruleaza mai intai: python setup.py")
        return False
    
    load_dotenv()
    
    current_token = os.getenv('TELEGRAM_BOT_TOKEN', '')
    current_chat_id = os.getenv('TELEGRAM_CHAT_ID', '')
    
    print("\n[PASUL 1] Creare Bot Telegram")
    print("-" * 60)
    print("1. Deschide Telegram")
    print("2. Cauta: @BotFather")
    print("3. Trimite: /newbot")
    print("4. Alege un nume si username pentru bot")
    print("5. Copiaza token-ul primit\n")
    
    if current_token:
        print(f"Token curent: {current_token[:10]}...{current_token[-5:]}")
        change_token = input("Vrei sa schimbi token-ul? (y/n): ").strip().lower()
    else:
        change_token = 'y'
    
    if change_token == 'y':
        bot_token = input("\nIntrodu token-ul botului: ").strip()
        
        if not bot_token:
            print("Token-ul nu poate fi gol!")
            return False
        
        # Actualizează .env
        with open(env_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        updated = False
        for i, line in enumerate(lines):
            if line.startswith('TELEGRAM_BOT_TOKEN='):
                lines[i] = f'TELEGRAM_BOT_TOKEN={bot_token}\n'
                updated = True
                break
        
        if not updated:
            # Adaugă la final
            lines.append(f'\nTELEGRAM_BOT_TOKEN={bot_token}\n')
        
        with open(env_file, 'w', encoding='utf-8') as f:
            f.writelines(lines)
        
        print("✓ Token salvat!")
        
        # Reîncarcă pentru următorul pas
        load_dotenv()
    
    print("\n[PASUL 2] Obtinere Chat ID")
    print("-" * 60)
    print("Acum trebuie sa obtii Chat ID-ul tau.\n")
    print("Metoda 1: Foloseste scriptul automat")
    print("  1. Deschide Telegram")
    print("  2. Cauta botul tau (username-ul ales)")
    print("  3. Trimite: /start")
    print("  4. Apoi ruleaza: python get_telegram_id.py\n")
    
    print("Metoda 2: Manual")
    print("  1. Cauta: @userinfobot")
    print("  2. Trimite: /start")
    print("  3. Copiaza ID-ul afisat\n")
    
    if current_chat_id:
        print(f"Chat ID curent: {current_chat_id}")
        change_id = input("Vrei sa schimbi Chat ID-ul? (y/n): ").strip().lower()
    else:
        change_id = 'y'
    
    if change_id == 'y':
        print("\nOptiuni:")
        print("1. Ruleaza script automat (python get_telegram_id.py)")
        print("2. Introdu manual Chat ID-ul")
        
        choice = input("Alege (1/2): ").strip()
        
        if choice == '1':
            print("\nRuleaza acum: python get_telegram_id.py")
            print("Apoi revino si introdu Chat ID-ul gasit.")
            chat_id = input("\nIntrodu Chat ID-ul: ").strip()
        else:
            chat_id = input("\nIntrodu Chat ID-ul: ").strip()
        
        if chat_id:
            # Actualizează .env
            with open(env_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            updated = False
            for i, line in enumerate(lines):
                if line.startswith('TELEGRAM_CHAT_ID='):
                    lines[i] = f'TELEGRAM_CHAT_ID={chat_id}\n'
                    updated = True
                    break
            
            if not updated:
                lines.append(f'TELEGRAM_CHAT_ID={chat_id}\n')
            
            with open(env_file, 'w', encoding='utf-8') as f:
                f.writelines(lines)
            
            print("✓ Chat ID salvat!")
    
    print("\n[PASUL 3] Test Conexiune")
    print("-" * 60)
    test = input("Vrei sa testezi conexiunea acum? (y/n): ").strip().lower()
    
    if test == 'y':
        print("\nTrimitere mesaj de test...")
        try:
            from telegram_notifier import TelegramNotifier
            notifier = TelegramNotifier()
            if notifier.send_notification("🧪 Test", "Aceasta este o notificare de test!\n\nDaca vezi acest mesaj, configurarea este corecta! ✅"):
                print("\n✓ SUCCESS! Mesajul a fost trimis pe Telegram!")
                print("Verifica telefonul sau desktop-ul Telegram.")
            else:
                print("\n✗ EROARE: Mesajul nu a putut fi trimis.")
                print("Verifica token-ul si Chat ID-ul in .env")
        except Exception as e:
            print(f"\n✗ EROARE: {e}")
    
    print("\n" + "=" * 60)
    print("Setup completat!")
    print("=" * 60)
    print("\nPentru a folosi Telegram cu monitorul:")
    print("1. Ruleaza aplicatia normal: python computer_monitor.py")
    print("2. Notificarile vor fi trimise si pe Telegram")
    print("=" * 60)
    
    return True

if __name__ == "__main__":
    setup_telegram()

