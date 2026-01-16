"""
Prevy - Proposal Generator Agent
Genera proposte commerciali personalizzate.
"""
from typing import Any, Dict, List
import uuid

from .base_agent import BaseAgent
from ..models import Lead, Proposal
from ..models.proposal import PricingOption


class PrevyAgent(BaseAgent):
    """
    Prevy - Proposal Generator
    
    Responsabilità:
    - Creare proposte commerciali personalizzate
    - Adattare tono, benefici e argomentazioni
    - Evidenziare problema + soluzione + valore economico
    """
    
    def __init__(self):
        super().__init__(
            name="Prevy",
            role="Proposal Generator",
            description="Genera proposte commerciali personalizzate per ogni lead"
        )
    
    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Genera proposte per i lead qualificati.
        
        Args:
            context: {
                "leads": List[Lead]
            }
        
        Returns:
            {
                "proposals": List[Proposal]
            }
        """
        self.log_start("Generazione proposte commerciali")
        
        leads = context.get("leads", [])[:50]  # Max 50 proposte
        
        proposals = []
        for lead in leads:
            proposal = self._generate_proposal(lead)
            proposals.append(proposal)
            lead.selected_for_proposal = True
        
        self.log_complete(f"{len(proposals)} proposte generate")
        
        return {
            "proposals": proposals
        }
    
    def _generate_proposal(self, lead: Lead) -> Proposal:
        """Genera una proposta personalizzata per un lead."""
        
        proposal = Proposal(
            id=str(uuid.uuid4()),
            lead_id=lead.id,
            company_name=lead.company_name,
            sector=lead.sector,
            main_problem=lead.get_main_problem(),
            problems_list=lead.problems[:5]
        )
        
        # Determina tono in base al settore
        proposal.tone = self._determine_tone(lead.sector)
        
        # Genera subject line
        proposal.subject_line = self._generate_subject_line(lead)
        
        # Genera hook di apertura
        proposal.opening_hook = self._generate_opening_hook(lead, proposal.tone)
        
        # Problem statement
        proposal.problem_statement = self._generate_problem_statement(lead)
        
        # Soluzione
        proposal.solution_description = self._generate_solution(lead)
        
        # Benefici
        proposal.benefits = self._generate_benefits(lead)
        
        # Social proof
        proposal.social_proof = self._generate_social_proof(lead.sector)
        
        # Opzioni di prezzo
        proposal.pricing_options = self._generate_pricing_options(lead)
        
        # Call to action
        proposal.call_to_action = self._generate_cta(lead)
        
        # Elemento di urgenza
        proposal.urgency_element = self._generate_urgency(lead)
        
        # Genera testo completo
        proposal.generate_full_text()
        proposal.generate_email_version()
        
        return proposal
    
    def _determine_tone(self, sector: str) -> str:
        """Determina il tono appropriato per il settore."""
        formal_sectors = ["studio", "professionale", "medic", "clinica"]
        
        for keyword in formal_sectors:
            if keyword in sector.lower():
                return "formale"
        
        return "professionale"
    
    def _generate_subject_line(self, lead: Lead) -> str:
        """Genera l'oggetto della proposta."""
        subjects = [
            f"Opportunità di crescita online per {lead.company_name}",
            f"Come {lead.company_name} può attrarre più clienti dal web",
            f"Proposta personalizzata per {lead.company_name}",
            f"Il vostro nuovo sito web professionale - {lead.company_name}"
        ]
        
        if "nessun sito" in lead.get_main_problem().lower():
            return f"La vostra presenza online manca - Proposta per {lead.company_name}"
        
        return subjects[hash(lead.id) % len(subjects)]
    
    def _generate_opening_hook(self, lead: Lead, tone: str = "professionale") -> str:
        """Genera l'hook di apertura."""
        
        if tone == "formale":
            return f"Gentile {lead.company_name},\n\nabbiamo analizzato la vostra presenza digitale e identificato significative opportunità di miglioramento che potrebbero incrementare sensibilmente la vostra acquisizione di nuovi clienti."
        else:
            return f"Buongiorno,\n\nci siamo imbattuti nella vostra attività e abbiamo notato alcune opportunità concrete per aiutarvi ad attirare più clienti attraverso il web."
    
    def _generate_problem_statement(self, lead: Lead) -> str:
        """Genera la descrizione del problema."""
        
        main_problem = lead.get_main_problem()
        
        statements = {
            "nessun sito": f"Attualmente {lead.company_name} non dispone di un sito web, il che significa perdere quotidianamente potenziali clienti che cercano i vostri servizi online. In un mercato sempre più digitale, la mancanza di una presenza web professionale equivale a essere invisibili per la maggior parte dei consumatori.",
            
            "obsoleto": f"Il vostro sito web attuale presenta una serie di criticità che danneggiano la vostra immagine professionale e allontanano potenziali clienti. Un design obsoleto e una tecnologia datata trasmettono un messaggio negativo sulla vostra attività.",
            
            "non responsive": f"Il vostro sito web non è ottimizzato per smartphone e tablet. Considerando che oltre il 70% degli utenti naviga da mobile, questo significa perdere la maggior parte dei potenziali clienti che vi cercano.",
            
            "SEO": f"Il vostro sito web è praticamente invisibile sui motori di ricerca. Quando potenziali clienti cercano i vostri servizi su Google, sono i vostri concorrenti ad apparire, non voi."
        }
        
        for key, statement in statements.items():
            if key in main_problem.lower():
                return statement
        
        return f"Abbiamo identificato diverse aree di miglioramento nella vostra presenza digitale che stanno limitando la vostra crescita."
    
    def _generate_solution(self, lead: Lead) -> str:
        """Genera la descrizione della soluzione."""
        
        if "nessun sito" in lead.get_main_problem().lower():
            return f"Vi proponiamo la creazione di un sito web professionale e moderno, ottimizzato per convertire i visitatori in clienti. Un sito responsive, veloce, sicuro e progettato specificamente per il settore {lead.sector.lower()}, che vi permetterà di competere efficacemente online e di essere trovati facilmente dai vostri potenziali clienti."
        else:
            return f"Vi proponiamo un rifacimento completo del vostro sito web, con tecnologie moderne, design responsive e ottimizzazione SEO. Il nuovo sito sarà progettato per massimizzare le conversioni, migliorare la vostra immagine professionale e posizionarvi efficacemente sui motori di ricerca."
    
    def _generate_benefits(self, lead: Lead) -> List[str]:
        """Genera la lista di benefici."""
        
        benefits = [
            f"Maggiore visibilità: essere trovati facilmente da chi cerca {lead.sector.lower()} a {lead.city}",
            "Acquisizione automatica di nuovi clienti 24/7, anche quando siete chiusi",
            "Immagine professionale e credibile che ispira fiducia",
            "Vantaggio competitivo rispetto ai concorrenti senza presenza digitale",
            "ROI misurabile: ogni euro investito genera clienti reali",
            "Gestione autonoma dei contenuti senza necessità di programmatori",
            "Ottimizzazione per mobile: raggiungi i clienti ovunque siano",
            "Integrazione con Google Maps e strumenti di prenotazione online"
        ]
        
        # Seleziona i 5-6 più rilevanti
        return benefits[:6]
    
    def _generate_social_proof(self, sector: str) -> str:
        """Genera elemento di social proof."""
        
        return f"Abbiamo già aiutato oltre 150 aziende nel settore {sector.lower()} a incrementare la loro presenza online con risultati misurabili: in media, i nostri clienti registrano un aumento del 40% nelle richieste di contatto nei primi 6 mesi."
    
    def _generate_pricing_options(self, lead: Lead) -> List[PricingOption]:
        """Genera le opzioni di prezzo."""
        
        options = []
        
        # Opzione Base
        base_price = lead.estimated_budget_min
        options.append(PricingOption(
            name="Soluzione Base",
            description="Perfetta per iniziare con una presenza professionale",
            price=base_price,
            features=[
                "Sito web responsive (5-6 pagine)",
                "Design moderno e professionale",
                "Ottimizzazione SEO di base",
                "Certificato SSL incluso",
                "Form di contatto",
                "Integrazione Google Maps",
                "1 anno di hosting incluso"
            ],
            recommended=False
        ))
        
        # Opzione Professional (consigliata)
        pro_price = int((lead.estimated_budget_min + lead.estimated_budget_max) / 2)
        options.append(PricingOption(
            name="Soluzione Professional",
            description="La soluzione più completa per massimizzare i risultati",
            price=pro_price,
            features=[
                "Tutto della Soluzione Base, più:",
                "10-12 pagine con contenuti ottimizzati",
                "Blog integrato per SEO",
                "Sistema di prenotazione/preventivi online",
                "Galleria foto professionale",
                "Integrazione social media",
                "Google Analytics e tracking",
                "3 mesi di supporto prioritario",
                "Training per gestione autonoma"
            ],
            recommended=True
        ))
        
        # Opzione Premium
        premium_price = lead.estimated_budget_max
        options.append(PricingOption(
            name="Soluzione Premium",
            description="Per chi vuole il massimo: funzionalità avanzate e strategia completa",
            price=premium_price,
            features=[
                "Tutto della Soluzione Professional, più:",
                "E-commerce o funzionalità custom",
                "Strategia SEO avanzata",
                "Campagna Google Ads iniziale (budget pubblicitario escluso)",
                "Copywriting professionale",
                "Shooting fotografico professionale",
                "Area riservata clienti",
                "6 mesi di supporto e manutenzione",
                "Report mensili e ottimizzazioni continue"
            ],
            recommended=False
        ))
        
        return options
    
    def _generate_cta(self, lead: Lead) -> str:
        """Genera la call to action."""
        
        return f"""Per procedere o per ricevere maggiori informazioni:

1. **Chiamateci** al vostro numero: {lead.phone or '[inserire numero]'}
2. **Rispondete a questa email** con la vostra disponibilità per una chiamata
3. **Fissiamo un incontro** (anche online) per discutere nel dettaglio il progetto

Saremo lieti di rispondere a tutte le vostre domande e di personalizzare ulteriormente la proposta in base alle vostre specifiche esigenze."""
    
    def _generate_urgency(self, lead: Lead) -> str:
        """Genera l'elemento di urgenza."""
        
        urgencies = [
            "Offerta valida fino a fine mese: sconto del 15% se confermate entro 10 giorni.",
            "I primi 5 clienti che confermano entro questo mese ricevono un pacchetto fotografie professionali in omaggio (valore €500).",
            "Ogni giorno senza un sito web efficace significa potenziali clienti persi a favore dei concorrenti."
        ]
        
        return urgencies[hash(lead.id) % len(urgencies)]
