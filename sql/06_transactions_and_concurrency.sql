-- ============================================================================
-- SMART CAMPUS RESOURCE & LAB BOOKING SYSTEM (ETCCMS304)
-- TRANSACTIONS, ACID DEMONSTRATION & CONCURRENCY (CO3 Alignment)
-- Demonstrating COMMIT, ROLLBACK, SAVEPOINT, and Two-Session Concurrency Control
-- ============================================================================

-- ============================================================================
-- SCENARIO 1: ATOMIC MULTI-STEP TRANSACTION WITH SUCCESSFUL COMMIT
-- ============================================================================
-- Demonstrates Atomicity & Consistency:
-- A faculty member reserves Ada Lovelace AI Supercomputing Cluster (resource_id=4)
-- Step 1: Insert booking record
-- Step 2: Auto-record supervisor endorsement
-- Step 3: Atomic commit ensuring no orphaned reservations exist

BEGIN TRANSACTION;

-- Step 1: Insert reservation
INSERT INTO bookings (
    booking_reference,
    requested_by_user_id,
    resource_id,
    start_time,
    end_time,
    purpose,
    status
) VALUES (
    'BKG-TXN-SUCCESS-001',
    14, -- Dr. Rohan Chawla (Faculty)
    4,  -- Ada Lovelace Supercomputing Cluster
    '2026-12-11 09:00:00',
    '2026-12-11 15:00:00',
    'High-throughput Protein Folding Molecular Dynamics',
    'APPROVED'
);

-- Step 2: Insert approval audit record linked to the new booking
INSERT INTO booking_approvals (
    booking_id,
    reviewed_by_user_id,
    decision,
    remarks,
    decided_at
) VALUES (
    (SELECT booking_id FROM bookings WHERE booking_reference = 'BKG-TXN-SUCCESS-001'),
    4,  -- Dr. Pradeep K. Verma (HOD AI & DS)
    'APPROVED',
    'Principal Investigator sponsored research grant approved.',
    CURRENT_TIMESTAMP
);

-- Commit transaction atomically
COMMIT;


-- ============================================================================
-- SCENARIO 2: TRANSACTION FAILURE & COMPLETE ROLLBACK
-- ============================================================================
-- Demonstrates Atomicity & Integrity:
-- A student attempts to book a lab beyond allowable constraints.
-- When a failure condition is detected, all operations within the transaction
-- boundary are discarded, leaving the database in its pristine prior state.

BEGIN TRANSACTION;

-- Step 1: Insert student booking
INSERT INTO bookings (
    booking_reference,
    requested_by_user_id,
    resource_id,
    start_time,
    end_time,
    purpose,
    status
) VALUES (
    'BKG-TXN-FAIL-002',
    17, -- Aarav Patel (Student)
    1,  -- Alan Turing Lab-305
    '2026-12-12 10:00:00',
    '2026-12-12 18:00:00', -- 8 hours requested (Student quota is max 4 hours!)
    'Autonomous Agent Hackathon Sprint',
    'PENDING'
);

-- Integrity Check: Check role quota rule (BR-04)
-- In application logic or procedure, this triggers a ROLLBACK:
ROLLBACK;

-- Verification: The booking reference BKG-TXN-FAIL-002 does NOT exist in table!
SELECT COUNT(*) AS should_be_zero 
FROM bookings 
WHERE booking_reference = 'BKG-TXN-FAIL-002';


-- ============================================================================
-- SCENARIO 3: MULTI-STEP OPERATION WITH SAVEPOINT
-- ============================================================================
-- Demonstrates Granular Partial Rollback:
-- 1. Reserve seminar hall
-- 2. Create SAVEPOINT before requesting premium AV technician support
-- 3. If specialized equipment assignment fails, rollback to savepoint
--    preserving the primary hall reservation without failing the entire request.

BEGIN TRANSACTION;

-- Step 1: Primary Booking
INSERT INTO bookings (
    booking_reference,
    requested_by_user_id,
    resource_id,
    start_time,
    end_time,
    purpose,
    status
) VALUES (
    'BKG-TXN-SAVEPOINT-003',
    10, -- Prof. Sunita Deshmukh
    3,  -- Turing Memorial Seminar Hall
    '2026-12-15 14:00:00',
    '2026-12-15 17:00:00',
    'ACM Student Chapter Workshop on Distributed Ledger Systems',
    'PENDING'
);

-- Define Savepoint
SAVEPOINT sp_after_hall_booking;

-- Step 2: Attempt secondary add-on (portable projector allocation)
-- Suppose the add-on portable projector is already booked or defective:
-- We rollback to savepoint rather than losing the entire hall reservation.
ROLLBACK TO SAVEPOINT sp_after_hall_booking;

-- Release savepoint and commit master hall reservation
RELEASE SAVEPOINT sp_after_hall_booking;
COMMIT;


-- ============================================================================
-- SCENARIO 4: TWO-SESSION CONCURRENCY EXPERIMENT & LOCKING PROTOCOL
-- ============================================================================
-- The Problem (BR-02 & Course Challenge):
-- Two users concurrently submit reservations for Lab-305:
-- User A requests: 10:00 - 12:00
-- User B requests: 11:00 - 13:00 (Overlapping with User A!)
--
-- Session 1 Execution:
--   SET TRANSACTION ISOLATION LEVEL SERIALIZABLE;
--   BEGIN TRANSACTION;
--   SELECT * FROM bookings WHERE resource_id = 1 AND status = 'APPROVED' ... FOR UPDATE;
--   INSERT INTO bookings VALUES (..., '10:00:00', '12:00:00', 'APPROVED');
--   -- (Session 1 holds exclusive lock)
--
-- Session 2 Execution (Concurrent):
--   SET TRANSACTION ISOLATION LEVEL SERIALIZABLE;
--   BEGIN TRANSACTION;
--   SELECT * FROM bookings WHERE resource_id = 1 ... FOR UPDATE; -- BLOCKS or waits
--   INSERT INTO bookings VALUES (..., '11:00:00', '13:00:00', 'APPROVED');
--   -- Session 2 receives INTERVAL_COLLISION_EXCEPTION and issues ROLLBACK.
--
-- Session 1 COMMITS.
-- Outcome: Exactly one reservation succeeds; lost updates and double bookings are mathematically impossible.
