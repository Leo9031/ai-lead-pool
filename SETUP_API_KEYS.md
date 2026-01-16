# 🔍 Setup API Keys per Dati Reali

## 🆓 TUTTO GRATIS - Limiti Automatici

Il sistema include **rate limiting automatico** per rimanere sempre nel tier gratuito!

### Limiti Gratuiti Configurati:

| API | Limite Giornaliero | Note |
|-----|-------------------|------|
| **Groq LLM** | 14,400 req/giorno | Molto generoso! |
| **Google Places** | 200 req/giorno | Se configurata |
| **DuckDuckGo** | 500 req/giorno | Conservativo |
| **Web Scraping** | 1,000 req/giorno | Generico |

### Verifica Uso

```bash
# Via API
curl http://localhost:5000/api/limits

# Via Python
from ai_lead_pool.utils.rate_limiter import get_rate_limiter
limiter = get_rate_limiter()
limiter.print_status()
```

---

## Google Places API (Opzionale)

### 1. Ottieni API Key Google

1. Vai su [Google Cloud Console](https://console.cloud.google.com/)
2. Crea nuovo progetto o seleziona esistente
3. Abilita **Google Places API**
4. Vai su "Credenziali" → "Crea credenziali" → "Chiave API"
5. Copia la chiave

### 2. Configura nel Sistema

Crea file `.env` nella root del progetto:

```bash
GOOGLE_PLACES_API_KEY=AIzaSyDCHQ_LlCPDXupuicTy1LyQ9xjU1OJywfg
```

Oppure passa direttamente nel codice:

```python
from ai_lead_pool.agents.real_analy_agent import RealAnalyAgent

# Con API key
agent = RealAnalyAgent(google_api_key="AIzaSyDCHQ_LlCPDXupuicTy1LyQ9xjU1OJywfg")

# Senza API key (modalità limitata)
agent = RealAnalyAgent()
```

## Costi Google Places API

- **Gratis**: 200 richieste/giorno (gratuito sempre)
- ~~**Text Search**: $32 per 1000 richieste~~ **NON USATO** (limite a 200)
- ~~**Place Details**: $17 per 1000 richieste~~ **NON USATO** (limite a 200)

⚠️ **Il sistema blocca automaticamente le richieste oltre il limite gratuito!**

## Metodi Alternativi (Senza API Key)

Se non hai API key, il sistema usa:

1. **Web Scraping** da:
   - Pagine Gialle Italia
   - Yelp Italia
   - TripAdvisor
   
2. **Limitazioni**:
   - Meno risultati
   - Dati meno completi
   - Più lento

## Installazione Dipendenze

```bash
pip install requests beautifulsoup4 python-dotenv
```

## Esempio Uso

```python
# Usa agent con dati reali
orchy.register_agent("analy", RealAnalyAgent(google_api_key="YOUR_KEY"))

# Esegui workflow
context = {
    "user_request": "Trova ristoranti senza sito web",
    "target_area": "Milano",
    "max_leads": 20
}

result = orchy.execute(context)
```

## Test API Key

```python
from ai_lead_pool.utils.real_data_collector import RealBusinessFinder

finder = RealBusinessFinder(google_api_key="YOUR_KEY")
businesses = finder.find_businesses("ristoranti", "Milano", 5)

for b in businesses:
    print(f"{b['nome']} - {b['telefono']} - {b['website']}")
```

## Privacy & GDPR

⚠️ **Importante**: I dati raccolti sono pubblici ma:
- Non salvare dati personali senza consenso
- Usa solo per lead generation B2B
- Rispetta policy Google Places API
- Non fare scraping aggressivo

## Rate Limiting

Il sistema include automaticamente:
- Delay 100ms tra richieste
- Timeout 10s per connessioni
- Retry automatico su errori temporanei

## Troubleshooting

**Errore API Key**:
```
Errore Google Places API: 403
```
→ Verifica che Places API sia abilitata nel progetto

**Nessun risultato**:
```
Trovate 0 aziende reali
```
→ Prova query più generiche o cambia location

**Timeout**:
```
Timeout: https://example.com
```
→ Normale, il sito potrebbe essere offline o lento
