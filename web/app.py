"""
Web Interface per AI Lead Pool
Server Flask con WebSocket per comunicazione real-time con gli agenti.
VERSIONE AI - Usa Groq LLM per intelligenza reale!
"""
from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit
import logging
import sys
from pathlib import Path
from datetime import datetime
import json
from typing import Dict, Any, List
import threading

# Aggiungi path
sys.path.insert(0, str(Path(__file__).parent.parent))

from ai_lead_pool import (
    OrchyAgent, EphnaAgent, AnalyAgent, MonyAgent,
    SelezyAgent, PrevyAgent, EndyAgent, GruppyAgent
)
# NUOVI AGENT AI INTELLIGENTI
from ai_lead_pool.agents.smart_scraper import SmartScraperAgent
from ai_lead_pool.agents.smart_analyzer import SmartAnalyzerAgent
from ai_lead_pool.agents.smart_orchestrator import SmartOrchestrator
from ai_lead_pool.utils.llm_client import init_llm
from ai_lead_pool.utils import DataExporter
import os
from dotenv import load_dotenv

# Carica variabili ambiente dal file .env nella root del progetto
load_dotenv(Path(__file__).parent.parent / '.env')

# Configurazione Flask
app = Flask(__name__, static_folder='static', static_url_path='/static')
app.config['SECRET_KEY'] = 'ai-lead-pool-secret-key-2026'
socketio = SocketIO(app, cors_allowed_origins="*")

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("WebInterface")

# Stato globale
workflow_state = {
    "running": False,
    "current_phase": None,
    "agents_status": {},
    "results": {},
    "logs": []
}


class WebOrchyAgent(OrchyAgent):
    """Orchestratore esteso con notifiche WebSocket."""
    
    def __init__(self, socketio_instance):
        super().__init__()
        self.socketio = socketio_instance
    
    def _execute_phase_market_analysis(self, strategy):
        """Override con notifiche real-time."""
        self._emit_phase_start("market_analysis", "Ephna")
        result = super()._execute_phase_market_analysis(strategy)
        self._emit_phase_complete("market_analysis", "Ephna", {
            "sectors_count": len(result),
            "top_sector": result[0].name if result else None
        })
        return result
    
    def _execute_phase_opportunity_scanning(self, sectors, strategy):
        """Override con notifiche real-time."""
        self._emit_phase_start("opportunity_scanning", "Analy")
        result = super()._execute_phase_opportunity_scanning(sectors, strategy)
        self._emit_phase_complete("opportunity_scanning", "Analy", {
            "leads_found": len(result)
        })
        return result
    
    def _execute_phase_pricing_analysis(self, leads, sectors):
        """Override con notifiche real-time."""
        self._emit_phase_start("pricing_analysis", "Mony")
        result = super()._execute_phase_pricing_analysis(leads, sectors)
        total_value = sum(l.estimated_budget_max for l in result)
        self._emit_phase_complete("pricing_analysis", "Mony", {
            "leads_analyzed": len(result),
            "total_value": total_value
        })
        return result
    
    def _execute_phase_lead_qualification(self, leads):
        """Override con notifiche real-time."""
        self._emit_phase_start("lead_qualification", "Selezy")
        result = super()._execute_phase_lead_qualification(leads)
        self._emit_phase_complete("lead_qualification", "Selezy", {
            "qualified_count": len(result),
            "qualification_rate": len(result) / len(leads) * 100 if leads else 0
        })
        return result
    
    def _execute_phase_proposal_generation(self, leads):
        """Override con notifiche real-time."""
        self._emit_phase_start("proposal_generation", "Prevy")
        result = super()._execute_phase_proposal_generation(leads)
        self._emit_phase_complete("proposal_generation", "Prevy", {
            "proposals_generated": len(result)
        })
        return result
    
    def _execute_phase_final_selection(self, leads, proposals):
        """Override con notifiche real-time."""
        self._emit_phase_start("final_selection", "Endy")
        result = super()._execute_phase_final_selection(leads, proposals)
        self._emit_phase_complete("final_selection", "Endy", {
            "final_leads": len(result)
        })
        return result
    
    def _execute_phase_report_generation(self, context, strategy, sectors, final_leads, proposals):
        """Override con notifiche real-time."""
        self._emit_phase_start("report_generation", "Gruppy")
        result = super()._execute_phase_report_generation(
            context, strategy, sectors, final_leads, proposals
        )
        self._emit_phase_complete("report_generation", "Gruppy", {
            "report_generated": True
        })
        return result
    
    def _emit_phase_start(self, phase_name: str, agent_name: str):
        """Notifica inizio fase."""
        self.socketio.emit('phase_start', {
            'phase': phase_name,
            'agent': agent_name,
            'timestamp': datetime.now().isoformat()
        })
    
    def _emit_phase_complete(self, phase_name: str, agent_name: str, data: Dict[str, Any]):
        """Notifica completamento fase."""
        self.socketio.emit('phase_complete', {
            'phase': phase_name,
            'agent': agent_name,
            'data': data,
            'timestamp': datetime.now().isoformat()
        })


# Inizializza agenti
orchy = None
smart_orchestrator = None
smart_scraper = None
smart_analyzer = None

# API KEY GROQ - Carica da variabile d'ambiente
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")


def init_agents():
    """Inizializza il pool di agenti AI INTELLIGENTI."""
    global orchy, smart_orchestrator, smart_scraper, smart_analyzer
    
    # Inizializza LLM GROQ
    logger.info("🧠 Inizializzazione Groq LLM...")
    init_llm(GROQ_API_KEY)
    
    # CREA AGENT AI INTELLIGENTI
    logger.info("🤖 Creazione Smart Agent con AI...")
    smart_scraper = SmartScraperAgent(GROQ_API_KEY)
    smart_analyzer = SmartAnalyzerAgent(GROQ_API_KEY)
    smart_orchestrator = SmartOrchestrator(GROQ_API_KEY)
    
    # Registra agent nel orchestrator intelligente
    smart_orchestrator.register_agent(smart_scraper)
    smart_orchestrator.register_agent(smart_analyzer)
    
    # Mantieni anche orchy legacy per compatibilità
    orchy = WebOrchyAgent(socketio)
    orchy.register_agent("ephna", EphnaAgent())
    orchy.register_agent("mony", MonyAgent())
    orchy.register_agent("selezy", SelezyAgent())
    orchy.register_agent("prevy", PrevyAgent())
    orchy.register_agent("endy", EndyAgent())
    orchy.register_agent("gruppy", GruppyAgent())
    
    logger.info("✅ Sistema AI inizializzato con Groq LLM!")
    logger.info("   🕷️ SmartScraper - Ricerca intelligente")
    logger.info("   🔬 SmartAnalyzer - Analisi AI")
    logger.info("   🎯 SmartOrchestrator - Coordinamento AI")


# Routes
@app.route('/')
def index():
    """Homepage con dashboard."""
    return render_template('dashboard.html')


@app.route('/api/agents')
def get_agents():
    """Restituisce info su tutti gli agenti."""
    agents_info = [
        {
            "id": "smart_orchestrator",
            "name": "Smart Orchestrator",
            "role": "🎯 AI Coordinator",
            "description": "Coordinatore AI - Capisce richieste e orchestra gli agent",
            "icon": "🎯",
            "color": "#6366f1",
            "ai_powered": True
        },
        {
            "id": "smart_scraper",
            "name": "Smart Scraper",
            "role": "🧠 AI Web Researcher",
            "description": "PENSA e DECIDE cosa cercare - Trova lead intelligentemente",
            "icon": "🕷️",
            "color": "#ec4899",
            "ai_powered": True
        },
        {
            "id": "smart_analyzer",
            "name": "Smart Analyzer",
            "role": "🔬 AI Business Analyst",
            "description": "Analizza lead con AI - Valuta potenziale e priorità",
            "icon": "🔬",
            "color": "#8b5cf6",
            "ai_powered": True
        },
        {
            "id": "ephna",
            "name": "Ephna",
            "role": "Market Strategist",
            "description": "Analizza settori e identifica opportunità",
            "icon": "📊",
            "color": "#8b5cf6",
            "ai_powered": False
        },
        {
            "id": "mony",
            "name": "Mony",
            "role": "Pricing Analyst",
            "description": "Stima budget e potenziale economico",
            "icon": "💰",
            "color": "#10b981",
            "ai_powered": False
        },
        {
            "id": "selezy",
            "name": "Selezy",
            "role": "Lead Qualifier",
            "description": "Qualifica e filtra i lead migliori",
            "icon": "✅",
            "color": "#f59e0b",
            "ai_powered": False
        },
        {
            "id": "prevy",
            "name": "Prevy",
            "role": "Proposal Generator",
            "description": "Crea proposte commerciali personalizzate",
            "icon": "📝",
            "color": "#06b6d4",
            "ai_powered": False
        },
        {
            "id": "endy",
            "name": "Endy",
            "role": "Final Selector",
            "description": "Seleziona i lead ad altissima priorità",
            "icon": "🏆",
            "color": "#ef4444",
            "ai_powered": False
        },
        {
            "id": "gruppy",
            "name": "Gruppy",
            "role": "Report Manager",
            "description": "Genera report e insight operativi",
            "icon": "📄",
            "color": "#3b82f6",
            "ai_powered": False
        }
    ]
    return jsonify(agents_info)


@app.route('/api/status')
def get_status():
    """Restituisce lo stato corrente del workflow."""
    return jsonify(workflow_state)


@app.route('/api/limits')
def get_api_limits():
    """
    📊 STATO LIMITI API - Verifica uso gratuito
    
    Mostra quante richieste hai usato e quante ne rimangono
    per rimanere nel tier GRATUITO di ogni API.
    """
    try:
        from ai_lead_pool.utils.rate_limiter import get_rate_limiter
        limiter = get_rate_limiter()
        usage = limiter.get_usage()
        
        return jsonify({
            'success': True,
            'date': str(datetime.now().date()),
            'message': '🆓 Tutti i limiti sono per il tier GRATUITO',
            'limits': usage
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/ai/search', methods=['POST'])
def ai_smart_search():
    """
    🧠 RICERCA INTELLIGENTE CON AI
    L'agent PENSA e DECIDE autonomamente cosa cercare!
    
    POST /api/ai/search
    {
        "query": "restaurant",
        "location": "Brisbane",
        "country": "Australia",
        "max_results": 10
    }
    """
    data = request.get_json() or {}
    
    query = data.get('query', '')
    location = data.get('location', 'Brisbane')
    country = data.get('country', 'Australia')
    max_results = data.get('max_results', 10)
    
    logger.info(f"🧠 AI SMART SEARCH: {query} in {location}, {country}")
    
    if not smart_scraper:
        return jsonify({'error': 'SmartScraperAgent non inizializzato'}), 500
    
    try:
        # L'AI decide la strategia e cerca
        result = smart_scraper.execute({
            'query': query,
            'location': location,
            'country': country,
            'max_results': max_results
        })
        
        # Converti leads per JSON
        leads_data = []
        for lead in result.get('leads', []):
            leads_data.append({
                'id': lead.id,
                'company_name': lead.company_name,
                'sector': lead.sector,
                'address': lead.address,
                'city': lead.city,
                'phone': lead.phone,
                'website': lead.website,
                'priority': lead.priority.value,
                'notes': lead.notes,
                'problems': lead.problems
            })
        
        return jsonify({
            'success': True,
            'ai_powered': True,
            'query': query,
            'location': location,
            'country': country,
            'strategy': result.get('strategy_used', {}),
            'leads_count': len(leads_data),
            'leads': leads_data,
            'report': result.get('report').full_report_text if result.get('report') else None
        })
        
    except Exception as e:
        logger.error(f"Errore AI search: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@app.route('/api/ai/analyze', methods=['POST'])
def ai_analyze_leads():
    """
    🔬 ANALISI INTELLIGENTE DEI LEAD
    L'AI analizza i lead e fornisce raccomandazioni.
    """
    data = request.get_json() or {}
    
    # Questo richiederebbe lead esistenti - per ora usa smart search
    return jsonify({
        'message': 'Usa /api/ai/search per ricerca con analisi integrata'
    })


@app.route('/api/ai/ask', methods=['POST'])
def ai_ask():
    """
    💬 CHIEDI ALL'AI
    Fai una domanda libera all'orchestratore AI.
    
    POST /api/ai/ask
    {
        "question": "Quali settori sono più promettenti a Brisbane?"
    }
    """
    data = request.get_json() or {}
    question = data.get('question', '')
    
    if not question:
        return jsonify({'error': 'Domanda mancante'}), 400
    
    if not smart_orchestrator:
        return jsonify({'error': 'AI non inizializzata'}), 500
    
    try:
        answer = smart_orchestrator.ask(question)
        return jsonify({
            'success': True,
            'question': question,
            'answer': answer
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/scrape', methods=['POST'])
def live_scrape():
    """
    Endpoint per LIVE WEB SCRAPING (legacy - usa /api/ai/search invece).
    
    POST /api/scrape
    {
        "query": "restaurant",
        "location": "Brisbane CBD",
        "country": "Australia",
        "max_results": 15
    }
    """
    # Redirect a smart search
    return ai_smart_search()


# WebSocket Events
@socketio.on('connect')
def handle_connect():
    """Client connesso."""
    logger.info('Client connesso')
    emit('connected', {'message': 'Connesso al sistema AI Lead Pool'})


@socketio.on('disconnect')
def handle_disconnect():
    """Client disconnesso."""
    logger.info('Client disconnesso')


@socketio.on('start_workflow')
def handle_start_workflow(data):
    """Avvia il workflow di lead generation."""
    global workflow_state
    
    if workflow_state["running"]:
        emit('error', {'message': 'Workflow già in esecuzione'})
        return
    
    # Estrai parametri
    user_request = data.get('user_request', 'Trova aziende con bisogno di servizi web')
    target_area = data.get('target_area', 'Brisbane, Australia')
    target_sectors = data.get('target_sectors', [])
    max_leads = data.get('max_leads', 15)
    
    # Resetta stato
    workflow_state = {
        "running": True,
        "current_phase": "initializing",
        "agents_status": {},
        "results": {},
        "logs": []
    }
    
    # Notifica inizio
    emit('workflow_started', {
        'message': 'Workflow avviato - LIVE SCRAPING',
        'parameters': {
            'user_request': user_request,
            'target_area': target_area,
            'target_sectors': target_sectors,
            'max_leads': max_leads
        }
    })
    
    # Esegui in thread separato
    def run_workflow():
        try:
            # USA SmartScraperAgent con AI!
            if not smart_scraper:
                raise Exception("SmartScraperAgent non inizializzato")
            
            # Notifica inizio scraping
            socketio.emit('phase_start', {
                'phase': 'live_scraping',
                'agent': 'SmartScraper',
                'message': f'🧠 Avvio ricerca AI: {user_request} a {target_area}'
            })
            
            # Esegui scraping con AI
            result = smart_scraper.execute({
                'query': user_request,
                'location': target_area,
                'country': 'Australia',
                'max_results': max_leads
            })
            
            leads = result.get('leads', [])
            report = result.get('report')
            
            if not leads:
                raise Exception("Nessun risultato trovato dalla ricerca AI")
            
            # Notifica completamento scraping
            socketio.emit('phase_complete', {
                'phase': 'live_scraping',
                'agent': 'SmartScraper',
                'data': result.get('strategy_used', {})
            })
            
            # Export risultati
            csv_file = None
            json_file = None
            report_file = None
            
            try:
                exporter = DataExporter("web_output")
                csv_file = exporter.export_leads_to_csv(leads, "leads_brisbane.csv")
                json_file = exporter.export_leads_to_json(leads, "leads_brisbane.json")
                if report:
                    report_file = exporter.export_report_to_markdown(report, "report_brisbane.md")
            except Exception as export_err:
                logger.warning(f"Errore export: {export_err}")
            
            # Calcola valore totale
            total_value = sum(l.estimated_budget_max for l in leads)
            
            # Aggiorna stato finale
            workflow_state["running"] = False
            workflow_state["current_phase"] = "completed"
            workflow_state["results"] = {
                "success": True,
                "final_leads_count": len(leads),
                "proposals_count": len(leads),  # Ogni lead ha una proposta potenziale
                "total_value": total_value,
                "stats": result.get('stats', {}),
                "csv_file": csv_file,
                "json_file": json_file,
                "report_file": report_file
            }
            
            # Notifica completamento
            logger.info(f"📊 Invio risultati al frontend: {len(leads)} leads, €{total_value}")
            socketio.emit('workflow_completed', {
                'message': f'✅ Scraping completato! Trovate {len(leads)} aziende REALI',
                'results': workflow_state["results"],
                'leads': [l.to_dict() for l in leads]
            })
            
        except Exception as e:
            logger.error(f"Errore workflow: {e}")
            workflow_state["running"] = False
            workflow_state["current_phase"] = "error"
            socketio.emit('workflow_error', {
                'message': f'Errore: {str(e)}'
            })
    
    # Avvia thread
    thread = threading.Thread(target=run_workflow)
    thread.daemon = True
    thread.start()


@socketio.on('chat_message')
def handle_chat_message(data):
    """Gestisce messaggi chat."""
    message = data.get('message', '')
    logger.info(f"Chat message: {message}")
    
    # Echo back per ora
    emit('chat_response', {
        'agent': 'Orchy',
        'message': f'Messaggio ricevuto: {message}',
        'timestamp': datetime.now().isoformat()
    })


def main():
    """Avvia il server web."""
    init_agents()
    
    print("\n" + "="*70)
    print("  🌐 AI LEAD POOL - Web Interface")
    print("="*70)
    print("\n  Server in ascolto su: http://localhost:5000")
    print("\n  Apri il browser e vai su http://localhost:5000")
    print("\n  Premi CTRL+C per fermare il server\n")
    print("="*70 + "\n")
    
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)


if __name__ == '__main__':
    main()
