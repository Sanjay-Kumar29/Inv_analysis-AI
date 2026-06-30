import json
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from typing import Dict, Any

def run_report_agent(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    The Report Agent Node.
    Compiles all upstream state variables into a structured markdown report.
    """
    print("Report Agent: Generating final investment report markdown...")
    company_name = state.get("company_name", "")
    ticker = state.get("ticker", "")
    stock_data = state.get("raw_stock_data", {})
    analysis_res = state.get("analysis_results", {})
    factcheck_res = state.get("factcheck_results", {})
    sentiment_label = state.get("sentiment_label", "neutral")
    sentiment_score = state.get("sentiment_score", 0.0)
    
    # 1. Structure the inputs to feed to the report compiler prompt
    input_context = {
        "company_name": company_name,
        "ticker": ticker,
        "stock_data": json.dumps(stock_data, indent=2),
        "sentiment_label": sentiment_label,
        "sentiment_score": sentiment_score,
        "valuation_analysis": analysis_res.get("valuation_analysis", ""),
        "key_themes": json.dumps(analysis_res.get("key_themes", []), indent=2),
        "key_findings": json.dumps(factcheck_res.get("key_findings", []), indent=2),
        "contradictions": json.dumps(factcheck_res.get("contradictions_flagged", []), indent=2),
        "factcheck_notes": factcheck_res.get("summary_notes", "")
    }
    
    # 2. Call Google Gemini to compile the report
    try:
        llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.3)
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", 
             "You are a Principal Investment Strategist. Your task is to compile all financial and news research gathered by your research, analysis, and fact-checking teams into a professional, highly readable Investment Research Report.\n"
             "Write the report in clean Markdown (DO NOT wrap in a ```markdown codeblock, just return raw markdown text).\n\n"
             "The report MUST include the following sections:\n"
             "1. Executive Summary: High-level overview of the company, recent developments, and overall sentiment.\n"
             "2. Market Data: Display the stock price, PE ratio, market cap, and 52-week range in a clean markdown table.\n"
             "3. Sentiment Analysis: Summarize news sentiment, discuss headline trends, and interpret the overall sentiment score.\n"
             "4. Key Findings: List verified findings with their confidence scores and sources. Mention any contradictions that were flagged.\n"
             "5. Risk Factors: Highlight potential operational, financial, or news-driven risks.\n"
             "6. Conclusion: Actionable investment conclusion and summary rating (Bullish / Bearish / Neutral).\n\n"
             "Maintain a objective, professional financial tone."),
            ("user", 
             "Here is the context gathered for {company_name} ({ticker}):\n\n"
             "STOCK FINANCIAL DATA:\n{stock_data}\n\n"
             "SENTIMENT SCORE: {sentiment_score} ({sentiment_label})\n"
             "VALUATION ANALYSIS:\n{valuation_analysis}\n\n"
             "IDENTIFIED THEMES:\n{key_themes}\n\n"
             "FACT-CHECKED FINDINGS:\n{key_findings}\n\n"
             "CONTRADICTIONS FLAGGED:\n{contradictions}\n\n"
             "VERIFICATION NOTES: {factcheck_notes}")
        ])
        
        chain = prompt | llm | StrOutputParser()
        report_markdown = chain.invoke(input_context)
        
        print("Report Agent: Report compile complete.")
        
        return {
            "final_report_markdown": report_markdown,
            "current_step": "report_completed"
        }
        
    except Exception as e:
        print(f"Error in Report Agent: {e}")
        fallback_markdown = f"""# Investment Research Report: {company_name} ({ticker})
*Generated on demand*

## Error Generating Report
We encountered an issue compiling the full Markdown report. However, raw metrics are preserved below:

- **Ticker**: {ticker}
- **Current Price**: {stock_data.get('current_price')} {stock_data.get('currency')}
- **Market Cap**: {stock_data.get('market_cap')}
- **Sentiment Score**: {sentiment_score} ({sentiment_label})

*Error details: {e}*
"""
        return {
            "final_report_markdown": fallback_markdown,
            "current_step": "report_failed"
        }
