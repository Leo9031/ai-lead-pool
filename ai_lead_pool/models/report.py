"""
Modello dati per i Report.
"""
from dataclasses import dataclass, field
from typing import List, Dict, Any
from datetime import datetime


@dataclass
class ExecutiveSummary:
    """Riepilogo esecutivo del report."""
    total_sectors_analyzed: int = 0
    total_leads_found: int = 0
    total_leads_qualified: int = 0
    total_proposals_generated: int = 0
    final_leads_selected: int = 0
    estimated_total_value: int = 0
    top_sectors: List[str] = field(default_factory=list)
    key_insights: List[str] = field(default_factory=list)


@dataclass
class PhaseReport:
    """Report di una singola fase del processo."""
    phase_name: str = ""
    agent_name: str = ""
    description: str = ""
    started_at: datetime = field(default_factory=datetime.now)
    completed_at: datetime = field(default_factory=datetime.now)
    duration_seconds: float = 0
    input_count: int = 0
    output_count: int = 0
    success: bool = True
    notes: str = ""
    metrics: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Report:
    """Report finale completo del processo di lead generation."""
    
    # Identificazione
    id: str = ""
    title: str = "Report Lead Generation"
    generated_at: datetime = field(default_factory=datetime.now)
    
    # Richiesta iniziale
    original_request: str = ""
    target_area: str = ""
    target_sectors: List[str] = field(default_factory=list)
    
    # Executive Summary
    executive_summary: ExecutiveSummary = field(default_factory=ExecutiveSummary)
    
    # Report per fase
    phase_reports: List[PhaseReport] = field(default_factory=list)
    
    # Strategia adottata
    strategy_description: str = ""
    selection_criteria: List[str] = field(default_factory=list)
    
    # Risultati chiave
    sectors_ranking: List[Dict[str, Any]] = field(default_factory=list)
    top_leads: List[Dict[str, Any]] = field(default_factory=list)
    pricing_recommendations: Dict[str, Any] = field(default_factory=dict)
    
    # Insight operativi
    operational_insights: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    next_steps: List[str] = field(default_factory=list)
    
    # Rischi e limitazioni
    limitations: List[str] = field(default_factory=list)
    risks: List[str] = field(default_factory=list)
    
    # Metriche complessive
    total_processing_time: float = 0
    success_rate: float = 0
    
    # Output
    full_report_text: str = ""
    
    def generate_full_report(self) -> str:
        """Genera il report completo in formato Markdown."""
        lines = []
        
        # Header
        lines.append(f"# {self.title}")
        lines.append(f"\n📅 **Generato il:** {self.generated_at.strftime('%d/%m/%Y %H:%M')}")
        lines.append(f"📍 **Area target:** {self.target_area}")
        lines.append(f"🎯 **Settori analizzati:** {', '.join(self.target_sectors)}\n")
        
        # Executive Summary
        lines.append("---")
        lines.append("\n## 📊 Executive Summary\n")
        es = self.executive_summary
        lines.append(f"| Metrica | Valore |")
        lines.append(f"|---------|--------|")
        lines.append(f"| Settori analizzati | {es.total_sectors_analyzed} |")
        lines.append(f"| Lead identificati | {es.total_leads_found} |")
        lines.append(f"| Lead qualificati | {es.total_leads_qualified} |")
        lines.append(f"| Proposte generate | {es.total_proposals_generated} |")
        lines.append(f"| Lead selezionati (finale) | {es.final_leads_selected} |")
        lines.append(f"| Valore stimato totale | €{es.estimated_total_value:,} |")
        
        if es.key_insights:
            lines.append("\n### 💡 Insight Chiave\n")
            for insight in es.key_insights:
                lines.append(f"- {insight}")
        
        # Strategia
        lines.append("\n---")
        lines.append("\n## 🎯 Strategia Adottata\n")
        lines.append(self.strategy_description)
        
        if self.selection_criteria:
            lines.append("\n### Criteri di Selezione\n")
            for i, criterion in enumerate(self.selection_criteria, 1):
                lines.append(f"{i}. {criterion}")
        
        # Ranking Settori
        if self.sectors_ranking:
            lines.append("\n---")
            lines.append("\n## 📈 Ranking Settori per Opportunità\n")
            lines.append("| # | Settore | Score | Domanda | Concorrenza |")
            lines.append("|---|---------|-------|---------|-------------|")
            for i, sector in enumerate(self.sectors_ranking[:10], 1):
                lines.append(f"| {i} | {sector.get('nome', 'N/A')} | {sector.get('score', 0)} | {sector.get('domanda', 'N/A')} | {sector.get('concorrenza', 'N/A')} |")
        
        # Top Leads
        if self.top_leads:
            lines.append("\n---")
            lines.append("\n## 🏆 Lead Selezionati\n")
            for i, lead in enumerate(self.top_leads[:20], 1):
                lines.append(f"\n### {i}. {lead.get('azienda', 'N/A')}")
                lines.append(f"- **Settore:** {lead.get('settore', 'N/A')}")
                lines.append(f"- **Località:** {lead.get('citta', 'N/A')}")
                lines.append(f"- **Problema principale:** {lead.get('problema', 'N/A')}")
                lines.append(f"- **Score:** {lead.get('score', 0)}/100")
                lines.append(f"- **Budget stimato:** €{lead.get('budget_min', 0):,} - €{lead.get('budget_max', 0):,}")
        
        # Report per fase
        if self.phase_reports:
            lines.append("\n---")
            lines.append("\n## ⚙️ Dettaglio Fasi di Elaborazione\n")
            for phase in self.phase_reports:
                status = "✅" if phase.success else "❌"
                lines.append(f"\n### {status} {phase.phase_name} ({phase.agent_name})")
                lines.append(f"- **Descrizione:** {phase.description}")
                lines.append(f"- **Durata:** {phase.duration_seconds:.1f}s")
                lines.append(f"- **Input:** {phase.input_count} → **Output:** {phase.output_count}")
                if phase.notes:
                    lines.append(f"- **Note:** {phase.notes}")
        
        # Raccomandazioni pricing
        if self.pricing_recommendations:
            lines.append("\n---")
            lines.append("\n## 💰 Raccomandazioni Pricing\n")
            for sector, pricing in self.pricing_recommendations.items():
                lines.append(f"\n### {sector}")
                lines.append(f"- Budget medio: €{pricing.get('budget_medio', 0):,}")
                lines.append(f"- Range consigliato: €{pricing.get('min', 0):,} - €{pricing.get('max', 0):,}")
        
        # Insight Operativi
        if self.operational_insights:
            lines.append("\n---")
            lines.append("\n## 🔍 Insight Operativi\n")
            for insight in self.operational_insights:
                lines.append(f"- {insight}")
        
        # Raccomandazioni
        if self.recommendations:
            lines.append("\n---")
            lines.append("\n## 📋 Raccomandazioni\n")
            for rec in self.recommendations:
                lines.append(f"- {rec}")
        
        # Prossimi passi
        if self.next_steps:
            lines.append("\n---")
            lines.append("\n## ➡️ Prossimi Passi Consigliati\n")
            for i, step in enumerate(self.next_steps, 1):
                lines.append(f"{i}. {step}")
        
        # Limitazioni
        if self.limitations:
            lines.append("\n---")
            lines.append("\n## ⚠️ Limitazioni\n")
            for limitation in self.limitations:
                lines.append(f"- {limitation}")
        
        # Footer
        lines.append("\n---")
        lines.append(f"\n*Report generato automaticamente dal sistema AI Lead Pool*")
        lines.append(f"*Tempo totale di elaborazione: {self.total_processing_time:.1f} secondi*")
        
        self.full_report_text = "\n".join(lines)
        return self.full_report_text
    
    def to_dict(self) -> dict:
        """Converte il report in dizionario."""
        return {
            "id": self.id,
            "titolo": self.title,
            "generato_il": self.generated_at.isoformat(),
            "richiesta_originale": self.original_request,
            "area_target": self.target_area,
            "settori_target": self.target_sectors,
            "lead_totali": self.executive_summary.total_leads_found,
            "lead_qualificati": self.executive_summary.total_leads_qualified,
            "lead_finali": self.executive_summary.final_leads_selected,
            "valore_stimato": self.executive_summary.estimated_total_value,
            "tempo_elaborazione": self.total_processing_time
        }
