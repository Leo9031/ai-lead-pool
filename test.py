"""
Test suite per verificare il funzionamento del sistema.
"""
import sys
from pathlib import Path

# Aggiungi path
sys.path.insert(0, str(Path(__file__).parent))

from ai_lead_pool.models import Lead, Sector, Proposal, Report
from ai_lead_pool.models.lead import WebsiteStatus, LeadPriority
from ai_lead_pool.models.sector import DemandLevel, CompetitionLevel, MarginLevel
from ai_lead_pool.agents import (
    EphnaAgent, AnalyAgent, MonyAgent, SelezyAgent,
    PrevyAgent, EndyAgent, GruppyAgent
)


def test_models():
    """Test dei modelli dati."""
    print("\n🧪 Test Modelli...")
    
    # Test Lead
    lead = Lead(
        id="test-1",
        company_name="Test Ristorante",
        sector="Ristorazione",
        city="Milano"
    )
    lead.problems = ["Nessun sito web", "Zero presenza online"]
    lead.economic_potential = 8
    lead.conversion_score = 85
    lead.urgency_score = 90
    
    assert lead.calculate_total_score() > 0, "Score calculation failed"
    print("  ✓ Lead model OK")
    
    # Test Sector
    sector = Sector(
        id="test-sector",
        name="Test Sector",
        demand_level=DemandLevel.HIGH,
        competition_level=CompetitionLevel.MEDIUM,
        margin_level=MarginLevel.HIGH
    )
    score = sector.calculate_opportunity_score()
    assert score > 0, "Sector scoring failed"
    print("  ✓ Sector model OK")
    
    # Test Proposal
    proposal = Proposal(
        id="test-proposal",
        lead_id=lead.id,
        company_name=lead.company_name
    )
    proposal.subject_line = "Test Subject"
    proposal.opening_hook = "Test Hook"
    proposal.generate_full_text()
    assert len(proposal.full_text) > 0, "Proposal generation failed"
    print("  ✓ Proposal model OK")
    
    print("✅ Modelli: PASS\n")


def test_ephna_agent():
    """Test agente Ephna."""
    print("🧪 Test Ephna (Market Strategist)...")
    
    ephna = EphnaAgent()
    result = ephna.execute({
        "target_area": "Italia",
        "target_sectors": ["Ristorazione", "Hotel e B&B"]
    })
    
    assert "sectors" in result, "Ephna: sectors not in result"
    assert len(result["sectors"]) > 0, "Ephna: no sectors returned"
    assert result["sectors"][0].opportunity_score > 0, "Ephna: invalid score"
    
    print(f"  ✓ Analizzati {len(result['sectors'])} settori")
    print(f"  ✓ Top settore: {result['sectors'][0].name} (score: {result['sectors'][0].opportunity_score})")
    print("✅ Ephna: PASS\n")


def test_analy_agent():
    """Test agente Analy."""
    print("🧪 Test Analy (Opportunity Scanner)...")
    
    # Prima crea settori con Ephna
    ephna = EphnaAgent()
    ephna_result = ephna.execute({
        "target_area": "Italia",
        "target_sectors": ["Ristorazione"]
    })
    
    analy = AnalyAgent()
    result = analy.execute({
        "sectors": ephna_result["sectors"],
        "target_area": "Italia"
    })
    
    assert "leads" in result, "Analy: leads not in result"
    assert len(result["leads"]) > 0, "Analy: no leads returned"
    assert len(result["leads"][0].problems) > 0, "Analy: no problems identified"
    
    print(f"  ✓ Identificati {len(result['leads'])} lead")
    print(f"  ✓ Primo lead: {result['leads'][0].company_name}")
    print("✅ Analy: PASS\n")


def test_mony_agent():
    """Test agente Mony."""
    print("🧪 Test Mony (Pricing Analyst)...")
    
    # Setup
    ephna = EphnaAgent()
    ephna_result = ephna.execute({"target_area": "Italia", "target_sectors": ["Ristorazione"]})
    
    analy = AnalyAgent()
    analy_result = analy.execute({"sectors": ephna_result["sectors"], "target_area": "Italia"})
    
    # Test Mony
    mony = MonyAgent()
    result = mony.execute({
        "leads": analy_result["leads"],
        "sectors": ephna_result["sectors"]
    })
    
    assert "leads" in result, "Mony: leads not in result"
    assert result["leads"][0].estimated_budget_min > 0, "Mony: invalid budget"
    assert result["leads"][0].economic_potential > 0, "Mony: invalid potential"
    
    print(f"  ✓ Analisi economica per {len(result['leads'])} lead")
    print(f"  ✓ Budget esempio: €{result['leads'][0].estimated_budget_min:,} - €{result['leads'][0].estimated_budget_max:,}")
    print("✅ Mony: PASS\n")


def test_selezy_agent():
    """Test agente Selezy."""
    print("🧪 Test Selezy (Lead Qualifier)...")
    
    # Setup completo
    ephna = EphnaAgent()
    ephna_result = ephna.execute({"target_area": "Italia", "target_sectors": ["Ristorazione"]})
    
    analy = AnalyAgent()
    analy_result = analy.execute({"sectors": ephna_result["sectors"], "target_area": "Italia"})
    
    mony = MonyAgent()
    mony_result = mony.execute({"leads": analy_result["leads"], "sectors": ephna_result["sectors"]})
    
    # Test Selezy
    selezy = SelezyAgent()
    result = selezy.execute({"leads": mony_result["leads"]})
    
    assert "qualified_leads" in result, "Selezy: qualified_leads not in result"
    assert len(result["qualified_leads"]) > 0, "Selezy: no qualified leads"
    assert result["qualified_leads"][0].qualified, "Selezy: lead not marked as qualified"
    
    print(f"  ✓ Qualificati {len(result['qualified_leads'])} lead")
    print(f"  ✓ Tasso qualificazione: {result['qualification_summary']['qualification_rate']:.1f}%")
    print("✅ Selezy: PASS\n")


def test_full_workflow():
    """Test del workflow completo (versione ridotta)."""
    print("🧪 Test Workflow Completo...")
    
    print("  → Ephna: analisi settori...")
    ephna = EphnaAgent()
    sectors = ephna.execute({"target_area": "Italia", "target_sectors": ["Ristorazione"]})["sectors"]
    
    print("  → Analy: scansione opportunità...")
    analy = AnalyAgent()
    leads = analy.execute({"sectors": sectors, "target_area": "Italia"})["leads"]
    
    print("  → Mony: analisi pricing...")
    mony = MonyAgent()
    leads = mony.execute({"leads": leads, "sectors": sectors})["leads"]
    
    print("  → Selezy: qualificazione...")
    selezy = SelezyAgent()
    qualified_leads = selezy.execute({"leads": leads})["qualified_leads"]
    
    print("  → Prevy: generazione proposte...")
    prevy = PrevyAgent()
    proposals = prevy.execute({"leads": qualified_leads[:5]})["proposals"]
    
    print("  → Endy: selezione finale...")
    endy = EndyAgent()
    final_leads = endy.execute({"leads": qualified_leads, "max_leads": 3})["final_leads"]
    
    assert len(final_leads) > 0, "Workflow: no final leads"
    assert len(proposals) > 0, "Workflow: no proposals"
    
    print(f"\n  ✓ Workflow completato:")
    print(f"    • Settori analizzati: {len(sectors)}")
    print(f"    • Lead iniziali: {len(leads)}")
    print(f"    • Lead qualificati: {len(qualified_leads)}")
    print(f"    • Proposte: {len(proposals)}")
    print(f"    • Lead finali: {len(final_leads)}")
    
    print("\n✅ Workflow Completo: PASS\n")


def run_all_tests():
    """Esegue tutti i test."""
    print("\n" + "="*80)
    print("  🧪 AI LEAD POOL - Test Suite")
    print("="*80)
    
    try:
        test_models()
        test_ephna_agent()
        test_analy_agent()
        test_mony_agent()
        test_selezy_agent()
        test_full_workflow()
        
        print("="*80)
        print("  ✅ TUTTI I TEST SUPERATI")
        print("="*80 + "\n")
        
        return True
        
    except AssertionError as e:
        print(f"\n❌ TEST FALLITO: {e}\n")
        return False
    except Exception as e:
        print(f"\n❌ ERRORE: {e}\n")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
