"""
🔒 Rate Limiter - Mantiene tutto GRATIS!
Limita le richieste per rimanere nei tier gratuiti delle API.
"""
import json
import os
from datetime import datetime, date
from pathlib import Path
from typing import Dict, Optional
import logging

logger = logging.getLogger("RateLimiter")


class RateLimiter:
    """
    Gestisce i limiti delle API per rimanere nel tier GRATUITO.
    
    LIMITI GRATUITI:
    - Google Places API: 200 richieste/giorno
    - Groq LLM: 30 richieste/minuto, 14,400/giorno (generoso!)
    - DuckDuckGo: ~100 richieste/ora (non ufficiale)
    """
    
    # Limiti GRATUITI per API
    LIMITS = {
        "google_places": {
            "daily": 200,          # 200/giorno GRATIS
            "description": "Google Places API - 200 req/giorno gratis"
        },
        "groq": {
            "daily": 14400,        # Groq è molto generoso
            "per_minute": 30,
            "description": "Groq LLM - 30 req/min, ~14k/giorno gratis"
        },
        "duckduckgo": {
            "daily": 500,          # Limite conservativo
            "per_hour": 50,
            "description": "DuckDuckGo - ~50 req/ora (non ufficiale)"
        },
        "web_scraping": {
            "daily": 1000,         # Limite per scraping generico
            "per_minute": 10,
            "description": "Web scraping generico"
        }
    }
    
    def __init__(self, storage_path: Optional[str] = None):
        """
        Inizializza il rate limiter.
        
        Args:
            storage_path: Path per salvare i contatori (default: nella cartella progetto)
        """
        if storage_path:
            self.storage_path = Path(storage_path)
        else:
            self.storage_path = Path(__file__).parent.parent.parent / "rate_limits.json"
        
        self.counters: Dict[str, Dict] = {}
        self._load_counters()
    
    def _load_counters(self):
        """Carica i contatori da file."""
        if self.storage_path.exists():
            try:
                with open(self.storage_path, 'r') as f:
                    data = json.load(f)
                    
                # Verifica se è un nuovo giorno
                saved_date = data.get("date", "")
                today = str(date.today())
                
                if saved_date != today:
                    # Nuovo giorno - resetta contatori giornalieri
                    logger.info("🔄 Nuovo giorno - Reset contatori giornalieri")
                    self.counters = {"date": today}
                else:
                    self.counters = data
                    
            except Exception as e:
                logger.error(f"Errore caricamento rate limits: {e}")
                self.counters = {"date": str(date.today())}
        else:
            self.counters = {"date": str(date.today())}
    
    def _save_counters(self):
        """Salva i contatori su file."""
        try:
            self.counters["date"] = str(date.today())
            with open(self.storage_path, 'w') as f:
                json.dump(self.counters, f, indent=2)
        except Exception as e:
            logger.error(f"Errore salvataggio rate limits: {e}")
    
    def can_make_request(self, api_name: str) -> bool:
        """
        Verifica se è possibile fare una richiesta.
        
        Args:
            api_name: Nome dell'API (google_places, groq, duckduckgo, web_scraping)
            
        Returns:
            True se la richiesta è permessa
        """
        if api_name not in self.LIMITS:
            return True  # API non limitata
        
        limit_config = self.LIMITS[api_name]
        daily_limit = limit_config.get("daily", float('inf'))
        
        # Controlla limite giornaliero
        current_count = self.counters.get(api_name, {}).get("daily", 0)
        
        if current_count >= daily_limit:
            logger.warning(f"⚠️ LIMITE RAGGIUNTO: {api_name} - {current_count}/{daily_limit} richieste oggi")
            return False
        
        return True
    
    def record_request(self, api_name: str, count: int = 1):
        """
        Registra una richiesta effettuata.
        
        Args:
            api_name: Nome dell'API
            count: Numero di richieste da registrare
        """
        if api_name not in self.counters:
            self.counters[api_name] = {"daily": 0, "last_minute": 0, "minute_start": datetime.now().isoformat()}
        
        self.counters[api_name]["daily"] = self.counters[api_name].get("daily", 0) + count
        self._save_counters()
        
        # Log uso
        limit = self.LIMITS.get(api_name, {}).get("daily", "∞")
        current = self.counters[api_name]["daily"]
        remaining = limit - current if isinstance(limit, int) else "∞"
        
        logger.debug(f"📊 {api_name}: {current}/{limit} - Rimanenti: {remaining}")
    
    def get_usage(self, api_name: str = None) -> Dict:
        """
        Ottiene statistiche di utilizzo.
        
        Args:
            api_name: Nome API specifica o None per tutte
            
        Returns:
            Dizionario con statistiche
        """
        if api_name:
            limit = self.LIMITS.get(api_name, {}).get("daily", "∞")
            used = self.counters.get(api_name, {}).get("daily", 0)
            return {
                "api": api_name,
                "used": used,
                "limit": limit,
                "remaining": limit - used if isinstance(limit, int) else "∞",
                "percentage": round(used / limit * 100, 1) if isinstance(limit, int) and limit > 0 else 0
            }
        
        # Tutte le API
        usage = {}
        for api in self.LIMITS:
            usage[api] = self.get_usage(api)
        return usage
    
    def get_remaining(self, api_name: str) -> int:
        """Ottiene richieste rimanenti per un'API."""
        limit = self.LIMITS.get(api_name, {}).get("daily", float('inf'))
        used = self.counters.get(api_name, {}).get("daily", 0)
        return max(0, limit - used) if isinstance(limit, int) else float('inf')
    
    def reset_daily(self, api_name: str = None):
        """Resetta i contatori giornalieri (manuale)."""
        if api_name:
            if api_name in self.counters:
                self.counters[api_name]["daily"] = 0
        else:
            for api in self.counters:
                if isinstance(self.counters[api], dict):
                    self.counters[api]["daily"] = 0
        
        self._save_counters()
        logger.info(f"🔄 Contatori resettati: {api_name or 'tutti'}")
    
    def print_status(self):
        """Stampa lo stato attuale dei limiti."""
        print("\n" + "=" * 50)
        print("📊 STATO LIMITI API (Tier Gratuito)")
        print("=" * 50)
        
        for api_name, config in self.LIMITS.items():
            usage = self.get_usage(api_name)
            bar_length = 20
            filled = int(bar_length * usage["percentage"] / 100)
            bar = "█" * filled + "░" * (bar_length - filled)
            
            status = "✅" if usage["percentage"] < 80 else "⚠️" if usage["percentage"] < 100 else "❌"
            
            print(f"\n{status} {api_name.upper()}")
            print(f"   [{bar}] {usage['percentage']}%")
            print(f"   Usate: {usage['used']} / {usage['limit']}")
            print(f"   Rimanenti: {usage['remaining']}")
        
        print("\n" + "=" * 50)


# Istanza globale
_rate_limiter: Optional[RateLimiter] = None


def get_rate_limiter() -> RateLimiter:
    """Ottiene l'istanza globale del rate limiter."""
    global _rate_limiter
    if _rate_limiter is None:
        _rate_limiter = RateLimiter()
    return _rate_limiter


def check_limit(api_name: str) -> bool:
    """Verifica se è possibile fare una richiesta."""
    return get_rate_limiter().can_make_request(api_name)


def record_usage(api_name: str, count: int = 1):
    """Registra l'uso di un'API."""
    get_rate_limiter().record_request(api_name, count)


def get_remaining(api_name: str) -> int:
    """Ottiene richieste rimanenti."""
    return get_rate_limiter().get_remaining(api_name)
