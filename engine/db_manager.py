"""
SMART CAMPUS RESOURCE & LAB BOOKING SYSTEM (ETCCMS304)
Relational Database Manager & Execution Engine
Enforces WAL Journaling, Foreign Key Constraints, and Parameterized Queries
"""

import sqlite3
import os
import re

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "campus_resource.db")
SQL_DIR = os.path.join(os.path.dirname(__file__), "..", "sql")

def get_db_connection():
    """Returns a thread-safe connection configured with WAL mode and foreign keys."""
    conn = sqlite3.connect(DB_PATH, timeout=10.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode = WAL;")
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def initialize_database(force=True):
    """Initializes schema, seeds 270+ records, installs views, indexes and triggers."""
    if force and os.path.exists(DB_PATH):
        try:
            os.remove(DB_PATH)
        except PermissionError:
            pass

    conn = get_db_connection()
    cur = conn.cursor()

    print("[*] Initializing Database Schema (DDL)...")
    with open(os.path.join(SQL_DIR, "01_schema_ddl.sql"), "r", encoding="utf-8") as f:
        cur.executescript(f.read())

    print("[*] Seeding 270+ Realistic Master & Transaction Records (DML)...")
    with open(os.path.join(SQL_DIR, "02_seed_data_dml.sql"), "r", encoding="utf-8") as f:
        cur.executescript(f.read())

    print("[*] Installing Relational Views and Composite B-Tree Indexes...")
    with open(os.path.join(SQL_DIR, "04_views_and_indexing.sql"), "r", encoding="utf-8") as f:
        cur.executescript(f.read())

    print("[*] Installing Business Rule Triggers...")
    with open(os.path.join(SQL_DIR, "05_procedures_functions_triggers.sql"), "r", encoding="utf-8") as f:
        raw = f.read()
        sql_triggers = raw.split("/*")[0] # Strip MySQL DELIMITER documentation block
        cur.executescript(sql_triggers)

    conn.commit()
    conn.close()
    print("[+] Database successfully initialized with all constraints active!")

def check_interval_availability(resource_id, start_time, end_time):
    """
    Checks if a resource is available for a requested interval [start_time, end_time).
    Returns (is_available: bool, reason: str)
    """
    conn = get_db_connection()
    cur = conn.cursor()

    # Check maintenance blackout
    cur.execute("""
        SELECT maint_id, issue_category FROM maintenance_records
        WHERE resource_id = ?
          AND status IN ('SCHEDULED', 'IN_PROGRESS')
          AND scheduled_start < ?
          AND (completed_at IS NULL OR completed_at > ?)
    """, (resource_id, end_time, start_time))
    maint = cur.fetchone()
    if maint:
        conn.close()
        return False, f"Resource scheduled for {maint['issue_category']} maintenance"

    # Check interval overlap against active bookings
    cur.execute("""
        SELECT booking_reference, start_time, end_time FROM bookings
        WHERE resource_id = ?
          AND status IN ('APPROVED', 'IN_USE')
          AND start_time < ?
          AND end_time > ?
    """, (resource_id, end_time, start_time))
    collision = cur.fetchone()
    conn.close()

    if collision:
        return False, f"Interval collision with confirmed booking {collision['booking_reference']} ({collision['start_time']} to {collision['end_time']})"

    return True, "Available"

def create_booking_atomic(user_id, resource_id, start_time, end_time, purpose, status="PENDING"):
    """
    Atomically creates a booking request under transaction isolation.
    Returns (success: bool, booking_ref: str, error_msg: str)
    """
    conn = get_db_connection()
    try:
        conn.execute("BEGIN IMMEDIATE;")
        cur = conn.cursor()

        # Generate unique reference
        import random, datetime
        ref = f"BKG-{datetime.datetime.now().strftime('%Y%m%d')}-{random.randint(1000, 9999)}"

        cur.execute("""
            INSERT INTO bookings (
                booking_reference, requested_by_user_id, resource_id, 
                start_time, end_time, purpose, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?);
        """, (ref, user_id, resource_id, start_time, end_time, purpose, status))

        conn.commit()
        conn.close()
        return True, ref, "Booking created successfully"
    except sqlite3.IntegrityError as e:
        conn.rollback()
        conn.close()
        return False, None, str(e)
    except Exception as e:
        conn.rollback()
        conn.close()
        return False, None, str(e)

def demonstrate_sqli_defense(test_email_input):
    """
    Directly demonstrates vulnerable dynamic concatenation vs secure parameterized execution.
    Returns comparison dict.
    """
    conn = get_db_connection()
    cur = conn.cursor()

    # 1. Vulnerable execution using string concatenation
    vulnerable_sql = f"SELECT user_id, institutional_id, full_name, email, account_status FROM users WHERE email = '{test_email_input}'"
    vulnerable_results = []
    vulnerable_error = None
    try:
        # Note: SQLite executescript allows multiple statements; execute runs single statement
        cur.execute(vulnerable_sql)
        vulnerable_results = [dict(row) for row in cur.fetchall()]
    except Exception as e:
        vulnerable_error = str(e)

    # 2. Secure Parameterized execution
    secure_sql = "SELECT user_id, institutional_id, full_name, email, account_status FROM users WHERE email = ?"
    secure_results = []
    secure_error = None
    try:
        cur.execute(secure_sql, (test_email_input,))
        secure_results = [dict(row) for row in cur.fetchall()]
    except Exception as e:
        secure_error = str(e)

    conn.close()
    return {
        "input_payload": test_email_input,
        "vulnerable_sql": vulnerable_sql,
        "vulnerable_match_count": len(vulnerable_results),
        "vulnerable_rows": vulnerable_results[:3], # Sample
        "vulnerable_error": vulnerable_error,
        "secure_sql": secure_sql,
        "secure_match_count": len(secure_results),
        "secure_rows": secure_results,
        "secure_error": secure_error
    }

if __name__ == "__main__":
    initialize_database()
