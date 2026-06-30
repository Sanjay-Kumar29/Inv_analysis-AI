import json
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field
from typing import List, Dict, Any

class VerifiedFinding(BaseModel):
    finding: str = Field(description="Statement of verified fact.")
    confidence_score: float = Field(description="Confidence rating from 0.0 (unverified/doubtful) to 1.0 (highly verified/factual).")
    sources: List[str] = Field(description="List of news sources or URLs supporting this finding.")
    contradictions: List[str] = Field(description="List of conflicting claims or source names found in the articles, if any.")

class FactCheckOutput(BaseModel):
    key_findings: List[VerifiedFinding] = Field(description="List of key investment/operational findings cross-referenced and verified.")
    contradictions_flagged: List[str] = Field(description="Direct contradictions or inconsistencies discovered in the news articles, if any.")
    summary_notes: str = Field(description="Summary of the overall reliability and quality of current media reports.")

def run_factcheck_agent(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    The Fact-Check Agent Node.
    Analyzes gathered articles to verify claims, find contradictions,
    and attach confidence levels to findings.
    """
    print("Fact-Check Agent: Cross-referencing claims and verifying information...")
    raw_news = state.get("raw_news_articles", [])
    analysis_res = state.get("analysis_results", {})
    
    # 1. Format news content as context for verification
    news_context = []
    for idx, art in enumerate(raw_news):
        news_context.append(
            f"Article #{idx+1} Source: {art.get('source')}\n"
            f"Title: {art.get('title')}\n"
            f"Description: {art.get('description')}\n"
            f"Content: {art.get('content')}\n"
        )
    news_string = "\n".join(news_context) if news_context else "No articles available."
    
    # 2. Extract themes identified by Analysis Agent to serve as claims to check
    themes = analysis_res.get("key_themes", [])
    claims_to_check = []
    for t in themes:
        claims_to_check.append(f"Claim/Theme: {t.get('theme_name')} - {t.get('description')}")
    claims_string = "\n".join(claims_to_check) if claims_to_check else "No specific themes identified yet."
    
    # 3. Call Google Gemini to fact-check
    try:
        llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.1)
        parser = JsonOutputParser(pydantic_object=FactCheckOutput)
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", 
             "You are an expert Fact-Checker and Auditor for financial reports.\n"
             "Your job is to cross-reference news claims against all available news articles to verify facts.\n"
             "Perform three main tasks:\n"
             "1. Review the claims identified by the analysis agent and verify them against the raw articles.\n"
             "2. Flag any direct contradictions or factual inconsistencies (e.g. conflicting figures, dates, or statements).\n"
             "3. Assign a confidence score from 0.0 to 1.0 based on how well-supported each finding is by multiple sources.\n\n"
             "Return your findings as a strict JSON object matching the format instructions.\n"
             "{format_instructions}"),
            ("user", 
             "CLAIMS TO VERIFY:\n{claims}\n\n"
             "RAW NEWS ARTICLES:\n{news}")
        ])
        
        chain = prompt | llm | parser
        factcheck_res = chain.invoke({
            "claims": claims_string,
            "news": news_string,
            "format_instructions": parser.get_format_instructions()
        })
        
        print(f"Fact-Check Agent: Verified {len(factcheck_res.get('key_findings', []))} key findings.")
        
        # Save key findings in a format compatible with database and downstream models
        key_findings = factcheck_res.get("key_findings", [])
        
        return {
            "factcheck_results": factcheck_res,
            "key_findings": key_findings,
            "current_step": "factcheck_completed"
        }
        
    except Exception as e:
        print(f"Error in Fact-Check Agent: {e}")
        fallback = {
            "key_findings": [],
            "contradictions_flagged": [],
            "summary_notes": "Fact-checking failed due to LLM processing error."
        }
        return {
            "factcheck_results": fallback,
            "key_findings": [],
            "current_step": "factcheck_failed"
        }
