# 🚀 GUIDA RAPIDA - AI Lead Pool

## ✅ Installazione Completata

Il sistema è stato installato e testato con successo! Tutti i componenti funzionano correttamente.

## 📂 Struttura del Progetto

```
c:\Users\leoba\Documents\POOOOOLY\
├── ai_lead_pool/          # Sistema principale
│   ├── agents/            # 8 agenti AI collaborativi
│   ├── models/            # Modelli dati (Lead, Sector, Proposal, Report)
│   ├── config/            # Configurazione
│   └── utils/             # Utilità per export
├── output/                # Output generati (creato automaticamente)
│   ├── leads_qualificati.csv
│   ├── leads_qualificati.json
│   ├── proposte/          # 50 proposte personalizzate
│   ├── report_finale.md
│   └── LEGGIMI.md
├── main.py               # Script principale
├── esempi.py             # Script con esempi d'uso
├── test.py               # Suite di test
├── README.md             # Documentazione completa
└── ai_lead_pool.log      # Log di esecuzione
```

## 🎯 Come Usare il Sistema

### Opzione 1: Esecuzione Rapida (Default)

```powershell
cd "c:\Users\leoba\Documents\POOOOOLY"
python main.py
```

Questo:
- Analizza tutti i settori di default
- Genera ~20 lead qualificati
- Crea ~50 proposte personalizzate
- Produce report completo
- Export in CSV/JSON/Markdown

**Output:** Directory `output/` con tutti i file pronti all'uso.

### Opzione 2: Esempi Predefiniti

```powershell
python esempi.py
```

Scegli tra 5 scenari predefiniti:
1. Settori specifici (ristoranti e hotel)
2. Area geografica specifica (Emilia-Romagna)
3. Opportunità alto valore (budget elevati)
4. Analisi rapida (10 lead)
5. Analisi completa (tutti i settori)

### Opzione 3: Personalizzazione Avanzata

Modifica `main.py` o crea un nuovo script:

```python
from main import run_lead_generation

result = run_lead_generation(
    user_request="Trova palestre che necessitano di un sito web moderno",
    target_area="Lombardia",
    target_sectors=["Palestre e centri fitness", "Saloni di bellezza"],
    max_leads=15,
    clean_previous=True
)
```

## 📊 Cosa Contiene l'Output

### 1. leads_qualificati.csv
**Usa questo per:** Importare in Excel, Google Sheets, CRM

Contiene per ogni lead:
- Dati azienda (nome, settore, località)
- Contatti (telefono, email)
- Analisi sito web e problemi
- Budget stimato (min-max)
- Score (conversione, urgenza, totale)
- Priorità (critical/high/medium/low)

### 2. proposte/ (directory)
**Usa questo per:** Inviare proposte commerciali via email

50 file Markdown, uno per ogni lead:
- Subject line pronto
- Proposta completa personalizzata
- 3 opzioni di prezzo
- Call-to-action chiara

**Come usare:**
1. Apri il file del cliente che vuoi contattare
2. Copia il contenuto
3. Incolla in una email
4. Personalizza se necessario
5. Invia!

### 3. report_finale.md
**Usa questo per:** Analisi strategica completa

Contiene:
- Executive summary con KPI
- Ranking settori per opportunità
- Lista dettagliata di tutti i lead
- Insight operativi
- Raccomandazioni strategiche
- Prossimi passi suggeriti

### 4. LEGGIMI.md
**Usa questo per:** Guida operativa immediata

File di riepilogo con:
- Statistiche risultati
- Istruzioni passo-passo
- Suggerimenti per il contatto
- Metriche da tracciare

## 🎨 Personalizzazione

### Modificare i Settori Analizzati

Opzione A - In `main.py`:
```python
result = run_lead_generation(
    target_sectors=[
        "Ristorazione",
        "Studi professionali",
        "Palestre"
    ]
)
```

Opzione B - In `ai_lead_pool/config/settings.py`:
```python
DEFAULT_SECTORS = [
    "Il tuo settore 1",
    "Il tuo settore 2",
    # ...
]
```

### Modificare i Criteri di Scoring

File: `ai_lead_pool/agents/selezy_agent.py`

```python
def _calculate_conversion_score(self, lead: Lead) -> int:
    # Personalizza i pesi e i criteri qui
    score = 0
    if len(lead.problems) >= 4:
        score += 40  # Cambia questo valore
    # ...
```

### Modificare le Proposte

File: `ai_lead_pool/agents/prevy_agent.py`

Personalizza:
- Tono delle proposte
- Benefici evidenziati
- Fasce di prezzo
- Call-to-action

## 🔧 Test e Troubleshooting

### Eseguire i Test

```powershell
python test.py
```

Verifica:
- ✅ Modelli dati
- ✅ Tutti gli agenti
- ✅ Workflow completo

### Problemi Comuni

**Errore: "No module named 'ai_lead_pool'"**
- Soluzione: Assicurati di essere nella directory del progetto

**Output non generato**
- Verifica: Controlla `ai_lead_pool.log` per errori
- Soluzione: Riesegui con `clean_previous=True`

**Pochi lead generati**
- È normale nella versione demo (dati simulati)
- In produzione: integra API reali

## 📈 Prossimi Passi Operativi

### Fase 1: Analisi (5 minuti)
1. ✅ Sistema installato e funzionante
2. Leggi `output/report_finale.md`
3. Apri `output/leads_qualificati.csv`
4. Identifica lead CRITICAL

### Fase 2: Preparazione (30 minuti)
1. Seleziona i 5 lead più promettenti
2. Leggi le loro proposte in `output/proposte/`
3. Personalizza ulteriormente se necessario
4. Prepara uno script per le chiamate

### Fase 3: Contatto (questa settimana)
1. Inizia dai lead CRITICAL
2. Email + follow-up telefonico
3. Traccia le risposte
4. Ripeti con altri lead

### Fase 4: Ottimizzazione (continua)
1. Monitora metriche (tasso risposta, conversioni)
2. Aggiorna i criteri di selezione
3. Testa nuovi settori/aree
4. Itera e migliora

## 🔮 Sviluppi Futuri

### Da Integrare (Produzione)
- [ ] Google Places API (dati reali aziende)
- [ ] PageSpeed Insights (analisi siti)
- [ ] Hunter.io (ricerca email)
- [ ] CRM integration (Pipedrive, HubSpot)

### Funzionalità Avanzate
- [ ] Machine Learning per predizione conversione
- [ ] A/B testing proposte
- [ ] Dashboard web interattiva
- [ ] Email automation

## 💡 Tips & Best Practices

### Per Massimizzare i Risultati

1. **Focus sulla qualità, non quantità**: Meglio 10 lead ottimi che 100 mediocri
2. **Personalizza sempre**: Usa le proposte come base, non come copia-incolla
3. **Approccio multicanale**: Email + telefono + LinkedIn
4. **Follow-up costante**: 3 tentativi minimo (giorno 0, 3, 7)
5. **Traccia tutto**: Usa un CRM o anche un semplice foglio Excel

### Script Telefonico Suggerito

```
"Buongiorno, sono [nome] di [azienda]. 

Ho notato che [problema specifico del lead, es: "il vostro sito 
non è ottimizzato per mobile"] e questo potrebbe costarvi clienti 
ogni giorno.

Ho preparato una proposta concreta che potrebbe aumentare 
significativamente le vostre richieste di contatto. 

Avete 5 minuti per una breve chiacchierata?"
```

## 📞 Supporto

- **Documentazione**: Leggi `README.md` completo
- **Log**: Controlla `ai_lead_pool.log` per dettagli
- **Test**: Esegui `python test.py` se sospetti problemi

## ✨ Congratulazioni!

Hai ora un sistema completo di lead generation AI. 

**Inizia subito:**
```powershell
# 1. Genera i lead
python main.py

# 2. Apri i risultati
cd output
start leads_qualificati.csv
```

Buona caccia ai lead! 🎯
