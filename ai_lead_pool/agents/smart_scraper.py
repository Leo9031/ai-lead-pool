"""
🕷️ Smart Scraper Agent - Agent intelligente per web scraping.
USA l'intelligenza artificiale per decidere COSA cercare e COME farlo.
"""
import json
from typing import Dict, Any, List, Optional
from datetime import datetime
import logging

from .intelligent_agent import IntelligentAgent
from ..models.lead import Lead, LeadPriority, WebsiteStatus, WebsiteAnalysis
from ..models.report import Report
from ..utils.live_scraper import LiveWebScraper, LiveWebsiteAnalyzer


class SmartScraperAgent(IntelligentAgent):
    """
    Agent intelligente per web scraping.
    
    CAPACITÀ:
    - Decide autonomamente quali settori cercare
    - Analizza i risultati con AI
    - Prioritizza i lead intelligentemente
    - Si adatta alla situazione
    """
    
    def __init__(self, api_key: Optional[str] = None):
        super().__init__(
            name="SmartScraper",
            role="Specialista Ricerca Business",
            personality="""Sono un esperto ricercatore di business con anni di esperienza.
            
Il mio obiettivo è trovare aziende che hanno BISOGNO di servizi web/digitali.
Cerco segnali come:
- Assenza di sito web (opportunità massima)
- Siti obsoleti o non responsive
- Poca presenza online
- Settori tradizionali che necessitano digitalizzazione

Sono metodico, analitico e ho un occhio per le opportunità nascoste.
Non mi accontento dei primi risultati - cerco i MIGLIORI lead.""",
            capabilities=[
                "Cercare aziende in aree geografiche specifiche",
                "Analizzare siti web per identificare problemi",
                "Valutare il potenziale di conversione di un lead",
                "Decidere quali settori sono più promettenti",
                "Prioritizzare i lead in base a criteri multipli",
                "Generare report dettagliati sui risultati"
            ],
            api_key=api_key
        )
        
        self.scraper = LiveWebScraper()
        self.analyzer = LiveWebsiteAnalyzer()
        self.logger = logging.getLogger("AI.SmartScraper")
    
    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Esegue una ricerca intelligente di lead.
        
        Il processo:
        1. Analizza la richiesta e DECIDE la strategia
        2. Cerca i business
        3. Analizza ogni risultato con AI
        4. Prioritizza con intelligenza
        5. Genera un report ragionato
        """
        self.logger.info("🧠 SmartScraper: Avvio ricerca intelligente...")
        
        # Estrai parametri dal contesto
        query = context.get("query", "")
        location = context.get("location", "Brisbane")
        country = context.get("country", "Australia")
        max_results = context.get("max_results", 10)
        
        # FASE 1: L'AI decide la strategia
        strategy = self._plan_search_strategy(query, location, country)
        self.logger.info(f"📋 Strategia decisa: {strategy.get('settori_target', [])}")
        
        # FASE 2: Cerca i business
        all_leads = []
        sectors_to_search = strategy.get("settori_target", [query] if query else ["restaurant"])
        
        for sector in sectors_to_search[:3]:  # Max 3 settori per evitare troppi risultati
            self.logger.info(f"🔍 Cerco: {sector} in {location}")
            
            businesses = self.scraper.search_businesses(
                sector=sector,
                location=location,
                country=country,
                max_results=max_results // len(sectors_to_search) + 1
            )
            
            for biz in businesses:
                lead = self._create_smart_lead(biz, sector, location)
                if lead:
                    all_leads.append(lead)
        
        # FASE 3: L'AI analizza e prioritizza
        if all_leads:
            prioritized_leads = self._ai_prioritize_leads(all_leads, context)
        else:
            prioritized_leads = []
        
        # FASE 4: Genera report con AI
        report = self._generate_ai_report(prioritized_leads, context, strategy)
        
        self.tasks_completed += 1
        
        return {
            "status": "success",
            "leads": prioritized_leads[:max_results],
            "report": report,
            "strategy_used": strategy,
            "total_found": len(all_leads),
            "ai_analysis": True
        }
    
    def _plan_search_strategy(self, query: str, location: str, country: str) -> Dict[str, Any]:
        """
        L'AI pianifica la strategia di ricerca.
        Decide quali settori cercare e perché.
        """
        prompt = f"""Devo cercare potenziali clienti per servizi web/digitali.

RICHIESTA: {query if query else 'Ricerca generica business'}
LOCATION: {location}, {country}

Decidi la strategia ottimale:
1. Quali settori di business sono più promettenti per vendere servizi web?
2. Quali parole chiave usare per trovare aziende che NECESSITANO un sito web?
3. Quali segnali indicano un'opportunità di vendita?

IMPORTANTE: I settori DEVONO essere in INGLESE (es. "restaurant", "plumber", "dentist", "cafe", "gym", "lawyer", "accountant", "hairdresser")

Rispondi in JSON:
{{
    "settori_target": ["settore1_inglese", "settore2_inglese", "settore3_inglese"],
    "ragionamento": "perché questi settori",
    "segnali_opportunita": ["segnale1", "segnale2"],
    "priorita_ricerca": "alta/media/bassa"
}}"""

        response = self.think(prompt, temperature=0.4)
        
        try:
            start = response.find("{")
            end = response.rfind("}") + 1
            if start >= 0 and end > start:
                strategy = json.loads(response[start:end])
                # Assicura che ci siano settori
                if not strategy.get("settori_target"):
                    strategy["settori_target"] = [query] if query else ["restaurant", "plumber", "dentist"]
                return strategy
        except:
            pass
        
        # Fallback
        return {
            "settori_target": [query] if query else ["restaurant", "plumber", "dentist"],
            "ragionamento": "Ricerca standard",
            "segnali_opportunita": ["no website", "outdated design"],
            "priorita_ricerca": "media"
        }
    
    def _create_smart_lead(self, business: Dict, sector: str, location: str) -> Optional[Lead]:
        """Crea un lead dai dati di un business."""
        try:
            # Supporta sia campi inglesi che italiani
            name = business.get("name") or business.get("nome", "")
            if not name:
                return None
            
            # Analizza il sito web se presente
            website = business.get("website")
            website_analysis = WebsiteAnalysis()
            
            if website:
                analysis = self.analyzer.analyze(website)
                website_analysis = WebsiteAnalysis(
                    url=website,
                    status=analysis.get("status", WebsiteStatus.ACCEPTABLE),
                    is_responsive=analysis.get("is_responsive", False),
                    has_ssl=analysis.get("has_ssl", False),
                    issues=analysis.get("issues", [])
                )
            else:
                website_analysis.status = WebsiteStatus.NO_WEBSITE
            
            # Calcola priorità iniziale
            priority = self._calculate_priority(website_analysis)
            
            # Supporta sia campi inglesi che italiani
            address = business.get("address") or business.get("indirizzo", "")
            phone = business.get("phone") or business.get("telefono")
            city = business.get("city") or business.get("citta") or location
            
            lead = Lead(
                id=f"smart_{datetime.now().strftime('%Y%m%d%H%M%S')}_{hash(name) % 10000}",
                company_name=name,
                sector=sector,
                address=address,
                city=city,
                phone=phone,
                website=website,
                website_analysis=website_analysis,
                priority=priority,
                source="SmartScraper AI",
                problems=website_analysis.issues
            )
            
            return lead
            
        except Exception as e:
            self.logger.error(f"Errore creazione lead: {e}")
            return None
    
    def _calculate_priority(self, analysis: WebsiteAnalysis) -> LeadPriority:
        """Calcola priorità base dal sito web."""
        if analysis.status == WebsiteStatus.NO_WEBSITE:
            return LeadPriority.CRITICAL
        elif analysis.status in [WebsiteStatus.OUTDATED, WebsiteStatus.NOT_RESPONSIVE]:
            return LeadPriority.HIGH
        elif analysis.status in [WebsiteStatus.NO_SSL, WebsiteStatus.POOR_SEO]:
            return LeadPriority.MEDIUM
        else:
            return LeadPriority.LOW
    
    def _ai_prioritize_leads(self, leads: List[Lead], context: Dict) -> List[Lead]:
        """
        L'AI analizza e ri-prioritizza i lead.
        Usa ragionamento avanzato per decidere quali sono i migliori.
        """
        if not leads:
            return []
        
        # Prepara dati per l'AI
        leads_data = []
        for lead in leads:
            leads_data.append({
                "nome": lead.company_name,
                "settore": lead.sector,
                "ha_sito": lead.website is not None,
                "problemi": lead.problems[:3],
                "priorita_attuale": lead.priority.value
            })
        
        prompt = f"""Analizza questi {len(leads_data)} lead potenziali e ri-prioritizzali.

LEAD TROVATI:
{json.dumps(leads_data, indent=2, ensure_ascii=False)}

CONTESTO RICERCA:
{json.dumps(context, indent=2, ensure_ascii=False)}

Per ogni lead, valuta:
1. Probabilità che abbiano bisogno di un sito/servizio web
2. Probabilità che abbiano budget
3. Urgenza della loro necessità

Rispondi con i nomi dei lead ordinati dal MIGLIORE al peggiore:
{{"ordine": ["nome1", "nome2", ...], "top_pick": "nome", "ragionamento": "..."}}"""

        response = self.think(prompt, temperature=0.3)
        
        try:
            start = response.find("{")
            end = response.rfind("}") + 1
            if start >= 0 and end > start:
                result = json.loads(response[start:end])
                ordine = result.get("ordine", [])
                
                # Riordina i lead secondo l'AI
                lead_dict = {l.company_name: l for l in leads}
                ordered_leads = []
                
                for nome in ordine:
                    if nome in lead_dict:
                        # Il top pick diventa CRITICAL
                        if nome == result.get("top_pick"):
                            lead_dict[nome].priority = LeadPriority.CRITICAL
                            lead_dict[nome].notes = f"🌟 TOP PICK AI: {result.get('ragionamento', '')}"
                        ordered_leads.append(lead_dict[nome])
                        del lead_dict[nome]
                
                # Aggiungi eventuali lead non menzionati
                ordered_leads.extend(lead_dict.values())
                
                return ordered_leads
        except:
            pass
        
        # Fallback: ordina per priorità esistente
        priority_order = {
            LeadPriority.CRITICAL: 0,
            LeadPriority.HIGH: 1,
            LeadPriority.MEDIUM: 2,
            LeadPriority.LOW: 3
        }
        return sorted(leads, key=lambda l: priority_order.get(l.priority, 4))
    
    def _generate_ai_report(
        self,
        leads: List[Lead],
        context: Dict,
        strategy: Dict
    ) -> Report:
        """Genera un report intelligente con analisi AI."""
        
        leads_summary = []
        for i, lead in enumerate(leads[:10], 1):
            leads_summary.append(
                f"{i}. {lead.company_name} ({lead.sector}) - "
                f"Priorità: {lead.priority.value} - "
                f"{'🌐 Ha sito' if lead.website else '❌ NO SITO'}"
            )
        
        prompt = f"""Genera un report executive sui risultati della ricerca.

STRATEGIA USATA:
{json.dumps(strategy, indent=2, ensure_ascii=False)}

LEAD TROVATI ({len(leads)} totali):
{chr(10).join(leads_summary)}

CONTESTO:
{json.dumps(context, indent=2, ensure_ascii=False)}

Scrivi un report che include:
1. Sommario esecutivo
2. Opportunità principali identificate
3. Raccomandazioni su chi contattare prima
4. Potenziale stimato

Sii conciso ma informativo."""

        report_text = self.think(prompt, temperature=0.5)
        
        # Crea statistiche
        stats = {
            "critical": sum(1 for l in leads if l.priority == LeadPriority.CRITICAL),
            "high": sum(1 for l in leads if l.priority == LeadPriority.HIGH),
            "medium": sum(1 for l in leads if l.priority == LeadPriority.MEDIUM),
            "low": sum(1 for l in leads if l.priority == LeadPriority.LOW),
            "no_website": sum(1 for l in leads if not l.website),
            "with_website": sum(1 for l in leads if l.website)
        }
        
        report = Report(
            title=f"🧠 AI Report - {context.get('location', 'Ricerca')}",
            original_request=context.get("query", "Ricerca business"),
            target_area=f"{context.get('location', '')}, {context.get('country', '')}",
            full_report_text=report_text
        )
        
        return report


# Funzione di convenienza per uso diretto
def search_with_ai(
    query: str,
    location: str = "Brisbane",
    country: str = "Australia",
    max_results: int = 10,
    api_key: Optional[str] = None
) -> Dict[str, Any]:
    """
    Esegue una ricerca intelligente con AI.
    
    Args:
        query: Cosa cercare (es. "restaurant", "plumber")
        location: Città/area
        country: Paese
        max_results: Numero massimo risultati
        api_key: Chiave Groq (opzionale se già configurata)
    
    Returns:
        Risultati con lead e report AI
    """
    agent = SmartScraperAgent(api_key)
    return agent.execute({
        "query": query,
        "location": location,
        "country": country,
        "max_results": max_results
    })
