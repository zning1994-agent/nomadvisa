"""
Database setup and initialization.
Loads mock visa data from JSON into SQLite.
"""
import json
import sqlite3
from pathlib import Path
from typing import Optional

DB_PATH = Path(__file__).parent / "visa.db"
SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS visa_policies (
    id TEXT PRIMARY KEY,
    origin_country TEXT NOT NULL,
    destination_country TEXT NOT NULL,
    destination_name TEXT NOT NULL,
    visa_type TEXT NOT NULL,
    duration_days INTEGER NOT NULL,
    duration_days_max INTEGER,
    cost_amount REAL NOT NULL,
    cost_currency TEXT NOT NULL,
    cost_note TEXT,
    application_method TEXT NOT NULL,
    processing_days INTEGER,
    income_requirement REAL,
    income_currency TEXT,
    allowed_activities TEXT NOT NULL,
    restrictions TEXT,
    renewal_possible INTEGER NOT NULL,
    freedom_score REAL NOT NULL,
    nomad_friendly REAL,
    cost_of_living REAL,
    internet_speed REAL,
    source_url TEXT,
    last_verified TEXT,
    data_confidence TEXT NOT NULL,
    notes TEXT
);

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT UNIQUE NOT NULL,
    hashed_password TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS search_usage (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    search_date TEXT NOT NULL,
    search_count INTEGER DEFAULT 0,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE INDEX IF NOT EXISTS idx_origin ON visa_policies(origin_country);
CREATE INDEX IF NOT EXISTS idx_destination ON visa_policies(destination_country);
"""


def get_db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.executescript(SCHEMA_SQL)
    conn.commit()
    
    # Check if data already loaded
    cursor = conn.execute("SELECT COUNT(*) FROM visa_policies")
    count = cursor.fetchone()[0]
    
    if count == 0:
        load_mock_data(conn)
    
    conn.close()


def load_mock_data(conn: sqlite3.Connection):
    data_path = Path(__file__).parent / "data" / "visa_data.json"
    with open(data_path, "r", encoding="utf-8") as f:
        records = json.load(f)
    
    for r in records:
        conn.execute("""
            INSERT OR REPLACE INTO visa_policies (
                id, origin_country, destination_country, destination_name,
                visa_type, duration_days, duration_days_max,
                cost_amount, cost_currency, cost_note,
                application_method, processing_days,
                income_requirement, income_currency,
                allowed_activities, restrictions, renewal_possible,
                freedom_score, nomad_friendly, cost_of_living, internet_speed,
                source_url, last_verified, data_confidence, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            r["id"],
            r["origin_country"],
            r["destination_country"],
            r["destination_name"],
            r["visa_type"],
            r["duration_days"],
            r.get("duration_days_max"),
            r["cost_amount"],
            r["cost_currency"],
            r.get("cost_note"),
            r["application_method"],
            r.get("processing_days"),
            r.get("income_requirement"),
            r.get("income_currency"),
            json.dumps(r["allowed_activities"]),
            r.get("restrictions"),
            1 if r.get("renewal_possible") else 0,
            r["freedom_score"],
            r.get("nomad_friendly"),
            r.get("cost_of_living"),
            r.get("internet_speed"),
            r.get("source_url"),
            r.get("last_verified"),
            r.get("data_confidence", "mock"),
            r.get("notes"),
        ))
    
    conn.commit()
    print(f"[DB] Loaded {len(records)} visa records.")


def reset_db():
    """Reset database — for testing only."""
    if DB_PATH.exists():
        DB_PATH.unlink()
    init_db()
