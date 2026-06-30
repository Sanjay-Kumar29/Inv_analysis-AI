import os
import json
from fastapi import FastAPI, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime

# Import database module and pipeline execution
import backend.database as db
from pipeline.graph import run_investment_pipeline

app = FastAPI(
    title="AI Investment Research Agent API",
    description="Backend API serving the LangGraph multi-agent investment reporting pipeline",
    version="1.0.0"
)

# Enable CORS so our Streamlit frontend can communicate with the backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify the Streamlit app URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ResearchRequest(BaseModel):
    company: str

# In-memory backup in case MongoDB connection is not set up
_in_memory_reports: List[Dict[str, Any]] = []
_in_memory_sentiment: List[Dict[str, Any]] = []

def is_db_connected() -> bool:
    return db.test_connection()

@app.get("/")
def read_root():
    db_status = "Connected" if is_db_connected() else "Disconnected (Running in fallback memory mode)"
    return {
        "status": "online",
        "database": db_status,
        "message": "AI Investment Research Agent Backend API is active."
    }

@app.post("/research")
async def trigger_research(request: ResearchRequest):
    """
    Triggers the multi-agent pipeline for a company.
    Streams progress updates followed by the final report.
    Saves the final report to MongoDB automatically.
    """
    company_name = request.company.strip()
    if not company_name:
        raise HTTPException(status_code=400, detail="Company name cannot be blank.")

    def stream_generator():
        current_date = datetime.now().strftime("%Y-%m-%d")
        
        # Call the LangGraph streaming generator
        for event in run_investment_pipeline(company_name):
            # Check if this is the final completed event
            if event["step"] == "completed" and event["data"] is not None:
                report_data = event["data"]
                report_data["date"] = current_date
                
                # Check if sentiment label exists
                score = report_data.get("sentiment_score", 0.0)
                label = report_data.get("sentiment_label", "neutral")
                
                # Format database document for reports collection
                db_report = {
                    "company": report_data.get("company", company_name),
                    "date": current_date,
                    "sentiment_score": score,
                    "report_markdown": report_data.get("report_markdown", ""),
                    "key_findings": report_data.get("key_findings", []),
                    "stock_data": report_data.get("stock_data", {})
                }
                
                # Format database document for sentiment_history collection
                db_sentiment = {
                    "company": report_data.get("company", company_name),
                    "date": current_date,
                    "sentiment": label,
                    "score": score
                }
                
                # Persist to database
                if is_db_connected():
                    db.save_report(db_report)
                    db.save_sentiment_history(db_sentiment)
                else:
                    print("Warning: MongoDB not connected. Saving report to local in-memory storage.")
                    _in_memory_reports.append(db_report)
                    _in_memory_sentiment.append(db_sentiment)
                
                # Feed final date back to client
                event["data"]["date"] = current_date
                
            # Stream the JSON-serialized event followed by newline
            yield json.dumps(event) + "\n"

    return StreamingResponse(stream_generator(), media_type="text/event-stream")

@app.get("/report/{company}")
def get_report(company: str):
    """
    Fetches the latest research report for a company from MongoDB.
    """
    if is_db_connected():
        report = db.get_latest_report(company)
        if not report:
            raise HTTPException(status_code=404, detail=f"No reports found for company '{company}'.")
        return report
    else:
        # Check in-memory database
        matches = [r for r in _in_memory_reports if r["company"].lower() == company.lower()]
        if not matches:
            raise HTTPException(status_code=404, detail=f"No reports found for company '{company}'.")
        # Return latest (last element)
        return matches[-1]

@app.get("/history")
def get_history():
    """
    Lists summary metrics of all past investment reports.
    """
    if is_db_connected():
        return db.get_all_reports()
    else:
        # Return summary of in-memory reports
        summaries = []
        for r in reversed(_in_memory_reports):
            summaries.append({
                "company": r.get("company"),
                "date": r.get("date"),
                "sentiment_score": r.get("sentiment_score"),
                "stock_data": {
                    "ticker": r.get("stock_data", {}).get("ticker"),
                    "current_price": r.get("stock_data", {}).get("current_price"),
                    "currency": r.get("stock_data", {}).get("currency")
                }
            })
        return summaries

@app.get("/sentiment/{company}")
def get_sentiment(company: str):
    """
    Returns historical sentiment trend data for plotting.
    """
    if is_db_connected():
        return db.get_sentiment_history(company)
    else:
        # Return in-memory history matching company sorted by date ascending
        matches = [s for s in _in_memory_sentiment if s["company"].lower() == company.lower()]
        # Sort by date
        matches.sort(key=lambda x: x["date"])
        return matches
