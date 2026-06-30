from pydantic import BaseModel, Field
from typing import List, Optional

class StockData(BaseModel):
    ticker: str
    company_name: str
    current_price: Optional[float] = None
    pe_ratio: Optional[float] = None
    market_cap: Optional[float] = None
    fifty_two_week_high: Optional[float] = None
    fifty_two_week_low: Optional[float] = None
    currency: str = "USD"

class KeyFinding(BaseModel):
    finding: str
    confidence_score: float = Field(..., description="Confidence score from 0.0 to 1.0")
    sources: List[str] = Field(default_factory=list)
    contradictions: List[str] = Field(default_factory=list)

class InvestmentReport(BaseModel):
    company: str
    date: str
    sentiment_score: float = Field(..., description="Sentiment score from -1.0 to 1.0 (or 0.0 to 1.0)")
    report_markdown: str
    key_findings: List[KeyFinding] = Field(default_factory=list)
    stock_data: StockData

class SentimentHistoryEntry(BaseModel):
    company: str
    date: str
    sentiment: str = Field(..., description="'positive', 'negative', or 'neutral'")
    score: float
