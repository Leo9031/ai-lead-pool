"""
Script principale per eseguire il sistema di lead generation.
"""
import logging
import sys
from pathlib import Path

# Aggiungi il path del progetto
sys.path.insert(0, str(Path(__file__).parent))

from ai_lead_pool import (
    OrchyAgent, EphnaAgent, AnalyAgent, MonyAgent,
    SelezyAgent, PrevyAgent, EndyAgent, GruppyAgent
)
from ai_lead_pool.utils import DataExporter, clean_output_dir
from ai_lead_pool.config import OUTPUT_CONFIG


def setup_logging():
    """Configura il logging."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('ai_lead_pool.log', encoding='utf-8')
        ]
    )


def create_agent_pool():
    """Crea e configura tutti gli agenti."""
    
    # Crea orchestratore
    orchy = OrchyAgent()
    
    # Crea agenti operativi
    ephna = EphnaAgent()
    analy = AnalyAgent()
    mony = MonyAgent()
    selezy = SelezyAgent()
    prevy = PrevyAgent()
    endy = EndyAgent()
    gruppy = GruppyAgent()
    
    # Registra agenti nell'orchestratore
    orchy.register_agent("ephna", ephna)
    orchy.register_agent("analy", analy)
    orchy.register_agent("mony", mony)
    orchy.register_agent("selezy", selezy)
    orchy.register_agent("prevy", prevy)
    orchy.register_agent("endy", endy)
    orchy.register_agent("gruppy", gruppy)
    
    return orchy


def run_lead_generation(
    user_request: str,
    target_area: str = "Italia",
    target_sectors: list = None,
    max_leads: int = 20,
    clean_previous: bool = True
):
    """
    Esegue il processo completo di lead generation.
    
    Args:
        user_request: Richiesta dell'utente
        target_area: Area geografica target
        target_sectors: Lista di settori da analizzare (opzionale)
        max_leads: Numero massimo di lead finali
        clean_previous: Se True, pulisce gli output precedenti
    
    Returns:
        dict con risultati
    """
    
    print("\n" + "="*80)
    print("  🤖 AI LEAD POOL - Sistema di Lead Generation Collaborativo")
    print("="*80 + "\n")
    
    # Setup logging
    setup_logging()
    logger = logging.getLogger("Main")
    
    # Pulisci output directory se richiesto
    if clean_previous:
        output_dir = OUTPUT_CONFIG["output_dir"]
        logger.info(f"Pulizia directory output: {output_dir}")
        clean_output_dir(output_dir)
    
    # Crea pool di agenti
    logger.info("Inizializzazione pool di agenti...")
    orchy = create_agent_pool()
    
    # Prepara contesto
    context = {
        "user_request": user_request,
        "target_area": target_area,
        "target_sectors": target_sectors or [],
        "max_leads": max_leads
    }
    
    # Esegui workflow
    logger.info("Avvio workflow di lead generation...")
    print("\n🚀 Avvio processo di analisi e selezione lead...\n")
    
    result = orchy.execute(context)
    
    if not result.get("success"):
        logger.error(f"Errore durante l'esecuzione: {result.get('error')}")
        print(f"\n❌ Errore: {result.get('error')}\n")
        return result
    
    # Estrai risultati
    final_leads = result["final_leads"]
    proposals = result["proposals"]
    report = result["report"]
    
    logger.info(f"Processo completato: {len(final_leads)} lead finali, {len(proposals)} proposte")
    
    # Export dati
    logger.info("Export risultati...")
    print("\n📤 Export risultati in corso...\n")
    
    exporter = DataExporter(OUTPUT_CONFIG["output_dir"])
    
    # Export lead in CSV e JSON
    csv_file = exporter.export_leads_to_csv(
        final_leads, 
        OUTPUT_CONFIG["leads_file"]
    )
    json_file = exporter.export_leads_to_json(final_leads, "leads_qualificati.json")
    
    # Export proposte
    proposal_files = exporter.export_proposals_to_files(
        proposals,
        OUTPUT_CONFIG["proposals_dir"]
    )
    
    # Export report
    report_file = exporter.export_report_to_markdown(
        report,
        OUTPUT_CONFIG["report_file"]
    )
    
    # Crea file riepilogo
    summary_file = exporter.create_summary_file(final_leads, proposals, report)
    
    # Stampa sommario
    print("\n" + "="*80)
    print("  ✅ PROCESSO COMPLETATO CON SUCCESSO")
    print("="*80 + "\n")
    
    print(f"📊 STATISTICHE:")
    print(f"   • Lead finali selezionati: {len(final_leads)}")
    print(f"   • Proposte commerciali: {len(proposals)}")
    print(f"   • Valore totale stimato: €{sum(l.estimated_budget_max for l in final_leads):,}")
    print(f"   • Tempo totale: {result['total_processing_time']:.1f} secondi")
    
    print(f"\n📁 FILE GENERATI:")
    print(f"   • Lead CSV: {csv_file}")
    print(f"   • Lead JSON: {json_file}")
    print(f"   • Proposte: {len(proposal_files)} file in {OUTPUT_CONFIG['proposals_dir']}/")
    print(f"   • Report: {report_file}")
    print(f"   • Riepilogo: {summary_file}")
    
    print(f"\n💡 PROSSIMI PASSI:")
    print(f"   1. Leggi '{summary_file}' per istruzioni dettagliate")
    print(f"   2. Apri '{csv_file}' per vedere tutti i lead")
    print(f"   3. Inizia a contattare i lead CRITICAL (priorità massima)")
    
    print("\n" + "="*80 + "\n")
    
    return result


def main():
    """Funzione principale."""
    
    # Esempio di utilizzo
    user_request = """
    Trova aziende in Italia che potrebbero avere bisogno di un nuovo sito web
    o di rifare quello esistente. Concentrati su settori con alto potenziale
    di conversione e budget disponibile.
    """
    
    result = run_lead_generation(
        user_request=user_request,
        target_area="Italia",
        target_sectors=[],  # Vuoto = usa tutti i settori di default
        max_leads=20,
        clean_previous=True
    )
    
    return result


if __name__ == "__main__":
    main()
