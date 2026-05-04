import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables
load_dotenv(BASE_DIR / ".env")

# Database
DB_PATH = BASE_DIR / "leads.db"

# Scraper Limits
SCRAPE_LIMIT_PER_TAG = int(os.environ.get("SCRAPE_LIMIT_PER_TAG", 10))
DELAY_MIN = int(os.environ.get("DELAY_MIN", 2))
DELAY_MAX = int(os.environ.get("DELAY_MAX", 7))
MAX_REQUESTS_PER_CYCLE = int(os.environ.get("MAX_REQUESTS_PER_CYCLE", 20))

# Intelligence
SCORE_THRESHOLD = int(os.environ.get("SCORE_THRESHOLD", 50))  # Out of 100
LLM_MODEL = os.environ.get("LLM_MODEL", "gemma-2-27b-it")

# Default exploration
DEFAULT_HASHTAGS = ["#buildinpublic", "#startupfounder", "#saas"]

def load_icp() -> str:
    icp_file = BASE_DIR / "icp.txt"
    try:
        with open(icp_file, "r", encoding="utf-8") as f:
            return f.read().strip()
    except FileNotFoundError:
        return ""
