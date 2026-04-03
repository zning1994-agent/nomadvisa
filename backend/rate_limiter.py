"""
Simple rate limiter — tracks daily search usage per user in SQLite.
Free tier: 5 searches per day.
"""
from datetime import datetime, timezone, date
from typing import Tuple

from database import get_db


DAILY_LIMIT = 5


def get_usage(user_id: int) -> Tuple[int, int, int]:
    """
    Returns (searches_today, limit, remaining).
    """
    today = date.today().isoformat()
    conn = get_db()
    row = conn.execute(
        "SELECT search_count FROM search_usage WHERE user_id = ? AND search_date = ?",
        (user_id, today),
    ).fetchone()
    conn.close()
    
    searches = row["search_count"] if row else 0
    remaining = max(0, DAILY_LIMIT - searches)
    return searches, DAILY_LIMIT, remaining


def increment_usage(user_id: int) -> Tuple[int, int, int]:
    """
    Increment search count for today. Returns updated usage tuple.
    """
    today = date.today().isoformat()
    conn = get_db()
    
    existing = conn.execute(
        "SELECT id, search_count FROM search_usage WHERE user_id = ? AND search_date = ?",
        (user_id, today),
    ).fetchone()
    
    if existing:
        new_count = existing["search_count"] + 1
        conn.execute(
            "UPDATE search_usage SET search_count = ? WHERE id = ?",
            (new_count, existing["id"]),
        )
    else:
        new_count = 1
        conn.execute(
            "INSERT INTO search_usage (user_id, search_date, search_count) VALUES (?, ?, ?)",
            (user_id, today, new_count),
        )
    
    conn.commit()
    conn.close()
    
    remaining = max(0, DAILY_LIMIT - new_count)
    return new_count, DAILY_LIMIT, remaining


def check_and_increment(user_id: int) -> Tuple[bool, int, int, int]:
    """
    Check if user has quota left; if so, increment and return (True, ...).
    If not, return (False, current_count, limit, 0).
    """
    current, limit, _ = get_usage(user_id)
    if current >= limit:
        return False, current, limit, 0
    new_count, new_limit, remaining = increment_usage(user_id)
    return True, new_count, new_limit, remaining
