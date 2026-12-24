"""Small local SQLite persistence layer."""
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[1] / "muse_lab.db"


def connect(db_path: Path | str = DB_PATH):
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("""
        CREATE TABLE IF NOT EXISTS cases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            category TEXT NOT NULL,
            prompt TEXT NOT NULL,
            context TEXT DEFAULT '',
            goal TEXT DEFAULT '',
            response TEXT DEFAULT '',
            user_rating TEXT DEFAULT '',
            notes TEXT DEFAULT ''
        )
    """)
    conn.commit()
    return conn


def save_case(category, prompt, context, goal, response, user_rating, notes, db_path=DB_PATH):
    with connect(db_path) as conn:
        cur = conn.execute(
            "INSERT INTO cases(created_at,category,prompt,context,goal,response,user_rating,notes) VALUES(?,?,?,?,?,?,?,?)",
            (datetime.now(timezone.utc).isoformat(timespec="seconds"), category, prompt, context, goal, response, user_rating, notes),
        )
        return cur.lastrowid


def load_cases(db_path=DB_PATH):
    with connect(db_path) as conn:
        return [dict(row) for row in conn.execute("SELECT * FROM cases ORDER BY id DESC").fetchall()]
