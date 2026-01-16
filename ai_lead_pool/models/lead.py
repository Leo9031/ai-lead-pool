"""
Modello dati per i Lead.
"""
from dataclasses import dataclass, field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class LeadPriority(Enum):
    """Priorità del lead per la conversione."""
    CRITICAL = "critical"      # Urgenza massima, alta probabilità
    HIGH = "high"              # Alta priorità
    MEDIUM = "medium"          # Media priorità
    LOW = "low"                # Bassa priorità


class WebsiteStatus(Enum):
    """Stato del sito web dell'azienda."""
    NO_WEBSITE = "no_website"           # Nessun sito
    OUTDATED = "outdated"               # Sito obsoleto (>3 anni)
    NOT_RESPONSIVE = "not_responsive"   # Non mobile-friendly
    POOR_SEO = "poor_seo"               # SEO scarso
    SLOW = "slow"                       # Lento nel caricamento
    NO_SSL = "no_ssl"                   # Senza HTTPS
    ACCEPTABLE = "acceptable"           # Accettabile, bassa priorità


@dataclass
class WebsiteAnalysis:
    """Analisi dettagliata del sito web."""
    url: Optional[str] = None
    status: WebsiteStatus = WebsiteStatus.NO_WEBSITE
    is_responsive: bool = False
    has_ssl: bool = False
    load_time_seconds: Optional[float] = None
    seo_score: int = 0  # 0-100
    design_score: int = 0  # 0-100
    issues: List[str] = field(default_factory=list)
    last_updated_estimate: Optional[str] = None


@dataclass
class Lead:
    """Rappresenta un potenziale cliente."""
    
    # Informazioni base
    id: str = ""
    company_name: str = ""
    sector: str = ""
    subsector: Optional[str] = None
    
    # Contatti
    address: str = ""
    city: str = ""
    province: str = ""
    region: str = ""
    phone: Optional[str] = None
    email: Optional[str] = None
    website: Optional[str] = None
    
    # Analisi sito web
    website_analysis: WebsiteAnalysis = field(default_factory=WebsiteAnalysis)
    
    # Valutazione economica
    estimated_budget_min: int = 0
    estimated_budget_max: int = 0
    economic_potential: int = 0  # 1-10
    
    # Scoring e priorità
    priority: LeadPriority = LeadPriority.LOW
    conversion_score: int = 0  # 0-100
    urgency_score: int = 0  # 0-100
    
    # Problemi identificati
    problems: List[str] = field(default_factory=list)
    
    # Metadata
    source: str = ""
    discovered_at: datetime = field(default_factory=datetime.now)
    qualified: bool = False
    selected_for_proposal: bool = False
    final_selection: bool = False
    
    # Note aggiuntive
    notes: str = ""
    
    def calculate_total_score(self) -> int:
        """Calcola il punteggio totale del lead."""
        return int(
            (self.conversion_score * 0.4) +
            (self.urgency_score * 0.3) +
            (self.economic_potential * 10 * 0.3)
        )
    
    def to_dict(self) -> dict:
        """Converte il lead in dizionario per export."""
        return {
            "id": self.id,
            "azienda": self.company_name,
            "settore": self.sector,
            "sottosettore": self.subsector or "",
            "indirizzo": self.address,
            "citta": self.city,
            "provincia": self.province,
            "regione": self.region,
            "telefono": self.phone or "",
            "email": self.email or "",
            "sito_web": self.website or "",
            "stato_sito": self.website_analysis.status.value,
            "problemi": self.problems,  # Lista per il frontend
            "budget_min": self.estimated_budget_min,
            "budget_max": self.estimated_budget_max,
            "potenziale_economico": self.economic_potential,
            "priorita": self.priority.value,
            "score_conversione": self.conversion_score,
            "urgenza": self.urgency_score,
            "score_urgenza": self.urgency_score,
            "score_totale": self.calculate_total_score(),
            "qualificato": self.qualified,
            "selezionato_proposta": self.selected_for_proposal,
            "selezione_finale": self.final_selection,
            "note": self.notes
        }
    
    def get_main_problem(self) -> str:
        """Restituisce il problema principale identificato."""
        if not self.problems:
            return "Nessun problema specifico identificato"
        return self.problems[0]
    
    def __str__(self) -> str:
        return f"Lead({self.company_name}, {self.city}, Score: {self.calculate_total_score()})"
