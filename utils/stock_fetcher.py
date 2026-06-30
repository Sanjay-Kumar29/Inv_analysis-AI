import yfinance as yf
from typing import Dict, Any

def fetch_stock_data(ticker: str) -> Dict[str, Any]:
    """
    Fetches key stock market metrics for a given ticker symbol using yfinance.
    
    Args:
        ticker (str): The stock ticker symbol (e.g., 'AAPL', 'MSFT').
        
    Returns:
        Dict[str, Any]: Dictionary containing stock price, PE ratio, market cap, 
                        52-week range, and success flag.
    """
    try:
        # Check if the ticker is empty
        if not ticker or not ticker.strip():
            return {
                "ticker": "",
                "success": False,
                "error": "Empty ticker symbol provided."
            }
            
        stock = yf.Ticker(ticker.strip().upper())
        info = stock.info
        
        # Extract fields with safe fallbacks
        current_price = info.get("currentPrice") or info.get("regularMarketPrice") or info.get("navPrice")
        pe_ratio = info.get("trailingPE") or info.get("forwardPE")
        market_cap = info.get("marketCap")
        fifty_two_week_high = info.get("fiftyTwoWeekHigh")
        fifty_two_week_low = info.get("fiftyTwoWeekLow")
        company_name = info.get("longName") or info.get("shortName") or ticker
        currency = info.get("currency", "USD")
        
        # If we couldn't get the current price, check if history returns anything to be safe
        if current_price is None:
            history = stock.history(period="1d")
            if not history.empty:
                current_price = float(history["Close"].iloc[-1])
        
        return {
            "ticker": ticker.strip().upper(),
            "company_name": company_name,
            "current_price": current_price,
            "pe_ratio": pe_ratio,
            "market_cap": market_cap,
            "fifty_two_week_high": fifty_two_week_high,
            "fifty_two_week_low": fifty_two_week_low,
            "currency": currency,
            "success": True if current_price is not None else False,
            "error": None
        }
    except Exception as e:
        return {
            "ticker": ticker.upper() if ticker else "",
            "success": False,
            "error": str(e)
        }
