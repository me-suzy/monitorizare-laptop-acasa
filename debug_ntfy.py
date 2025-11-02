#!/usr/bin/env python3
"""Debug script pentru a vedea ce returnează NTFY"""
import requests
import os
from dotenv import load_dotenv

load_dotenv()
ntfy_topic = os.getenv('NTFY_TOPIC', 'topicul-tau-ntfy-aici-0000')
ntfy_server = os.getenv('NTFY_SERVER', 'https://ntfy.sh')

print(f"Testing NTFY topic: {ntfy_topic}")
print(f"Server: {ntfy_server}")
print(f"\n=== Testing GET (JSON) ===")

# Test 1: GET JSON (ultimele mesaje)
url1 = f"{ntfy_server}/{ntfy_topic}"
try:
    r = requests.get(url1, timeout=10)
    print(f"Status: {r.status_code}")
    if r.status_code == 200:
        data = r.json()
        if isinstance(data, list):
            print(f"Număr mesaje: {len(data)}")
            for i, msg in enumerate(data[:3]):  # Primele 3 mesaje
                print(f"\nMesaj {i+1}:")
                print(f"  ID: {msg.get('id', 'N/A')}")
                print(f"  Time: {msg.get('time', 'N/A')}")
                print(f"  Topic: {msg.get('topic', 'N/A')}")
                print(f"  Title: {msg.get('title', 'N/A')}")
                print(f"  Message: {msg.get('message', 'N/A')[:100]}")
                print(f"  Tags: {msg.get('tags', 'N/A')}")
        else:
            print(f"Response: {data}")
    else:
        print(f"Error response: {r.text[:200]}")
except Exception as e:
    print(f"Error: {e}")

print(f"\n=== Testing SSE Subscription (since=20m) ===")
url2 = f"{ntfy_server}/{ntfy_topic}?since=20m"
try:
    r = requests.get(url2, stream=True, timeout=10, headers={'Accept': 'text/event-stream'})
    print(f"Status: {r.status_code}")
    print(f"Headers: {dict(r.headers)}")
    
    if r.status_code == 200:
        line_count = 0
        for line in r.iter_lines():
            if line_count >= 30:
                break
            line_count += 1
            try:
                decoded = line.decode('utf-8', errors='ignore') if isinstance(line, bytes) else line
                print(f"Line {line_count}: {decoded[:150]}")
            except:
                print(f"Line {line_count}: [binary/error]")
except Exception as e:
    print(f"Error: {e}")

print(f"\n=== Testing with ?since=all ===")
url3 = f"{ntfy_server}/{ntfy_topic}?since=all"
try:
    r = requests.get(url3, stream=True, timeout=5, headers={'Accept': 'text/event-stream'})
    print(f"Status: {r.status_code}")
    
    if r.status_code == 200:
        event_count = 0
        current_event = {}
        for line in r.iter_lines():
            if event_count >= 5:
                break
            try:
                decoded = line.decode('utf-8', errors='ignore') if isinstance(line, bytes) else line
                print(f"Raw: {repr(decoded)}")
                
                if not decoded.strip():
                    if current_event.get('data'):
                        event_count += 1
                        print(f"\n--- Event {event_count} ---")
                        print(f"ID: {current_event.get('id', 'N/A')}")
                        print(f"Event: {current_event.get('event', 'N/A')}")
                        print(f"Data: {current_event.get('data', 'N/A')[:200]}")
                        print(f"All keys: {list(current_event.keys())}")
                    current_event = {}
                    continue
                
                if ':' in decoded:
                    key, value = decoded.split(':', 1)
                    current_event[key.strip().lower()] = value.strip()
                    
            except Exception as e:
                print(f"Error decoding: {e}")
except Exception as e:
    print(f"Error: {e}")

