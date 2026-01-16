# 🌐 AI Lead Pool - Web Interface

Interfaccia web interattiva per comunicare con il team di agenti AI in tempo reale.

## 🚀 Installazione

### 1. Installa dipendenze
```powershell
cd web
pip install -r requirements.txt
```

### 2. Avvia il server
```powershell
python app.py
```

### 3. Apri il browser
Vai su: **http://localhost:5000**

## 🎨 Funzionalità

### Dashboard Principale
- **Panel Agenti (Sinistra)**: Visualizza tutti gli 8 agenti e il loro stato in tempo reale
- **Panel Workflow (Centro)**: Configura e avvia il workflow, visualizza le fasi in esecuzione
- **Panel Chat/Risultati (Destra)**: Chat con gli agenti e visualizza i risultati finali

### Workflow Interattivo
1. **Configura parametri**:
   - Richiesta personalizzata
   - Area geografica target
   - Numero di lead desiderati

2. **Avvia workflow**:
   - Click su "Avvia Generazione Lead"
   - Osserva gli agenti lavorare in real-time

3. **Monitora progresso**:
   - Ogni agente mostra il suo stato
   - Le fasi si aggiornano in tempo reale
   - Chat mostra i progressi

4. **Visualizza risultati**:
   - Tab "Risultati" mostra lead generati
   - Statistiche complete
   - Top 10 lead con scoring

### Chat con gli Agenti
- Comunicazione real-time con il sistema
- Notifiche per ogni fase
- Feedback immediato

## 🎯 Agenti Visualizzati

Ogni agente ha:
- **Icona distintiva** e colore
- **Nome e ruolo**
- **Stato in tempo reale** (Pronto / In Esecuzione / Completato)
- **Indicatore visuale** quando sta lavorando

### Team:
- 🎯 **Orchy** - Orchestrator (Viola)
- 📊 **Ephna** - Market Strategist (Indaco)
- 🔍 **Analy** - Opportunity Scanner (Rosa)
- 💰 **Mony** - Pricing Analyst (Verde)
- ✅ **Selezy** - Lead Qualifier (Arancione)
- 📝 **Prevy** - Proposal Generator (Ciano)
- 🏆 **Endy** - Final Selector (Rosso)
- 📄 **Gruppy** - Report Manager (Blu)

## 🔧 Tecnologie

- **Backend**: Flask + Flask-SocketIO
- **Frontend**: HTML5 + CSS3 + JavaScript
- **Real-time**: WebSockets (Socket.IO)
- **Design**: Responsive, gradiente moderno

## 📊 Output

I risultati vengono salvati in `web_output/`:
- `leads_web.csv` - Lead in formato CSV
- `leads_web.json` - Lead in formato JSON
- `report_web.md` - Report completo

## 🎨 Personalizzazione

### Modifica colori degli agenti
Edita `dashboard.html` nella funzione `loadAgents()`:
```javascript
{
    id: "ephna",
    color: "#8b5cf6"  // Cambia questo
}
```

### Aggiungi nuove fasi
In `app.py`, aggiungi override in `WebOrchyAgent`.

## 🔒 Sicurezza

**⚠️ IMPORTANTE**: Questa è una versione demo.
Per produzione:
- Aggiungi autenticazione
- Usa HTTPS
- Limita CORS
- Valida input utente
- Rate limiting

## 🐛 Troubleshooting

**Port 5000 già in uso?**
Modifica in `app.py`:
```python
socketio.run(app, port=5001)  # Usa porta diversa
```

**WebSocket non si connette?**
- Verifica firewall
- Controlla console browser (F12)
- Assicurati Flask-SocketIO sia installato

**Agenti non si aggiornano?**
- Controlla log server
- Verifica connessione WebSocket
- Ricarica pagina (F5)

## 📱 Responsive

L'interfaccia è ottimizzata per:
- ✅ Desktop (>1600px) - Layout a 3 colonne
- ⚠️ Tablet/Mobile - In sviluppo

## 🚀 Prossimi Sviluppi

- [ ] Salvataggio configurazioni
- [ ] Cronologia workflow
- [ ] Export risultati da UI
- [ ] Dark mode
- [ ] Autenticazione utenti
- [ ] API REST completa
- [ ] Dashboard analytics avanzata
- [ ] Mobile responsive completo

## 💡 Tips

- **F5** per ricaricare la pagina
- **F12** per console sviluppatore
- Gli agenti si animano quando lavorano
- La chat mostra tutti i progressi
- Passa al tab Risultati per vedere i lead

---

**Versione**: 1.0.0  
**Port**: 5000  
**Status**: ✅ Funzionante
