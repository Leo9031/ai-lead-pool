"""
Classe base per tutti gli agenti AI.
"""
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from datetime import datetime
import logging


class BaseAgent(ABC):
    """Classe base astratta per tutti gli agenti."""
    
    def __init__(self, name: str, role: str, description: str):
        """
        Inizializza un agente.
        
        Args:
            name: Nome dell'agente
            role: Ruolo dell'agente
            description: Descrizione delle responsabilità
        """
        self.name = name
        self.role = role
        self.description = description
        self.logger = logging.getLogger(f"Agent.{name}")
        
        # Tracking esecuzione
        self.tasks_completed = 0
        self.last_execution_time = None
        self.total_processing_time = 0.0
        
    @abstractmethod
    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Esegue il task principale dell'agente.
        
        Args:
            context: Contesto di esecuzione con dati di input
            
        Returns:
            Dizionario con i risultati dell'esecuzione
        """
        pass
    
    def log_start(self, task_description: str):
        """Log inizio task."""
        self.logger.info(f"[{self.name}] Avvio: {task_description}")
        self.last_execution_time = datetime.now()
    
    def log_complete(self, result_summary: str):
        """Log completamento task."""
        if self.last_execution_time:
            duration = (datetime.now() - self.last_execution_time).total_seconds()
            self.total_processing_time += duration
            self.logger.info(f"[{self.name}] Completato in {duration:.2f}s: {result_summary}")
        
        self.tasks_completed += 1
    
    def log_error(self, error_message: str):
        """Log errore."""
        self.logger.error(f"[{self.name}] Errore: {error_message}")
    
    def get_stats(self) -> Dict[str, Any]:
        """Restituisce statistiche sull'agente."""
        return {
            "name": self.name,
            "role": self.role,
            "tasks_completed": self.tasks_completed,
            "total_processing_time": self.total_processing_time
        }
    
    def __str__(self) -> str:
        return f"{self.name} ({self.role})"
