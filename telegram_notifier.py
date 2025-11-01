#!/usr/bin/env python3
"""
Telegram Notifier - Wrapper pentru trimiterea notificărilor prin Telegram
Poate fi folosit ca alternativă sau în plus față de NTFY
"""

import os
import requests
from dotenv import load_dotenv

load_dotenv()

class TelegramNotifier:
    def __init__(self):
        self.bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
        self.chat_id = os.getenv('TELEGRAM_CHAT_ID')
        self.base_url = f"https://api.telegram.org/bot{self.bot_token}"
    
    def send_message(self, text, parse_mode='HTML'):
        """Trimite mesaj prin Telegram"""
        import sys
        import io
        # Fix encoding for Windows console
        if sys.stdout.encoding != 'utf-8':
            sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        
        if not self.bot_token or not self.chat_id:
            print("WARNING: Telegram nu este configurat. Completeaza TELEGRAM_BOT_TOKEN si TELEGRAM_CHAT_ID in .env")
            return False
        
        try:
            url = f"{self.base_url}/sendMessage"
            payload = {
                'chat_id': self.chat_id,
                'text': text,
                'parse_mode': parse_mode
            }
            
            response = requests.post(url, json=payload, timeout=10)
            
            if response.status_code == 200:
                print("OK Mesaj Telegram trimis cu succes!")
                return True
            else:
                error_data = response.json() if response.text else {}
                error_msg = error_data.get('description', response.text)
                print(f"EROARE Telegram: {response.status_code} - {error_msg}")
                return False
        except Exception as e:
            print(f"EROARE la trimiterea mesajului Telegram: {e}")
            return False
    
    def send_notification(self, title, message):
        """Trimite notificare formatată"""
        text = f"<b>{title}</b>\n\n{message}"
        return self.send_message(text)

if __name__ == "__main__":
    # Test
    notifier = TelegramNotifier()
    notifier.send_notification("🧪 Test", "Aceasta este o notificare de test!")

