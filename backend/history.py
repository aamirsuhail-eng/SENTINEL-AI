import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "data" / "sentinel_history.db"

def initialize_database():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS scans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                input_text TEXT NOT NULL,
                scan_type TEXT NOT NULL,
                classification TEXT NOT NULL,
                risk_score INTEGER NOT NULL,
                timestamp TEXT NOT NULL,
                result_json TEXT
            )
        """)
        # Safe migration for an existing database created by an earlier version.
        columns = {row[1] for row in conn.execute("PRAGMA table_info(scans)")}
        if "result_json" not in columns:
            conn.execute("ALTER TABLE scans ADD COLUMN result_json TEXT")

def save_scan(input_text, scan_type, classification, risk_score, result=None):
    initialize_database()
    timestamp = datetime.now(timezone.utc).isoformat()
    payload = json.dumps(result or {}, ensure_ascii=False)
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.execute("""
            INSERT INTO scans
            (input_text, scan_type, classification, risk_score, timestamp, result_json)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (input_text[:2000], scan_type.upper(), classification,
              int(risk_score), timestamp, payload))
        return cur.lastrowid

def get_history(limit=100, scan_type=None):
    initialize_database()
    query = "SELECT * FROM scans"
    params = []
    if scan_type:
        query += " WHERE scan_type = ?"
        params.append(scan_type.upper())
    query += " ORDER BY id DESC LIMIT ?"
    params.append(max(1, min(int(limit), 500)))
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(query, params).fetchall()
    records = []
    for row in rows:
        item = dict(row)
        try:
            item["result"] = json.loads(item.pop("result_json") or "{}")
        except (TypeError, json.JSONDecodeError):
            item["result"] = {}
        records.append(item)
    return records

def clear_history():
    initialize_database()
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("DELETE FROM scans")
