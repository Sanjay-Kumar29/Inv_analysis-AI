import json
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field
from typing import List, Dict, Any

class HeadlineSentiment(BaseModel):
    headline: str = Field(description="The headline title.")
    sentiment: str = Field(description="Sentiment classification: 'positive', 'negative', or 'neutral'.")
    score: float = Field(description="Sentiment score ranging from -1.0 (very hostile/negative) to 1.0 (very constructive/positive).")

class Theme(BaseModel):
    theme_name: str = Field(description="Name of the theme (e.g., 'Product Launches', 'Earnings Performance', 'Legal Disputes').")
    description: str = Field(description="Summary explanation of the finding and the articles associated with it.")

class AnalysisOutput(BaseModel):
    overall_sentiment_score: float = Field(description="The aggregate/average sentiment score across all news, from -1.0 (highly bearish) to 1.0 (highly bullish).")
    overall_sentiment_label: str = Field(description="Overall sentiment label: 'positive', 'negative', or 'neutral'.")
    valuation_analysis: str = Field(description="An analysis of the current stock price relative to its 52-week high and low. Mention how close it is to support/resistance and what this implies.")
    key_themes: List[Theme] = Field(description="List of key operational/financial themes identified in the news.")
    headlines_sentiment: List[HeadlineSentiment] = Field(description="Individual sentiment analyses of the top article headlines.")

def run_analysis_agent(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    The Analysis Agent Node.
    Performs sentiment analysis and thematic extraction on news and stock levels.
    """
    print("Analysis Agent: Analyzing gathered stock and news data...")
    raw_stock = state.get("raw_stock_data", {})
    raw_news = state.get("raw_news_articles", [])
    company_name = state.get("company_name", "")
    
    # 1. Prepare News summary context for the prompt
    news_context = []
    for idx, art in enumerate(raw_news):
        news_context.append(
            f"Article #{idx+1}:\n"
            f"Headline: {art.get('title')}\n"
            f"Description: {art.get('description')}\n"
            f"Source: {art.get('source')}\n"
        )
    news_string = "\n".join(news_context) if news_context else "No news articles found."
    
    # 2. Prepare Stock data summary for the prompt
    stock_string = json.dumps(raw_stock, indent=2)
    
    # 3. Call Google Gemini to analyze
    try:
        llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.2)
        parser = JsonOutputParser(pydantic_object=AnalysisOutput)
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", 
             "You are a Senior Investment Analyst. Your goal is to analyze stock metrics and recent news articles for {company_name}.\n"
             "Perform three main tasks:\n"
             "1. Sentiment analysis: Score each headline from -1.0 (bearish) to 1.0 (bullish) and calculate an overall aggregate score.\n"
             "2. Thematic analysis: Categorize recent events into distinct themes (e.g. earnings, regulatory, leadership).\n"
             "3. Valuation context: Evaluate where the current stock price stands in relation to its 52-week range.\n\n"
             "Return your findings as a strict JSON object that conforms to the schema below.\n"
             "{format_instructions}"),
            ("user", 
             "STOCK METRICS:\n{stock_data}\n\n"
             "NEWS ARTICLES:\n{news_data}")
        ])
        
        chain = prompt | llm | parser
        analysis_res = chain.invoke({
            "company_name": company_name,
            "stock_data": stock_string,
            "news_data": news_string,
            "format_instructions": parser.get_format_instructions()
        })
        
        print("Analysis Agent: Sentiment and thematic analysis completed successfully.")
        
        return {
            "analysis_results": analysis_res,
            "sentiment_score": analysis_res.get("overall_sentiment_score", 0.0),
            "sentiment_label": analysis_res.get("overall_sentiment_label", "neutral"),
            "current_step": "analysis_completed"
        }
        
    except Exception as e:
        print(f"Error in Analysis Agent: {e}")
        # Return structured fallback values
        fallback = {
            "overall_sentiment_score": 0.0,
            "overall_sentiment_label": "neutral",
            "valuation_analysis": "Valuation analysis could not be calculated due to an LLM error.",
            "key_themes": [],
            "headlines_sentiment": []
        }
        return {
            "analysis_results": fallback,
            "sentiment_score": 0.0,
            "sentiment_label": "neutral",
            "current_step": "analysis_failed"
        }
