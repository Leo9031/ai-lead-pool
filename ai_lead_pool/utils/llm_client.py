"""
Client LLM per gli Agent AI - Integrazione Groq.
Permette agli agent di pensare, ragionare e decidere autonomamente.
INCLUDE RATE LIMITING per rimanere nel tier GRATUITO!
"""
import os
import json
import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass

from .rate_limiter import check_limit, record_usage, get_remaining

try:
    from groq import Groq
    GROQ_AVAILABLE = True
except ImportError:
    GROQ_AVAILABLE = False
    Groq = None

logger = logging.getLogger("LLM.Client")


@dataclass
class LLMResponse:
    """Risposta dal modello LLM."""
    content: str
    model: str
    tokens_used: int
    success: bool
    error: Optional[str] = None
    

class LLMClient:
    """
    Client per comunicare con Groq LLM.
    Fornisce intelligenza artificiale agli agent.
    """
    
    # Modelli disponibili su Groq (gratuiti)
    MODELS = {
        "fast": "llama-3.1-8b-instant",      # Velocissimo, buono per task semplici
        "balanced": "llama-3.3-70b-versatile", # Bilanciato, ottimo per analisi
        "smart": "llama-3.3-70b-specdec",    # Più intelligente, per decisioni complesse
        "mixtral": "mixtral-8x7b-32768",     # Alternativa Mixtral
    }
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Inizializza il client LLM.
        
        Args:
            api_key: Chiave API Groq (opzionale, può essere da env)
        """
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        self.client = None
        self.default_model = self.MODELS["balanced"]
        
        if not GROQ_AVAILABLE:
            logger.warning("⚠️ Libreria 'groq' non installata. Esegui: pip install groq")
            return
            
        if not self.api_key:
            logger.warning("⚠️ GROQ_API_KEY non configurata")
            return
            
        try:
            self.client = Groq(api_key=self.api_key)
            logger.info("✅ Groq LLM Client inizializzato")
        except Exception as e:
            logger.error(f"❌ Errore inizializzazione Groq: {e}")
    
    def is_available(self) -> bool:
        """Verifica se il client LLM è disponibile."""
        return self.client is not None
    
    def think(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        model: str = "balanced",
        temperature: float = 0.7,
        max_tokens: int = 2048
    ) -> LLMResponse:
        """
        Fa "pensare" l'LLM - metodo principale per ragionamento.
        
        Args:
            prompt: La domanda o task per l'AI
            system_prompt: Istruzioni di sistema (personalità agent)
            model: Quale modello usare (fast/balanced/smart)
            temperature: Creatività (0=deterministic, 1=creative)
            max_tokens: Lunghezza massima risposta
            
        Returns:
            LLMResponse con il pensiero dell'AI
        """
        if not self.is_available():
            return LLMResponse(
                content="",
                model="none",
                tokens_used=0,
                success=False,
                error="LLM non disponibile"
            )
        
        # 🔒 CHECK RATE LIMIT - Rimani GRATIS!
        if not check_limit("groq"):
            remaining = get_remaining("groq")
            logger.warning(f"⚠️ Limite Groq raggiunto! Rimanenti: {remaining}")
            return LLMResponse(
                content="",
                model="none",
                tokens_used=0,
                success=False,
                error=f"Limite giornaliero Groq raggiunto. Riprova domani!"
            )
        
        model_name = self.MODELS.get(model, self.default_model)
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        try:
            response = self.client.chat.completions.create(
                model=model_name,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            # 📊 Registra uso
            record_usage("groq")
            
            content = response.choices[0].message.content
            tokens = response.usage.total_tokens if response.usage else 0
            
            logger.debug(f"🧠 LLM Response ({tokens} tokens): {content[:100]}...")
            
            return LLMResponse(
                content=content,
                model=model_name,
                tokens_used=tokens,
                success=True
            )
            
        except Exception as e:
            logger.error(f"❌ Errore LLM: {e}")
            return LLMResponse(
                content="",
                model=model_name,
                tokens_used=0,
                success=False,
                error=str(e)
            )
    
    def analyze(self, data: Any, question: str, context: str = "") -> LLMResponse:
        """
        Analizza dati e risponde a una domanda specifica.
        
        Args:
            data: Dati da analizzare (verranno convertiti in JSON)
            question: Domanda sui dati
            context: Contesto aggiuntivo
            
        Returns:
            LLMResponse con l'analisi
        """
        data_str = json.dumps(data, indent=2, default=str, ensure_ascii=False) if not isinstance(data, str) else data
        
        prompt = f"""Analizza questi dati e rispondi alla domanda.

DATI:
{data_str}

{f'CONTESTO: {context}' if context else ''}

DOMANDA: {question}

Fornisci un'analisi dettagliata e concreta."""

        return self.think(prompt, model="balanced", temperature=0.3)
    
    def decide(
        self,
        situation: str,
        options: List[str],
        criteria: str = ""
    ) -> Dict[str, Any]:
        """
        Prende una decisione tra opzioni disponibili.
        
        Args:
            situation: Descrizione della situazione
            options: Lista di opzioni possibili
            criteria: Criteri per la decisione
            
        Returns:
            Dizionario con decisione e ragionamento
        """
        options_str = "\n".join([f"{i+1}. {opt}" for i, opt in enumerate(options)])
        
        prompt = f"""Devi prendere una decisione.

SITUAZIONE:
{situation}

OPZIONI DISPONIBILI:
{options_str}

{f'CRITERI: {criteria}' if criteria else ''}

Rispondi SOLO in questo formato JSON:
{{
    "decisione": <numero opzione scelta>,
    "opzione_scelta": "<testo opzione>",
    "ragionamento": "<perché hai scelto questa opzione>",
    "confidenza": <0-100>
}}"""

        response = self.think(prompt, model="smart", temperature=0.2)
        
        if not response.success:
            return {"error": response.error, "decisione": 1}
        
        try:
            # Estrai JSON dalla risposta
            content = response.content
            start = content.find("{")
            end = content.rfind("}") + 1
            if start >= 0 and end > start:
                return json.loads(content[start:end])
        except:
            pass
        
        return {"decisione": 1, "ragionamento": response.content}
    
    def generate_structured(
        self,
        prompt: str,
        output_schema: Dict[str, str],
        system_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Genera output strutturato secondo uno schema.
        
        Args:
            prompt: Istruzioni per la generazione
            output_schema: Schema JSON atteso
            system_prompt: Istruzioni di sistema
            
        Returns:
            Dizionario con dati strutturati
        """
        schema_str = json.dumps(output_schema, indent=2, ensure_ascii=False)
        
        full_prompt = f"""{prompt}

IMPORTANTE: Rispondi SOLO con un JSON valido che segue questo schema:
{schema_str}

Non aggiungere altro testo, solo il JSON."""

        response = self.think(full_prompt, system_prompt, model="balanced", temperature=0.2)
        
        if not response.success:
            return {"error": response.error}
        
        try:
            content = response.content
            start = content.find("{")
            end = content.rfind("}") + 1
            if start >= 0 and end > start:
                return json.loads(content[start:end])
        except Exception as e:
            return {"error": str(e), "raw": response.content}
        
        return {"raw": response.content}


# Istanza globale con la chiave API
_global_client: Optional[LLMClient] = None

def get_llm_client(api_key: Optional[str] = None) -> LLMClient:
    """Ottiene l'istanza globale del client LLM."""
    global _global_client
    
    if _global_client is None or api_key:
        _global_client = LLMClient(api_key)
    
    return _global_client


def init_llm(api_key: str):
    """Inizializza il client LLM globale con la chiave API."""
    global _global_client
    _global_client = LLMClient(api_key)
    return _global_client
