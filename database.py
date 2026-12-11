import sqlite3
from pathlib import Path
from datetime import datetime, timezone

SCHEMA = """
CREATE TABLE IF NOT EXISTS reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    type TEXT NOT NULL CHECK(type IN ('lost', 'found')),
    item_name TEXT NOT NULL,
    category TEXT NOT NULL,
    location TEXT NOT NULL,
    description TEXT NOT NULL,
    reporter_name TEXT NOT NULL,
    contact TEXT NOT NULL,
    created_at TEXT NOT NULL,
    match_count INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_reports_type ON reports(type);
CREATE INDEX IF NOT EXISTS idx_reports_category ON reports(category);
"""


def connect(db_path):
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db(db_path):
    with connect(db_path) as connection:
        connection.executescript(SCHEMA)


def row_to_dict(row):
    if row is None:
        return None
    return dict(row)


def create_report(db_path, data):
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with connect(db_path) as connection:
        cursor = connection.execute(
            """INSERT INTO reports
            (type, item_name, category, location, description, reporter_name, contact, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (data["type"], data["item_name"], data["category"], data["location"],
             data["description"], data["reporter_name"], data["contact"], now)
        )
        return cursor.lastrowid


def list_reports(db_path, kind="", category="", location="", search=""):
    sql = "SELECT * FROM reports WHERE 1=1"
    values = []
    if kind:
        sql += " AND type = ?"
        values.append(kind)
    if category:
        sql += " AND category = ?"
        values.append(category)
    if location:
        sql += " AND location LIKE ?"
        values.append(f"%{location}%")
    if search:
        sql += """ AND (item_name LIKE ? OR description LIKE ? OR location LIKE ?
                   OR category LIKE ?)"""
        term = f"%{search}%"
        values.extend([term, term, term, term])
    sql += " ORDER BY id DESC LIMIT 100"
    with connect(db_path) as connection:
        return [row_to_dict(row) for row in connection.execute(sql, values).fetchall()]


def get_report(db_path, report_id):
    with connect(db_path) as connection:
        return row_to_dict(connection.execute(
            "SELECT * FROM reports WHERE id = ?", (report_id,)
        ).fetchone())


def update_match_count(db_path, report_id, count):
    with connect(db_path) as connection:
        connection.execute("UPDATE reports SET match_count = ? WHERE id = ?", (count, report_id))


def seed_demo_data(db_path):
    """Add a small, fictional starter board only when the database is empty."""
    with connect(db_path) as connection:
        count = connection.execute("SELECT COUNT(*) FROM reports").fetchone()[0]
    if count:
        return
    samples = [
        {"type":"lost", "item_name":"Navy blue backpack", "category":"Bags", "location":"Central library", "description":"Navy backpack with a small orange keychain on the front zip.", "reporter_name":"Mira", "contact":"mira.demo@example.com"},
        {"type":"found", "item_name":"Blue steel water bottle", "category":"Other", "location":"Library reading room", "description":"Blue steel bottle with a mountain sticker near the base.", "reporter_name":"Arjun", "contact":"arjun.demo@example.com"},
        {"type":"lost", "item_name":"Silver wireless earbuds case", "category":"Electronics", "location":"Main cafeteria", "description":"Small silver earbuds charging case, no earbuds inside.", "reporter_name":"Sam", "contact":"sam.demo@example.com"},
        {"type":"found", "item_name":"Black umbrella", "category":"Other", "location":"East gate security desk", "description":"Compact black folding umbrella left near the entrance.", "reporter_name":"Nisha", "contact":"nisha.demo@example.com"},
        {"type":"lost", "item_name":"Set of two brass keys", "category":"Keys", "location":"Sports complex", "description":"Two brass keys on a plain round metal ring.", "reporter_name":"Dev", "contact":"dev.demo@example.com"},
        {"type":"found", "item_name":"Two keys on metal ring", "category":"Keys", "location":"Sports centre reception", "description":"Pair of brass keys attached to a simple metal ring.", "reporter_name":"Ira", "contact":"ira.demo@example.com"}
    ]
    for sample in samples:
        create_report(db_path, sample)
