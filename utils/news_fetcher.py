import os
import requests
from typing import List, Dict, Any
from dotenv import load_dotenv

load_dotenv()

def fetch_company_news(query: str, page_size: int = 20) -> List[Dict[str, Any]]:
    """
    Fetches the latest news articles for a company/stock query using NewsAPI.
    
    Args:
        query (str): The search query (e.g. company name 'Apple' or ticker 'AAPL').
        page_size (int): Number of articles to retrieve (default is 20).
        
    Returns:
        List[Dict[str, Any]]: List of cleaned article dictionaries.
    """
    api_key = os.getenv("NEWS_API_KEY")
    if not api_key:
        print("Warning: NEWS_API_KEY environment variable is not set.")
        return []
        
    url = "https://newsapi.org/v2/everything"
    # We query for both relevance and latest published by default
    params = {
        "q": query,
        "language": "en",
        "sortBy": "publishedAt",
        "pageSize": page_size,
        "apiKey": api_key
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        if response.status_code == 200:
            data = response.json()
            articles = data.get("articles", [])
            
            cleaned_articles = []
            for art in articles:
                # Basic cleaning and selection of fields
                title = art.get("title")
                # Exclude articles without title or marked as removed
                if not title or "[Removed]" in title:
                    continue
                    
                cleaned_articles.append({
                    "title": title,
                    "description": art.get("description") or "",
                    "source": art.get("source", {}).get("name") or "Unknown",
                    "url": art.get("url") or "",
                    "published_at": art.get("publishedAt") or "",
                    "content": art.get("content") or ""
                })
            return cleaned_articles
        else:
            print(f"Error fetching news: API returned status code {response.status_code}")
            # Try to print the API error message if present
            try:
                error_msg = response.json().get("message")
                if error_msg:
                    print(f"NewsAPI error details: {error_msg}")
            except Exception:
                pass
            return []
    except Exception as e:
        print(f"Exception during news fetch: {e}")
        return []
