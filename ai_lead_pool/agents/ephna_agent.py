"""
Ephna - Market Strategist Agent
Analizza settori e nicchie per identificare le migliori opportunità.
"""
from typing import Any, Dict, List
import uuid

from .base_agent import BaseAgent
from ..models import Sector
from ..models.sector import DemandLevel, CompetitionLevel, MarginLevel
from ..config import DEFAULT_SECTORS


class EphnaAgent(BaseAgent):
    """
    Ephna - Market Strategist
    
    Responsabilità:
    - Analizzare settori e nicchie
    - Individuare mercati con alta domanda, bassa/media concorrenza, margini sostenibili
    - Valutare il potenziale di spesa delle aziende
    - Prioritizzare i settori più redditizi
    """
    
    def __init__(self):
        super().__init__(
            name="Ephna",
            role="Market Strategist",
            description="Analizza settori e identifica le migliori opportunità di mercato"
        )
        
        # Database knowledge dei settori
        self.sector_knowledge = self._build_sector_knowledge()
    
    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Esegue l'analisi di mercato.
        
        Args:
            context: {
                "target_area": str,
                "target_sectors": List[str] (opzionale)
            }
        
        Returns:
            {
                "sectors": List[Sector],
                "top_sectors": List[str],
                "analysis_summary": str
            }
        """
        self.log_start("Analisi settori e opportunità di mercato")
        
        target_sectors = context.get("target_sectors", [])
        
        # Se non specificati settori, analizza tutti quelli di default
        if not target_sectors:
            target_sectors = DEFAULT_SECTORS
        
        sectors = []
        for sector_name in target_sectors:
            sector = self._analyze_sector(sector_name)
            sectors.append(sector)
        
        # Ordina per opportunità
        sectors.sort(key=lambda s: s.opportunity_score, reverse=True)
        
        # Assegna ranking
        for i, sector in enumerate(sectors, 1):
            sector.priority_rank = i
        
        top_sectors = [s.name for s in sectors[:5]]
        
        self.log_complete(f"{len(sectors)} settori analizzati, top 5 identificati")
        
        return {
            "sectors": sectors,
            "top_sectors": top_sectors,
            "analysis_summary": self._generate_summary(sectors)
        }
    
    def _analyze_sector(self, sector_name: str) -> Sector:
        """Analizza un singolo settore."""
        
        # Recupera conoscenza base del settore
        knowledge = self.sector_knowledge.get(
            sector_name.lower(),
            self._get_default_sector_analysis()
        )
        
        sector = Sector(
            id=str(uuid.uuid4()),
            name=sector_name,
            description=knowledge["description"],
            subsectors=knowledge["subsectors"],
            demand_level=knowledge["demand_level"],
            competition_level=knowledge["competition_level"],
            margin_level=knowledge["margin_level"],
            avg_budget_min=knowledge["budget_min"],
            avg_budget_max=knowledge["budget_max"],
            typical_project_type=knowledge["project_type"],
            typical_company_size=knowledge["company_size"],
            digital_maturity=knowledge["digital_maturity"],
            decision_speed=knowledge["decision_speed"],
            selling_points=knowledge["selling_points"],
            common_objections=knowledge["objections"],
            search_keywords=knowledge["keywords"]
        )
        
        # Calcola score
        sector.calculate_opportunity_score()
        
        return sector
    
    def _build_sector_knowledge(self) -> Dict[str, Dict[str, Any]]:
        """Costruisce il database di conoscenza dei settori."""
        return {
            "ristorazione": {
                "description": "Ristoranti, pizzerie, bar, trattorie",
                "subsectors": ["Ristoranti", "Pizzerie", "Bar/Caffè", "Trattorie", "Fast food"],
                "demand_level": DemandLevel.VERY_HIGH,
                "competition_level": CompetitionLevel.HIGH,
                "margin_level": MarginLevel.MEDIUM,
                "budget_min": 1500,
                "budget_max": 4000,
                "project_type": "sito_vetrina",
                "company_size": "micro",
                "digital_maturity": "low",
                "decision_speed": "medium",
                "selling_points": [
                    "Menu online e prenotazioni dirette",
                    "Visibilità su Google Maps",
                    "Foto professionali dei piatti",
                    "Recensioni integrate",
                    "Ordinazioni online"
                ],
                "objections": ["Costa troppo", "Non ho tempo", "I social bastano"],
                "keywords": ["ristorante", "pizzeria", "trattoria", "osteria", "bar"]
            },
            "studi professionali (avvocati, commercialisti, notai)": {
                "description": "Studi legali, commercialisti, consulenti",
                "subsectors": ["Avvocati", "Commercialisti", "Notai", "Consulenti del lavoro"],
                "demand_level": DemandLevel.HIGH,
                "competition_level": CompetitionLevel.MEDIUM,
                "margin_level": MarginLevel.HIGH,
                "budget_min": 2500,
                "budget_max": 8000,
                "project_type": "sito_avanzato",
                "company_size": "small",
                "digital_maturity": "low",
                "decision_speed": "slow",
                "selling_points": [
                    "Credibilità e autorevolezza online",
                    "Acquisizione nuovi clienti",
                    "Area riservata clienti",
                    "Blog per posizionamento SEO",
                    "Privacy e GDPR compliant"
                ],
                "objections": ["I clienti arrivano da referenze", "Non ho budget", "È complicato"],
                "keywords": ["avvocato", "commercialista", "notaio", "studio legale", "consulente"]
            },
            "cliniche mediche e dentistiche": {
                "description": "Studi medici, dentisti, cliniche specialistiche",
                "subsectors": ["Dentisti", "Medici generici", "Specialisti", "Cliniche"],
                "demand_level": DemandLevel.VERY_HIGH,
                "competition_level": CompetitionLevel.MEDIUM,
                "margin_level": MarginLevel.HIGH,
                "budget_min": 3000,
                "budget_max": 10000,
                "project_type": "sito_avanzato",
                "company_size": "small",
                "digital_maturity": "medium",
                "decision_speed": "medium",
                "selling_points": [
                    "Prenotazioni online automatiche",
                    "Acquisizione nuovi pazienti",
                    "Informazioni sui servizi e prezzi",
                    "Recensioni e testimonianze",
                    "Area riservata pazienti"
                ],
                "objections": ["Non ho tempo per gestirlo", "Costa troppo", "Privacy dati sanitari"],
                "keywords": ["dentista", "clinica", "studio medico", "odontoiatra", "poliambulatorio"]
            },
            "palestre e centri fitness": {
                "description": "Palestre, centri fitness, personal trainer",
                "subsectors": ["Palestre", "CrossFit", "Yoga", "Pilates", "Personal training"],
                "demand_level": DemandLevel.HIGH,
                "competition_level": CompetitionLevel.HIGH,
                "margin_level": MarginLevel.MEDIUM,
                "budget_min": 2000,
                "budget_max": 5000,
                "project_type": "sito_vetrina",
                "company_size": "micro",
                "digital_maturity": "medium",
                "decision_speed": "fast",
                "selling_points": [
                    "Iscrizioni e abbonamenti online",
                    "Calendario corsi aggiornato",
                    "Galleria foto struttura",
                    "Promozioni e offerte",
                    "App mobile integrata"
                ],
                "objections": ["Instagram basta", "Troppo costoso", "Non serve"],
                "keywords": ["palestra", "fitness", "crossfit", "yoga", "personal trainer"]
            },
            "saloni di bellezza e parrucchieri": {
                "description": "Parrucchieri, estetisti, barbieri",
                "subsectors": ["Parrucchieri", "Estetisti", "Barbieri", "Nail artist", "Spa"],
                "demand_level": DemandLevel.HIGH,
                "competition_level": CompetitionLevel.VERY_HIGH,
                "margin_level": MarginLevel.MEDIUM,
                "budget_min": 1200,
                "budget_max": 3500,
                "project_type": "landing_page",
                "company_size": "micro",
                "digital_maturity": "low",
                "decision_speed": "fast",
                "selling_points": [
                    "Prenotazioni online 24/7",
                    "Galleria lavori",
                    "Listino prezzi visibile",
                    "Promozioni e offerte",
                    "Integrazione social"
                ],
                "objections": ["I social bastano", "Costa troppo", "Ho già tanti clienti"],
                "keywords": ["parrucchiere", "estetista", "barbiere", "salone", "beauty"]
            },
            "agenzie immobiliari": {
                "description": "Agenzie immobiliari e consulenti",
                "subsectors": ["Agenzie immobiliari", "Agenti indipendenti"],
                "demand_level": DemandLevel.VERY_HIGH,
                "competition_level": CompetitionLevel.VERY_HIGH,
                "margin_level": MarginLevel.HIGH,
                "budget_min": 3500,
                "budget_max": 12000,
                "project_type": "sito_avanzato",
                "company_size": "small",
                "digital_maturity": "medium",
                "decision_speed": "medium",
                "selling_points": [
                    "Catalogo immobili sempre aggiornato",
                    "Ricerca avanzata",
                    "Virtual tour",
                    "Lead generation automatica",
                    "CRM integrato"
                ],
                "objections": ["Uso solo portali immobiliari", "Troppo costoso", "È complicato"],
                "keywords": ["agenzia immobiliare", "immobiliare", "casa", "appartamento"]
            },
            "officine e carrozzerie": {
                "description": "Officine meccaniche, carrozzerie, gommisti",
                "subsectors": ["Officine", "Carrozzerie", "Gommisti", "Elettrauto"],
                "demand_level": DemandLevel.MEDIUM,
                "competition_level": CompetitionLevel.MEDIUM,
                "margin_level": MarginLevel.MEDIUM,
                "budget_min": 1500,
                "budget_max": 4000,
                "project_type": "sito_vetrina",
                "company_size": "micro",
                "digital_maturity": "low",
                "decision_speed": "medium",
                "selling_points": [
                    "Prenotazioni online",
                    "Preventivi automatici",
                    "Servizi offerti chiari",
                    "Visibilità Google Maps",
                    "Recensioni clienti"
                ],
                "objections": ["I clienti arrivano già", "Non serve", "Costa troppo"],
                "keywords": ["officina", "carrozzeria", "gommista", "meccanico", "autofficina"]
            },
            "negozi al dettaglio": {
                "description": "Negozi fisici di varie tipologie",
                "subsectors": ["Abbigliamento", "Alimentari", "Elettronica", "Casa", "Altro"],
                "demand_level": DemandLevel.HIGH,
                "competition_level": CompetitionLevel.VERY_HIGH,
                "margin_level": MarginLevel.MEDIUM,
                "budget_min": 3000,
                "budget_max": 10000,
                "project_type": "ecommerce_base",
                "company_size": "micro",
                "digital_maturity": "low",
                "decision_speed": "medium",
                "selling_points": [
                    "Vendita online 24/7",
                    "Catalogo prodotti digitale",
                    "Pagamenti sicuri",
                    "Spedizioni integrate",
                    "Click & collect"
                ],
                "objections": ["Amazon è troppo forte", "È complicato", "Non ho tempo"],
                "keywords": ["negozio", "shop", "store", "boutique"]
            },
            "artigiani (idraulici, elettricisti, falegnami)": {
                "description": "Artigiani e professionisti dei servizi",
                "subsectors": ["Idraulici", "Elettricisti", "Falegnami", "Imbianchini", "Fabbri"],
                "demand_level": DemandLevel.MEDIUM,
                "competition_level": CompetitionLevel.LOW,
                "margin_level": MarginLevel.MEDIUM,
                "budget_min": 800,
                "budget_max": 2500,
                "project_type": "landing_page",
                "company_size": "micro",
                "digital_maturity": "low",
                "decision_speed": "fast",
                "selling_points": [
                    "Essere trovati quando serve",
                    "Richieste di preventivo online",
                    "Galleria lavori realizzati",
                    "Zona di intervento chiara",
                    "Numero sempre visibile"
                ],
                "objections": ["Passa tutto dal telefono", "Non mi serve", "Costa troppo"],
                "keywords": ["idraulico", "elettricista", "falegname", "imbianchino", "fabbro"]
            },
            "hotel e b&b": {
                "description": "Strutture ricettive turistiche",
                "subsectors": ["Hotel", "B&B", "Affittacamere", "Agriturismi", "Case vacanza"],
                "demand_level": DemandLevel.VERY_HIGH,
                "competition_level": CompetitionLevel.VERY_HIGH,
                "margin_level": MarginLevel.MEDIUM,
                "budget_min": 4000,
                "budget_max": 15000,
                "project_type": "sito_avanzato",
                "company_size": "small",
                "digital_maturity": "medium",
                "decision_speed": "medium",
                "selling_points": [
                    "Prenotazioni dirette senza commissioni",
                    "Booking engine integrato",
                    "Galleria foto professionale",
                    "Multilingua",
                    "SEO per turismo"
                ],
                "objections": ["Uso Booking.com", "Costa troppo", "È complicato gestirlo"],
                "keywords": ["hotel", "b&b", "bed and breakfast", "affittacamere", "agriturismo"]
            },
            "centri di formazione": {
                "description": "Scuole, enti formativi, corsi professionali",
                "subsectors": ["Scuole private", "Corsi professionali", "Università private", "Formazione aziendale"],
                "demand_level": DemandLevel.HIGH,
                "competition_level": CompetitionLevel.MEDIUM,
                "margin_level": MarginLevel.HIGH,
                "budget_min": 3500,
                "budget_max": 12000,
                "project_type": "sito_avanzato",
                "company_size": "small",
                "digital_maturity": "medium",
                "decision_speed": "slow",
                "selling_points": [
                    "Iscrizioni online",
                    "Catalogo corsi aggiornato",
                    "Area riservata studenti",
                    "Calendario e orari",
                    "Certificazioni e testimonianze"
                ],
                "objections": ["Abbiamo già un sito", "È costoso", "Serve personale dedicato"],
                "keywords": ["scuola", "corso", "formazione", "master", "accademia"]
            },
            "aziende agricole e agriturismi": {
                "description": "Aziende agricole con vendita diretta e agriturismi",
                "subsectors": ["Agriturismi", "Fattorie didattiche", "Vendita diretta", "Cantine"],
                "demand_level": DemandLevel.MEDIUM,
                "competition_level": CompetitionLevel.LOW,
                "margin_level": MarginLevel.MEDIUM,
                "budget_min": 2000,
                "budget_max": 6000,
                "project_type": "sito_vetrina",
                "company_size": "micro",
                "digital_maturity": "low",
                "decision_speed": "slow",
                "selling_points": [
                    "Vendita prodotti online",
                    "Prenotazioni agriturismo",
                    "Storia dell'azienda",
                    "Galleria foto natura",
                    "Eventi e degustazioni"
                ],
                "objections": ["Non abbiamo tempo", "I clienti vengono già", "Costa troppo"],
                "keywords": ["agriturismo", "azienda agricola", "fattoria", "cantina", "vendita diretta"]
            }
        }
    
    def _get_default_sector_analysis(self) -> Dict[str, Any]:
        """Analisi di default per settori non conosciuti."""
        return {
            "description": "Settore generico",
            "subsectors": [],
            "demand_level": DemandLevel.MEDIUM,
            "competition_level": CompetitionLevel.MEDIUM,
            "margin_level": MarginLevel.MEDIUM,
            "budget_min": 2000,
            "budget_max": 5000,
            "project_type": "sito_vetrina",
            "company_size": "micro",
            "digital_maturity": "low",
            "decision_speed": "medium",
            "selling_points": [
                "Visibilità online",
                "Acquisizione clienti",
                "Credibilità aziendale"
            ],
            "objections": ["Costa troppo", "Non ho tempo"],
            "keywords": []
        }
    
    def _generate_summary(self, sectors: List[Sector]) -> str:
        """Genera un sommario dell'analisi."""
        if not sectors:
            return "Nessun settore analizzato"
        
        top_sector = sectors[0]
        high_opportunity = [s for s in sectors if s.opportunity_score >= 70]
        
        summary = f"Analizzati {len(sectors)} settori. "
        summary += f"Miglior opportunità: {top_sector.name} (score: {top_sector.opportunity_score}). "
        summary += f"{len(high_opportunity)} settori ad alta opportunità identificati."
        
        return summary
