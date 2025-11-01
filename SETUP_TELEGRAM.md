# 📱 Setup Telegram - Ghid Pas cu Pas

## Pasul 1: Creează Bot Telegram

1. **Deschide Telegram** pe telefon sau computer
2. **Caută @BotFather** în Telegram
3. **Trimite mesajul:** `/start`
4. **Apoi trimite:** `/newbot`
5. **Alege un nume pentru bot:**
   - Exemplu: "Computer Monitor Bot"
6. **Alege un username pentru bot:**
   - Trebuie să se termine cu `bot` (ex: `computer_monitor_bot`)
   - Trebuie să fie unic
7. **BotFather îți va da un token** - **COPIAZĂ-ȚI TOKEN-UL!**
   - Arată așa: `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`

## Pasul 2: Obține Chat ID-ul tău

### Metoda 1: Folosind @userinfobot (Recomandat)

1. **Caută @userinfobot** în Telegram
2. **Trimite `/start`**
3. **Botul îți va răspunde cu informații despre tine**
4. **Copiază ID-ul** (arată așa: `123456789`)

### Metoda 2: Folosind @getidsbot

1. **Caută @getidsbot**
2. **Trimite `/start`**
3. **Copiază ID-ul tău**

### Metoda 3: Mesajează botul tău

1. **Caută botul tău creat** (ex: `@computer_monitor_bot`)
2. **Trimite `/start`**
3. **Folosește scriptul de mai jos pentru a obține ID-ul**

## Pasul 3: Configurează Aplicația

1. **Deschide fișierul `.env`** în folderul `G:\ComputerMonitor`
2. **Adaugă sau editează:**
   ```
   TELEGRAM_BOT_TOKEN=token_botului_aici
   TELEGRAM_CHAT_ID=chat_id_ul_tau_aici
   ```
3. **Salvează fișierul**

## Pasul 4: Testează Conexiunea

Rulează:
```bash
python telegram_notifier.py
```

Ar trebui să primești un mesaj pe Telegram cu "🧪 Test - Aceasta este o notificare de test!"

---

## ⚠️ Probleme Comune

### Botul nu răspunde
- Verifică că ai trimis `/start` botului tău
- Verifică că token-ul este corect

### Nu primești mesaje
- Verifică că `TELEGRAM_CHAT_ID` este corect
- Verifică că ai trimis `/start` botului
- Rulează testul: `python telegram_notifier.py`

### Token invalid
- Verifică că nu ai spații în token
- Verifică că ai copiat tot token-ul (înainte și după `:`)

---

## 🔒 Securitate

- **NU partaja niciodată token-ul botului!**
- **NU comite fișierul `.env` în git!**
- Token-ul dă acces complet la botul tău

