"""
Configurazione globale del sistema di agenti AI per lead generation.
"""

# Configurazione API (da impostare con le proprie chiavi)
OPENAI_API_KEY = "your-openai-api-key-here"
GOOGLE_PLACES_API_KEY = "your-google-places-api-key-here"
SERPAPI_KEY = "your-serpapi-key-here"

# Configurazione agenti
AGENT_CONFIG = {
    "orchy": {
        "name": "Orchy",
        "role": "Orchestrator Leader",
        "description": "Coordina tutti gli agenti e gestisce il workflow"
    },
    "ephna": {
        "name": "Ephna",
        "role": "Market Strategist",
        "description": "Analizza settori e nicchie di mercato"
    },
    "analy": {
        "name": "Analy",
        "role": "Opportunity Scanner",
        "description": "Individua aziende con problemi digitali"
    },
    "mony": {
        "name": "Mony",
        "role": "Pricing & Economics Analyst",
        "description": "Stima budget e fasce di prezzo"
    },
    "selezy": {
        "name": "Selezy",
        "role": "Lead Qualifier",
        "description": "Filtra e qualifica i lead migliori"
    },
    "prevy": {
        "name": "Prevy",
        "role": "Proposal Generator",
        "description": "Crea proposte commerciali personalizzate"
    },
    "endy": {
        "name": "Endy",
        "role": "Final Selector",
        "description": "Seleziona i lead con maggiore probabilità di conversione"
    },
    "gruppy": {
        "name": "Gruppy",
        "role": "Report & Insight Manager",
        "description": "Genera report dettagliati e insight operativi"
    }
}

# Settori target di default
DEFAULT_SECTORS = [
    "Ristorazione",
    "Studi professionali (avvocati, commercialisti, notai)",
    "Cliniche mediche e dentistiche",
    "Palestre e centri fitness",
    "Saloni di bellezza e parrucchieri",
    "Agenzie immobiliari",
    "Officine e carrozzerie",
    "Negozi al dettaglio",
    "Artigiani (idraulici, elettricisti, falegnami)",
    "Hotel e B&B",
    "Centri di formazione",
    "Aziende agricole e agriturismi"
]

# Criteri di valutazione siti web
WEBSITE_CRITERIA = {
    "mobile_responsive": {"weight": 25, "description": "Sito responsive per mobile"},
    "ssl_certificate": {"weight": 15, "description": "Certificato SSL/HTTPS"},
    "loading_speed": {"weight": 20, "description": "Velocità di caricamento"},
    "seo_basics": {"weight": 20, "description": "SEO di base (meta, title, H1)"},
    "modern_design": {"weight": 10, "description": "Design moderno e aggiornato"},
    "contact_info": {"weight": 10, "description": "Informazioni di contatto visibili"}
}

# Fasce di prezzo per tipologia sito
PRICE_RANGES = {
    "landing_page": {"min": 500, "max": 1500, "description": "Landing page semplice"},
    "sito_vetrina": {"min": 1500, "max": 4000, "description": "Sito vetrina 5-10 pagine"},
    "sito_avanzato": {"min": 4000, "max": 8000, "description": "Sito con funzionalità avanzate"},
    "ecommerce_base": {"min": 5000, "max": 12000, "description": "E-commerce base"},
    "ecommerce_avanzato": {"min": 12000, "max": 30000, "description": "E-commerce complesso"},
    "webapp": {"min": 15000, "max": 50000, "description": "Web application custom"}
}

# Configurazione output
OUTPUT_CONFIG = {
    "output_dir": "output",
    "leads_file": "leads_qualificati.csv",
    "proposals_dir": "proposte",
    "report_file": "report_finale.md",
    "max_final_leads": 20
}

# Criteri di priorità lead
LEAD_PRIORITY_WEIGHTS = {
    "no_website": 30,
    "outdated_website": 25,
    "not_responsive": 20,
    "no_ssl": 10,
    "poor_seo": 10,
    "sector_potential": 5
}
