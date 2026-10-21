# AI Investment Research Agent

A multi-agent AI system that automatically researches companies/stocks, conducts sentiment analysis on recent news headlines, cross-references and factchecks findings, and generates a structured investment research report. Accessible via a modern, responsive React + Vite dashboard.

---

## 🛠️ Tech Stack
- **Core Orchestration**: LangGraph (Sequential agent state management)
- **LLM**: Google Gemini (`gemini-2.5-flash`)
- **Backend API**: FastAPI (JSON streaming, CORS)
- **Database**: MongoDB Atlas (Cloud document database)
- **Frontend Dashboard**: React + Vite (Lucide icons, Recharts interactive graphs, React-Markdown)
- **Data Integrations**: `yfinance` (Stock stats) & `NewsAPI` (Recent news articles)

---

## 🚀 Local Setup & Run

### 1. Prerequisites
- Python 3.10 or higher.
- Node.js 18 or higher (and npm).
- A Google Gemini API key (Free at [Google AI Studio](https://aistudio.google.com/)).
- A NewsAPI developer key (Free at [newsapi.org](https://newsapi.org/)).
- A MongoDB cluster connection URI (Free sandbox cluster at [mongodb.com/atlas](https://mongodb.com/atlas)).

### 2. Environment Configuration
Create a `.env` file at the root of the project directory based on `.env.example`:
```env
GEMINI_API_KEY=your_gemini_api_key
NEWS_API_KEY=your_news_api_key
MONGODB_URI=your_mongodb_connection_string
```

For the frontend, `frontend/.env.example` provides the backend base URL (defaults to `http://localhost:8000`):
```env
VITE_API_BASE_URL=http://localhost:8000
```

### 3. Initialize Environment & Install Dependencies

**Backend:**
```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment
# On Windows:
.venv\Scripts\activate
# On macOS/Linux:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

**Frontend:**
```bash
cd frontend
npm install
cd ..
```

### 4. Run the Application

#### Option A: Run Both Together (Recommended)
From the project root:
```bash
npm run dev
```
*(Starts FastAPI backend on http://127.0.0.1:8000 and React frontend on http://localhost:5173 concurrently).*

#### Option B: Run in Separate Terminals

**Terminal 1 — Backend:**
```bash
.venv\Scripts\activate
uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```
- Open [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) in your browser for Swagger API docs.

**Terminal 2 — Frontend:**
```bash
npm run dev:frontend
```
- Open [http://localhost:5173](http://localhost:5173) to view the React dashboard.

---

## 📁 Project Structure
```
ai-investment-agent/
├── agents/
│   ├── research_agent.py   # Resolves tickers, gathers news and finance metrics
│   ├── analysis_agent.py   # Analyzes news sentiment and extracts themes
│   ├── factcheck_agent.py  # Cross-references claims and flags contradictions
│   └── report_agent.py     # Compiles Markdown report document
├── pipeline/
│   └── graph.py            # LangGraph sequence and progress generator
├── backend/
│   ├── main.py             # FastAPI REST router and stream controller
│   ├── database.py         # MongoDB PyMongo connection and queries
│   └── models.py           # Pydantic typing schemas
├── frontend/
│   ├── index.html          # Vite HTML entrypoint
│   ├── vite.config.js      # Vite configuration
│   ├── package.json        # Frontend package manifest
│   ├── .env.example        # Frontend environment template
│   └── src/
│       ├── main.jsx        # React DOM client entrypoint
│       ├── App.jsx         # App router and session cache
│       ├── index.css       # GitHub dark theme design system
│       ├── services/
│       │   └── api.js      # Streaming fetch client and REST endpoints
│       ├── utils/
│       │   └── formatters.js # Financial number and market cap helpers
│       └── components/
│           ├── Navbar.jsx          # Sidebar navigation tabs
│           ├── ResearchTerminal.jsx # Streaming progress & research hub
│           ├── MarketOverview.jsx   # Metrics grid & 52-week visualizer
│           ├── MarkdownReport.jsx   # Markdown thesis renderer
│           ├── HistoryDatabase.jsx  # Past reports index & reader
│           └── SentimentTrends.jsx  # Interactive Recharts line graph
├── utils/
│   ├── news_fetcher.py     # Custom HTTP client for NewsAPI queries
│   └── stock_fetcher.py    # Custom wrapper for yfinance queries
├── requirements.txt        # Python backend dependencies
├── package.json            # Root workspace scripts
└── README.md               # User guide
```

---

## 🤖 Multi-Agent Flow Details
1. **Research Agent**: Resolves company searches to stock symbols via Gemini (e.g. "Google" -> "GOOGL"). Fetches metrics (Current Price, PE, 52-Week High/Low) and queries the latest 20 news articles from NewsAPI.
2. **Analysis Agent**: Reviews headlines, calculates news sentiment indexes (-1.0 to +1.0), maps operational themes, and relates stock price location to its historical range.
3. **Fact-Check Agent**: Audits analysis findings by cross-referencing news bodies. Detects conflicts and computes a confidence level for each claim.
4. **Report Agent**: Compiles all findings into a structured Investment Research Report in Markdown.
5. **Database Storage**: The backend interceptor saves the full report and appends to the sentiment history log automatically.
