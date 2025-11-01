#!/usr/bin/env python3
"""Creează repository pe GitHub prin API"""

import requests
import json

token = 'TOKENUL_TAU_GITHUB'
username = 'me-suzy'

headers = {
    'Authorization': f'token {token}',
    'Accept': 'application/vnd.github.v3+json'
}

data = {
    'name': 'computer-monitor',
    'description': 'Monitorizează calculatorul - locație și status',
    'private': True,
    'auto_init': False
}

print("Creare repository pe GitHub...")
print(f"Username: {username}")
print(f"Repository: computer-monitor")
print(f"Visibility: Private")
print("-" * 60)

try:
    response = requests.post(
        'https://api.github.com/user/repos',
        headers=headers,
        json=data,
        timeout=30
    )
    
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 201:
        repo_data = response.json()
        print("\n✓ SUCCESS! Repository creat!")
        print(f"  URL: {repo_data.get('html_url')}")
        print(f"  Clone URL: {repo_data.get('clone_url')}")
        print("\nAcum poti face push cu:")
        print("  git push -u origin main")
        exit(0)
    elif response.status_code == 422:
        error_data = response.json()
        if 'already exists' in str(error_data).lower():
            print("\n⚠ Repository deja exista!")
            print(f"  URL: https://github.com/{username}/computer-monitor")
            print("\nPoti face push acum!")
            exit(0)
        else:
            print(f"\n✗ EROARE: {error_data}")
    elif response.status_code == 401:
        print("\nEROARE: Token invalid sau expirat")
        print("  Verifica token-ul GitHub")
    else:
        print(f"\n✗ EROARE: {response.status_code}")
        print(f"  Response: {response.text[:500]}")
        exit(1)

except Exception as e:
    print(f"\nEROARE: {e}")
    exit(1)

