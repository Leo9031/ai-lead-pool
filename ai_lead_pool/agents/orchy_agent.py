"""
Orchy - Agente Orchestratore (Leader)
Coordina tutti gli altri agenti e gestisce il workflow.
"""
from typing import Any, Dict, List, Optional
from datetime import datetime
import logging

from .base_agent import BaseAgent
from ..models import Lead, Sector, Proposal, Report
from ..models.report import ExecutiveSummary, PhaseReport


class OrchyAgent(BaseAgent):
    """
    Orchy - Orchestrator Leader
    
    Responsabilità:
    - Riceve la richiesta iniziale dell'utente
    - Definisce la strategia globale
    - Assegna task specifici agli altri agenti
    - Verifica coerenza, completezza e qualità degli output
    - Decide quando il processo è concluso
    """
    
    def __init__(self):
        super().__init__(
            name="Orchy",
            role="Orchestrator Leader",
            description="Coordina tutti gli agenti e gestisce il workflow completo"
        )
        
        self.agents: Dict[str, BaseAgent] = {}
        self.workflow_phases: List[str] = []
        self.phase_reports: List[PhaseReport] = []
        
    def register_agent(self, agent_key: str, agent: BaseAgent):
        """Registra un agente nel pool."""
        self.agents[agent_key] = agent
        self.logger.info(f"Agente registrato: {agent.name} ({agent.role})")
    
    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Esegue il workflow completo di lead generation.
        
        Args:
            context: {
                "user_request": str,
                "target_area": str (opzionale),
                "target_sectors": List[str] (opzionale),
                "max_leads": int (opzionale)
            }
        
        Returns:
            {
                "success": bool,
                "final_leads": List[Lead],
                "proposals": List[Proposal],
                "report": Report,
                "error": str (se success=False)
            }
        """
        self.log_start("Workflow completo di lead generation")
        start_time = datetime.now()
        
        try:
            # 1. Analizza la richiesta e definisce la strategia
            strategy = self._define_strategy(context)
            self.logger.info(f"Strategia definita: {strategy['description']}")
            
            # 2. Esegue le fasi in sequenza
            sectors = self._execute_phase_market_analysis(strategy)
            raw_leads = self._execute_phase_opportunity_scanning(sectors, strategy)
            priced_leads = self._execute_phase_pricing_analysis(raw_leads, sectors)
            qualified_leads = self._execute_phase_lead_qualification(priced_leads)
            proposals = self._execute_phase_proposal_generation(qualified_leads)
            final_leads = self._execute_phase_final_selection(qualified_leads, proposals)
            
            # 3. Genera il report finale
            report = self._execute_phase_report_generation(
                context, strategy, sectors, final_leads, proposals
            )
            
            # 4. Verifica qualità e completezza
            validation_result = self._validate_output(final_leads, proposals, report)
            
            if not validation_result["valid"]:
                self.logger.warning(f"Output validation issues: {validation_result['issues']}")
            
            total_time = (datetime.now() - start_time).total_seconds()
            self.log_complete(f"{len(final_leads)} lead finali selezionati, {len(proposals)} proposte generate")
            
            return {
                "success": True,
                "final_leads": final_leads,
                "proposals": proposals,
                "report": report,
                "validation": validation_result,
                "total_processing_time": total_time
            }
            
        except Exception as e:
            self.log_error(str(e))
            return {
                "success": False,
                "error": str(e),
                "final_leads": [],
                "proposals": [],
                "report": None
            }
    
    def _define_strategy(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Definisce la strategia globale basata sulla richiesta."""
        user_request = context.get("user_request", "")
        target_area = context.get("target_area", "Italia")
        target_sectors = context.get("target_sectors", [])
        max_leads = context.get("max_leads", 20)
        
        strategy = {
            "description": "Identificazione sistematica di aziende con alta probabilità di acquisto servizi web",
            "target_area": target_area,
            "target_sectors": target_sectors,
            "max_final_leads": max_leads,
            "selection_criteria": [
                "Presenza di problemi digitali evidenti",
                "Potenziale economico del cliente",
                "Urgenza del bisogno",
                "Probabilità di conversione",
                "Coerenza con il profilo ideale"
            ],
            "phases": [
                "market_analysis",
                "opportunity_scanning",
                "pricing_analysis",
                "lead_qualification",
                "proposal_generation",
                "final_selection",
                "report_generation"
            ]
        }
        
        return strategy
    
    def _execute_phase_market_analysis(self, strategy: Dict[str, Any]) -> List[Sector]:
        """Fase 1: Analisi di mercato (Ephna)."""
        phase_start = datetime.now()
        self.logger.info("=== FASE 1: Market Analysis (Ephna) ===")
        
        ephna = self.agents.get("ephna")
        if not ephna:
            self.logger.warning("Ephna non disponibile, uso settori di default")
            sectors = []
        else:
            result = ephna.execute({
                "target_area": strategy["target_area"],
                "target_sectors": strategy["target_sectors"]
            })
            sectors = result.get("sectors", [])
        
        phase_duration = (datetime.now() - phase_start).total_seconds()
        
        phase_report = PhaseReport(
            phase_name="Market Analysis",
            agent_name="Ephna",
            description="Analisi settori e identificazione opportunità di mercato",
            duration_seconds=phase_duration,
            input_count=len(strategy.get("target_sectors", [])),
            output_count=len(sectors),
            success=True,
            notes=f"Analizzati {len(sectors)} settori, ordinati per opportunità"
        )
        self.phase_reports.append(phase_report)
        
        return sectors
    
    def _execute_phase_opportunity_scanning(
        self, sectors: List[Sector], strategy: Dict[str, Any]
    ) -> List[Lead]:
        """Fase 2: Scansione opportunità (Analy)."""
        phase_start = datetime.now()
        self.logger.info("=== FASE 2: Opportunity Scanning (Analy) ===")
        
        analy = self.agents.get("analy")
        if not analy:
            self.logger.error("Analy non disponibile")
            return []
        
        result = analy.execute({
            "sectors": sectors,
            "target_area": strategy["target_area"]
        })
        
        raw_leads = result.get("leads", [])
        phase_duration = (datetime.now() - phase_start).total_seconds()
        
        phase_report = PhaseReport(
            phase_name="Opportunity Scanning",
            agent_name="Analy",
            description="Scansione e identificazione aziende con problemi digitali",
            duration_seconds=phase_duration,
            input_count=len(sectors),
            output_count=len(raw_leads),
            success=True,
            notes=f"Identificati {len(raw_leads)} lead potenziali"
        )
        self.phase_reports.append(phase_report)
        
        return raw_leads
    
    def _execute_phase_pricing_analysis(
        self, leads: List[Lead], sectors: List[Sector]
    ) -> List[Lead]:
        """Fase 3: Analisi pricing (Mony)."""
        phase_start = datetime.now()
        self.logger.info("=== FASE 3: Pricing Analysis (Mony) ===")
        
        mony = self.agents.get("mony")
        if not mony:
            self.logger.error("Mony non disponibile")
            return leads
        
        result = mony.execute({
            "leads": leads,
            "sectors": sectors
        })
        
        priced_leads = result.get("leads", leads)
        phase_duration = (datetime.now() - phase_start).total_seconds()
        
        phase_report = PhaseReport(
            phase_name="Pricing Analysis",
            agent_name="Mony",
            description="Stima budget e potenziale economico per ogni lead",
            duration_seconds=phase_duration,
            input_count=len(leads),
            output_count=len(priced_leads),
            success=True,
            notes=f"Analisi economica completata per {len(priced_leads)} lead"
        )
        self.phase_reports.append(phase_report)
        
        return priced_leads
    
    def _execute_phase_lead_qualification(self, leads: List[Lead]) -> List[Lead]:
        """Fase 4: Qualificazione lead (Selezy)."""
        phase_start = datetime.now()
        self.logger.info("=== FASE 4: Lead Qualification (Selezy) ===")
        
        selezy = self.agents.get("selezy")
        if not selezy:
            self.logger.error("Selezy non disponibile")
            return leads
        
        result = selezy.execute({
            "leads": leads
        })
        
        qualified_leads = result.get("qualified_leads", [])
        phase_duration = (datetime.now() - phase_start).total_seconds()
        
        phase_report = PhaseReport(
            phase_name="Lead Qualification",
            agent_name="Selezy",
            description="Qualificazione e scoring dei lead migliori",
            duration_seconds=phase_duration,
            input_count=len(leads),
            output_count=len(qualified_leads),
            success=True,
            notes=f"{len(qualified_leads)} lead qualificati da {len(leads)} totali"
        )
        self.phase_reports.append(phase_report)
        
        return qualified_leads
    
    def _execute_phase_proposal_generation(self, leads: List[Lead]) -> List[Proposal]:
        """Fase 5: Generazione proposte (Prevy)."""
        phase_start = datetime.now()
        self.logger.info("=== FASE 5: Proposal Generation (Prevy) ===")
        
        prevy = self.agents.get("prevy")
        if not prevy:
            self.logger.error("Prevy non disponibile")
            return []
        
        result = prevy.execute({
            "leads": leads
        })
        
        proposals = result.get("proposals", [])
        phase_duration = (datetime.now() - phase_start).total_seconds()
        
        phase_report = PhaseReport(
            phase_name="Proposal Generation",
            agent_name="Prevy",
            description="Generazione proposte commerciali personalizzate",
            duration_seconds=phase_duration,
            input_count=len(leads),
            output_count=len(proposals),
            success=True,
            notes=f"Generate {len(proposals)} proposte personalizzate"
        )
        self.phase_reports.append(phase_report)
        
        return proposals
    
    def _execute_phase_final_selection(
        self, leads: List[Lead], proposals: List[Proposal]
    ) -> List[Lead]:
        """Fase 6: Selezione finale (Endy)."""
        phase_start = datetime.now()
        self.logger.info("=== FASE 6: Final Selection (Endy) ===")
        
        endy = self.agents.get("endy")
        if not endy:
            self.logger.error("Endy non disponibile")
            return leads[:20]  # Fallback: prendi i primi 20
        
        result = endy.execute({
            "leads": leads,
            "proposals": proposals
        })
        
        final_leads = result.get("final_leads", [])
        phase_duration = (datetime.now() - phase_start).total_seconds()
        
        phase_report = PhaseReport(
            phase_name="Final Selection",
            agent_name="Endy",
            description="Selezione finale dei lead ad altissima priorità",
            duration_seconds=phase_duration,
            input_count=len(leads),
            output_count=len(final_leads),
            success=True,
            notes=f"Selezionati {len(final_leads)} lead finali ad alta conversione"
        )
        self.phase_reports.append(phase_report)
        
        return final_leads
    
    def _execute_phase_report_generation(
        self,
        context: Dict[str, Any],
        strategy: Dict[str, Any],
        sectors: List[Sector],
        final_leads: List[Lead],
        proposals: List[Proposal]
    ) -> Report:
        """Fase 7: Generazione report (Gruppy)."""
        phase_start = datetime.now()
        self.logger.info("=== FASE 7: Report Generation (Gruppy) ===")
        
        gruppy = self.agents.get("gruppy")
        if not gruppy:
            self.logger.error("Gruppy non disponibile")
            return Report()
        
        result = gruppy.execute({
            "context": context,
            "strategy": strategy,
            "sectors": sectors,
            "final_leads": final_leads,
            "proposals": proposals,
            "phase_reports": self.phase_reports
        })
        
        report = result.get("report")
        phase_duration = (datetime.now() - phase_start).total_seconds()
        
        phase_report = PhaseReport(
            phase_name="Report Generation",
            agent_name="Gruppy",
            description="Generazione report finale e insight operativi",
            duration_seconds=phase_duration,
            input_count=len(final_leads),
            output_count=1,
            success=True,
            notes="Report completo generato con successo"
        )
        self.phase_reports.append(phase_report)
        
        return report
    
    def _validate_output(
        self, leads: List[Lead], proposals: List[Proposal], report: Report
    ) -> Dict[str, Any]:
        """Valida la qualità e completezza dell'output."""
        issues = []
        
        if not leads:
            issues.append("Nessun lead finale selezionato")
        
        if not proposals:
            issues.append("Nessuna proposta generata")
        
        if not report:
            issues.append("Report non generato")
        
        # Verifica coerenza tra lead e proposte
        lead_ids = {lead.id for lead in leads}
        proposal_lead_ids = {prop.lead_id for prop in proposals}
        
        missing_proposals = lead_ids - proposal_lead_ids
        if missing_proposals:
            issues.append(f"{len(missing_proposals)} lead senza proposta")
        
        # Verifica qualità dei lead
        leads_without_problems = [l for l in leads if not l.problems]
        if leads_without_problems:
            issues.append(f"{len(leads_without_problems)} lead senza problemi identificati")
        
        leads_without_budget = [l for l in leads if l.estimated_budget_min == 0]
        if leads_without_budget:
            issues.append(f"{len(leads_without_budget)} lead senza stima budget")
        
        return {
            "valid": len(issues) == 0,
            "issues": issues,
            "quality_score": max(0, 100 - len(issues) * 10)
        }
    
    def get_workflow_summary(self) -> Dict[str, Any]:
        """Restituisce un sommario del workflow eseguito."""
        total_time = sum(p.duration_seconds for p in self.phase_reports)
        
        return {
            "total_phases": len(self.phase_reports),
            "total_processing_time": total_time,
            "phases": [
                {
                    "phase": p.phase_name,
                    "agent": p.agent_name,
                    "duration": p.duration_seconds,
                    "success": p.success
                }
                for p in self.phase_reports
            ]
        }
