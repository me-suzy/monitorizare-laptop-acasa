#!/usr/bin/env python3
"""
Setup script pentru Computer Monitor
"""

import os
import shutil
from pathlib import Path

def setup():
    """Configurează aplicația"""
    print("=" * 60)
    print("🖥️  Computer Monitor - Setup")
    print("=" * 60)
    
    # 1. Verifică dacă .env există
    env_file = Path('.env')
    example_file = Path('config.example.env')
    
    if not env_file.exists():
        print("\n📝 Creare fișier de configurare...")
        if example_file.exists():
            shutil.copy(example_file, env_file)
            print("✓ Fișier .env creat din config.example.env")
        else:
            print("✗ config.example.env nu există!")
            return False
    else:
        print("✓ Fișier .env deja există")
    
    # 2. Solicită configurarea topic-ului NTFY
    print("\n📡 Configurare NTFY:")
    print("Pentru a primi notificări, ai nevoie de un topic NTFY.")
    print("1. Mergi pe https://ntfy.sh")
    print("2. Alege un nume unic pentru topic (ex: monitor-laptop-2024)")
    print("3. Topic-ul trebuie să fie greu de ghicit pentru securitate\n")
    
    current_topic = os.getenv('NTFY_TOPIC', '')
    if current_topic:
        print(f"Topic curent: {current_topic}")
    
    new_topic = input("Introdu topic-ul NTFY (sau Enter pentru a păstra cel curent): ").strip()
    
    if new_topic:
        # Actualizează .env
        with open(env_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Înlocuiește sau adaugă NTFY_TOPIC
        if 'NTFY_TOPIC=' in content:
            lines = content.split('\n')
            for i, line in enumerate(lines):
                if line.startswith('NTFY_TOPIC='):
                    lines[i] = f'NTFY_TOPIC={new_topic}'
                    break
            content = '\n'.join(lines)
        else:
            content += f'\nNTFY_TOPIC={new_topic}\n'
        
        with open(env_file, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"✓ Topic NTFY setat: {new_topic}")
    
    # 3. Configurare Telegram (opțional)
    print("\n📱 Configurare Telegram (opțional):")
    print("Dacă vrei să primești notificări și pe Telegram:")
    print("1. Creează un bot la @BotFather")
    print("2. Obține token-ul botului")
    print("3. Obține Chat ID-ul tău (@userinfobot)\n")
    
    setup_telegram = input("Vrei să configurezi Telegram acum? (y/n): ").strip().lower()
    
    if setup_telegram == 'y':
        bot_token = input("Token bot Telegram: ").strip()
        chat_id = input("Chat ID: ").strip()
        
        if bot_token and chat_id:
            with open(env_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Actualizează sau adaugă token și chat ID
            lines = content.split('\n')
            updated = False
            
            for i, line in enumerate(lines):
                if line.startswith('TELEGRAM_BOT_TOKEN='):
                    lines[i] = f'TELEGRAM_BOT_TOKEN={bot_token}'
                    updated = True
                elif line.startswith('TELEGRAM_CHAT_ID='):
                    lines[i] = f'TELEGRAM_CHAT_ID={chat_id}'
                    updated = True
            
            if not updated:
                content += f'\nTELEGRAM_BOT_TOKEN={bot_token}\n'
                content += f'TELEGRAM_CHAT_ID={chat_id}\n'
                with open(env_file, 'w', encoding='utf-8') as f:
                    f.write(content)
            else:
                content = '\n'.join(lines)
                with open(env_file, 'w', encoding='utf-8') as f:
                    f.write(content)
            
            print("✓ Telegram configurat")
    
    # 4. Verifică dependențele
    print("\n📦 Verificare dependențe...")
    try:
        import requests
        import psutil
        import schedule
        from dotenv import load_dotenv
        print("✓ Toate dependențele sunt instalate")
    except ImportError as e:
        print(f"✗ Dependențe lipsă: {e}")
        print("Rulează: pip install -r requirements.txt")
        return False
    
    print("\n" + "=" * 60)
    print("✓ Setup complet!")
    print("=" * 60)
    print("\nPentru a porni monitorizarea, rulează:")
    print("  python computer_monitor.py")
    print("\nSau folosește:")
    print("  start_monitor.bat")
    print("=" * 60)
    
    return True

if __name__ == "__main__":
    setup()

