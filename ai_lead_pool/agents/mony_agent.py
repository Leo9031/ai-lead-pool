"""
Mony - Pricing & Economics Analyst Agent
Stima budget e potenziale economico dei lead.
"""
from typing import Any, Dict, List
import random

from .base_agent import BaseAgent
from ..models import Lead, Sector
from ..config import PRICE_RANGES


class MonyAgent(BaseAgent):
    """
    Mony - Pricing & Economics Analyst
    
    Responsabilità:
    - Stimare budget medio per settore e zona
    - Valutare disponibilità a pagare
    - Definire fasce di prezzo accettabili
    - Generare preventivi realistici per ogni tipologia di cliente
    """
    
    def __init__(self):
        super().__init__(
            name="Mony",
            role="Pricing & Economics Analyst",
            description="Analizza aspetti economici e stima budget per ogni lead"
        )
    
    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Esegue l'analisi economica dei lead.
        
        Args:
            context: {
                "leads": List[Lead],
                "sectors": List[Sector]
            }
        
        Returns:
            {
                "leads": List[Lead] (con pricing aggiunto),
                "pricing_summary": Dict
            }
        """
        self.log_start("Analisi economica e pricing")
        
        leads = context.get("leads", [])
        sectors = context.get("sectors", [])
        
        # Crea mappa settore -> info economiche
        sector_map = {s.name: s for s in sectors}
        
        pricing_summary = {}
        
        for lead in leads:
            # Determina range di prezzo base dal settore
            sector = sector_map.get(lead.sector)
            if sector:
                budget_min = sector.avg_budget_min
                budget_max = sector.avg_budget_max
            else:
                budget_min = 1500
                budget_max = 4000
            
            # Adatta in base ai problemi specifici
            budget_min, budget_max = self._adjust_for_problems(
                lead, budget_min, budget_max
            )
            
            # Aggiusta per area geografica
            budget_min, budget_max = self._adjust_for_location(
                lead.city, budget_min, budget_max
            )
            
            lead.estimated_budget_min = int(budget_min)
            lead.estimated_budget_max = int(budget_max)
            
            # Calcola potenziale economico (1-10)
            lead.economic_potential = self._calculate_economic_potential(lead)
            
            # Aggiorna summary
            if lead.sector not in pricing_summary:
                pricing_summary[lead.sector] = {
                    "count": 0,
                    "total_min": 0,
                    "total_max": 0
                }
            
            pricing_summary[lead.sector]["count"] += 1
            pricing_summary[lead.sector]["total_min"] += lead.estimated_budget_min
            pricing_summary[lead.sector]["total_max"] += lead.estimated_budget_max
        
        # Calcola medie
        for sector_data in pricing_summary.values():
            if sector_data["count"] > 0:
                sector_data["avg_min"] = sector_data["total_min"] // sector_data["count"]
                sector_data["avg_max"] = sector_data["total_max"] // sector_data["count"]
        
        self.log_complete(f"Analisi economica completata per {len(leads)} lead")
        
        return {
            "leads": leads,
            "pricing_summary": pricing_summary
        }
    
    def _adjust_for_problems(
        self, lead: Lead, budget_min: int, budget_max: int
    ) -> tuple:
        """Adatta il budget in base ai problemi identificati."""
        
        # Più problemi = progetto più complesso = budget più alto
        problem_count = len(lead.problems)
        
        if "Nessun sito web" in str(lead.problems):
            # Nuovo sito da zero
            pass  # Budget base
        elif "obsoleto" in str(lead.problems).lower():
            # Rifacimento completo
            budget_min = int(budget_min * 1.2)
            budget_max = int(budget_max * 1.3)
        elif "non responsive" in str(lead.problems).lower():
            # Restyling
            budget_min = int(budget_min * 0.8)
            budget_max = int(budget_max * 1.1)
        elif "SEO" in str(lead.problems):
            # Ottimizzazione
            budget_min = int(budget_min * 0.7)
            budget_max = int(budget_max * 0.9)
        
        return budget_min, budget_max
    
    def _adjust_for_location(
        self, city: str, budget_min: int, budget_max: int
    ) -> tuple:
        """Adatta il budget in base alla località."""
        
        # Città grandi = budget più alto
        high_value_cities = ["Milano", "Roma", "Torino", "Bologna", "Firenze"]
        medium_value_cities = ["Genova", "Verona", "Padova", "Brescia", "Parma"]
        
        if city in high_value_cities:
            budget_min = int(budget_min * 1.2)
            budget_max = int(budget_max * 1.3)
        elif city in medium_value_cities:
            budget_min = int(budget_min * 1.1)
            budget_max = int(budget_max * 1.15)
        # Altrimenti budget base
        
        return budget_min, budget_max
    
    def _calculate_economic_potential(self, lead: Lead) -> int:
        """Calcola il potenziale economico del lead (1-10)."""
        
        score = 5  # Base
        
        # Budget alto = potenziale alto
        if lead.estimated_budget_max > 8000:
            score += 3
        elif lead.estimated_budget_max > 4000:
            score += 2
        elif lead.estimated_budget_max > 2000:
            score += 1
        
        # Problemi gravi = più valore per la soluzione
        if len(lead.problems) >= 4:
            score += 2
        elif len(lead.problems) >= 2:
            score += 1
        
        return min(10, score)
