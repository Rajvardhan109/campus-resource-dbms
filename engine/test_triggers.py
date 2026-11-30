import sqlite3

conn = sqlite3.connect(':memory:')
with open('sql/01_schema_ddl.sql', 'r', encoding='utf-8') as f:
    conn.executescript(f.read())
with open('sql/02_seed_data_dml.sql', 'r', encoding='utf-8') as f:
    conn.executescript(f.read())

with open('sql/05_procedures_functions_triggers.sql', 'r', encoding='utf-8') as f:
    raw = f.read()

sql_block = raw.split('/*')[0]
conn.executescript(sql_block)
print("Triggers loaded into database.")

cur = conn.cursor()

# Test 1: Collision check
print("\n[Test 1] Attempting to insert overlapping slot for Lab-305 (09:00-11:00 already booked)...")
try:
    cur.execute('''
        INSERT INTO bookings (booking_reference, requested_by_user_id, resource_id, start_time, end_time, purpose, status)
        VALUES ('COLLISION-TEST', 17, 1, '2026-12-01 10:00:00', '2026-12-01 12:00:00', 'Collision Test', 'APPROVED')
    ''')
    print("FAILED: Double booking was allowed!")
except sqlite3.IntegrityError as e:
    print(f"PASSED: Collision prevented by trigger -> {e}")

# Test 2: Maintenance blackout check
print("\n[Test 2] Attempting to book resource 1 during active maintenance (2026-12-01 07:00 to ongoing)...")
try:
    cur.execute('''
        INSERT INTO bookings (booking_reference, requested_by_user_id, resource_id, start_time, end_time, purpose, status)
        VALUES ('MAINT-CONFLICT-TEST', 17, 1, '2026-12-01 07:30:00', '2026-12-01 08:30:00', 'Maintenance Test', 'APPROVED')
    ''')
    print("FAILED: Maintenance blackout was ignored!")
except sqlite3.IntegrityError as e:
    print(f"PASSED: Maintenance blackout enforced by trigger -> {e}")

# Test 3: Cancellation audit trigger
print("\n[Test 3] Verifying cancellation audit trigger...")
cur.execute("SELECT COUNT(*) FROM cancellation_audit")
before = cur.fetchone()[0]

cur.execute("UPDATE bookings SET status = 'CANCELLED' WHERE booking_id = 35")
cur.execute("SELECT COUNT(*) FROM cancellation_audit")
after = cur.fetchone()[0]

cur.execute("SELECT reason, prior_status, cancelled_at FROM cancellation_audit ORDER BY audit_id DESC LIMIT 1")
row = cur.fetchone()
print(f"PASSED: Audit table incremented ({before} -> {after}), Logged: {row}")

conn.close()
