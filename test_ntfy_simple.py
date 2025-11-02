#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Test simplu pentru a verifica mesajele NTFY"""
import os
import sys
import io
import requests
import json
from dotenv import load_dotenv

# Fix encoding
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

load_dotenv()
topic = os.getenv('NTFY_TOPIC', 'topicul-tau-ntfy-aici-0000')
server = os.getenv('NTFY_SERVER', 'https://ntfy.sh')

print(f"Testing topic: {topic}")
print(f"Server: {server}\n")

# Test 1: Trimite un mesaj de test
print("1. Trimitere mesaj de test...")
try:
    test_msg = "TEST_HEARTBEAT\nTimp: test"
    url = f"{server}/{topic}"
    headers = {'Title': 'Test', 'Tags': 'heartbeat,test'}
    r = requests.post(url, data=test_msg, headers=headers, timeout=10)
    print(f"   Status: {r.status_code}")
    if r.status_code == 200:
        print("   OK Mesaj trimis")
    else:
        print(f"   EROARE: {r.text[:100]}")
except Exception as e:
    print(f"   EROARE: {e}")

print("\n2. Citire mesaje prin SSE subscription...")
try:
    url = f"{server}/{topic}?since=1m"
    r = requests.get(url, stream=True, timeout=5, headers={'Accept': 'text/event-stream', 'Cache-Control': 'no-cache'})
    print(f"   Status: {r.status_code}")
    print(f"   Content-Type: {r.headers.get('Content-Type', 'N/A')}")
    
    if r.status_code == 200:
        count = 0
        current = {}
        for line_bytes in r.iter_lines():
            if count >= 30:
                break
            count += 1
            try:
                line = line_bytes.decode('utf-8', errors='ignore') if isinstance(line_bytes, bytes) else str(line_bytes)
                if not line.strip():
                    if current.get('data'):
                        print(f"\n   Event {count}:")
                        print(f"      Data: {current.get('data', '')[:100]}")
                        print(f"      Keys: {list(current.keys())}")
                    current = {}
                elif ':' in line:
                    key, val = line.split(':', 1)
                    key = key.strip().lower()
                    val = val.strip()
                    current[key] = val
                    if count <= 5:
                        print(f"   Line {count}: {key} = {val[:50]}")
            except:
                pass
    else:
        print(f"   Response: {r.text[:200]}")
except Exception as e:
    print(f"   EROARE: {e}")

print("\n3. Test direct GET...")
try:
    url = f"{server}/{topic}"
    r = requests.get(url, timeout=5)
    print(f"   Status: {r.status_code}")
    print(f"   Content-Type: {r.headers.get('Content-Type', 'N/A')}")
    print(f"   Content length: {len(r.content)} bytes")
    if '<html' in r.text[:200].lower():
        print("   ⚠️  Returnează HTML (pagina web)")
    elif r.text.strip().startswith('[') or r.text.strip().startswith('{'):
        print("   ✓ Pare să fie JSON")
        try:
            data = json.loads(r.text)
            print(f"   JSON valid: {type(data)}")
            if isinstance(data, list):
                print(f"   Număr mesaje: {len(data)}")
        except:
            print("   JSON invalid")
    else:
        print(f"   Content: {r.text[:100]}")
except Exception as e:
    print(f"   EROARE: {e}")

print("\nDone!")

