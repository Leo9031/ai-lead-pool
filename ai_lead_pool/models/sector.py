"""
Modello dati per i Settori di mercato.
"""
from dataclasses import dataclass, field
from typing import List, Optional
from enum import Enum


class DemandLevel(Enum):
    """Livello di domanda nel settore."""
    VERY_HIGH = "very_high"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class CompetitionLevel(Enum):
    """Livello di concorrenza nel settore."""
    VERY_HIGH = "very_high"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class MarginLevel(Enum):
    """Livello di margini nel settore."""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


@dataclass
class Sector:
    """Rappresenta un settore di mercato."""
    
    # Identificazione
    id: str = ""
    name: str = ""
    description: str = ""
    
    # Sottosettori
    subsectors: List[str] = field(default_factory=list)
    
    # Analisi di mercato
    demand_level: DemandLevel = DemandLevel.MEDIUM
    competition_level: CompetitionLevel = CompetitionLevel.MEDIUM
    margin_level: MarginLevel = MarginLevel.MEDIUM
    
    # Scoring
    opportunity_score: int = 0  # 0-100
    priority_rank: int = 0
    
    # Caratteristiche economiche
    avg_budget_min: int = 0
    avg_budget_max: int = 0
    typical_project_type: str = ""
    
    # Caratteristiche del target
    typical_company_size: str = ""  # "micro", "small", "medium"
    digital_maturity: str = ""  # "low", "medium", "high"
    decision_speed: str = ""  # "fast", "medium", "slow"
    
    # Punti di forza per la vendita
    selling_points: List[str] = field(default_factory=list)
    common_objections: List[str] = field(default_factory=list)
    
    # Keywords per ricerca
    search_keywords: List[str] = field(default_factory=list)
    
    # Note
    notes: str = ""
    
    def calculate_opportunity_score(self) -> int:
        """Calcola il punteggio di opportunità del settore."""
        demand_scores = {
            DemandLevel.VERY_HIGH: 40,
            DemandLevel.HIGH: 30,
            DemandLevel.MEDIUM: 20,
            DemandLevel.LOW: 10
        }
        
        competition_scores = {
            CompetitionLevel.LOW: 35,
            CompetitionLevel.MEDIUM: 25,
            CompetitionLevel.HIGH: 15,
            CompetitionLevel.VERY_HIGH: 5
        }
        
        margin_scores = {
            MarginLevel.HIGH: 25,
            MarginLevel.MEDIUM: 15,
            MarginLevel.LOW: 5
        }
        
        self.opportunity_score = (
            demand_scores.get(self.demand_level, 20) +
            competition_scores.get(self.competition_level, 20) +
            margin_scores.get(self.margin_level, 15)
        )
        
        return self.opportunity_score
    
    def to_dict(self) -> dict:
        """Converte il settore in dizionario."""
        return {
            "id": self.id,
            "nome": self.name,
            "descrizione": self.description,
            "sottosettori": ", ".join(self.subsectors),
            "domanda": self.demand_level.value,
            "concorrenza": self.competition_level.value,
            "margini": self.margin_level.value,
            "score_opportunita": self.opportunity_score,
            "ranking": self.priority_rank,
            "budget_medio_min": self.avg_budget_min,
            "budget_medio_max": self.avg_budget_max,
            "tipo_progetto_tipico": self.typical_project_type,
            "punti_vendita": "; ".join(self.selling_points)
        }
    
    def __str__(self) -> str:
        return f"Sector({self.name}, Score: {self.opportunity_score}, Rank: {self.priority_rank})"
