"""
Script di esempio per personalizzare l'esecuzione del sistema.
"""
from main import run_lead_generation


def esempio_settori_specifici():
    """Esempio: analizza solo settori specifici."""
    
    result = run_lead_generation(
        user_request="Trova ristoranti e hotel che necessitano di un sito web",
        target_area="Lombardia",
        target_sectors=[
            "Ristorazione",
            "Hotel e B&B"
        ],
        max_leads=15
    )
    
    return result


def esempio_area_geografica():
    """Esempio: concentrati su un'area geografica specifica."""
    
    result = run_lead_generation(
        user_request="Trova studi professionali nella regione Emilia-Romagna",
        target_area="Emilia-Romagna",
        target_sectors=[
            "Studi professionali (avvocati, commercialisti, notai)",
            "Cliniche mediche e dentistiche"
        ],
        max_leads=25
    )
    
    return result


def esempio_alto_valore():
    """Esempio: focus su settori ad alto valore."""
    
    result = run_lead_generation(
        user_request="Identifica opportunità ad alto budget",
        target_area="Italia",
        target_sectors=[
            "Cliniche mediche e dentistiche",
            "Agenzie immobiliari",
            "Hotel e B&B",
            "Centri di formazione"
        ],
        max_leads=10  # Solo i migliori
    )
    
    return result


def esempio_rapido_inizio():
    """Esempio: analisi rapida per iniziare subito."""
    
    result = run_lead_generation(
        user_request="Trova velocemente le migliori opportunità",
        target_area="Italia",
        target_sectors=[
            "Ristorazione",
            "Palestre e centri fitness",
            "Saloni di bellezza e parrucchieri"
        ],
        max_leads=10
    )
    
    return result


def esempio_completo():
    """Esempio: analisi completa di tutti i settori."""
    
    result = run_lead_generation(
        user_request="""
        Analisi completa di tutti i settori per identificare le migliori
        opportunità di business nel settore web design e development.
        Focus su aziende con problemi digitali gravi e budget adeguato.
        """,
        target_area="Italia",
        target_sectors=[],  # Tutti i settori di default
        max_leads=30
    )
    
    return result


if __name__ == "__main__":
    print("\n🎯 Esempi di utilizzo AI Lead Pool\n")
    print("1. Settori specifici (es: ristoranti e hotel)")
    print("2. Area geografica specifica (es: Emilia-Romagna)")
    print("3. Opportunità alto valore")
    print("4. Analisi rapida (10 lead)")
    print("5. Analisi completa (tutti i settori)")
    print()
    
    choice = input("Scegli un esempio (1-5) o premi Enter per #1: ").strip() or "1"
    
    esempi = {
        "1": esempio_settori_specifici,
        "2": esempio_area_geografica,
        "3": esempio_alto_valore,
        "4": esempio_rapido_inizio,
        "5": esempio_completo
    }
    
    func = esempi.get(choice, esempio_settori_specifici)
    
    print(f"\n▶️  Esecuzione esempio selezionato...\n")
    result = func()
    
    if result.get("success"):
        print("\n✅ Esempio completato con successo!")
        print("📁 Controlla la directory 'output/' per i risultati.")
    else:
        print(f"\n❌ Errore: {result.get('error')}")
