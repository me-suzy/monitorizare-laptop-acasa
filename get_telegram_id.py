#!/usr/bin/env python3
"""
Script pentru a obține Chat ID-ul tău Telegram
"""

import os
import requests
from dotenv import load_dotenv

load_dotenv()

def get_telegram_updates():
    """Obține ultimele mesaje primite de bot pentru a găsi Chat ID"""
    bot_token = os.getenv('TELEGRAM_BOT_TOKEN', '')
    
    if not bot_token:
        print("=" * 60)
        print("EROARE: TELEGRAM_BOT_TOKEN nu este configurat!")
        print("=" * 60)
        print("\nPasii pentru setup:")
        print("1. Creeaza un bot la @BotFather")
        print("2. Copiaza token-ul botului")
        print("3. Adauga in .env: TELEGRAM_BOT_TOKEN=token_ul_tau")
        print("\nApoi ruleaza din nou acest script.")
        return None
    
    url = f"https://api.telegram.org/bot{bot_token}/getUpdates"
    
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if data.get('ok'):
                updates = data.get('result', [])
                
                if not updates:
                    print("=" * 60)
                    print("Nu s-au gasit mesaje pentru bot.")
                    print("=" * 60)
                    print("\nPentru a obtine Chat ID:")
                    print("1. Deschide Telegram")
                    print("2. Cauta botul tau (ex: @computer_monitor_bot)")
                    print("3. Trimite mesajul: /start")
                    print("4. Apoi ruleaza din nou acest script:")
                    print("   python get_telegram_id.py")
                    return None
                
                print("=" * 60)
                print("Chat ID-uri gasite:")
                print("=" * 60)
                
                seen_chats = set()
                for update in updates:
                    message = update.get('message', {})
                    if message:
                        chat = message.get('chat', {})
                        chat_id = chat.get('id')
                        chat_type = chat.get('type')
                        chat_name = chat.get('first_name') or chat.get('title') or chat.get('username', 'Unknown')
                        
                        if chat_id and chat_id not in seen_chats:
                            seen_chats.add(chat_id)
                            print(f"\nChat ID: {chat_id}")
                            print(f"  Tip: {chat_type}")
                            print(f"  Nume: {chat_name}")
                
                if seen_chats:
                    print("\n" + "=" * 60)
                    print("Copiază unul dintre Chat ID-uri de mai sus")
                    print("si adauga-l in .env:")
                    print("TELEGRAM_CHAT_ID=chat_id_ul_copiat")
                    print("=" * 60)
                    return list(seen_chats)[0]  # Returnează primul găsit
                
            else:
                print(f"EROARE: {data.get('description', 'Unknown error')}")
        else:
            print(f"EROARE HTTP: {response.status_code}")
            print(f"Raspuns: {response.text}")
            if response.status_code == 401:
                print("\nToken-ul botului pare invalid. Verifica TELEGRAM_BOT_TOKEN in .env")
    
    except Exception as e:
        print(f"EROARE: {e}")
        return None

if __name__ == "__main__":
    get_telegram_updates()

