"""
Gruppy - Report & Insight Manager Agent
Genera report dettagliati e insight operativi.
"""
from typing import Any, Dict, List
import uuid
from datetime import datetime

from .base_agent import BaseAgent
from ..models import Lead, Sector, Proposal, Report
from ..models.report import ExecutiveSummary, PhaseReport


class GruppyAgent(BaseAgent):
    """
    Gruppy - Report & Insight Manager
    
    Responsabilità:
    - Riassumere tutto il lavoro svolto
    - Evidenziare strategia adottata, criteri di selezione, motivazioni
    - Fornire insight operativi per i prossimi passi
    """
    
    def __init__(self):
        super().__init__(
            name="Gruppy",
            role="Report & Insight Manager",
            description="Genera report completi e insight operativi"
        )
    
    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Genera il report finale.
        
        Args:
            context: {
                "context": Dict (richiesta originale),
                "strategy": Dict,
                "sectors": List[Sector],
                "final_leads": List[Lead],
                "proposals": List[Proposal],
                "phase_reports": List[PhaseReport]
            }
        
        Returns:
            {
                "report": Report
            }
        """
        self.log_start("Generazione report finale")
        
        original_context = context.get("context", {})
        strategy = context.get("strategy", {})
        sectors = context.get("sectors", [])
        final_leads = context.get("final_leads", [])
        proposals = context.get("proposals", [])
        phase_reports = context.get("phase_reports", [])
        
        # Crea report
        report = Report(
            id=str(uuid.uuid4()),
            title="Report Lead Generation - Servizi Web",
            generated_at=datetime.now(),
            original_request=original_context.get("user_request", ""),
            target_area=strategy.get("target_area", "Italia"),
            target_sectors=strategy.get("target_sectors", [])
        )
        
        # Executive Summary
        report.executive_summary = self._create_executive_summary(
            sectors, final_leads, proposals
        )
        
        # Strategia
        report.strategy_description = self._create_strategy_description(strategy)
        report.selection_criteria = strategy.get("selection_criteria", [])
        
        # Ranking settori
        report.sectors_ranking = [s.to_dict() for s in sectors[:10]]
        
        # Top leads
        report.top_leads = [self._format_lead_for_report(l) for l in final_leads]
        
        # Pricing recommendations
        report.pricing_recommendations = self._create_pricing_recommendations(final_leads)
        
        # Insight operativi
        report.operational_insights = self._generate_operational_insights(
            final_leads, sectors
        )
        
        # Raccomandazioni
        report.recommendations = self._generate_recommendations(final_leads)
        
        # Next steps
        report.next_steps = self._generate_next_steps(final_leads)
        
        # Limitazioni
        report.limitations = self._generate_limitations()
        
        # Phase reports
        report.phase_reports = phase_reports
        
        # Metriche
        report.total_processing_time = sum(p.duration_seconds for p in phase_reports)
        report.success_rate = len(final_leads) / len(proposals) * 100 if proposals else 0
        
        # Genera testo completo
        report.generate_full_report()
        
        self.log_complete("Report finale generato")
        
        return {
            "report": report
        }
    
    def _create_executive_summary(
        self, sectors: List[Sector], leads: List[Lead], proposals: List[Proposal]
    ) -> ExecutiveSummary:
        """Crea l'executive summary."""
        
        # Calcola valore totale stimato
        total_value = sum(lead.estimated_budget_max for lead in leads)
        
        # Top settori
        top_sectors = [s.name for s in sectors[:3]]
        
        # Key insights
        key_insights = [
            f"Identificati {len(leads)} lead ad altissimo potenziale di conversione",
            f"Valore totale stimato: €{total_value:,}",
            f"Settori più promettenti: {', '.join(top_sectors)}",
            f"Tasso di qualificazione: {len(leads)/max(len(proposals), 1)*100:.1f}%"
        ]
        
        return ExecutiveSummary(
            total_sectors_analyzed=len(sectors),
            total_leads_found=len(proposals),
            total_leads_qualified=len(proposals),
            total_proposals_generated=len(proposals),
            final_leads_selected=len(leads),
            estimated_total_value=total_value,
            top_sectors=top_sectors,
            key_insights=key_insights
        )
    
    def _create_strategy_description(self, strategy: Dict) -> str:
        """Crea la descrizione della strategia."""
        
        return f"""La strategia adottata si è concentrata sull'identificazione sistematica di aziende con alta probabilità di acquisto di servizi web.

**Approccio:**
1. Analisi preliminare dei settori più promettenti nell'area target ({strategy.get('target_area', 'Italia')})
2. Scansione automatizzata per identificare aziende con presenza digitale carente o assente
3. Valutazione economica del potenziale di ogni lead
4. Qualificazione rigorosa basata su criteri oggettivi
5. Generazione di proposte commerciali personalizzate
6. Selezione finale dei lead con massima probabilità di conversione

**Focus principale:** Problemi digitali evidenti + potenziale economico + urgenza del bisogno"""
    
    def _format_lead_for_report(self, lead: Lead) -> Dict[str, Any]:
        """Formatta un lead per il report."""
        return {
            "azienda": lead.company_name,
            "settore": lead.sector,
            "citta": lead.city,
            "problema": lead.get_main_problem(),
            "score": lead.calculate_total_score(),
            "budget_min": lead.estimated_budget_min,
            "budget_max": lead.estimated_budget_max,
            "priorita": lead.priority.value,
            "telefono": lead.phone or "N/D",
            "email": lead.email or "N/D"
        }
    
    def _create_pricing_recommendations(self, leads: List[Lead]) -> Dict[str, Any]:
        """Crea raccomandazioni di pricing per settore."""
        
        sector_pricing = {}
        
        for lead in leads:
            if lead.sector not in sector_pricing:
                sector_pricing[lead.sector] = {
                    "count": 0,
                    "total_min": 0,
                    "total_max": 0
                }
            
            sector_pricing[lead.sector]["count"] += 1
            sector_pricing[lead.sector]["total_min"] += lead.estimated_budget_min
            sector_pricing[lead.sector]["total_max"] += lead.estimated_budget_max
        
        # Calcola medie
        recommendations = {}
        for sector, data in sector_pricing.items():
            if data["count"] > 0:
                recommendations[sector] = {
                    "budget_medio": (data["total_min"] + data["total_max"]) // (2 * data["count"]),
                    "min": data["total_min"] // data["count"],
                    "max": data["total_max"] // data["count"],
                    "numero_lead": data["count"]
                }
        
        return recommendations
    
    def _generate_operational_insights(
        self, leads: List[Lead], sectors: List[Sector]
    ) -> List[str]:
        """Genera insight operativi."""
        
        insights = []
        
        # Insight geografici
        cities = {}
        for lead in leads:
            cities[lead.city] = cities.get(lead.city, 0) + 1
        
        top_city = max(cities, key=cities.get) if cities else "N/D"
        insights.append(f"Concentrazione geografica: {top_city} ha il maggior numero di opportunità ({cities.get(top_city, 0)} lead)")
        
        # Insight problemi
        no_website = sum(1 for l in leads if "nessun sito" in l.get_main_problem().lower())
        if no_website > 0:
            insights.append(f"{no_website} aziende ({no_website/len(leads)*100:.0f}%) sono completamente prive di sito web - massima urgenza")
        
        # Insight economici
        high_value = sum(1 for l in leads if l.estimated_budget_max > 8000)
        if high_value > 0:
            insights.append(f"{high_value} lead hanno potenziale budget elevato (>€8.000) - opportunità premium")
        
        # Insight priorità
        critical = sum(1 for l in leads if l.priority.value == "critical")
        insights.append(f"{critical} lead classificati come CRITICAL - da contattare immediatamente")
        
        return insights
    
    def _generate_recommendations(self, leads: List[Lead]) -> List[str]:
        """Genera raccomandazioni strategiche."""
        
        return [
            "Iniziare il contatto dai lead CRITICAL: hanno la massima urgenza e probabilità di chiusura",
            "Preparare portfolio di casi studio specifici per settore prima dei contatti",
            "Utilizzare approccio multicanale: telefono + email + LinkedIn per massimizzare le risposte",
            "Offrire audit gratuito del sito web esistente come ice-breaker per i lead con sito obsoleto",
            "Per lead senza sito, enfatizzare il vantaggio competitivo immediato rispetto alla concorrenza",
            "Considerare pacchetti entry-level per abbassare la barriera d'ingresso nei settori price-sensitive",
            "Monitorare tasso di risposta per settore e ottimizzare l'approccio di conseguenza"
        ]
    
    def _generate_next_steps(self, leads: List[Lead]) -> List[str]:
        """Genera i prossimi passi operativi."""
        
        return [
            "Esportare i lead finali in CRM o sistema di gestione contatti",
            "Inviare le proposte personalizzate via email ai lead con indirizzo disponibile",
            "Pianificare chiamate di follow-up per i lead CRITICAL entro 48 ore",
            "Preparare presentazioni personalizzate per i settori ad alto valore",
            "Impostare reminder automatici per follow-up a 3, 7 e 14 giorni",
            "Tracciare le metriche: tasso di risposta, appuntamenti fissati, proposte accettate",
            "Iterare il processo per altri settori o aree geografiche in base ai risultati"
        ]
    
    def _generate_limitations(self) -> List[str]:
        """Genera le limitazioni del processo."""
        
        return [
            "Dati generati in modalità demo - in produzione usare API reali (Google Places, etc.)",
            "Analisi siti web simulata - in produzione integrare strumenti di analisi automatica",
            "Informazioni di contatto potrebbero richiedere verifica manuale",
            "Budget stimati basati su medie di settore - necessaria validazione caso per caso",
            "Alcune aziende potrebbero aver già investito recentemente in servizi web",
            "Disponibilità effettiva del budget va validata in fase di trattativa"
        ]
