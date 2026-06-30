from typing import TypedDict, List, Dict, Any, Optional
from langgraph.graph import StateGraph, START, END

# Import the agent run nodes
from agents.research_agent import run_research_agent
from agents.analysis_agent import run_analysis_agent
from agents.factcheck_agent import run_factcheck_agent
from agents.report_agent import run_report_agent

class AgentState(TypedDict):
    company_name: str
    ticker: Optional[str]
    raw_stock_data: Dict[str, Any]
    raw_news_articles: List[Dict[str, Any]]
    analysis_results: Dict[str, Any]
    sentiment_score: float
    sentiment_label: str
    factcheck_results: Dict[str, Any]
    key_findings: List[Dict[str, Any]]
    final_report_markdown: str
    current_step: str

# Initialize StateGraph with the AgentState schema
workflow = StateGraph(AgentState)

# Add our four agent nodes to the graph
workflow.add_node("research", run_research_agent)
workflow.add_node("analysis", run_analysis_agent)
workflow.add_node("factcheck", run_factcheck_agent)
workflow.add_node("report", run_report_agent)

# Set up the sequential edge flow
workflow.add_edge(START, "research")
workflow.add_edge("research", "analysis")
workflow.add_edge("analysis", "factcheck")
workflow.add_edge("factcheck", "report")
workflow.add_edge("report", END)

# Compile the graph
app = workflow.compile()

def run_investment_pipeline(company_name: str):
    """
    Executes the multi-agent graph sequentially for a given company name.
    Yields step-by-step progress events for streaming in FastAPI.
    """
    # 1. Initialize starting state
    state = {
        "company_name": company_name,
        "ticker": "",
        "raw_stock_data": {},
        "raw_news_articles": [],
        "analysis_results": {},
        "sentiment_score": 0.0,
        "sentiment_label": "neutral",
        "factcheck_results": {},
        "key_findings": [],
        "final_report_markdown": "",
        "current_step": "started"
    }
    
    # 2. Yield initial trigger event
    yield {
        "step": "research_started",
        "message": "Research Agent is active: Resolving ticker and fetching news/stock data...",
        "data": None
    }
    
    # Variables to collect results as they flow
    ticker_resolved = ""
    company_resolved = ""
    stock_data = {}
    sentiment_score = 0.0
    sentiment_label = "neutral"
    key_findings = []
    final_report_markdown = ""
    
    # 3. Stream graph execution
    try:
        for event in app.stream(state):
            # Each node yield is grouped by node name key
            if "research" in event:
                data = event["research"]
                ticker_resolved = data.get("ticker", "")
                company_resolved = data.get("company_name", "")
                stock_data = data.get("raw_stock_data", {})
                yield {
                    "step": "analysis_started",
                    "message": f"Research finished. Resolved query to {company_resolved} ({ticker_resolved}). Analysis Agent is active: Scoring headline sentiments...",
                    "data": {
                        "ticker": ticker_resolved,
                        "company_name": company_resolved,
                        "stock_data": stock_data
                    }
                }
                
            elif "analysis" in event:
                data = event["analysis"]
                sentiment_score = data.get("sentiment_score", 0.0)
                sentiment_label = data.get("sentiment_label", "neutral")
                yield {
                    "step": "factcheck_started",
                    "message": f"Analysis finished. Headline sentiment score: {sentiment_score} ({sentiment_label}). Factcheck Agent is active: Cross-referencing claims...",
                    "data": {
                        "sentiment_score": sentiment_score,
                        "sentiment_label": sentiment_label
                    }
                }
                
            elif "factcheck" in event:
                data = event["factcheck"]
                key_findings = data.get("key_findings", [])
                yield {
                    "step": "report_started",
                    "message": f"Factcheck finished. Audited {len(key_findings)} claims. Report Agent is active: Formatting final Markdown publication...",
                    "data": {
                        "key_findings_count": len(key_findings)
                    }
                }
                
            elif "report" in event:
                data = event["report"]
                final_report_markdown = data.get("final_report_markdown", "")
                
        # 4. Yield final completed state
        yield {
            "step": "completed",
            "message": "Investment Report compiled successfully!",
            "data": {
                "company": company_resolved,
                "ticker": ticker_resolved,
                "date": None,  # Will be populated by backend with local time
                "sentiment_score": sentiment_score,
                "sentiment_label": sentiment_label,
                "report_markdown": final_report_markdown,
                "key_findings": key_findings,
                "stock_data": stock_data
            }
        }
        
    except Exception as e:
        print(f"Exception during LangGraph stream execution: {e}")
        yield {
            "step": "failed",
            "message": f"Pipeline failure during execution: {str(e)}",
            "data": None
        }
