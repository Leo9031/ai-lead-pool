# 🤖 AI Lead Pool

> **Intelligent Lead Generation System powered by AI Agents**

A sophisticated multi-agent AI system that automatically finds, analyzes, and qualifies business leads using web scraping and LLM intelligence.

![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0+-green.svg)
![Groq](https://img.shields.io/badge/LLM-Groq-orange.svg)
![License](https://img.shields.io/badge/License-MIT-purple.svg)

---

## ✨ Features

- 🧠 **AI-Powered Agents** - Multiple specialized agents working together
- 🔍 **Smart Web Scraping** - Real-time business discovery via DuckDuckGo & Pagine Gialle
- 📊 **Lead Qualification** - Automatic scoring and prioritization
- 💰 **Budget Analysis** - AI-estimated project values
- 📝 **Proposal Generation** - Automated business proposals
- 🎨 **Glass UI Dashboard** - Beautiful iOS-style interface
- ⚡ **Real-time Updates** - WebSocket-powered live progress

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     🎨 Glass UI Dashboard                    │
│                   (Flask + Socket.IO)                        │
└─────────────────────────┬───────────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────────┐
│                 🎯 Smart Orchestrator                        │
│              (Coordinates all AI agents)                     │
└─────────────────────────┬───────────────────────────────────┘
                          │
        ┌─────────────────┼─────────────────┐
        │                 │                 │
        ▼                 ▼                 ▼
┌───────────────┐ ┌───────────────┐ ┌───────────────┐
│ 🕷️ SmartScraper│ │ 🔬 SmartAnalyzer│ │ 📊 Other Agents│
│ (Web Search)  │ │ (AI Analysis) │ │ (Specialized) │
└───────────────┘ └───────────────┘ └───────────────┘
```

### 🤖 AI Agents

| Agent | Role | Description |
|-------|------|-------------|
| **Orchy** | Orchestrator | Coordinates workflow and agent communication |
| **SmartScraper** | Web Researcher | Finds real businesses online using AI strategies |
| **SmartAnalyzer** | Business Analyst | Analyzes leads with LLM intelligence |
| **Ephna** | Market Strategist | Identifies market opportunities |
| **Mony** | Pricing Analyst | Estimates budgets and project values |
| **Selezy** | Lead Qualifier | Scores and qualifies leads |
| **Prevy** | Proposal Generator | Creates business proposals |
| **Endy** | Final Selector | Selects best leads |
| **Gruppy** | Report Manager | Generates insights and reports |

---

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- Groq API Key (free at [console.groq.com](https://console.groq.com))

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/ai-lead-pool.git
cd ai-lead-pool

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env and add your GROQ_API_KEY
```

### Running

```bash
# Start the web interface
cd web
python app.py

# Open browser at http://localhost:5000
```

---

## 📁 Project Structure

```
ai-lead-pool/
├── ai_lead_pool/           # Core package
│   ├── agents/             # AI Agents
│   │   ├── smart_scraper.py    # Web scraping agent
│   │   ├── smart_analyzer.py   # Analysis agent
│   │   ├── smart_orchestrator.py # Coordinator
│   │   └── ...                # Other agents
│   ├── utils/              # Utilities
│   │   ├── llm_client.py      # Groq LLM client
│   │   ├── live_scraper.py    # DuckDuckGo scraper
│   │   └── rate_limiter.py    # API rate limiting
│   └── models/             # Data models
├── web/                    # Web interface
│   ├── app.py              # Flask application
│   ├── static/             # Static assets
│   └── templates/          # HTML templates
├── requirements.txt        # Python dependencies
├── .env.example           # Environment template
└── README.md              # This file
```

---

## ⚙️ Configuration

### Environment Variables

```env
# Required
GROQ_API_KEY=your_groq_api_key_here

# Optional
FLASK_DEBUG=true
FLASK_PORT=5000
```

---

## 🎨 UI Features

- **Glass Morphism Design** - iOS-inspired translucent panels with displacement filter
- **Real-time Updates** - Live agent status and progress via WebSocket
- **Dark/Light Theme** - Toggle between themes
- **Responsive Layout** - Works on desktop and mobile
- **Custom Background** - Personalize with your own image

---

## 📊 How It Works

1. **Input** - Enter your search criteria (industry, location, requirements)
2. **AI Strategy** - SmartScraper uses LLM to plan the best search approach
3. **Web Scraping** - Finds real businesses online (no fake data!)
4. **Analysis** - SmartAnalyzer evaluates each lead with AI
5. **Qualification** - Leads are scored based on multiple factors
6. **Results** - Get qualified leads with contact info and proposals

---

## 🔧 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Dashboard UI |
| `/api/agents` | GET | List all agents |
| `/api/scrape` | POST | Start scraping job |

### WebSocket Events

| Event | Direction | Description |
|-------|-----------|-------------|
| `start_workflow` | Client → Server | Start the AI workflow |
| `workflow_started` | Server → Client | Workflow has begun |
| `phase_start` | Server → Client | Agent phase started |
| `phase_complete` | Server → Client | Agent phase completed |
| `workflow_completed` | Server → Client | All done with results |

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

---

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- [Groq](https://groq.com) - Ultra-fast LLM inference
- [Flask](https://flask.palletsprojects.com) - Web framework
- [Socket.IO](https://socket.io) - Real-time communication

---

<p align="center">
  Made with ❤️ and 🤖 AI
</p>
