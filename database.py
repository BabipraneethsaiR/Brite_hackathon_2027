import sqlite3
import json
import os
from datetime import datetime

DB_FILE = "caseflow.db"

def get_connection():
    """Connect to the SQLite database."""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Create database tables if they do not exist."""
    conn = get_connection()
    cursor = conn.cursor()

    # Table for storing referrals
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS referrals (
        referral_id TEXT PRIMARY KEY,
        resident_name TEXT,
        program_type TEXT,
        referral_source TEXT,
        priority TEXT,
        notes TEXT,
        created_at TEXT
    )
    """)

    # Table for storing household members
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS households (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        referral_id TEXT,
        name TEXT,
        age INTEGER,
        relationship TEXT
    )
    """)

    # Table for storing triage recommendations
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS triage_results (
        referral_id TEXT PRIMARY KEY,
        recommendation TEXT,
        urgency_score INTEGER,
        reasoning TEXT,
        created_at TEXT
    )
    """)

    # Table for human handoff packages
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS handoffs (
        referral_id TEXT PRIMARY KEY,
        reason TEXT,
        assigned_queue TEXT,
        summary TEXT,
        created_at TEXT
    )
    """)

    # Table for audit logs
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS audit_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        referral_id TEXT,
        agent TEXT,
        action TEXT,
        result TEXT,
        timestamp TEXT
    )
    """)

    conn.commit()
    conn.close()

def log_action(referral_id: str, agent: str, action: str, result):
    """Log an agent action to the audit_logs table."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Convert dict or list result to JSON string for storage
    result_str = json.dumps(result) if isinstance(result, (dict, list)) else str(result)
    timestamp = datetime.now().isoformat()

    cursor.execute("""
    INSERT INTO audit_logs (referral_id, agent, action, result, timestamp)
    VALUES (?, ?, ?, ?, ?)
    """, (referral_id, agent, action, result_str, timestamp))

    conn.commit()
    conn.close()

def seed_database():
    """Seed sample data from data/referrals.json and data/households.json."""
    init_db()
    conn = get_connection()
    cursor = conn.cursor()

    # Check if data is already seeded
    cursor.execute("SELECT COUNT(*) FROM referrals")
    if cursor.fetchone()[0] > 0:
        conn.close()
        return

    # Seed referrals
    referrals_file = os.path.join("data", "referrals.json")
    if os.path.exists(referrals_file):
        with open(referrals_file, "r") as f:
            referrals = json.load(f)
            for ref in referrals:
                cursor.execute("""
                INSERT INTO referrals (referral_id, resident_name, program_type, referral_source, priority, notes, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (ref["referral_id"], ref["resident_name"], ref["program_type"], ref["referral_source"], ref["priority"], ref["notes"], ref["created_at"]))

    # Seed households
    households_file = os.path.join("data", "households.json")
    if os.path.exists(households_file):
        with open(households_file, "r") as f:
            households = json.load(f)
            for item in households:
                ref_id = item["referral_id"]
                for member in item["members"]:
                    cursor.execute("""
                    INSERT INTO households (referral_id, name, age, relationship)
                    VALUES (?, ?, ?, ?)
                    """, (ref_id, member["name"], member["age"], member["relationship"]))

    conn.commit()
    conn.close()
