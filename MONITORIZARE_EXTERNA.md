# 🔍 Monitorizare Externă - Fără Script Local

## Concept

**Problema:** Dacă laptopul este furat/închis, scriptul local nu mai rulează.

**Soluție:** Monitorizare externă prin GitHub Actions care verifică heartbeat-urile trimise prin NTFY.

## Cum Funcționează

```
┌─────────────────────────────────────────┐
│  Calculator Local (când e pornit)       │
│  - heartbeat_sender.py rulează         │
│  - Trimite heartbeat la fiecare 5 min  │
│  - Prin NTFY (test-computer-monitor)   │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│  NTFY Topic                             │
│  - Stochează heartbeat-urile            │
│  - Public (dar topic privat/unic)      │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│  GitHub Actions (Cloud)                 │
│  - Rulează la fiecare 10 minute        │
│  - Verifică ultimele heartbeat-uri     │
│  - Dacă nu există heartbeat recent     │
│    → Calculator INACTIV                │
│  - Trimite alertă pe Telegram          │
└─────────────────────────────────────────┘
```

## Setup

### 1. Pe Calculator Local

**Când calculatorul este pornit, rulează:**

```bash
cd G:\ComputerMonitor
python heartbeat_sender.py
```

Acest script:
- Trimite heartbeat la fiecare 5 minute
- Nu necesită configurare suplimentară (folosește `.env`)
- Rulează continuu cât timp calculatorul este pornit

### 2. GitHub Actions

**Rulează automat** la fiecare 10 minute și:
- Verifică dacă există heartbeat-uri recente (< 15 minute)
- Dacă NU există → calculator INACTIV
- Trimite alertă pe Telegram

## Configurare pentru Rulare Automată

### Pe Calculator - Rulare la Boot

**Opțiunea A - Task Scheduler:**

1. Deschide Task Scheduler
2. Create Task → General:
   - Name: "Heartbeat Sender"
   - Run whether user is logged on or not
   - Run with highest privileges
3. Triggers → New:
   - Begin the task: "At startup"
4. Actions → New:
   - Program: `python`
   - Arguments: `G:\ComputerMonitor\heartbeat_sender.py`
   - Start in: `G:\ComputerMonitor`

**Opțiunea B - Startup Folder:**

1. `Win + R` → `shell:startup`
2. Creează shortcut la `heartbeat_sender.py`

## Ce Se Întâmplă Când Laptopul Este Furat/Închis

1. **Laptopul se închide/furt** → `heartbeat_sender.py` nu mai rulează
2. **Heartbeat-urile se opresc** → NTFY nu mai primește mesaje
3. **GitHub Actions verifică** (la 10 minute):
   - Caută heartbeat-uri recente
   - Nu găsește niciunul
   - **Detectează: Calculator INACTIV**
4. **Trimite alertă** pe Telegram:
   ```
   ⚠️ Calculator Inactiv Detectat!
   
   Status: Nu s-a gasit heartbeat recent
   Timp: [data/ora]
   
   Verifica imediat statusul calculatorului!
   ```

## Avantaje

✅ **Nu depinde de script local** - verificarea este externă
✅ **Funcționează și când laptopul e furat** - nu trebuie să ruleze nimic local
✅ **Automated** - GitHub Actions rulează automat
✅ **Notificări instant** - Telegram trimite alertă imediat
✅ **Privat** - Topic-ul NTFY poate fi greu de ghicit

## Limitări

⚠️ **Dacă internetul cade** - heartbeat-urile nu se trimit (detectabil)
⚠️ **Dacă calculatorul nu rulează heartbeat_sender** - va fi detectat ca inactiv
⚠️ **NTFY public** - heartbeat-urile sunt vizibile pentru cei care știu topic-ul

## Securitate

- Folosește un topic NTFY greu de ghicit (ex: `monitor-laptop-[random]`)
- Nu comite `.env` în git (token-ul rămâne local)
- Repository privat pe GitHub

## Testare

1. **Rulează heartbeat_sender.py** pe calculator
2. **Așteaptă 5 minute** - heartbeat-uri trimise
3. **Rulează GitHub Actions manual** - ar trebui să detecteze calculatorul ca ACTIV
4. **Oprește heartbeat_sender.py** - simulare laptop închis
5. **Așteaptă 15+ minute**
6. **GitHub Actions rulează automat** - ar trebui să detecteze INACTIV și să trimită alertă

