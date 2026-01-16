# 🤖 AI LEAD POOL - Architettura del Sistema

## 🏗️ Architettura Multi-Agente

```
┌─────────────────────────────────────────────────────────────────┐
│                         ORCHY                                   │
│                   (Orchestrator Leader)                         │
│                                                                 │
│  • Coordina tutti gli agenti                                   │
│  • Gestisce il workflow                                        │
│  • Valida la qualità degli output                             │
└────────────┬────────────────────────────────────┬──────────────┘
             │                                     │
             ▼                                     ▼
┌────────────────────────┐          ┌────────────────────────────┐
│       EPHNA            │          │        ANALY               │
│   (Market Strategist)  │──────────│  (Opportunity Scanner)     │
│                        │          │                            │
│ • Analizza settori     │          │ • Trova aziende           │
│ • Valuta opportunità   │          │ • Identifica problemi     │
│ • Ranking mercati      │          │ • Analizza siti web       │
└────────────┬───────────┘          └──────────┬─────────────────┘
             │                                  │
             └──────────────┬───────────────────┘
                           ▼
                ┌──────────────────────┐
                │       MONY           │
                │  (Pricing Analyst)   │
                │                      │
                │ • Stima budget       │
                │ • Fasce di prezzo    │
                │ • Potenziale economico│
                └──────────┬───────────┘
                           │
                           ▼
                ┌──────────────────────┐
                │      SELEZY          │
                │  (Lead Qualifier)    │
                │                      │
                │ • Qualifica lead     │
                │ • Scoring conversione│
                │ • Filtra i migliori  │
                └──────────┬───────────┘
                           │
             ┌─────────────┴─────────────┐
             ▼                           ▼
  ┌──────────────────────┐    ┌──────────────────────┐
  │       PREVY          │    │       ENDY           │
  │ (Proposal Generator) │    │  (Final Selector)    │
  │                      │    │                      │
  │ • Crea proposte      │    │ • Selezione finale   │
  │ • Personalizzazione  │    │ • Massima priorità   │
  │ • Opzioni pricing    │    │ • Top leads only     │
  └──────────┬───────────┘    └──────────┬───────────┘
             │                           │
             └──────────────┬────────────┘
                           ▼
                ┌──────────────────────┐
                │      GRUPPY          │
                │ (Report Manager)     │
                │                      │
                │ • Report completo    │
                │ • Insight operativi  │
                │ • Raccomandazioni    │
                └──────────────────────┘
```

## 🔄 Workflow di Esecuzione

```
[START]
   │
   ▼
┌─────────────────────────────────────────────┐
│  FASE 1: Market Analysis (Ephna)           │
│  Input:  Settori target                    │
│  Output: 12 settori ranked per opportunità │
└─────────────────┬───────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────┐
│  FASE 2: Opportunity Scanning (Analy)      │
│  Input:  Settori prioritari                │
│  Output: ~90 lead con problemi digitali    │
└─────────────────┬───────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────┐
│  FASE 3: Pricing Analysis (Mony)           │
│  Input:  Lead grezzi                       │
│  Output: Lead con budget stimato           │
└─────────────────┬───────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────┐
│  FASE 4: Lead Qualification (Selezy)       │
│  Input:  Lead con pricing                  │
│  Output: ~90 lead qualificati + scoring    │
└─────────────────┬───────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────┐
│  FASE 5: Proposal Generation (Prevy)       │
│  Input:  Lead qualificati                  │
│  Output: 50 proposte personalizzate        │
└─────────────────┬───────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────┐
│  FASE 6: Final Selection (Endy)            │
│  Input:  Lead + Proposte                   │
│  Output: 20 lead finali ad alta priorità   │
└─────────────────┬───────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────┐
│  FASE 7: Report Generation (Gruppy)        │
│  Input:  Tutti i dati del processo         │
│  Output: Report completo + insight         │
└─────────────────┬───────────────────────────┘
                  │
                  ▼
               [EXPORT]
    ┌──────────────┼──────────────┐
    │              │              │
    ▼              ▼              ▼
  CSV          Proposte       Report.md
```

## 📊 Modelli Dati

### Lead (Modello Principale)
```python
Lead {
    # Identificazione
    id: str
    company_name: str
    sector: str
    
    # Contatti
    city: str
    phone: str
    email: str
    website: str
    
    # Analisi
    website_analysis: WebsiteAnalysis {
        status: no_website | outdated | not_responsive | ...
        issues: List[str]
        seo_score: int (0-100)
    }
    
    # Scoring
    conversion_score: int (0-100)
    urgency_score: int (0-100)
    economic_potential: int (1-10)
    priority: critical | high | medium | low
    
    # Budget
    estimated_budget_min: int
    estimated_budget_max: int
    
    # Problemi
    problems: List[str]
}
```

### Sector (Analisi Mercato)
```python
Sector {
    name: str
    demand_level: very_high | high | medium | low
    competition_level: very_high | high | medium | low
    margin_level: high | medium | low
    opportunity_score: int (0-100)
    avg_budget_min: int
    avg_budget_max: int
    selling_points: List[str]
}
```

### Proposal (Proposta Commerciale)
```python
Proposal {
    lead_id: str
    company_name: str
    subject_line: str
    opening_hook: str
    problem_statement: str
    solution_description: str
    benefits: List[str]
    pricing_options: List[PricingOption] {
        name: str
        price: int
        features: List[str]
        recommended: bool
    }
    call_to_action: str
    full_text: str (Markdown)
}
```

## 🎯 Criteri di Scoring

### Conversion Score (0-100)
```
Problemi identificati:    +40 max
Potenziale economico:     +30 max
Contatti disponibili:     +20 max
Status sito web:          +10 max
────────────────────────────────
TOTALE:                   100
```

### Urgency Score (0-100)
```
Base:                     50
Nessun sito web:          +40
Sito obsoleto:            +30
Non responsive:           +20
Senza SSL:                +10
────────────────────────────────
MAX:                      100
```

### Priority Assignment
```
Score >= 80   →  CRITICAL  (massima urgenza)
Score >= 65   →  HIGH      (alta priorità)
Score >= 45   →  MEDIUM    (media priorità)
Score < 45    →  LOW       (bassa priorità)
```

## 📁 Struttura File System

```
POOOOOLY/
│
├── ai_lead_pool/                    # Core System
│   ├── __init__.py
│   │
│   ├── agents/                      # 8 AI Agents
│   │   ├── __init__.py
│   │   ├── base_agent.py           # Abstract base
│   │   ├── orchy_agent.py          # Orchestrator
│   │   ├── ephna_agent.py          # Market Strategist
│   │   ├── analy_agent.py          # Opportunity Scanner
│   │   ├── mony_agent.py           # Pricing Analyst
│   │   ├── selezy_agent.py         # Lead Qualifier
│   │   ├── prevy_agent.py          # Proposal Generator
│   │   ├── endy_agent.py           # Final Selector
│   │   └── gruppy_agent.py         # Report Manager
│   │
│   ├── models/                      # Data Models
│   │   ├── __init__.py
│   │   ├── lead.py                 # Lead + WebsiteAnalysis
│   │   ├── sector.py               # Sector
│   │   ├── proposal.py             # Proposal + PricingOption
│   │   └── report.py               # Report + PhaseReport
│   │
│   ├── config/                      # Configuration
│   │   ├── __init__.py
│   │   └── settings.py             # Global settings
│   │
│   └── utils/                       # Utilities
│       ├── __init__.py
│       └── export.py               # Data export functions
│
├── output/                          # Generated Output
│   ├── leads_qualificati.csv       # CSV export
│   ├── leads_qualificati.json      # JSON export
│   ├── proposte/                   # 50 proposals
│   │   ├── 01_Company_Name.md
│   │   ├── 02_Company_Name.md
│   │   └── ...
│   ├── report_finale.md            # Complete report
│   └── LEGGIMI.md                  # Instructions
│
├── main.py                          # Main execution script
├── esempi.py                        # Usage examples
├── test.py                          # Test suite
├── requirements.txt                 # Dependencies
├── README.md                        # Full documentation
├── GUIDA_RAPIDA.md                 # Quick start guide
├── ARCHITETTURA.md                 # This file
├── .gitignore                       # Git ignore rules
└── ai_lead_pool.log                # Execution log
```

## 🔧 Tecnologie e Dipendenze

### Core (Built-in Python)
- `dataclasses` - Modelli dati
- `typing` - Type hints
- `enum` - Enumerazioni
- `logging` - Sistema di log
- `csv` - Export CSV
- `json` - Export JSON
- `datetime` - Timestamp
- `uuid` - ID univoci
- `random` - Simulazione dati (demo)

### Future (Opzionali)
- `requests` - API calls
- `beautifulsoup4` - Web scraping
- `pandas` - Data analysis
- `openpyxl` - Excel export

## 🎨 Pattern di Design

### 1. Agent Pattern
Ogni agente è autonomo e specializzato:
- Eredita da `BaseAgent`
- Implementa `execute(context) -> result`
- Ha responsabilità ben definite
- Produce output strutturato

### 2. Pipeline Pattern
Il workflow è una pipeline sequenziale:
```
Input → Agent1 → Agent2 → ... → AgentN → Output
```

### 3. Strategy Pattern
Orchy decide dinamicamente:
- Quali agenti eseguire
- In che ordine
- Con quali parametri
- Quando terminare

### 4. Observer Pattern
Tutti gli agenti loggano:
- Inizio esecuzione
- Completamento
- Errori
- Statistiche

## 📊 Metriche di Performance

### Demo Esecuzione
```
Tempo totale:          ~0.1 secondi
Settori analizzati:    12
Lead identificati:     ~90
Lead qualificati:      ~90
Proposte generate:     50
Lead finali:           20
Valore totale stimato: ~€250,000
```

### In Produzione (stima)
```
Tempo totale:          2-5 minuti (con API reali)
Settori analizzati:    10-20
Lead identificati:     500-1000
Lead qualificati:      100-200
Proposte generate:     50-100
Lead finali:           20-50
```

## 🚀 Scalabilità

### Orizzontale
- Agenti possono girare in parallelo
- API calls parallelizzabili
- Database per storage persistente

### Verticale
- Cache per settori/analisi
- Batch processing per grandi volumi
- Async/await per I/O

## 🔐 Sicurezza e Privacy

### Best Practices
- ✅ Usa solo dati pubblicamente disponibili
- ✅ Rispetta GDPR
- ✅ No spam / cold email senza consenso
- ✅ Rate limiting sulle API
- ✅ Logs non contengono dati sensibili

### Da Implementare
- [ ] API key management sicuro
- [ ] Encryption dei dati sensibili
- [ ] Audit trail completo
- [ ] GDPR compliance automatica

---

**Versione Sistema:** 1.0.0  
**Ultimo Aggiornamento:** 15/01/2026
