import sqlite3
import json

def create_connection():
    conn = sqlite3.connect('companies.db')
    return conn

def initialize_database():
    with create_connection() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS companies (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                website TEXT UNIQUE NOT NULL,
                signals TEXT,
                verdict TEXT,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

def save_company(name, website, signals):
    website = website.strip().rstrip('/')
    with create_connection() as db:
        db.execute("""
            INSERT INTO companies (name, website, signals)
            VALUES (?, ?, ?)
            ON CONFLICT(website) DO UPDATE SET
                name=excluded.name,
                signals=excluded.signals,
                updated_at=CURRENT_TIMESTAMP
            """, (name, website, json.dumps(signals)))

def save_verdict(website: str, verdict: dict):
    website = website.strip().rstrip("/")

    with create_connection() as db:
        cursor = db.execute("""
            UPDATE companies
            SET verdict = ?, updated_at = CURRENT_TIMESTAMP
            WHERE website = ?
        """, (json.dumps(verdict), website))

        if cursor.rowcount == 0:
            raise ValueError("Company not found in database")