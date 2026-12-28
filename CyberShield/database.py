import sqlite3
import json
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "database" / "cybershield.db"

def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS scans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                scan_type TEXT NOT NULL,
                content TEXT NOT NULL,
                risk TEXT NOT NULL,
                score INTEGER NOT NULL,
                result_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

def save_scan(scan_type, content, result):
    created = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with connect() as conn:
        cur = conn.execute(
            "INSERT INTO scans (scan_type, content, risk, score, result_json, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (scan_type, content[:12000], result["risk"], result["score"], json.dumps(result), created)
        )
        return cur.lastrowid

def get_scans(limit=50):
    with connect() as conn:
        rows = conn.execute(
            "SELECT id, scan_type, content, risk, score, created_at FROM scans ORDER BY id DESC LIMIT ?",
            (limit,)
        ).fetchall()
    return [dict(row) for row in rows]

def delete_scan(scan_id):
    with connect() as conn:
        cur = conn.execute("DELETE FROM scans WHERE id = ?", (scan_id,))
        return cur.rowcount > 0
