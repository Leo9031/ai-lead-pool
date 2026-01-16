"""
🎯 Smart Orchestrator - Il cervello centrale che coordina tutti gli agent.
Decide QUALI agent usare, QUANDO e COME farli collaborare.
"""
import json
from typing import Dict, Any, List, Optional, Type
from datetime import datetime
import logging

from .intelligent_agent import IntelligentAgent
from ..utils.llm_client import get_llm_client


class SmartOrchestrator(IntelligentAgent):
    """
    L'orchestratore intelligente - il "capo" di tutti gli agent.
    
    CAPACITÀ:
    - Capisce cosa vuole l'utente
    - Decide quali agent usare
    - Coordina il lavoro tra agent
    - Sintetizza i risultati finali
    """
    
    def __init__(self, api_key: Optional[str] = None):
        super().__init__(
            name="Orchestrator",
            role="Coordinatore Centrale AI",
            personality="""Sono il coordinatore centrale del sistema multi-agent.
            
Il mio lavoro è capire le richieste degli utenti e orchestrare gli agent specializzati.
Sono strategico, efficiente e so delegare i task all'agent giusto.

Prendo decisioni rapide ma ponderate. So quando un task richiede più agent
che collaborano e quando basta un singolo specialista.

Valuto sempre il risultato finale e mi assicuro che sia di alta qualità.""",
            capabilities=[
                "Interpretare richieste in linguaggio naturale",
                "Selezionare gli agent più adatti per ogni task",
                "Coordinare workflow multi-agent",
                "Sintetizzare risultati da più fonti",
                "Monitorare la qualità del lavoro",
                "Adattare la strategia in base ai risultati"
            ],
            api_key=api_key
        )
        
        # Registry degli agent disponibili
        self.agents: Dict[str, IntelligentAgent] = {}
        self.workflows: List[Dict] = []
        self.logger = logging.getLogger("AI.Orchestrator")
    
    def register_agent(self, agent: IntelligentAgent):
        """Registra un agent nel sistema."""
        self.agents[agent.name.lower()] = agent
        self.logger.info(f"✅ Agent registrato: {agent.name} ({agent.role})")
    
    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Esegue un workflow intelligente basato sulla richiesta.
        
        Il processo:
        1. Capisce cosa vuole l'utente
        2. Decide quali agent usare
        3. Coordina l'esecuzione
        4. Sintetizza i risultati
        """
        request = context.get("request", context.get("query", ""))
        self.logger.info(f"🎯 Nuova richiesta: {request[:100]}...")
        
        # FASE 1: Capisce la richiesta
        understanding = self._understand_request(request, context)
        self.logger.info(f"📋 Compreso: {understanding.get('tipo_task', 'unknown')}")
        
        # FASE 2: Pianifica quali agent usare
        plan = self._plan_execution(understanding, context)
        self.logger.info(f"🗺️ Piano: {[s['agent'] for s in plan.get('steps', [])]}")
        
        # FASE 3: Esegue il piano
        results = self._execute_plan(plan, context)
        
        # FASE 4: Sintetizza i risultati
        final_result = self._synthesize_results(results, understanding)
        
        self.tasks_completed += 1
        
        return final_result
    
    def _understand_request(self, request: str, context: Dict) -> Dict[str, Any]:
        """L'AI capisce cosa vuole l'utente."""
        
        available_agents = [
            f"- {name}: {agent.role}" 
            for name, agent in self.agents.items()
        ]
        
        prompt = f"""Analizza questa richiesta utente e determina cosa vuole.

RICHIESTA: {request}

CONTESTO AGGIUNTIVO:
{json.dumps(context, indent=2, ensure_ascii=False, default=str)}

AGENT DISPONIBILI:
{chr(10).join(available_agents) if available_agents else '- Nessun agent specializzato registrato'}

Rispondi in JSON:
{{
    "tipo_task": "search|analysis|report|workflow|unknown",
    "obiettivo_principale": "cosa vuole ottenere l'utente",
    "parametri_estratti": {{}},
    "agent_suggeriti": ["nome_agent1", "nome_agent2"],
    "complessita": "semplice|media|complessa",
    "chiarimenti_necessari": []
}}"""

        response = self.think(prompt, temperature=0.3)
        
        try:
            start = response.find("{")
            end = response.rfind("}") + 1
            if start >= 0 and end > start:
                return json.loads(response[start:end])
        except:
            pass
        
        # Fallback
        return {
            "tipo_task": "search",
            "obiettivo_principale": request,
            "parametri_estratti": context,
            "agent_suggeriti": list(self.agents.keys())[:1],
            "complessita": "semplice"
        }
    
    def _plan_execution(self, understanding: Dict, context: Dict) -> Dict[str, Any]:
        """Pianifica quali agent usare e in che ordine."""
        
        suggested_agents = understanding.get("agent_suggeriti", [])
        complexity = understanding.get("complessita", "semplice")
        
        prompt = f"""Pianifica l'esecuzione di questo task.

OBIETTIVO: {understanding.get('obiettivo_principale', '')}
TIPO: {understanding.get('tipo_task', '')}
COMPLESSITÀ: {complexity}
AGENT SUGGERITI: {suggested_agents}
AGENT DISPONIBILI: {list(self.agents.keys())}

Crea un piano di esecuzione.
Rispondi in JSON:
{{
    "steps": [
        {{"step": 1, "agent": "nome_agent", "task": "descrizione task", "dipende_da": []}},
        ...
    ],
    "strategia": "descrizione strategia",
    "risultato_atteso": "cosa ci aspettiamo"
}}"""

        response = self.think(prompt, temperature=0.3)
        
        try:
            start = response.find("{")
            end = response.rfind("}") + 1
            if start >= 0 and end > start:
                plan = json.loads(response[start:end])
                
                # Assicura che gli step usino agent esistenti
                valid_steps = []
                for step in plan.get("steps", []):
                    agent_name = step.get("agent", "").lower()
                    if agent_name in self.agents:
                        valid_steps.append(step)
                    elif self.agents:  # Usa il primo agent disponibile
                        step["agent"] = list(self.agents.keys())[0]
                        valid_steps.append(step)
                
                if valid_steps:
                    plan["steps"] = valid_steps
                    return plan
        except:
            pass
        
        # Fallback: usa il primo agent disponibile
        if self.agents:
            first_agent = list(self.agents.keys())[0]
            return {
                "steps": [{"step": 1, "agent": first_agent, "task": understanding.get("obiettivo_principale", ""), "dipende_da": []}],
                "strategia": "Esecuzione diretta",
                "risultato_atteso": "Risultati dalla ricerca"
            }
        
        return {"steps": [], "strategia": "Nessun agent disponibile", "risultato_atteso": "Nessuno"}
    
    def _execute_plan(self, plan: Dict, context: Dict) -> List[Dict[str, Any]]:
        """Esegue il piano step by step."""
        results = []
        step_outputs = {}  # Per passare risultati tra step
        
        for step in plan.get("steps", []):
            agent_name = step.get("agent", "").lower()
            task = step.get("task", "")
            step_num = step.get("step", 0)
            
            self.logger.info(f"⚙️ Step {step_num}: {agent_name} - {task[:50]}...")
            
            if agent_name not in self.agents:
                self.logger.warning(f"⚠️ Agent {agent_name} non trovato, skip")
                continue
            
            agent = self.agents[agent_name]
            
            # Prepara contesto per l'agent
            agent_context = {**context}
            agent_context["task"] = task
            agent_context["previous_results"] = step_outputs
            
            try:
                result = agent.execute(agent_context)
                step_outputs[step_num] = result
                results.append({
                    "step": step_num,
                    "agent": agent_name,
                    "task": task,
                    "result": result,
                    "success": result.get("status") == "success" if isinstance(result, dict) else True
                })
                
                self.logger.info(f"✅ Step {step_num} completato")
                
            except Exception as e:
                self.logger.error(f"❌ Errore step {step_num}: {e}")
                results.append({
                    "step": step_num,
                    "agent": agent_name,
                    "error": str(e),
                    "success": False
                })
        
        return results
    
    def _synthesize_results(self, results: List[Dict], understanding: Dict) -> Dict[str, Any]:
        """Sintetizza tutti i risultati in un output finale."""
        
        if not results:
            return {
                "status": "error",
                "message": "Nessun risultato prodotto",
                "leads": [],
                "report": None
            }
        
        # Raccogli tutti i lead
        all_leads = []
        all_reports = []
        
        for r in results:
            if r.get("success") and "result" in r:
                res = r["result"]
                if isinstance(res, dict):
                    if "leads" in res:
                        all_leads.extend(res["leads"])
                    if "report" in res:
                        all_reports.append(res["report"])
        
        # L'AI sintetizza
        prompt = f"""Sintetizza i risultati di questo workflow.

OBIETTIVO ORIGINALE: {understanding.get('obiettivo_principale', '')}

RISULTATI OTTENUTI:
- Lead trovati: {len(all_leads)}
- Report generati: {len(all_reports)}
- Step completati: {sum(1 for r in results if r.get('success'))} / {len(results)}

Scrivi un breve sommario dei risultati (2-3 frasi)."""

        summary = self.think(prompt, temperature=0.5)
        
        return {
            "status": "success",
            "leads": all_leads,
            "reports": all_reports,
            "summary": summary,
            "workflow_stats": {
                "total_steps": len(results),
                "successful_steps": sum(1 for r in results if r.get("success")),
                "total_leads": len(all_leads),
                "agents_used": list(set(r.get("agent") for r in results if r.get("agent")))
            }
        }
    
    def ask(self, question: str) -> str:
        """
        Metodo semplice per fare domande all'orchestratore.
        Utile per interazioni veloci.
        """
        return self.think(question)
    
    def get_available_agents(self) -> List[Dict[str, str]]:
        """Restituisce info sugli agent disponibili."""
        return [
            {
                "name": agent.name,
                "role": agent.role,
                "capabilities": agent.capabilities
            }
            for agent in self.agents.values()
        ]
