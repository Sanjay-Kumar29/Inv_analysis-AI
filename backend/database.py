import os
import sys
import urllib.parse
from pymongo import MongoClient, DESCENDING, ASCENDING
from dotenv import load_dotenv
from typing import List, Dict, Any, Optional

load_dotenv()

# Fallback to local default if no URI set
MONGODB_URI = os.getenv("MONGODB_URI")
DB_NAME = "investment_db"

_db_client = None

def clean_mongodb_uri(uri: str) -> str:
    """
    URL-encodes username and password in connection strings to escape special characters.
    """
    if not uri or "://" not in uri:
        return uri
    try:
        scheme, rest = uri.split("://", 1)
        query_split = rest.split("?", 1)
        host_and_auth = query_split[0]
        query_params = "?" + query_split[1] if len(query_split) > 1 else ""
        
        if "@" not in host_and_auth:
            return uri
            
        auth_info, host_info = host_and_auth.rsplit("@", 1)
        
        if ":" in auth_info:
            username, password = auth_info.split(":", 1)
            username_escaped = urllib.parse.quote_plus(username)
            password_escaped = urllib.parse.quote_plus(password)
            clean_auth = f"{username_escaped}:{password_escaped}"
        else:
            username_escaped = urllib.parse.quote_plus(auth_info)
            clean_auth = username_escaped
            
        return f"{scheme}://{clean_auth}@{host_info}{query_params}"
    except Exception as e:
        print(f"Warning: Failed to parse MONGODB_URI: {e}. Using original URI.")
        return uri

def get_db_client() -> MongoClient:
    """
    Returns a shared MongoClient. Gracefully raises an error if URI is missing.
    """
    global _db_client
    if _db_client is None:
        if not MONGODB_URI:
            print("CRITICAL ERROR: MONGODB_URI environment variable is not configured.")
            print("Please configure your .env file with a valid MongoDB connection string.")
            raise ValueError("MONGODB_URI is not set in environment variables.")
        
        try:
            # Escape connection credentials automatically
            cleaned_uri = clean_mongodb_uri(MONGODB_URI)
            # Set a 5-second timeout for server selection so it fails quickly if connection is bad
            _db_client = MongoClient(cleaned_uri, serverSelectionTimeoutMS=5000)
            # Test connection (ping)
            _db_client.admin.command('ping')
            print("Successfully connected to MongoDB.")
        except Exception as e:
            print(f"CRITICAL ERROR: Could not connect to MongoDB database at connection string: {MONGODB_URI}")
            print(f"Error details: {e}")
            raise e
            
    return _db_client

def get_database():
    """
    Returns the database instance.
    """
    client = get_db_client()
    return client[DB_NAME]

def test_connection() -> bool:
    """
    Tests if the database connection is currently alive.
    """
    try:
        get_db_client()
        return True
    except Exception:
        return False

def save_report(report_data: Dict[str, Any]) -> bool:
    """
    Saves an investment report to the database. Upserts if a report
    already exists for the same company on the same date.
    """
    try:
        db = get_database()
        reports_col = db["reports"]
        
        # We standardise search queries by trimming and making it uppercase/titled
        company = report_data.get("company", "").strip()
        date = report_data.get("date")
        
        if not company or not date:
            return False
            
        reports_col.update_one(
            {"company": company, "date": date},
            {"$set": report_data},
            upsert=True
        )
        return True
    except Exception as e:
        print(f"Error saving report to database: {e}")
        return False

def save_sentiment_history(sentiment_data: Dict[str, Any]) -> bool:
    """
    Saves a sentiment history entry to the database. Upserts if an entry
    already exists for the same company on the same date.
    """
    try:
        db = get_database()
        sentiment_col = db["sentiment_history"]
        
        company = sentiment_data.get("company", "").strip()
        date = sentiment_data.get("date")
        
        if not company or not date:
            return False
            
        sentiment_col.update_one(
            {"company": company, "date": date},
            {"$set": sentiment_data},
            upsert=True
        )
        return True
    except Exception as e:
        print(f"Error saving sentiment history to database: {e}")
        return False

def get_latest_report(company: str) -> Optional[Dict[str, Any]]:
    """
    Retrieves the latest investment report for a company, sorted by date descending.
    Case-insensitive match.
    """
    try:
        db = get_database()
        reports_col = db["reports"]
        
        # Search case-insensitively using regex
        query = {"company": {"$regex": f"^{company.strip()}$", "$options": "i"}}
        doc = reports_col.find_one(query, sort=[("date", DESCENDING)])
        
        if doc:
            doc["_id"] = str(doc["_id"])  # MongoDB ObjectId is not JSON serializable
        return doc
    except Exception as e:
        print(f"Error retrieving report for {company}: {e}")
        return None

def get_all_reports() -> List[Dict[str, Any]]:
    """
    Lists summary data for all past reports in the database, sorted by date descending.
    """
    try:
        db = get_database()
        reports_col = db["reports"]
        
        # Exclude report_markdown and key_findings to keep summary payloads light
        projection = {
            "company": 1,
            "date": 1,
            "sentiment_score": 1,
            "stock_data.ticker": 1,
            "stock_data.current_price": 1,
            "stock_data.currency": 1
        }
        
        cursor = reports_col.find({}, projection).sort("date", DESCENDING)
        reports = []
        for doc in cursor:
            doc["_id"] = str(doc["_id"])
            reports.append(doc)
        return reports
    except Exception as e:
        print(f"Error listing reports: {e}")
        return []

def get_sentiment_history(company: str) -> List[Dict[str, Any]]:
    """
    Fetches the historical sentiment scores for a company, sorted by date ascending
    for line charting. Case-insensitive.
    """
    try:
        db = get_database()
        sentiment_col = db["sentiment_history"]
        
        query = {"company": {"$regex": f"^{company.strip()}$", "$options": "i"}}
        cursor = sentiment_col.find(query).sort("date", ASCENDING)
        
        history = []
        for doc in cursor:
            doc["_id"] = str(doc["_id"])
            history.append(doc)
        return history
    except Exception as e:
        print(f"Error retrieving sentiment history: {e}")
        return []
