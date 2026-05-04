import sqlite3
import json
from datetime import datetime
from pathlib import Path
import sys

# Ensure app package can be imported
BASE_DIR = Path(__file__).resolve().parent.parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.append(str(BASE_DIR))

from app.config import DB_PATH

class LeadDB:
    def __init__(self):
        self.conn = sqlite3.connect(DB_PATH)
        self.conn.row_factory = sqlite3.Row
        self._create_tables()

    def _create_tables(self):
        with self.conn:
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS leads (
                    username TEXT PRIMARY KEY,
                    bio TEXT,
                    score INTEGER,
                    overview TEXT,
                    post_link TEXT,
                    source_type TEXT,
                    source_value TEXT,
                    signals TEXT,
                    created_at TIMESTAMP
                )
            """)
            
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS scraping_targets (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    target_type TEXT,
                    target_value TEXT UNIQUE,
                    status TEXT,
                    success_count INTEGER DEFAULT 0,
                    last_scraped_at TIMESTAMP,
                    created_at TIMESTAMP
                )
            """)

    def insert_lead(self, lead_data: dict) -> bool:
        try:
            with self.conn:
                self.conn.execute("""
                    INSERT INTO leads (username, bio, score, overview, post_link, source_type, source_value, signals, created_at)
                    VALUES (:username, :bio, :score, :overview, :post_link, :source_type, :source_value, :signals, :created_at)
                """, {
                    "username": lead_data["username"],
                    "bio": lead_data.get("bio", ""),
                    "score": lead_data.get("score", 0),
                    "overview": lead_data.get("overview", ""),
                    "post_link": lead_data.get("post_link", ""),
                    "source_type": lead_data.get("source_type", ""),
                    "source_value": lead_data.get("source_value", ""),
                    "signals": json.dumps(lead_data.get("signals", [])),
                    "created_at": datetime.now().isoformat()
                })
                return True
        except sqlite3.IntegrityError:
            # Duplicate username
            return False

    def get_top_leads(self, limit=10):
        cursor = self.conn.execute("SELECT * FROM leads ORDER BY score DESC LIMIT ?", (limit,))
        return [dict(row) for row in cursor.fetchall()]
        
    def add_target(self, target_type: str, target_value: str, status: str = "pending"):
        """Add a new target to the registry if it doesn't exist."""
        try:
            with self.conn:
                self.conn.execute("""
                    INSERT INTO scraping_targets (target_type, target_value, status, created_at)
                    VALUES (?, ?, ?, ?)
                """, (target_type, target_value, status, datetime.now().isoformat()))
                return True
        except sqlite3.IntegrityError:
            # Already exists
            return False
            
    def mark_target_scraped(self, target_value: str):
        """Update last_scraped_at and ensure status is active."""
        with self.conn:
            self.conn.execute("""
                UPDATE scraping_targets 
                SET last_scraped_at = ?, status = 'active'
                WHERE target_value = ?
            """, (datetime.now().isoformat(), target_value))

    def update_target_success(self, target_value: str):
        """Increment success count for a target."""
        with self.conn:
            self.conn.execute("""
                UPDATE scraping_targets 
                SET success_count = success_count + 1
                WHERE target_value = ?
            """, (target_value,))

    def get_active_targets(self, limit=5):
        """Get pending or active targets, prioritizing those with highest success count."""
        cursor = self.conn.execute("""
            SELECT * FROM scraping_targets 
            WHERE status IN ('pending', 'active') 
            ORDER BY success_count DESC, last_scraped_at ASC NULLS FIRST
            LIMIT ?
        """, (limit,))
        return [dict(row) for row in cursor.fetchall()]

    def get_all_targets(self):
        """Get all targets for the dashboard."""
        cursor = self.conn.execute("SELECT * FROM scraping_targets ORDER BY success_count DESC")
        return [dict(row) for row in cursor.fetchall()]
