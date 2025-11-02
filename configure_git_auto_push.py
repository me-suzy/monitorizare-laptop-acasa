#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script pentru configurare Git credentials pentru push automat
Salvează token-ul GitHub pentru push-uri fără solicitare de autorizare
"""

import subprocess
import os
import sys
import io

# Fix encoding pentru Windows console
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
    except:
        pass

def get_remote_url():
    """Obține URL-ul remote"""
    try:
        result = subprocess.run(
            ['git', 'remote', 'get-url', 'origin'],
            capture_output=True,
            text=True,
            timeout=5,
            cwd=os.getcwd()
        )
        if result.returncode == 0:
            return result.stdout.strip()
    except:
        pass
    return None

def extract_token_from_url(url):
    """Extrage token-ul din URL"""
    if url and 'ghp_' in url:
        # Format: https://ghp_TOKEN@github.com/...
        parts = url.split('@')
        if len(parts) > 1:
            token_part = parts[0].replace('https://', '').replace('http://', '')
            if token_part.startswith('ghp_'):
                return token_part
    return None

def save_token_to_credential_helper(token):
    """Salvează token-ul în Git Credential Manager"""
    try:
        # Folosim Git credential store pentru a salva token-ul
        # Format pentru credential helper: https://github.com
        credential_input = f"protocol=https\nhost=github.com\nusername=git\npassword={token}\n\n"
        
        # Trimite la git credential approve
        process = subprocess.Popen(
            ['git', 'credential', 'approve'],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            cwd=os.getcwd()
        )
        stdout, stderr = process.communicate(input=credential_input)
        
        if process.returncode == 0:
            return True
    except Exception as e:
        print(f"Eroare la salvare credential: {e}")
    return False

def test_push():
    """Testează dacă push-ul funcționează fără autorizare"""
    try:
        # Face un commit de test (doar dacă există modificări)
        result = subprocess.run(
            ['git', 'diff', '--quiet'],
            capture_output=True,
            timeout=5,
            cwd=os.getcwd()
        )
        
        if result.returncode != 0:
            # Există modificări, face commit
            subprocess.run(
                ['git', 'add', '.'],
                capture_output=True,
                timeout=5,
                cwd=os.getcwd()
            )
            subprocess.run(
                ['git', 'commit', '-m', 'Test credentials'],
                capture_output=True,
                timeout=5,
                cwd=os.getcwd()
            )
        
        # Testează push
        result = subprocess.run(
            ['git', 'push'],
            capture_output=True,
            text=True,
            timeout=30,
            cwd=os.getcwd()
        )
        
        return result.returncode == 0
    except Exception as e:
        print(f"Eroare la test push: {e}")
        return False

def main():
    print("=" * 60)
    print("Configurare Git Credentials pentru Push Automat")
    print("=" * 60)
    print()
    
    # Verifică că suntem într-un repository
    os.chdir('G:\\ComputerMonitor')
    
    remote_url = get_remote_url()
    if not remote_url:
        print("EROARE: Nu s-a putut obține URL-ul remote")
        sys.exit(1)
    
    print(f"Remote URL: {remote_url[:50]}...")
    
    token = extract_token_from_url(remote_url)
    if not token:
        print("EROARE: Token-ul nu a fost găsit în URL")
        print("Trebuie să rulezi un push manual o singură dată pentru a salva credentialele")
        sys.exit(1)
    
    print(f"Token gasit: {token[:10]}...")
    print()
    
    print("Salvare token în Git Credential Manager...")
    if save_token_to_credential_helper(token):
        print("✓ Token salvat")
    else:
        print("⚠ Nu s-a putut salva automat token-ul")
        print("  Trebuie să rulezi un push manual o singură dată")
    
    print()
    print("Testare push...")
    if test_push():
        print("✓ Push funcționează fără autorizare!")
        print()
        print("Configurare completă! Push-urile automate vor funcționa.")
    else:
        print("⚠ Push-ul necesită încă autorizare")
        print("  Rulează manual 'git push' o singură dată pentru a salva credentialele")
    
    print()
    print("=" * 60)

if __name__ == "__main__":
    main()

