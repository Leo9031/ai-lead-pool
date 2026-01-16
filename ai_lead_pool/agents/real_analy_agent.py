"""
REAL Analy Agent - Scanner di opportunità con dati VERI
Nessuna simulazione, tutto reale!
"""
from typing import List, Dict, Any
import logging
import uuid
from datetime import datetime

from .base_agent import BaseAgent
from ..models.lead import Lead, WebsiteAnalysis, WebsiteStatus, LeadPriority
from ..models.sector import Sector
from ..utils.real_scraper import RealWebScraper, RealWebsiteAnalyzer, RealContactFinder

logger = logging.getLogger(__name__)


class RealAnalyAgent(BaseAgent):
    """
    Agent Analy REALE - Trova e analizza aziende VERE.
    
    NON simula nulla. Fa web scraping reale da:
    - Pagine Gialle Italia
    - Siti web delle aziende
    - Pagine contatti
    """
    
    def __init__(self, google_api_key: str = None):
        super().__init__(
            name="Analy",
            role="Real Opportunity Scanner",
            description="Trova aziende REALI con problemi digitali"
        )
        self.scraper = RealWebScraper()
        self.website_analyzer = RealWebsiteAnalyzer()
        self.contact_finder = RealContactFinder()
        self.google_api_key = google_api_key
    
    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Esegue scansione REALE delle opportunità.
        """
        self.log_start("Scansione opportunità REALI")
        
        sectors = context.get("sectors", [])
        target_area = context.get("target_area", "Milano")
        
        all_leads = []
        problems_found = {}
        
        # Per ogni settore, cerca aziende REALI
        for sector in sectors[:5]:
            self.logger.info(f"🔍 Cerco {sector.name} in {target_area}...")
            
            # Cerca aziende reali
            businesses = self.scraper.search_businesses(
                sector=sector.name,
                city=target_area,
                max_results=8
            )
            
            self.logger.info(f"📊 Trovate {len(businesses)} aziende in {sector.name}")
            
            # Analizza ogni azienda
            for business in businesses:
                lead = self._analyze_real_business(business, sector, target_area)
                if lead:
                    all_leads.append(lead)
                    
                    for problem in lead.problems:
                        problems_found[problem] = problems_found.get(problem, 0) + 1
        
        self.log_complete(f"✅ {len(all_leads)} lead REALI identificati")
        
        return {
            "leads": all_leads,
            "total_scanned": len(all_leads),
            "problems_found": problems_found
        }
    
    def _analyze_real_business(self, business: Dict, sector: Sector, area: str) -> Lead:
        """Analizza un'azienda REALE e crea Lead."""
        
        try:
            nome = business.get('nome', '')
            if not nome:
                return None
            
            self.logger.info(f"  → Analizzo: {nome}")
            
            # Analizza sito web (se presente)
            website = business.get('website')
            website_analysis = self.website_analyzer.analyze_website(website) if website else {
                'exists': False,
                'problems': ['NO_WEBSITE'],
                'overall_score': 0
            }
            
            # Trova contatti
            contacts = {}
            if website:
                contacts = self.contact_finder.find_contacts(website, nome)
            
            # Determina status sito
            website_status = self._determine_status(website_analysis)
            
            # Calcola urgenza
            urgency = self._calculate_urgency(website_analysis)
            
            # Budget basato su settore
            budget_min = int(sector.avg_project_budget * 0.7) if hasattr(sector, 'avg_project_budget') else 1500
            budget_max = int(sector.avg_project_budget * 1.3) if hasattr(sector, 'avg_project_budget') else 5000
            
            # Crea Lead REALE usando il modello corretto
            lead = Lead(
                id=str(uuid.uuid4()),
                company_name=nome,
                sector=sector.name,
                city=business.get('citta', area),
                address=business.get('indirizzo', 'N/A'),
                phone=business.get('telefono') or contacts.get('phone'),
                email=contacts.get('email'),
                website=website,
                problems=website_analysis.get('problems', []),
                urgency_score=urgency,
                conversion_score=100 - len(website_analysis.get('problems', [])) * 10,
                estimated_budget_min=budget_min,
                estimated_budget_max=budget_max,
                economic_potential=min(10, max(1, 10 - len(website_analysis.get('problems', [])))),
                notes=self._generate_real_notes(business, website_analysis, contacts),
                source=business.get('fonte', 'Web Scraping')
            )
            
            # Popola analisi tecnica
            lead.website_analysis = WebsiteAnalysis(
                url=website,
                status=website_status,
                is_responsive=website_analysis.get('is_mobile_friendly', False),
                has_ssl=website_analysis.get('has_ssl', False),
                load_time_seconds=website_analysis.get('response_time_ms', 0) / 1000 if website_analysis.get('response_time_ms') else None,
                seo_score=website_analysis.get('overall_score', 0),
                issues=website_analysis.get('problems', [])
            )
            
            # Priorità basata su problemi reali
            problems_count = len(website_analysis.get('problems', []))
            if problems_count >= 3 or 'NO_WEBSITE' in website_analysis.get('problems', []):
                lead.priority = LeadPriority.HIGH
            elif problems_count >= 2:
                lead.priority = LeadPriority.MEDIUM
            else:
                lead.priority = LeadPriority.LOW
            
            return lead
            
        except Exception as e:
            logger.error(f"Errore analisi business {business.get('nome')}: {e}")
            return None
    
    def _determine_status(self, analysis: Dict) -> WebsiteStatus:
        """Determina status basato su analisi REALE."""
        
        if not analysis.get('exists'):
            return WebsiteStatus.NO_WEBSITE
        
        if not analysis.get('accessible'):
            return WebsiteStatus.SLOW
        
        problems = analysis.get('problems', [])
        
        if 'NO_SSL' in problems or 'SSL_ERROR' in problems:
            return WebsiteStatus.NO_SSL
        
        if 'NOT_MOBILE_FRIENDLY' in problems:
            return WebsiteStatus.NOT_RESPONSIVE
        
        if 'OUTDATED_DESIGN' in problems:
            return WebsiteStatus.OUTDATED
        
        if 'POOR_SEO' in problems:
            return WebsiteStatus.POOR_SEO
        
        score = analysis.get('overall_score', 0)
        if score >= 70:
            return WebsiteStatus.ACCEPTABLE
        elif score >= 50:
            return WebsiteStatus.POOR_SEO
        else:
            return WebsiteStatus.OUTDATED
    
    def _calculate_urgency(self, analysis: Dict) -> int:
        """Calcola urgenza basata su dati REALI."""
        
        urgency = 30
        
        if not analysis.get('exists'):
            return 90
        
        if not analysis.get('accessible'):
            return 85
        
        problems = analysis.get('problems', [])
        
        if 'NO_SSL' in problems:
            urgency += 25
        if 'NOT_MOBILE_FRIENDLY' in problems:
            urgency += 20
        if 'SLOW_LOADING' in problems:
            urgency += 15
        if 'POOR_SEO' in problems:
            urgency += 10
        if 'OUTDATED_DESIGN' in problems:
            urgency += 10
        
        return min(100, urgency)
    
    def _generate_real_notes(self, business: Dict, analysis: Dict, contacts: Dict) -> str:
        """Genera note con dati REALI."""
        
        notes = []
        
        notes.append(f"🏢 {business.get('nome', 'N/A')}")
        notes.append(f"📍 {business.get('indirizzo', 'N/A')}")
        if business.get('telefono'):
            notes.append(f"☎️ {business.get('telefono')}")
        
        notes.append(f"📌 Fonte: {business.get('fonte', 'Web')}")
        
        if analysis.get('exists'):
            notes.append(f"\n🌐 Sito: {analysis.get('url')}")
            notes.append(f"⚡ Tempo risposta: {analysis.get('response_time_ms', 'N/A')}ms")
            notes.append(f"🔒 SSL: {'✅' if analysis.get('has_ssl') else '❌'}")
            notes.append(f"📱 Mobile: {'✅' if analysis.get('is_mobile_friendly') else '❌'}")
            notes.append(f"📊 Score: {analysis.get('overall_score', 0)}/100")
            
            if analysis.get('technology_stack'):
                notes.append(f"🔧 Tech: {', '.join(analysis.get('technology_stack'))}")
        else:
            notes.append("\n❌ NESSUN SITO WEB - Opportunità principale!")
        
        if contacts:
            if contacts.get('email'):
                email_note = f"📧 {contacts.get('email')}"
                if contacts.get('email_guessed'):
                    email_note += " (stimata)"
                notes.append(email_note)
            
            if contacts.get('social'):
                social_links = ', '.join(contacts.get('social', {}).keys())
                notes.append(f"📱 Social: {social_links}")
        
        problems = analysis.get('problems', [])
        if problems:
            notes.append(f"\n⚠️ PROBLEMI RILEVATI ({len(problems)}):")
            problem_translations = {
                'NO_WEBSITE': '❌ Sito web assente',
                'NOT_MOBILE_FRIENDLY': '📵 Non ottimizzato mobile',
                'NO_SSL': '🔓 Certificato SSL mancante',
                'SLOW_LOADING': '🐌 Caricamento lento',
                'POOR_SEO': '📉 SEO insufficiente',
                'OUTDATED_DESIGN': '👴 Design obsoleto',
                'CONNECTION_ERROR': '🔌 Errore connessione',
                'TIMEOUT': '⏱️ Timeout'
            }
            for p in problems:
                notes.append(f"  • {problem_translations.get(p, p)}")
        
        return '\n'.join(notes)
