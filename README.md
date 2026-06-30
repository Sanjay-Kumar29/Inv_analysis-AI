# AI Investment Research Agent

A multi-agent AI system that automatically researches companies/stocks, conducts sentiment analysis on recent news headlines, cross-references and factchecks findings, and generates a structured investment research report. Accessible via a clean, premium Streamlit dashboard.

---

## 🛠️ Tech Stack
- **Core Orchestration**: LangGraph (Sequential agent state management)
- **LLM**: Google Gemini (`gemini-1.5-flash` / `gemini-1.5-pro`)
- **Backend API**: FastAPI (JSON streaming, CORS)
- **Database**: MongoDB Atlas (Cloud document database)
- **Frontend Dashboard**: Streamlit (Multi-page app navigation, Plotly Express interactive graphs)
- **Data Integrations**: `yfinance` (Stock stats) & `NewsAPI` (Recent news articles)

---

## 🚀 Local Setup & Run

### 1. Prerequisites
- Python 3.10 or higher.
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

### 3. Initialize Environment & Install Dependencies
If you haven't created the virtual environment and installed dependencies, run:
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

### 4. Run the Backend API
The backend handles the LangGraph pipeline execution, serves REST endpoints, and manages database updates.
```bash
# With virtual environment active:
uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```
- Open [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) in your browser to inspect the interactive Swagger API documentation.

### 5. Run the Streamlit Frontend
The frontend connects to the backend to trigger research streams, browse logs, and chart sentiment history.
```bash
# In a new terminal tab (with virtual environment active):
streamlit run frontend/app.py
```
- A browser window should automatically open pointing to the frontend dashboard. If not, open [http://localhost:8501](http://localhost:8501).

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
│   └── app.py              # Streamlit dashboard pages
├── utils/
│   ├── news_fetcher.py     # Custom HTTP client for NewsAPI queries
│   └── stock_fetcher.py    # Custom wrapper for yfinance queries
├── requirements.txt        # Package dependencies
└── README.md               # User guide
```

---

## 🤖 Multi-Agent Flow Details
1. **Research Agent**: Resolves company searches to stock symbols via Gemini (e.g. "Google" -> "GOOGL"). Fetches metrics (Current Price, PE, 52-Week High/Low) and queries the latest 20 news articles from NewsAPI.
2. **Analysis Agent**: Reviews headlines, calculates news sentiment indexes (-1.0 to +1.0), maps operational themes, and relates stock price location to its historical range.
3. **Fact-Check Agent**: Audits analysis findings by cross-referencing news bodies. Detects conflicts and computes a confidence level for each claim.
4. **Report Agent**: Compiles all findings into a structured Investment Research Report in Markdown.
5. **Database Storage**: The backend interceptor saves the full report and appends to the sentiment history log automatically.
