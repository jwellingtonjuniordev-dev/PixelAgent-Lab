"""SQLite persistence for MVP 0.2. No external credentials required."""
import os
import sqlite3
from pathlib import Path

DEFAULT_DB = Path(__file__).resolve().parents[2] / "data" / "pixelagent.sqlite3"

def connect():
    path = Path(os.getenv("PIXELAGENT_DB", str(DEFAULT_DB)))
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("""CREATE TABLE IF NOT EXISTS tasks (
        id TEXT PRIMARY KEY, title TEXT NOT NULL, description TEXT NOT NULL,
        status TEXT NOT NULL, created_at TEXT NOT NULL,
        result TEXT, error TEXT, agent_id TEXT
    )""")
    conn.commit()
    return conn

def insert_task(task):
    with connect() as db:
        db.execute("""INSERT INTO tasks(id,title,description,status,created_at,result,error,agent_id)
                      VALUES(:id,:title,:description,:status,:created_at,:result,:error,:agent_id)""", task)

def list_tasks():
    with connect() as db:
        return [dict(row) for row in db.execute("SELECT * FROM tasks ORDER BY created_at DESC")]

def get_task(task_id):
    with connect() as db:
        row=db.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
        return dict(row) if row else None

def claim_task(agent_id="nexus"):
    with connect() as db:
        db.execute("BEGIN IMMEDIATE")
        row=db.execute("SELECT id FROM tasks WHERE status='queued' ORDER BY created_at LIMIT 1").fetchone()
        if row is None:
            return None
        db.execute("UPDATE tasks SET status='running',agent_id=? WHERE id=? AND status='queued'",(agent_id,row["id"]))
        return dict(db.execute("SELECT * FROM tasks WHERE id=?", (row["id"],)).fetchone())

def finish_task(task_id, status, result=None, error=None):
    if status not in ("completed","failed"):
        raise ValueError("Invalid terminal status")
    with connect() as db:
        db.execute("UPDATE tasks SET status=?,result=?,error=? WHERE id=? AND status='running'",
                   (status,result,error,task_id))
