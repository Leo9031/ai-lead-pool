"""
Utilità per export e gestione dei dati.
"""
import csv
import json
import os
from typing import List
from datetime import datetime

from ..models import Lead, Proposal, Report


class DataExporter:
    """Gestisce l'export dei dati in vari formati."""
    
    def __init__(self, output_dir: str = "output"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def export_leads_to_csv(self, leads: List[Lead], filename: str = "leads.csv") -> str:
        """Esporta i lead in formato CSV."""
        filepath = os.path.join(self.output_dir, filename)
        
        if not leads:
            return filepath
        
        # Converti lead in dizionari
        leads_data = [lead.to_dict() for lead in leads]
        
        # Scrivi CSV
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            if leads_data:
                writer = csv.DictWriter(f, fieldnames=leads_data[0].keys())
                writer.writeheader()
                writer.writerows(leads_data)
        
        return filepath
    
    def export_leads_to_json(self, leads: List[Lead], filename: str = "leads.json") -> str:
        """Esporta i lead in formato JSON."""
        filepath = os.path.join(self.output_dir, filename)
        
        leads_data = [lead.to_dict() for lead in leads]
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(leads_data, f, ensure_ascii=False, indent=2)
        
        return filepath
    
    def export_proposals_to_files(self, proposals: List[Proposal], subdir: str = "proposte") -> List[str]:
        """Esporta ogni proposta in un file separato."""
        proposals_dir = os.path.join(self.output_dir, subdir)
        os.makedirs(proposals_dir, exist_ok=True)
        
        filepaths = []
        
        for i, proposal in enumerate(proposals, 1):
            # Nome file sicuro
            safe_name = "".join(c for c in proposal.company_name if c.isalnum() or c in (' ', '-', '_'))
            safe_name = safe_name.replace(' ', '_')
            filename = f"{i:02d}_{safe_name}.md"
            filepath = os.path.join(proposals_dir, filename)
            
            # Scrivi proposta
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(proposal.full_text)
            
            filepaths.append(filepath)
        
        return filepaths
    
    def export_report_to_markdown(self, report: Report, filename: str = "report_finale.md") -> str:
        """Esporta il report in formato Markdown."""
        filepath = os.path.join(self.output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(report.full_report_text)
        
        return filepath
    
    def create_summary_file(
        self, 
        leads: List[Lead], 
        proposals: List[Proposal],
        report: Report,
        filename: str = "LEGGIMI.md"
    ) -> str:
        """Crea un file di riepilogo con indicazioni operative."""
        filepath = os.path.join(self.output_dir, filename)
        
        content = f"""# Riepilogo Lead Generation - {datetime.now().strftime('%d/%m/%Y')}

## 📊 Risultati

- **Lead finali selezionati:** {len(leads)}
- **Proposte generate:** {len(proposals)}
- **Valore totale stimato:** €{sum(l.estimated_budget_max for l in leads):,}

## 📁 File Generati

### 1. leads_qualificati.csv
Contiene tutti i {len(leads)} lead selezionati con informazioni complete:
- Dati azienda (nome, settore, località, contatti)
- Analisi sito web e problemi identificati
- Budget stimato e scoring
- Priorità e note

**Come usarlo:** Importa in Excel, Google Sheets o nel tuo CRM.

### 2. proposte/
Directory con {len(proposals)} proposte commerciali personalizzate, una per ogni lead.
Ogni file contiene:
- Subject line pronto per l'email
- Proposta completa in formato Markdown
- Opzioni di pricing multiple
- Call-to-action chiara

**Come usarle:** 
1. Apri la proposta per il cliente che vuoi contattare
2. Copia il contenuto in una email
3. Personalizza ulteriormente se necessario
4. Invia!

### 3. report_finale.md
Report completo dell'analisi con:
- Executive summary
- Strategia adottata
- Ranking settori
- Dettaglio di tutti i lead
- Insight operativi e raccomandazioni

## 🎯 Prossimi Passi Consigliati

### Immediati (oggi)
1. Leggi il report_finale.md per avere una visione d'insieme
2. Apri leads_qualificati.csv e filtra per "priorita" = "critical"
3. Inizia a contattare i lead CRITICAL (hanno massima urgenza)

### Questa settimana
1. Invia le proposte via email ai lead con indirizzo disponibile
2. Chiama i lead più promettenti (quelli con score > 80)
3. Traccia le risposte in un foglio di calcolo o CRM

### Follow-up
- Ricontatta chi non risponde dopo 3 giorni
- Secondo follow-up dopo 7 giorni
- Terzo e ultimo follow-up dopo 14 giorni

## 💡 Suggerimenti per il Primo Contatto

### Via Email
- Usa il subject line dalla proposta
- Mantieni il messaggio breve e specifico
- Evidenzia subito il problema identificato
- Includi una CTA chiara (es: "Disponibile per una chiamata questa settimana?")

### Via Telefono
Script suggerito:
> "Buongiorno, sono [nome] di [azienda]. Ho notato che [problema specifico] e volevo proporvi una soluzione concreta che potrebbe aumentare significativamente i vostri clienti. Avete 5 minuti per una breve chiacchierata?"

## 📈 Metriche da Tracciare

- **Tasso di risposta:** quanti rispondono / quanti contattati
- **Appuntamenti fissati:** quanti accettano una call/meeting
- **Proposte inviate:** quante proposte invii effettivamente
- **Conversioni:** quanti diventano clienti
- **Valore medio deal:** €€€ medio per cliente acquisito

## ⚠️ Note Importanti

- I budget sono stime basate su medie di settore - potrebbero variare
- Verifica sempre che i contatti siano aggiornati prima di chiamare
- Personalizza ulteriormente le proposte se hai informazioni aggiuntive
- Alcuni lead potrebbero aver già investito di recente - chiedi sempre

---

**Generato il:** {datetime.now().strftime('%d/%m/%Y alle %H:%M')}
**Sistema:** AI Lead Pool v1.0
"""
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return filepath


def clean_output_dir(output_dir: str = "output"):
    """Pulisce la directory di output."""
    import shutil
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)
    os.makedirs(output_dir, exist_ok=True)
