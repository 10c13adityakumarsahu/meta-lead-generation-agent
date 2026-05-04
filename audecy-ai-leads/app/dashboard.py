import streamlit as st
import sqlite3
import pandas as pd
from pathlib import Path
import sys
import os
from dotenv import load_dotenv

# Ensure app package can be imported
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.append(str(BASE_DIR))

from app.config import DB_PATH

load_dotenv(BASE_DIR / ".env")

st.set_page_config(page_title="Audecy AI Leads Dashboard", layout="wide")

st.title("Audecy AI Lead Engine Dashboard")

# --- Error Handling & Config Status ---
def check_config():
    missing = []
    if not os.environ.get("GEMINI_API_KEY") or os.environ.get("GEMINI_API_KEY") == "your_gemini_api_key_here":
        missing.append("GEMINI_API_KEY")
    if not os.environ.get("IG_USERNAME") or os.environ.get("IG_USERNAME") == "your_instagram_username_here":
        missing.append("IG_USERNAME")
        
    if missing:
        st.error(f"⚠️ **Missing Credentials in `.env`**: {', '.join(missing)}")
        st.warning("The scraper or AI may return errors or dummy data until these are configured.")
    else:
        st.success(" All API keys and credentials are configured.")

check_config()

@st.cache_data(ttl=5)
def load_data():
    conn = sqlite3.connect(DB_PATH)
    
    # Load leads
    try:
        leads_df = pd.read_sql_query("SELECT * FROM leads ORDER BY score DESC, created_at DESC", conn)
    except:
        leads_df = pd.DataFrame()
        
    # Load targets
    try:
        targets_df = pd.read_sql_query("SELECT * FROM scraping_targets ORDER BY success_count DESC", conn)
    except:
        targets_df = pd.DataFrame()
        
    conn.close()
    return leads_df, targets_df

leads_df, targets_df = load_data()

# --- Registry/Targets View ---
st.header("Scraping Registry (Hashtags & Targets)")
if not targets_df.empty:
    st.dataframe(
        targets_df[["target_type", "target_value", "status", "success_count", "last_scraped_at", "created_at"]],
        hide_index=True
    )
else:
    st.info("No targets in registry yet. Run the main loop to populate.")

st.divider()

# --- Leads View ---
st.header("High-Quality Leads")

if not leads_df.empty:
    # Key metrics
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Leads", len(leads_df))
    col2.metric("Avg Score", f"{leads_df['score'].mean():.1f}")
    col3.metric("Top Hashtag Source", leads_df['source_value'].mode()[0] if not leads_df.empty else "N/A")

    # Interactive table for leads
    st.dataframe(
        leads_df[["username", "score", "source_value", "overview", "post_link", "created_at"]],
        hide_index=True
    )
else:
    st.info("No leads found. Run the engine to generate leads.")

# Sidebar Refresh & Actions
st.sidebar.title("Controls")
if st.sidebar.button("🔄 Refresh Data"):
    st.cache_data.clear()
    st.rerun()

st.sidebar.markdown("---")
st.sidebar.subheader("Danger Zone")
if st.sidebar.button("Clear All Data (Reset DB)"):
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.execute("DROP TABLE IF EXISTS leads")
        conn.execute("DROP TABLE IF EXISTS scraping_targets")
        conn.commit()
        conn.close()
        # Create empty tables again via LeadDB
        from app.db.models import LeadDB
        LeadDB()
        st.cache_data.clear()
        st.sidebar.success("Database wiped successfully!")
        st.rerun()
    except Exception as e:
        st.sidebar.error(f"Error wiping DB: {e}")

st.sidebar.markdown("---")
st.sidebar.markdown("**Audecy AI Lead Engine**\nRunning locally with SQLite.")
