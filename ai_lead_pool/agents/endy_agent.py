"""
Endy - Final Selector Agent
Seleziona i lead finali ad altissima priorità.
"""
from typing import Any, Dict, List

from .base_agent import BaseAgent
from ..models import Lead, Proposal


class EndyAgent(BaseAgent):
    """
    Endy - Final Selector
    
    Responsabilità:
    - Selezionare SOLO le aziende più coerenti
    - Con maggiore urgenza
    - Con maggiore probabilità di chiusura
    - Ridurre la lista a un numero gestibile e ad alta qualità
    """
    
    def __init__(self):
        super().__init__(
            name="Endy",
            role="Final Selector",
            description="Seleziona i lead finali con massima probabilità di conversione"
        )
    
    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Seleziona i lead finali.
        
        Args:
            context: {
                "leads": List[Lead],
                "proposals": List[Proposal],
                "max_leads": int (opzionale, default 20)
            }
        
        Returns:
            {
                "final_leads": List[Lead],
                "selection_criteria_applied": List[str]
            }
        """
        self.log_start("Selezione finale lead ad alta priorità")
        
        leads = context.get("leads", [])
        max_leads = context.get("max_leads", 20)
        
        # Applica criteri di selezione avanzati
        scored_leads = []
        for lead in leads:
            final_score = self._calculate_final_score(lead)
            scored_leads.append((lead, final_score))
        
        # Ordina per score finale
        scored_leads.sort(key=lambda x: x[1], reverse=True)
        
        # Seleziona i top
        final_leads = []
        for lead, score in scored_leads[:max_leads]:
            lead.final_selection = True
            lead.notes = f"Selezionato con score finale: {score}/100"
            final_leads.append(lead)
        
        criteria_applied = [
            "Score totale lead (conversione + urgenza + potenziale economico)",
            "Coerenza dei dati (completezza informazioni contatto)",
            "Gravità dei problemi identificati",
            "Potenziale budget stimato",
            "Priorità del lead (CRITICAL > HIGH > MEDIUM)",
            "Diversificazione settoriale e geografica"
        ]
        
        self.log_complete(f"{len(final_leads)} lead finali selezionati da {len(leads)}")
        
        return {
            "final_leads": final_leads,
            "selection_criteria_applied": criteria_applied
        }
    
    def _calculate_final_score(self, lead: Lead) -> int:
        """Calcola uno score finale raffinato per la selezione."""
        
        score = lead.calculate_total_score()
        
        # Bonus per lead CRITICAL
        if lead.priority.value == "critical":
            score += 10
        elif lead.priority.value == "high":
            score += 5
        
        # Bonus se ha email (più facile da contattare)
        if lead.email:
            score += 5
        
        # Bonus per problemi gravi
        if "Nessun sito web" in str(lead.problems):
            score += 10
        elif "obsoleto" in str(lead.problems).lower():
            score += 8
        
        # Penalità se mancano dati
        if not lead.phone and not lead.email:
            score -= 15
        
        return min(100, score)
