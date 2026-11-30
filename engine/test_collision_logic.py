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

cur = conn.cursor()

# Booking 4 is on resource 4: 2026-11-06 10:00:00 to 2026-11-06 16:00:00 (COMPLETED)
# Let's insert an APPROVED booking on resource 5 (no maintenance):
cur.execute('''
    INSERT INTO bookings (booking_reference, requested_by_user_id, resource_id, start_time, end_time, purpose, status)
    VALUES ('BKG-TEST-BASE', 10, 5, '2026-12-05 10:00:00', '2026-12-05 14:00:00', 'Base Booking', 'APPROVED')
''')

# Now attempt overlapping booking on resource 5: 12:00:00 to 16:00:00
print("\nTesting interval collision trigger on Resource 5 (Base: 10:00-14:00, Test: 12:00-16:00)...")
try:
    cur.execute('''
        INSERT INTO bookings (booking_reference, requested_by_user_id, resource_id, start_time, end_time, purpose, status)
        VALUES ('BKG-TEST-OVERLAP', 17, 5, '2026-12-05 12:00:00', '2026-12-05 16:00:00', 'Overlap Attempt', 'APPROVED')
    ''')
    print("FAILED: Collision allowed!")
except sqlite3.IntegrityError as e:
    print(f"PASSED: Collision blocked by trigger -> {e}")

# Now attempt non-overlapping booking: 14:00:00 to 16:00:00 -> MUST SUCCEED!
print("\nTesting adjacent non-overlapping booking on Resource 5 (14:00-16:00)...")
try:
    cur.execute('''
        INSERT INTO bookings (booking_reference, requested_by_user_id, resource_id, start_time, end_time, purpose, status)
        VALUES ('BKG-TEST-ADJACENT', 17, 5, '2026-12-05 14:00:00', '2026-12-05 16:00:00', 'Adjacent Booking', 'APPROVED')
    ''')
    print("PASSED: Adjacent non-overlapping booking accepted!")
except sqlite3.IntegrityError as e:
    print(f"FAILED: Adjacent booking rejected -> {e}")

conn.close()
