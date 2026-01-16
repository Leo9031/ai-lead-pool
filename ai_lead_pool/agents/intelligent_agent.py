"""
Base Agent Intelligente con capacità LLM.
Gli agent che ereditano da questa classe possono PENSARE e DECIDERE.
"""
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from datetime import datetime
import logging
import json

from ..utils.llm_client import get_llm_client, LLMClient, LLMResponse


class IntelligentAgent(ABC):
    """
    Classe base per Agent AI veramente intelligenti.
    Integra LLM per ragionamento, decisioni e autonomia.
    """
    
    def __init__(
        self,
        name: str,
        role: str,
        personality: str,
        capabilities: List[str],
        api_key: Optional[str] = None
    ):
        """
        Inizializza un agent intelligente.
        
        Args:
            name: Nome dell'agent
            role: Ruolo/specializzazione
            personality: Descrizione personalità per il system prompt
            capabilities: Lista di capacità dell'agent
            api_key: Chiave API Groq (opzionale)
        """
        self.name = name
        self.role = role
        self.personality = personality
        self.capabilities = capabilities
        self.logger = logging.getLogger(f"AI.{name}")
        
        # Client LLM per l'intelligenza
        self.llm = get_llm_client(api_key)
        
        # System prompt che definisce l'identità dell'agent
        self.system_prompt = self._build_system_prompt()
        
        # Memoria di lavoro
        self.memory: List[Dict[str, Any]] = []
        self.max_memory = 20
        
        # Stats
        self.tasks_completed = 0
        self.decisions_made = 0
        self.total_tokens_used = 0
        
        self.logger.info(f"🤖 Agent {name} inizializzato - LLM: {'✅' if self.llm.is_available() else '❌'}")
    
    def _build_system_prompt(self) -> str:
        """Costruisce il system prompt per l'agent."""
        capabilities_str = "\n".join([f"- {cap}" for cap in self.capabilities])
        
        return f"""Sei {self.name}, un agent AI specializzato.

RUOLO: {self.role}

PERSONALITÀ:
{self.personality}

LE TUE CAPACITÀ:
{capabilities_str}

ISTRUZIONI:
1. Sei autonomo e devi prendere decisioni intelligenti
2. Analizza sempre i dati prima di agire
3. Spiega il tuo ragionamento
4. Se non sei sicuro, chiedi chiarimenti
5. Prioritizza l'efficacia e la qualità
6. Rispondi sempre in italiano

Agisci come un professionista esperto nel tuo campo."""

    def think(self, prompt: str, temperature: float = 0.7) -> str:
        """
        Fa pensare l'agent su un problema.
        
        Args:
            prompt: Il problema/domanda da considerare
            temperature: Creatività (0-1)
            
        Returns:
            Il pensiero dell'agent
        """
        self.logger.debug(f"🧠 Pensando: {prompt[:100]}...")
        
        response = self.llm.think(
            prompt=prompt,
            system_prompt=self.system_prompt,
            temperature=temperature
        )
        
        if response.success:
            self.total_tokens_used += response.tokens_used
            self._add_to_memory("thought", prompt, response.content)
            return response.content
        else:
            self.logger.warning(f"⚠️ Fallback a logica base: {response.error}")
            return self._fallback_think(prompt)
    
    def decide(self, situation: str, options: List[str]) -> Dict[str, Any]:
        """
        Prende una decisione tra opzioni.
        
        Args:
            situation: Descrizione situazione
            options: Opzioni disponibili
            
        Returns:
            Decisione con ragionamento
        """
        self.logger.info(f"🎯 Decisione richiesta: {situation[:50]}...")
        
        result = self.llm.decide(situation, options, f"Agente: {self.name}, Ruolo: {self.role}")
        
        self.decisions_made += 1
        self._add_to_memory("decision", situation, result)
        
        return result
    
    def analyze_data(self, data: Any, question: str) -> str:
        """
        Analizza dati con intelligenza.
        
        Args:
            data: Dati da analizzare
            question: Domanda specifica
            
        Returns:
            Analisi dell'agent
        """
        self.logger.debug(f"📊 Analizzando dati per: {question}")
        
        response = self.llm.analyze(data, question, f"Agent {self.name} - {self.role}")
        
        if response.success:
            self.total_tokens_used += response.tokens_used
            return response.content
        else:
            return self._fallback_analyze(data, question)
    
    def plan(self, goal: str, constraints: List[str] = None) -> List[Dict[str, Any]]:
        """
        Crea un piano per raggiungere un obiettivo.
        
        Args:
            goal: Obiettivo da raggiungere
            constraints: Vincoli da rispettare
            
        Returns:
            Lista di step del piano
        """
        constraints_str = "\n".join([f"- {c}" for c in (constraints or [])])
        
        prompt = f"""Crea un piano dettagliato per raggiungere questo obiettivo.

OBIETTIVO: {goal}

{f'VINCOLI:{chr(10)}{constraints_str}' if constraints else ''}

Rispondi con una lista JSON di step:
[
    {{"step": 1, "azione": "...", "output_atteso": "...", "priorita": "alta/media/bassa"}},
    ...
]"""

        response = self.think(prompt, temperature=0.3)
        
        try:
            start = response.find("[")
            end = response.rfind("]") + 1
            if start >= 0 and end > start:
                return json.loads(response[start:end])
        except:
            pass
        
        return [{"step": 1, "azione": goal, "output_atteso": "Completamento", "priorita": "alta"}]
    
    def reflect(self, action: str, result: Any) -> str:
        """
        Riflette su un'azione e il suo risultato per migliorare.
        
        Args:
            action: Azione eseguita
            result: Risultato ottenuto
            
        Returns:
            Riflessione e lezioni apprese
        """
        prompt = f"""Rifletti su questa azione e il suo risultato.

AZIONE ESEGUITA: {action}

RISULTATO: {json.dumps(result, default=str, ensure_ascii=False) if not isinstance(result, str) else result}

Rispondi con:
1. Cosa ha funzionato bene?
2. Cosa poteva essere fatto meglio?
3. Lezioni apprese per il futuro"""

        return self.think(prompt, temperature=0.5)
    
    def _add_to_memory(self, type: str, input: str, output: Any):
        """Aggiunge un'interazione alla memoria."""
        self.memory.append({
            "type": type,
            "input": input[:500],  # Tronca per risparmiare memoria
            "output": str(output)[:500],
            "timestamp": datetime.now().isoformat()
        })
        
        # Mantieni solo gli ultimi N elementi
        if len(self.memory) > self.max_memory:
            self.memory = self.memory[-self.max_memory:]
    
    def get_memory_summary(self) -> str:
        """Restituisce un riassunto della memoria recente."""
        if not self.memory:
            return "Nessuna memoria recente."
        
        summary = []
        for m in self.memory[-5:]:
            summary.append(f"[{m['type']}] {m['input'][:50]}... -> {m['output'][:50]}...")
        
        return "\n".join(summary)
    
    @abstractmethod
    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Esegue il task principale dell'agent.
        Deve essere implementato dalle sottoclassi.
        """
        pass
    
    def _fallback_think(self, prompt: str) -> str:
        """Fallback quando LLM non è disponibile."""
        return f"[Modalità base] Elaboro: {prompt[:100]}..."
    
    def _fallback_analyze(self, data: Any, question: str) -> str:
        """Fallback per analisi senza LLM."""
        return f"[Modalità base] Dati ricevuti: {type(data).__name__}, Domanda: {question}"
    
    def get_stats(self) -> Dict[str, Any]:
        """Restituisce statistiche dell'agent."""
        return {
            "name": self.name,
            "role": self.role,
            "tasks_completed": self.tasks_completed,
            "decisions_made": self.decisions_made,
            "tokens_used": self.total_tokens_used,
            "memory_size": len(self.memory),
            "llm_available": self.llm.is_available()
        }
    
    def __str__(self) -> str:
        return f"🤖 {self.name} ({self.role}) - LLM: {'✅' if self.llm.is_available() else '❌'}"
