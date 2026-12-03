import json
import sqlite3
from datetime import datetime, timezone

DB_PATH = "tracker.db"


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row      # lets us read columns by name
    return conn


def init_db():
    conn = connect()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS postings (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            company    TEXT NOT NULL,
            role       TEXT NOT NULL,
            verdict    TEXT NOT NULL,
            status     TEXT NOT NULL DEFAULT 'Not started',
            details    TEXT NOT NULL,   -- the full check result, stored as JSON
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def add_posting(result: dict) -> int:
    conn = connect()
    cur = conn.execute(
        "INSERT INTO postings (company, role, verdict, details, created_at) VALUES (?, ?, ?, ?, ?)",
        (result["posting"]["company"], result["posting"]["role"], result["verdict"],
         json.dumps(result), datetime.now(timezone.utc).isoformat()),
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return new_id


def list_postings() -> list[dict]:
    conn = connect()
    rows = conn.execute("SELECT * FROM postings ORDER BY created_at DESC").fetchall()
    conn.close()
    return [
        {"id": r["id"], "company": r["company"], "role": r["role"], "verdict": r["verdict"],
         "status": r["status"], "created_at": r["created_at"], "details": json.loads(r["details"])}
        for r in rows
    ]


def update_status(posting_id: int, status: str) -> bool:
    conn = connect()
    cur = conn.execute("UPDATE postings SET status = ? WHERE id = ?", (status, posting_id))
    conn.commit()
    conn.close()
    return cur.rowcount > 0             # False if no posting had that id


def delete_posting(posting_id: int) -> bool:
    conn = connect()
    cur = conn.execute("DELETE FROM postings WHERE id = ?", (posting_id,))
    conn.commit()
    conn.close()
    return cur.rowcount > 0