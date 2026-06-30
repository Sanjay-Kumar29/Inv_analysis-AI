import streamlit as st
import requests
import json
import os
import pandas as pd
import plotly.express as px
from datetime import datetime

# Configure base page setup
st.set_page_config(
    page_title="AlphaIntelligence - Investment Research Agent",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Determine the backend endpoint from environment variables, fallback to local host
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

# Apply premium modern CSS overrides
st.markdown("""
<style>
    /* Global styles */
    .stApp {
        background-color: #0d1117;
        color: #c9d1d9;
        font-family: 'Outfit', 'Inter', -apple-system, sans-serif;
    }
    
    /* Sidebar customization */
    [data-testid="stSidebar"] {
        background-color: #161b22;
        border-right: 1px solid #30363d;
    }
    
    /* Headers */
    h1, h2, h3 {
        color: #58a6ff !important;
        font-weight: 700 !important;
    }
    
    /* Metric panel container */
    div[data-testid="metric-container"] {
        background-color: #161b22;
        border: 1px solid #30363d;
        padding: 15px;
        border-radius: 12px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    
    /* Input field box styling */
    .stTextInput>div>div>input {
        background-color: #0d1117;
        color: #c9d1d9;
        border: 1px solid #30363d;
        border-radius: 8px;
    }
    
    /* Buttons */
    .stButton>button {
        border-radius: 8px;
        font-weight: 600;
        background: linear-gradient(135deg, #1f6feb 0%, #1f6feb 100%);
        color: #ffffff;
        border: none;
        transition: transform 0.1s ease-in-out;
    }
    .stButton>button:hover {
        transform: scale(1.02);
        background: linear-gradient(135deg, #58a6ff 0%, #1f6feb 100%);
        border: none;
    }
    
    /* Info/Progress styling */
    .agent-status-box {
        padding: 15px;
        background-color: #161b22;
        border-left: 5px solid #58a6ff;
        border-radius: 8px;
        margin-bottom: 15px;
        font-size: 15px;
    }
</style>
""", unsafe_allow_html=True)

# Helper function to format big numbers (Market Cap)
def format_market_cap(number):
    if not number:
        return "N/A"
    try:
        num = float(number)
        if num >= 1e12:
            return f"${num / 1e12:.2f}T"
        elif num >= 1e9:
            return f"${num / 1e9:.2f}B"
        elif num >= 1e6:
            return f"${num / 1e6:.2f}M"
        else:
            return f"${num:,.2f}"
    except Exception:
        return str(number)

# Page 1: Research Execution Page
def page_research():
    st.markdown("<h1>🔍 Stock Research Hub</h1>", unsafe_allow_html=True)
    st.markdown("Enter a company name or ticker to command our multi-agent pipeline to crawl news, extract financial data, audit findings, and write an investment thesis.")
    st.write("---")
    
    # Input area
    col1, col2 = st.columns([3, 1])
    with col1:
        query = st.text_input("Company Name or Ticker", placeholder="e.g., Apple, Tesla, MSFT, NVIDIA", label_visibility="collapsed")
    with col2:
        generate_btn = st.button("Generate Report", use_container_width=True, type="primary")
        
    if generate_btn:
        if not query.strip():
            st.error("Please enter a valid company name or stock ticker.")
            return
            
        # UI Elements for progress monitoring
        progress_bar = st.progress(0)
        status_box = st.empty()
        
        # State placeholders
        report_placeholder = st.empty()
        metrics_placeholder = st.empty()
        
        try:
            # Connect to backend POST endpoint using streaming
            with st.spinner("Initializing Research Pipeline..."):
                response = requests.post(
                    f"{BACKEND_URL}/research",
                    json={"company": query},
                    stream=True,
                    timeout=120
                )
                
            if response.status_code != 200:
                st.error(f"Backend Server Error ({response.status_code}). Details: {response.text}")
                return
                
            # Parse the incoming Server-Sent event chunks
            for line in response.iter_lines():
                if line:
                    event = json.loads(line.decode("utf-8"))
                    step = event.get("step")
                    message = event.get("message")
                    event_data = event.get("data")
                    
                    # Update progress bar and description dynamically
                    if step == "research_started":
                        progress_bar.progress(10)
                        status_box.markdown(f'<div class="agent-status-box">🤖 <b>Research Agent:</b> {message}</div>', unsafe_allow_html=True)
                    elif step == "analysis_started":
                        progress_bar.progress(35)
                        status_box.markdown(f'<div class="agent-status-box">📊 <b>Analysis Agent:</b> {message}</div>', unsafe_allow_html=True)
                    elif step == "factcheck_started":
                        progress_bar.progress(65)
                        status_box.markdown(f'<div class="agent-status-box">🛡️ <b>Fact-Check Agent:</b> {message}</div>', unsafe_allow_html=True)
                    elif step == "report_started":
                        progress_bar.progress(85)
                        status_box.markdown(f'<div class="agent-status-box">✍️ <b>Report Agent:</b> {message}</div>', unsafe_allow_html=True)
                    elif step == "completed":
                        progress_bar.progress(100)
                        status_box.success("🎉 Research process completed!")
                        
                        # Populate and display report
                        report_details = event_data
                        
                        # Save in session state to survive page re-renders
                        st.session_state["latest_report"] = report_details
                        
                    elif step == "failed":
                        progress_bar.empty()
                        status_box.error(f"Execution Failed: {message}")
                        return
                        
        except Exception as e:
            st.error(f"Could not connect to the backend API at {BACKEND_URL}. Check if the server is running. Error: {e}")
            return
            
    # Display the report if it is in the session state
    if "latest_report" in st.session_state:
        report = st.session_state["latest_report"]
        
        # Render Stock Metrics in a beautiful top dashboard row
        stock = report.get("stock_data", {})
        ticker = report.get("ticker", "").upper()
        company = report.get("company", report.get("company_name", ""))
        date = report.get("date", datetime.now().strftime("%Y-%m-%d"))
        
        st.write("### Market Summary Overview")
        m1, m2, m3, m4 = st.columns(4)
        
        price = stock.get("current_price")
        currency = stock.get("currency", "USD")
        price_str = f"{price:.2f} {currency}" if price else "N/A"
        m1.metric("Stock Ticker", f"{company} ({ticker})", delta=f"As of {date}", delta_color="off")
        
        m2.metric("Current Price", price_str)
        
        pe = stock.get("pe_ratio")
        pe_str = f"{pe:.2f}" if pe else "N/A"
        m3.metric("P/E Ratio", pe_str)
        
        mcap = stock.get("market_cap")
        mcap_str = format_market_cap(mcap)
        m4.metric("Market Capitalization", mcap_str)
        
        # 52-week range progress bar visualizer
        high = stock.get("fifty_two_week_high")
        low = stock.get("fifty_two_week_low")
        if price and high and low:
            st.write(f"**52-Week Range**: {low:.2f} {currency} ——— ● (Current: {price:.2f}) ——— {high:.2f} {currency}")
            
        st.write("---")
        
        # Display Sentiment Score
        sentiment_score = report.get("sentiment_score", 0.0)
        sentiment_label = report.get("sentiment_label", "neutral").upper()
        
        # Map sentiment rating to color badge
        badge_color = "#3eaf7c" if sentiment_label == "POSITIVE" else ("#e06c75" if sentiment_label == "NEGATIVE" else "#d19a66")
        st.markdown(
            f"<h4>Sentiment Context: <span style='color:{badge_color}; border: 1px solid {badge_color}; padding: 3px 8px; border-radius: 5px;'>{sentiment_label} ({sentiment_score:.2f})</span></h4>",
            unsafe_allow_html=True
        )
        
        st.write("")
        
        # Render the final Markdown Report
        report_markdown = report.get("report_markdown", "# No report text compiled.")
        st.markdown(report_markdown)

# Page 2: History browsing
def page_history():
    st.markdown("<h1>📜 Research History Archive</h1>", unsafe_allow_html=True)
    st.markdown("Browse previously compiled research reports stored in the database.")
    st.write("---")
    
    try:
        response = requests.get(f"{BACKEND_URL}/history", timeout=10)
        if response.status_code != 200:
            st.error("Failed to retrieve report history from database.")
            return
            
        history = response.json()
        if not history:
            st.info("No reports found in database archive. Go to the Research page to run your first analysis!")
            return
            
        # Convert history list to pandas DataFrame for clean tabular view
        rows = []
        for doc in history:
            stock = doc.get("stock_data", {})
            rows.append({
                "Company": doc.get("company"),
                "Ticker": stock.get("ticker", "N/A"),
                "Analysis Date": doc.get("date"),
                "Sentiment Score": f"{doc.get('sentiment_score', 0.0):.2f}",
                "Last Price": f"{stock.get('current_price', 0.0):.2f} {stock.get('currency', 'USD')}" if stock.get('current_price') else "N/A"
            })
            
        df = pd.DataFrame(rows)
        st.write("### Past Reports Index")
        st.dataframe(df, use_container_width=True, hide_index=True)
        
        # Selectbox to select and view a full report
        st.write("---")
        st.write("### Load Full Historical Report")
        company_options = sorted(list(set(df["Company"].tolist())))
        selected_company = st.selectbox("Select a company report to load:", company_options)
        
        if selected_company:
            with st.spinner("Fetching report from database..."):
                rep_response = requests.get(f"{BACKEND_URL}/report/{selected_company}", timeout=10)
                if rep_response.status_code == 200:
                    report = rep_response.json()
                    
                    # Display metrics
                    stock = report.get("stock_data", {})
                    price = stock.get("current_price")
                    currency = stock.get("currency", "USD")
                    
                    st.write(f"## {report.get('company')} ({stock.get('ticker', '').upper()})")
                    st.caption(f"Analysis compiled on: {report.get('date')}")
                    
                    col1, col2, col3 = st.columns(3)
                    col1.metric("Database Score", f"{report.get('sentiment_score', 0.0):.2f}")
                    col2.metric("Saved Market Price", f"{price:.2f} {currency}" if price else "N/A")
                    col3.metric("Database P/E Ratio", f"{stock.get('pe_ratio', 0.0):.2f}" if stock.get('pe_ratio') else "N/A")
                    
                    st.write("---")
                    st.markdown(report.get("report_markdown", ""))
                else:
                    st.error("Report could not be retrieved.")
                    
    except Exception as e:
        st.error(f"Error connecting to backend database: {e}")

# Page 3: Sentiment Trends
def page_sentiment():
    st.markdown("<h1>📈 Sentiment Trend Analysis</h1>", unsafe_allow_html=True)
    st.markdown("Visualize stock sentiment momentum over time based on historical agent assessments.")
    st.write("---")
    
    try:
        # Get history to populate the company filter list
        hist_response = requests.get(f"{BACKEND_URL}/history", timeout=10)
        if hist_response.status_code != 200:
            st.error("Could not fetch reports list.")
            return
            
        history = hist_response.json()
        if not history:
            st.info("No research history available. Run an agent execution first to seed database statistics.")
            return
            
        company_list = sorted(list(set([doc["company"] for doc in history])))
        selected_company = st.selectbox("Select stock to chart sentiment trends:", company_list)
        
        if selected_company:
            with st.spinner("Querying historical sentiment records..."):
                trend_response = requests.get(f"{BACKEND_URL}/sentiment/{selected_company}", timeout=10)
                
            if trend_response.status_code == 200:
                trend_data = trend_response.json()
                if not trend_data:
                    st.warning(f"No sentiment trends logged for '{selected_company}'.")
                    return
                    
                # Build charting dataframe
                chart_rows = []
                for entry in trend_data:
                    chart_rows.append({
                        "Date": entry.get("date"),
                        "Sentiment Score": entry.get("score"),
                        "Sentiment Label": entry.get("sentiment", "neutral").upper()
                    })
                    
                df = pd.DataFrame(chart_rows)
                df = df.sort_values("Date")
                
                # Render line chart
                fig = px.line(
                    df, 
                    x="Date", 
                    y="Sentiment Score", 
                    title=f"Sentiment Score Trend for {selected_company}",
                    markers=True,
                    color_discrete_sequence=["#58a6ff"]
                )
                
                # Customise chart styling
                fig.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font_color="#c9d1d9",
                    xaxis=dict(showgrid=True, gridcolor="#21262d"),
                    yaxis=dict(showgrid=True, gridcolor="#21262d", range=[-1.05, 1.05])
                )
                
                st.plotly_chart(fig, use_container_width=True)
                
                # Display individual data records
                st.write("### Historical Record Log")
                st.dataframe(df, use_container_width=True, hide_index=True)
            else:
                st.error("Failed to query trends database.")
                
    except Exception as e:
        st.error(f"Error querying data statistics: {e}")

# Define the navigation structure
pg = st.navigation([
    st.Page(page_research, title="Research Terminal", icon="🔍"),
    st.Page(page_history, title="History Database", icon="📜"),
    st.Page(page_sentiment, title="Sentiment Trends", icon="📈")
])

# Run the selected page
pg.run()
