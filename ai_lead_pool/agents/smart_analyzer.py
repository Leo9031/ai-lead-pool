"""
🔬 Smart Analyzer Agent - Analizza lead con intelligenza artificiale.
Valuta il potenziale di ogni lead e decide le priorità.
"""
import json
from typing import Dict, Any, List, Optional
from datetime import datetime
import logging

from .intelligent_agent import IntelligentAgent
from ..models.lead import Lead, LeadPriority, WebsiteStatus


class SmartAnalyzerAgent(IntelligentAgent):
    """
    Agent intelligente per l'analisi dei lead.
    
    CAPACITÀ:
    - Analizza il potenziale di conversione
    - Stima il budget del cliente
    - Identifica problemi e opportunità
    - Suggerisce approcci di vendita personalizzati
    """
    
    def __init__(self, api_key: Optional[str] = None):
        super().__init__(
            name="SmartAnalyzer",
            role="Analista Business Intelligence",
            personality="""Sono un analista esperto con background in vendite B2B e marketing digitale.
            
Il mio obiettivo è valutare ogni lead per determinare:
- Quanto è probabile che comprino
- Quanto possono spendere
- Quali sono i loro pain point
- Come approcciarli nel modo migliore

Uso dati, intuizione e pattern recognition per dare valutazioni accurate.
Non sovrastimo mai - preferisco essere realistico.""",
            capabilities=[
                "Valutare il potenziale di conversione di un lead",
                "Stimare il budget disponibile dell'azienda",
                "Identificare pain point specifici",
                "Suggerire angoli di vendita personalizzati",
                "Classificare i lead per urgenza",
                "Analizzare trend di settore"
            ],
            api_key=api_key
        )
        
        self.logger = logging.getLogger("AI.SmartAnalyzer")
    
    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analizza una lista di lead e fornisce valutazioni dettagliate.
        """
        leads = context.get("leads", [])
        deep_analysis = context.get("deep_analysis", False)
        
        self.logger.info(f"🔬 Analisi di {len(leads)} lead...")
        
        if not leads:
            return {
                "status": "success",
                "analyzed_leads": [],
                "summary": "Nessun lead da analizzare"
            }
        
        analyzed = []
        for lead in leads:
            if deep_analysis:
                analysis = self._deep_analyze_lead(lead)
            else:
                analysis = self._quick_analyze_lead(lead)
            analyzed.append(analysis)
        
        # Genera sommario AI
        summary = self._generate_analysis_summary(analyzed)
        
        self.tasks_completed += 1
        
        return {
            "status": "success",
            "analyzed_leads": analyzed,
            "summary": summary,
            "top_opportunities": self._identify_top_opportunities(analyzed)
        }
    
    def _quick_analyze_lead(self, lead: Lead) -> Dict[str, Any]:
        """Analisi rapida di un lead."""
        
        # Calcola score base
        conversion_score = self._calculate_conversion_score(lead)
        urgency_score = self._calculate_urgency_score(lead)
        
        return {
            "lead": lead,
            "conversion_score": conversion_score,
            "urgency_score": urgency_score,
            "total_score": int((conversion_score * 0.6) + (urgency_score * 0.4)),
            "quick_assessment": self._get_quick_assessment(lead, conversion_score)
        }
    
    def _deep_analyze_lead(self, lead: Lead) -> Dict[str, Any]:
        """Analisi approfondita con AI di un lead."""
        
        lead_data = {
            "nome": lead.company_name,
            "settore": lead.sector,
            "città": lead.city,
            "ha_sito": lead.website is not None,
            "sito": lead.website,
            "telefono": lead.phone is not None,
            "problemi_identificati": lead.problems[:5],
            "priorita_attuale": lead.priority.value
        }
        
        prompt = f"""Analizza questo lead in modo approfondito.

DATI LEAD:
{json.dumps(lead_data, indent=2, ensure_ascii=False)}

Fornisci un'analisi completa in JSON:
{{
    "conversion_probability": 0-100,
    "estimated_budget_eur": {{"min": X, "max": Y}},
    "pain_points": ["problema1", "problema2"],
    "selling_angles": ["angolo1", "angolo2"],
    "urgency_level": "immediata|alta|media|bassa",
    "best_approach": "come contattarli",
    "red_flags": ["eventuali segnali negativi"],
    "overall_assessment": "valutazione in 2-3 frasi"
}}"""

        response = self.think(prompt, temperature=0.3)
        
        try:
            start = response.find("{")
            end = response.rfind("}") + 1
            if start >= 0 and end > start:
                ai_analysis = json.loads(response[start:end])
                
                return {
                    "lead": lead,
                    "ai_analysis": ai_analysis,
                    "conversion_score": ai_analysis.get("conversion_probability", 50),
                    "urgency_score": self._urgency_to_score(ai_analysis.get("urgency_level", "media")),
                    "total_score": ai_analysis.get("conversion_probability", 50),
                    "deep_analysis": True
                }
        except:
            pass
        
        # Fallback
        return self._quick_analyze_lead(lead)
    
    def _calculate_conversion_score(self, lead: Lead) -> int:
        """Calcola score di conversione base."""
        score = 50  # Base
        
        # Senza sito = grande opportunità
        if not lead.website:
            score += 30
        elif lead.website_analysis.status in [WebsiteStatus.OUTDATED, WebsiteStatus.NOT_RESPONSIVE]:
            score += 20
        elif lead.website_analysis.status == WebsiteStatus.NO_SSL:
            score += 10
        
        # Ha telefono = contattabile
        if lead.phone:
            score += 10
        
        # Problemi identificati = opportunità
        score += min(len(lead.problems) * 5, 20)
        
        return min(score, 100)
    
    def _calculate_urgency_score(self, lead: Lead) -> int:
        """Calcola score di urgenza."""
        score = 30  # Base
        
        if lead.priority == LeadPriority.CRITICAL:
            score += 50
        elif lead.priority == LeadPriority.HIGH:
            score += 30
        elif lead.priority == LeadPriority.MEDIUM:
            score += 15
        
        # Senza sito è urgente
        if not lead.website:
            score += 20
        
        return min(score, 100)
    
    def _urgency_to_score(self, urgency: str) -> int:
        """Converte livello urgenza in score."""
        mapping = {
            "immediata": 100,
            "alta": 75,
            "media": 50,
            "bassa": 25
        }
        return mapping.get(urgency.lower(), 50)
    
    def _get_quick_assessment(self, lead: Lead, score: int) -> str:
        """Valutazione rapida testuale."""
        if score >= 80:
            return f"🔥 ALTA PRIORITÀ - {lead.company_name} è un'ottima opportunità"
        elif score >= 60:
            return f"✅ BUONA OPPORTUNITÀ - {lead.company_name} merita attenzione"
        elif score >= 40:
            return f"🤔 DA VALUTARE - {lead.company_name} potrebbe essere interessante"
        else:
            return f"⬇️ BASSA PRIORITÀ - {lead.company_name} è secondario"
    
    def _identify_top_opportunities(self, analyzed: List[Dict]) -> List[Dict]:
        """Identifica le migliori opportunità."""
        sorted_leads = sorted(analyzed, key=lambda x: x.get("total_score", 0), reverse=True)
        return sorted_leads[:5]
    
    def _generate_analysis_summary(self, analyzed: List[Dict]) -> str:
        """Genera sommario dell'analisi con AI."""
        
        if not analyzed:
            return "Nessun lead analizzato."
        
        scores = [a.get("total_score", 0) for a in analyzed]
        avg_score = sum(scores) / len(scores)
        high_potential = sum(1 for s in scores if s >= 70)
        
        prompt = f"""Sintetizza questi risultati di analisi lead.

STATISTICHE:
- Lead analizzati: {len(analyzed)}
- Score medio: {avg_score:.1f}/100
- Lead ad alto potenziale (>70): {high_potential}
- Score più alto: {max(scores)}
- Score più basso: {min(scores)}

Scrivi un sommario executive di 2-3 frasi che evidenzi le opportunità principali."""

        return self.think(prompt, temperature=0.5)
    
    def analyze_single(self, lead: Lead, deep: bool = False) -> Dict[str, Any]:
        """Analizza un singolo lead."""
        if deep:
            return self._deep_analyze_lead(lead)
        return self._quick_analyze_lead(lead)
