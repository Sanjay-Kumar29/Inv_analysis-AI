import os
import json
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field
from utils.stock_fetcher import fetch_stock_data
from utils.news_fetcher import fetch_company_news
from typing import Dict, Any

# Define structure for LLM output parsing
class TickerResolution(BaseModel):
    ticker: str = Field(description="The primary stock ticker symbol, e.g., 'AAPL', 'GOOGL'. If no ticker exists, use empty string.")
    company_name: str = Field(description="The standard full company name, e.g., 'Apple Inc.', 'Alphabet Inc.'.")

def resolve_ticker_and_name(query: str) -> Dict[str, str]:
    """
    Uses Google Gemini to resolve a user query (like a company name or loose ticker)
    to a standardized company name and its official stock ticker symbol.
    """
    try:
        # Gemini setup (will automatically read GEMINI_API_KEY from environment)
        llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.0)
        
        parser = JsonOutputParser(pydantic_object=TickerResolution)
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are an expert financial assistant. Your job is to resolve a user's search query to its official stock ticker symbol and standard company name. Return your response in JSON format matching the schema instructions.\n{format_instructions}"),
            ("user", "Resolve this query: {query}")
        ])
        
        chain = prompt | llm | parser
        result = chain.invoke({
            "query": query,
            "format_instructions": parser.get_format_instructions()
        })
        
        return {
            "ticker": result.get("ticker", "").strip().upper(),
            "company_name": result.get("company_name", "").strip()
        }
    except Exception as e:
        print(f"Error resolving ticker: {e}")
        # Return fallback values
        return {
            "ticker": query.strip().upper(),
            "company_name": query.strip()
        }

def run_research_agent(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    The Research Agent Node.
    Collects raw stock metrics and news articles.
    """
    print("Research Agent: Started data gathering...")
    user_input = state.get("company_name", "")
    
    # 1. Resolve company name to ticker
    resolved = resolve_ticker_and_name(user_input)
    ticker = resolved["ticker"]
    company_name = resolved["company_name"]
    
    print(f"Research Agent: Resolved query '{user_input}' to '{company_name}' ({ticker})")
    
    # 2. Fetch stock price data
    stock_data = {}
    if ticker:
        print(f"Research Agent: Fetching stock statistics for {ticker}...")
        stock_data = fetch_stock_data(ticker)
    else:
        stock_data = {
            "ticker": user_input.upper(),
            "company_name": user_input,
            "success": False,
            "error": "No ticker symbol could be resolved."
        }
        
    # 3. Fetch news articles
    # Search news using the company name for broader results, falling back to query
    news_query = company_name if company_name else user_input
    print(f"Research Agent: Fetching latest news for query '{news_query}'...")
    news_articles = fetch_company_news(news_query, page_size=20)
    print(f"Research Agent: Retreived {len(news_articles)} articles.")
    
    # Update the LangGraph state
    return {
        "ticker": ticker,
        "company_name": company_name,
        "raw_stock_data": stock_data,
        "raw_news_articles": news_articles,
        "current_step": "research_completed"
    }
