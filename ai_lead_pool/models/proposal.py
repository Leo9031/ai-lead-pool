"""
Modello dati per le Proposte Commerciali.
"""
from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime


@dataclass
class ProposalSection:
    """Sezione di una proposta commerciale."""
    title: str = ""
    content: str = ""
    order: int = 0


@dataclass
class PricingOption:
    """Opzione di prezzo nella proposta."""
    name: str = ""
    description: str = ""
    price: int = 0
    features: List[str] = field(default_factory=list)
    recommended: bool = False


@dataclass
class Proposal:
    """Rappresenta una proposta commerciale personalizzata."""
    
    # Identificazione
    id: str = ""
    lead_id: str = ""
    company_name: str = ""
    
    # Contesto
    sector: str = ""
    main_problem: str = ""
    problems_list: List[str] = field(default_factory=list)
    
    # Personalizzazione
    tone: str = "professionale"  # "formale", "professionale", "friendly"
    
    # Contenuto strutturato
    subject_line: str = ""
    opening_hook: str = ""
    problem_statement: str = ""
    solution_description: str = ""
    benefits: List[str] = field(default_factory=list)
    social_proof: str = ""
    pricing_options: List[PricingOption] = field(default_factory=list)
    call_to_action: str = ""
    urgency_element: str = ""
    
    # Sezioni aggiuntive
    sections: List[ProposalSection] = field(default_factory=list)
    
    # Metadata
    created_at: datetime = field(default_factory=datetime.now)
    version: int = 1
    
    # Output
    full_text: str = ""
    email_version: str = ""
    pdf_ready: bool = False
    
    def generate_full_text(self) -> str:
        """Genera il testo completo della proposta."""
        lines = []
        
        # Oggetto
        lines.append(f"**Oggetto:** {self.subject_line}\n")
        
        # Apertura
        lines.append(f"{self.opening_hook}\n")
        
        # Problema identificato
        lines.append("## Il Problema\n")
        lines.append(f"{self.problem_statement}\n")
        
        if self.problems_list:
            lines.append("\nAbbiamo identificato le seguenti criticità:\n")
            for problem in self.problems_list:
                lines.append(f"- {problem}")
            lines.append("")
        
        # Soluzione
        lines.append("\n## La Nostra Soluzione\n")
        lines.append(f"{self.solution_description}\n")
        
        # Benefici
        if self.benefits:
            lines.append("\n### Benefici per la Vostra Attività\n")
            for benefit in self.benefits:
                lines.append(f"✓ {benefit}")
            lines.append("")
        
        # Social proof
        if self.social_proof:
            lines.append(f"\n{self.social_proof}\n")
        
        # Opzioni di prezzo
        if self.pricing_options:
            lines.append("\n## Opzioni e Investimento\n")
            for option in self.pricing_options:
                recommended = " ⭐ CONSIGLIATA" if option.recommended else ""
                lines.append(f"\n### {option.name}{recommended}")
                lines.append(f"**{option.description}**")
                lines.append(f"**Investimento:** €{option.price:,}")
                if option.features:
                    lines.append("\nInclude:")
                    for feature in option.features:
                        lines.append(f"  - {feature}")
        
        # Urgenza
        if self.urgency_element:
            lines.append(f"\n⏰ {self.urgency_element}\n")
        
        # Call to action
        lines.append(f"\n## Prossimi Passi\n")
        lines.append(f"{self.call_to_action}\n")
        
        self.full_text = "\n".join(lines)
        return self.full_text
    
    def generate_email_version(self) -> str:
        """Genera una versione più concisa per email."""
        lines = []
        
        lines.append(f"Oggetto: {self.subject_line}\n")
        lines.append(f"{self.opening_hook}\n")
        lines.append(f"{self.problem_statement}\n")
        
        if self.problems_list[:3]:  # Max 3 problemi per email
            for problem in self.problems_list[:3]:
                lines.append(f"• {problem}")
            lines.append("")
        
        lines.append(f"{self.solution_description}\n")
        
        if self.benefits[:3]:  # Max 3 benefici per email
            for benefit in self.benefits[:3]:
                lines.append(f"✓ {benefit}")
            lines.append("")
        
        # Solo opzione consigliata
        recommended = next((o for o in self.pricing_options if o.recommended), None)
        if recommended:
            lines.append(f"\n💰 Investimento consigliato: €{recommended.price:,}")
            lines.append(f"   {recommended.description}\n")
        
        if self.urgency_element:
            lines.append(f"⏰ {self.urgency_element}\n")
        
        lines.append(f"\n{self.call_to_action}")
        
        self.email_version = "\n".join(lines)
        return self.email_version
    
    def to_dict(self) -> dict:
        """Converte la proposta in dizionario."""
        return {
            "id": self.id,
            "lead_id": self.lead_id,
            "azienda": self.company_name,
            "settore": self.sector,
            "problema_principale": self.main_problem,
            "tono": self.tone,
            "oggetto": self.subject_line,
            "creata_il": self.created_at.isoformat(),
            "versione": self.version
        }
    
    def __str__(self) -> str:
        return f"Proposal({self.company_name}, v{self.version})"
