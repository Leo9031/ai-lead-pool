"""
SCRAPER AGENT - Agent dedicato al Web Scraping in tempo reale

Questo agent è SPECIALIZZATO nel trovare attività REALI tramite web scraping LIVE.
Non usa database - fa scraping VERO da:
- Yellow Pages Australia
- TrueLocal  
- Yelp
- E altre fonti pubbliche
"""
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
import uuid

from ..models.lead import Lead, WebsiteStatus, LeadPriority, WebsiteAnalysis
from ..models.report import Report
from .base_agent import BaseAgent
from ..utils.live_scraper import LiveWebScraper, LiveWebsiteAnalyzer, LiveContactFinder


class ScraperAgent(BaseAgent):
    """
    Agent LIVE che fa web scraping in tempo reale.
    NON usa database predefiniti - cerca REALMENTE online.
    """
    
    def __init__(self, verbose: bool = True):
        super().__init__(
            name="Scraper",
            role="🕷️ Live Web Scraper",
            description="Ricerca LIVE aziende tramite web scraping da Yellow Pages, TrueLocal, Yelp"
        )
        
        # Inizializza scraper LIVE
        self.scraper = LiveWebScraper()
        self.analyzer = LiveWebsiteAnalyzer()
        self.contact_finder = LiveContactFinder()
        self.verbose = verbose
        
        self.logger.info("🕷️ SCRAPER AGENT ATTIVO - Modalità LIVE")
        self.logger.info("   📍 Fonti: Yellow Pages AU, TrueLocal, Yelp")
    
    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Esegue lo scraping (implementazione metodo astratto)."""
        return self.process(context)
    
    def process(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Esegue lo scraping LIVE.
        
        Task:
        {
            "query": "restaurants",
            "location": "Brisbane",
            "country": "Australia",
            "max_results": 15
        }
        """
        self.logger.info("="*60)
        self.logger.info("🕷️ SCRAPER AGENT - INIZIO WEB SCRAPING LIVE")
        self.logger.info("="*60)
        
        # Parametri ricerca
        query = task.get('query', task.get('sector', 'business'))
        location = task.get('location', task.get('city', 'Brisbane'))
        country = task.get('country', 'Australia')
        max_results = task.get('max_results', 15)
        
        self.logger.info(f"🔍 Ricerca: {query}")
        self.logger.info(f"📍 Località: {location}, {country}")
        self.logger.info(f"📊 Max risultati: {max_results}")
        
        # STEP 1: Web scraping LIVE
        self.logger.info("\n" + "-"*40)
        self.logger.info("STEP 1: WEB SCRAPING IN TEMPO REALE")
        self.logger.info("-"*40)
        
        businesses = self.scraper.search_businesses(
            sector=query,
            location=location,
            country=country,
            max_results=max_results
        )
        
        if not businesses:
            self.logger.warning("⚠️ Nessuna attività trovata dallo scraping")
            return {
                'status': 'no_results',
                'leads': [],
                'report': None,
                'message': f'Nessuna attività trovata per "{query}" a {location}'
            }
        
        self.logger.info(f"✅ Trovate {len(businesses)} attività da analizzare")
        
        # STEP 2: Analizza ogni business
        self.logger.info("\n" + "-"*40)
        self.logger.info("STEP 2: ANALISI SITI WEB")
        self.logger.info("-"*40)
        
        leads = []
        
        for i, biz in enumerate(businesses, 1):
            self.logger.info(f"\n[{i}/{len(businesses)}] Analizzando: {biz.get('nome', 'N/A')}")
            
            # Analizza sito web
            website = biz.get('website')
            website_analysis = None
            
            if website:
                self.logger.info(f"   🌐 Analizzando: {website}")
                website_analysis = self.analyzer.analyze(website)
                self.logger.info(f"   📊 Score sito: {website_analysis.get('overall_score', 0)}/100")
            else:
                self.logger.info("   ❌ NESSUN SITO WEB")
                website_analysis = {'problems': ['NO_WEBSITE'], 'overall_score': 0}
            
            # Cerca contatti aggiuntivi
            contacts = {}
            if website:
                contacts = self.contact_finder.find_contacts(website, biz.get('nome', ''))
            
            # Crea Lead
            lead = self._create_lead(biz, website_analysis, contacts, query)
            leads.append(lead)
            
            self.logger.info(f"   ✅ Lead creato - Priorità: {lead.priority.value}")
        
        # STEP 3: Genera report
        self.logger.info("\n" + "-"*40)
        self.logger.info("STEP 3: GENERAZIONE REPORT")
        self.logger.info("-"*40)
        
        report = self._generate_report(leads, query, location, country)
        
        # Conta per priorità
        critical_count = sum(1 for l in leads if l.priority == LeadPriority.CRITICAL)
        high_count = sum(1 for l in leads if l.priority == LeadPriority.HIGH)
        medium_count = sum(1 for l in leads if l.priority == LeadPriority.MEDIUM)
        
        self.logger.info(f"\n✅ SCRAPING COMPLETATO")
        self.logger.info(f"   📊 Lead totali: {len(leads)}")
        self.logger.info(f"   🔥 Critical: {critical_count}")
        self.logger.info(f"   ♨️ High: {high_count}")
        self.logger.info(f"   📍 Medium: {medium_count}")
        
        return {
            'status': 'success',
            'leads': leads,
            'report': report,
            'stats': {
                'total': len(leads),
                'critical': critical_count,
                'high': high_count,
                'medium': medium_count,
                'low': sum(1 for l in leads if l.priority == LeadPriority.LOW),
                'sources': self._count_sources(businesses)
            }
        }
    
    def _create_lead(self, biz: Dict, website_analysis: Dict, contacts: Dict, sector: str) -> Lead:
        """Crea un Lead dai dati scrape."""
        
        problems = []
        website_status = WebsiteStatus.ACCEPTABLE
        
        # Determina problemi e status
        if not biz.get('website'):
            website_status = WebsiteStatus.NO_WEBSITE
            problems.append("Nessun sito web - grande opportunità")
        elif website_analysis:
            score = website_analysis.get('overall_score', 50)
            probs = website_analysis.get('problems', [])
            
            if score < 30:
                website_status = WebsiteStatus.OUTDATED
                problems.append("Sito web obsoleto o non funzionante")
            elif not website_analysis.get('has_ssl'):
                website_status = WebsiteStatus.NO_SSL
                problems.append("Manca certificato SSL (non sicuro)")
            elif not website_analysis.get('is_mobile_friendly'):
                website_status = WebsiteStatus.NOT_RESPONSIVE
                problems.append("Sito non ottimizzato per mobile")
            
            if 'POOR_SEO' in probs:
                website_status = WebsiteStatus.POOR_SEO
                problems.append("SEO scadente - poca visibilità online")
            if not website_analysis.get('has_contact_form'):
                problems.append("Manca form di contatto")
        
        # Priorità del lead
        lead_priority = LeadPriority.LOW
        
        if website_status == WebsiteStatus.NO_WEBSITE:
            lead_priority = LeadPriority.CRITICAL
        elif website_status == WebsiteStatus.OUTDATED:
            lead_priority = LeadPriority.CRITICAL
        elif website_status in [WebsiteStatus.NO_SSL, WebsiteStatus.NOT_RESPONSIVE]:
            lead_priority = LeadPriority.HIGH
        elif len(problems) >= 2:
            lead_priority = LeadPriority.HIGH
        elif len(problems) >= 1:
            lead_priority = LeadPriority.MEDIUM
        
        # Urgenza
        if lead_priority == LeadPriority.CRITICAL:
            urgency_score = 90
        elif lead_priority == LeadPriority.HIGH:
            urgency_score = 70
        elif lead_priority == LeadPriority.MEDIUM:
            urgency_score = 50
        else:
            urgency_score = 30
        
        # Crea Lead
        lead = Lead(
            id=str(uuid.uuid4())[:8],
            company_name=biz.get('nome', 'N/A'),
            sector=sector,
            city=biz.get('citta', ''),
            address=biz.get('indirizzo', ''),
            phone=biz.get('telefono') or contacts.get('phone', ''),
            email=contacts.get('email', ''),
            website=biz.get('website', ''),
            website_analysis=WebsiteAnalysis(
                url=biz.get('website'),
                status=website_status,
                has_ssl=website_analysis.get('has_ssl', False) if website_analysis else False,
                is_responsive=website_analysis.get('is_mobile_friendly', False) if website_analysis else False,
            ),
            problems=problems,
            priority=lead_priority,
            urgency_score=urgency_score,
            conversion_score=urgency_score,
            source=biz.get('fonte', 'Live Scraping')
        )
        
        return lead
    
    def _generate_report(self, leads: List[Lead], query: str, location: str, country: str) -> Report:
        """Genera report con i risultati."""
        
        critical_leads = [l for l in leads if l.priority == LeadPriority.CRITICAL]
        high_leads = [l for l in leads if l.priority == LeadPriority.HIGH]
        
        # Report testuale
        report_lines = [
            f"# 📊 REPORT SCRAPING LIVE",
            f"**Data:** {datetime.now().strftime('%d/%m/%Y %H:%M')}",
            f"**Ricerca:** {query}",
            f"**Località:** {location}, {country}",
            "",
            "---",
            "",
            f"## 📈 RIEPILOGO",
            f"- **Totale aziende trovate:** {len(leads)}",
            f"- **🔥 CRITICAL (da contattare subito):** {len(critical_leads)}",
            f"- **♨️ HIGH (opportunità):** {len(high_leads)}",
            "",
        ]
        
        if critical_leads:
            report_lines.append("## 🔥 LEAD CRITICAL - PRIORITÀ MASSIMA")
            report_lines.append("")
            for i, lead in enumerate(critical_leads, 1):
                report_lines.append(f"### {i}. {lead.company_name}")
                report_lines.append(f"- 📍 **Indirizzo:** {lead.address or 'N/A'}")
                report_lines.append(f"- 📞 **Telefono:** {lead.phone or 'N/A'}")
                report_lines.append(f"- 📧 **Email:** {lead.email or 'N/A'}")
                report_lines.append(f"- 🌐 **Sito:** {lead.website or 'ASSENTE'}")
                report_lines.append(f"- ⚠️ **Problemi:** {', '.join(lead.problems) if lead.problems else 'N/A'}")
                report_lines.append("")
        
        if high_leads:
            report_lines.append("## ♨️ LEAD HIGH - BUONE OPPORTUNITÀ")
            report_lines.append("")
            for i, lead in enumerate(high_leads, 1):
                report_lines.append(f"### {i}. {lead.company_name}")
                report_lines.append(f"- 📍 {lead.address or 'N/A'}")
                report_lines.append(f"- 📞 {lead.phone or 'N/A'}")
                report_lines.append(f"- 🌐 {lead.website or 'ASSENTE'}")
                report_lines.append("")
        
        report_text = "\n".join(report_lines)
        
        report = Report(
            title=f"Scraping: {query} - {location}",
            original_request=f"{query} in {location}, {country}",
            target_area=f"{location}, {country}",
            full_report_text=report_text,
        )
        
        return report
    
    def _count_sources(self, businesses: List[Dict]) -> Dict[str, int]:
        """Conta le fonti."""
        sources = {}
        for b in businesses:
            src = b.get('fonte', 'Unknown')
            sources[src] = sources.get(src, 0) + 1
        return sources


# Funzione helper per test
def run_live_scraping(query: str, location: str = "Brisbane", country: str = "Australia", max_results: int = 10):
    """
    Esegue scraping live.
    
    Esempio:
        run_live_scraping("restaurant", "Brisbane CBD", "Australia")
    """
    agent = ScraperAgent(verbose=True)
    
    result = agent.process({
        'query': query,
        'location': location,
        'country': country,
        'max_results': max_results
    })
    
    return result
