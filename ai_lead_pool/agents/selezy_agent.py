"""
Selezy - Lead Qualifier Agent
Qualifica e filtra i lead migliori.
"""
from typing import Any, Dict, List

from .base_agent import BaseAgent
from ..models import Lead
from ..models.lead import LeadPriority


class SelezyAgent(BaseAgent):
    """
    Selezy - Lead Qualifier
    
    Responsabilità:
    - Filtrare e selezionare i lead migliori
    - Scartare aziende a basso potenziale
    - Organizzare i dati in formato strutturato
    - Calcolare score di conversione
    """
    
    def __init__(self):
        super().__init__(
            name="Selezy",
            role="Lead Qualifier",
            description="Qualifica e filtra i lead con maggiore potenziale"
        )
    
    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Qualifica i lead.
        
        Args:
            context: {
                "leads": List[Lead]
            }
        
        Returns:
            {
                "qualified_leads": List[Lead],
                "rejected_count": int,
                "qualification_summary": Dict
            }
        """
        self.log_start("Qualificazione lead")
        
        leads = context.get("leads", [])
        
        qualified_leads = []
        rejected_leads = []
        
        for lead in leads:
            # Calcola scores
            lead.conversion_score = self._calculate_conversion_score(lead)
            lead.urgency_score = lead.urgency_score or self._calculate_urgency_score(lead)
            
            # Assegna priorità
            lead.priority = self._assign_priority(lead)
            
            # Qualifica o rifiuta
            if self._should_qualify(lead):
                lead.qualified = True
                qualified_leads.append(lead)
            else:
                rejected_leads.append(lead)
        
        # Ordina per score totale
        qualified_leads.sort(key=lambda l: l.calculate_total_score(), reverse=True)
        
        qualification_summary = {
            "total_analyzed": len(leads),
            "qualified": len(qualified_leads),
            "rejected": len(rejected_leads),
            "qualification_rate": len(qualified_leads) / len(leads) * 100 if leads else 0
        }
        
        self.log_complete(
            f"{len(qualified_leads)} lead qualificati da {len(leads)} totali"
        )
        
        return {
            "qualified_leads": qualified_leads,
            "rejected_count": len(rejected_leads),
            "qualification_summary": qualification_summary
        }
    
    def _calculate_conversion_score(self, lead: Lead) -> int:
        """Calcola score di conversione (0-100)."""
        score = 0
        
        # Problemi identificati (+40 max)
        if len(lead.problems) >= 4:
            score += 40
        elif len(lead.problems) >= 3:
            score += 30
        elif len(lead.problems) >= 2:
            score += 20
        elif len(lead.problems) >= 1:
            score += 10
        
        # Potenziale economico (+30 max)
        score += lead.economic_potential * 3
        
        # Informazioni di contatto (+20 max)
        if lead.phone:
            score += 10
        if lead.email:
            score += 10
        
        # Website status (+10 max)
        if lead.website_analysis.status.value in ["no_website", "outdated"]:
            score += 10
        elif lead.website_analysis.status.value in ["not_responsive", "poor_seo"]:
            score += 5
        
        return min(100, score)
    
    def _calculate_urgency_score(self, lead: Lead) -> int:
        """Calcola score di urgenza (0-100)."""
        score = 50  # Base
        
        # Nessun sito = massima urgenza
        if lead.website_analysis.status.value == "no_website":
            score += 40
        elif lead.website_analysis.status.value == "outdated":
            score += 30
        elif lead.website_analysis.status.value == "not_responsive":
            score += 20
        
        # No SSL = urgenza security
        if not lead.website_analysis.has_ssl:
            score += 10
        
        return min(100, score)
    
    def _assign_priority(self, lead: Lead) -> LeadPriority:
        """Assegna priorità al lead."""
        total_score = lead.calculate_total_score()
        
        if total_score >= 80:
            return LeadPriority.CRITICAL
        elif total_score >= 65:
            return LeadPriority.HIGH
        elif total_score >= 45:
            return LeadPriority.MEDIUM
        else:
            return LeadPriority.LOW
    
    def _should_qualify(self, lead: Lead) -> bool:
        """Determina se un lead dovrebbe essere qualificato."""
        
        # Criteri minimi
        if not lead.problems:
            return False
        
        if lead.economic_potential < 3:
            return False
        
        if lead.calculate_total_score() < 35:
            return False
        
        return True
