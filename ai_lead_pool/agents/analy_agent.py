"""
Analy - Opportunity Scanner Agent
Individua aziende con problemi digitali evidenti.
"""
from typing import Any, Dict, List
import uuid
import random

from .base_agent import BaseAgent
from ..models import Lead, Sector
from ..models.lead import WebsiteAnalysis, WebsiteStatus, LeadPriority


class AnalyAgent(BaseAgent):
    """
    Analy - Opportunity Scanner
    
    Responsabilità:
    - Individuare aziende senza sito web
    - Identificare siti obsoleti, non responsive o non ottimizzati
    - Analizzare area geografica e tipologia di attività
    - Segnalare criticità concrete (UX, SEO, performance, branding)
    """
    
    def __init__(self):
        super().__init__(
            name="Analy",
            role="Opportunity Scanner",
            description="Scansiona e identifica aziende con problemi digitali"
        )
    
    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Esegue la scansione delle opportunità.
        
        Args:
            context: {
                "sectors": List[Sector],
                "target_area": str
            }
        
        Returns:
            {
                "leads": List[Lead],
                "total_scanned": int,
                "problems_found": Dict[str, int]
            }
        """
        self.log_start("Scansione opportunità e identificazione problemi")
        
        sectors = context.get("sectors", [])
        target_area = context.get("target_area", "Italia")
        
        all_leads = []
        problems_count = {}
        
        # Per ogni settore, simula la ricerca di aziende
        # In produzione, qui si integrerebbero API reali (Google Places, ecc.)
        for sector in sectors[:10]:  # Limita ai top 10 settori
            leads_for_sector = self._scan_sector(sector, target_area)
            all_leads.extend(leads_for_sector)
            
            # Conta problemi
            for lead in leads_for_sector:
                for problem in lead.problems:
                    problems_count[problem] = problems_count.get(problem, 0) + 1
        
        self.log_complete(f"{len(all_leads)} lead identificati con problemi digitali")
        
        return {
            "leads": all_leads,
            "total_scanned": len(all_leads),
            "problems_found": problems_count
        }
    
    def _scan_sector(self, sector: Sector, area: str) -> List[Lead]:
        """
        Scansiona un settore specifico.
        In produzione, questa funzione farebbe:
        1. Query a Google Places API
        2. Scraping di directory settoriali
        3. Verifica automatica dei siti web
        4. Analisi tecnica (PageSpeed, Mobile-Friendly Test, SSL, ecc.)
        """
        leads = []
        
        # Simula la generazione di lead per demo
        # In produzione, questi dati verrebbero da API reali
        num_leads = random.randint(5, 15)
        
        cities = self._get_sample_cities(area)
        
        for i in range(num_leads):
            lead = self._generate_sample_lead(sector, cities)
            leads.append(lead)
        
        return leads
    
    def _generate_sample_lead(self, sector: Sector, cities: List[str]) -> Lead:
        """Genera un lead campione (in produzione: dati reali da API)."""
        
        lead_id = str(uuid.uuid4())
        city = random.choice(cities)
        
        # Simula diversi scenari di problemi
        scenarios = [
            self._scenario_no_website,
            self._scenario_outdated_website,
            self._scenario_not_responsive,
            self._scenario_no_ssl,
            self._scenario_poor_seo
        ]
        
        scenario_func = random.choice(scenarios)
        website_analysis, problems = scenario_func()
        
        lead = Lead(
            id=lead_id,
            company_name=self._generate_company_name(sector),
            sector=sector.name,
            address=f"Via {random.choice(['Roma', 'Milano', 'Garibaldi', 'Mazzini', 'Dante'])} {random.randint(1, 150)}",
            city=city,
            province=self._get_province_from_city(city),
            region=self._get_region_from_city(city),
            phone=self._generate_phone(),
            website=website_analysis.url,
            website_analysis=website_analysis,
            problems=problems,
            source="google_places",
            urgency_score=random.randint(40, 90)
        )
        
        return lead
    
    def _scenario_no_website(self) -> tuple:
        """Scenario: azienda senza sito web."""
        analysis = WebsiteAnalysis(
            url=None,
            status=WebsiteStatus.NO_WEBSITE,
            is_responsive=False,
            has_ssl=False
        )
        
        problems = [
            "Nessun sito web presente",
            "Zero presenza digitale proprietaria",
            "Impossibile trovare informazioni online",
            "Nessuna possibilità di contatto via web"
        ]
        
        return analysis, problems
    
    def _scenario_outdated_website(self) -> tuple:
        """Scenario: sito obsoleto."""
        analysis = WebsiteAnalysis(
            url=f"http://www.esempio-{random.randint(1000, 9999)}.it",
            status=WebsiteStatus.OUTDATED,
            is_responsive=False,
            has_ssl=False,
            load_time_seconds=random.uniform(5.0, 12.0),
            seo_score=random.randint(10, 35),
            design_score=random.randint(5, 25),
            last_updated_estimate="Più di 5 anni fa"
        )
        
        analysis.issues = [
            "Design vecchio stile (pre-2015)",
            "Tecnologia obsoleta (Flash, frame)",
            "Non compatibile con smartphone",
            "Contenuti non aggiornati da anni"
        ]
        
        problems = [
            "Sito web completamente obsoleto",
            "Design non professionale e datato",
            "Perde clienti per cattiva impressione",
            "Non funziona su mobile"
        ]
        
        return analysis, problems
    
    def _scenario_not_responsive(self) -> tuple:
        """Scenario: sito non responsive."""
        analysis = WebsiteAnalysis(
            url=f"http://www.esempio-{random.randint(1000, 9999)}.it",
            status=WebsiteStatus.NOT_RESPONSIVE,
            is_responsive=False,
            has_ssl=True,
            load_time_seconds=random.uniform(2.5, 5.0),
            seo_score=random.randint(35, 55),
            design_score=random.randint(30, 50)
        )
        
        analysis.issues = [
            "Non ottimizzato per mobile",
            "Testo troppo piccolo su smartphone",
            "Elementi non cliccabili facilmente",
            "Esperienza utente pessima da telefono"
        ]
        
        problems = [
            "Sito non mobile-friendly",
            "Perde oltre il 70% del traffico mobile",
            "Penalizzato da Google",
            "Clienti non riescono a navigare da smartphone"
        ]
        
        return analysis, problems
    
    def _scenario_no_ssl(self) -> tuple:
        """Scenario: sito senza HTTPS."""
        analysis = WebsiteAnalysis(
            url=f"http://www.esempio-{random.randint(1000, 9999)}.it",
            status=WebsiteStatus.NO_SSL,
            is_responsive=True,
            has_ssl=False,
            load_time_seconds=random.uniform(1.5, 3.5),
            seo_score=random.randint(40, 60),
            design_score=random.randint(50, 70)
        )
        
        analysis.issues = [
            "Nessun certificato SSL/HTTPS",
            "Browser mostrano 'Non sicuro'",
            "Penalizzazione SEO",
            "Problemi di fiducia utenti"
        ]
        
        problems = [
            "Sito marcato come 'Non sicuro' dai browser",
            "Perde credibilità e fiducia",
            "Penalizzato nei risultati Google",
            "Rischio per la privacy degli utenti"
        ]
        
        return analysis, problems
    
    def _scenario_poor_seo(self) -> tuple:
        """Scenario: SEO scarso."""
        analysis = WebsiteAnalysis(
            url=f"https://www.esempio-{random.randint(1000, 9999)}.it",
            status=WebsiteStatus.POOR_SEO,
            is_responsive=True,
            has_ssl=True,
            load_time_seconds=random.uniform(2.0, 4.0),
            seo_score=random.randint(15, 35),
            design_score=random.randint(60, 75)
        )
        
        analysis.issues = [
            "Meta tag mancanti o vuoti",
            "Nessuna ottimizzazione SEO",
            "Contenuti duplicati",
            "Velocità di caricamento migliorabile",
            "Struttura URL non ottimizzata"
        ]
        
        problems = [
            "Invisibile su Google per ricerche chiave",
            "SEO praticamente assente",
            "Concorrenti dominano i risultati",
            "Perde potenziali clienti ogni giorno"
        ]
        
        return analysis, problems
    
    def _generate_company_name(self, sector: Sector) -> str:
        """Genera un nome aziendale campione."""
        prefixes = ["", "Studio ", "Centro ", ""]
        names = ["Rossi", "Bianchi", "Verdi", "Neri", "Blu", "Oro", "Stella", "Luna", "Sole"]
        suffixes = ["", " & Associati", " Service", " Professional", ""]
        
        if "ristorante" in sector.name.lower() or "ristorazione" in sector.name.lower():
            return f"{random.choice(['Trattoria', 'Ristorante', 'Pizzeria'])} {random.choice(names)}"
        elif "hotel" in sector.name.lower() or "b&b" in sector.name.lower():
            return f"{random.choice(['Hotel', 'B&B'])} {random.choice(names)}"
        elif "studio" in sector.name.lower() or "professionale" in sector.name.lower():
            return f"Studio {random.choice(names)}{random.choice(suffixes)}"
        else:
            return f"{random.choice(prefixes)}{random.choice(names)}{random.choice(suffixes)}"
    
    def _generate_phone(self) -> str:
        """Genera un numero di telefono campione."""
        return f"+39 {random.randint(300, 399)} {random.randint(1000000, 9999999)}"
    
    def _get_sample_cities(self, area: str) -> List[str]:
        """Restituisce una lista di città campione."""
        return [
            "Milano", "Roma", "Torino", "Bologna", "Firenze",
            "Napoli", "Palermo", "Genova", "Verona", "Venezia",
            "Padova", "Brescia", "Parma", "Modena", "Reggio Emilia",
            "Perugia", "Ancona", "Bari", "Lecce", "Catania"
        ]
    
    def _get_province_from_city(self, city: str) -> str:
        """Restituisce la provincia dalla città (semplificato)."""
        provinces = {
            "Milano": "MI", "Roma": "RM", "Torino": "TO", "Bologna": "BO",
            "Firenze": "FI", "Napoli": "NA", "Palermo": "PA", "Genova": "GE",
            "Verona": "VR", "Venezia": "VE", "Padova": "PD", "Brescia": "BS",
            "Parma": "PR", "Modena": "MO", "Reggio Emilia": "RE", "Perugia": "PG",
            "Ancona": "AN", "Bari": "BA", "Lecce": "LE", "Catania": "CT"
        }
        return provinces.get(city, "XX")
    
    def _get_region_from_city(self, city: str) -> str:
        """Restituisce la regione dalla città (semplificato)."""
        regions = {
            "Milano": "Lombardia", "Roma": "Lazio", "Torino": "Piemonte",
            "Bologna": "Emilia-Romagna", "Firenze": "Toscana", "Napoli": "Campania",
            "Palermo": "Sicilia", "Genova": "Liguria", "Verona": "Veneto",
            "Venezia": "Veneto", "Padova": "Veneto", "Brescia": "Lombardia",
            "Parma": "Emilia-Romagna", "Modena": "Emilia-Romagna",
            "Reggio Emilia": "Emilia-Romagna", "Perugia": "Umbria",
            "Ancona": "Marche", "Bari": "Puglia", "Lecce": "Puglia",
            "Catania": "Sicilia"
        }
        return regions.get(city, "Italia")
