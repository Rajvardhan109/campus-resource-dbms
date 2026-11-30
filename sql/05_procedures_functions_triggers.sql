-- ============================================================================
-- SMART CAMPUS RESOURCE & LAB BOOKING SYSTEM (ETCCMS304)
-- ADVANCED PROCEDURES, FUNCTIONS & TRIGGERS (CO3 Alignment)
-- Demonstrating Automated Business Rules, Triggers, Functions & Procedures
-- ============================================================================

-- ============================================================================
-- SECTION 1: DATABASE ENGINE TRIGGERS (Active in SQLite / PostgreSQL / MySQL)
-- ============================================================================

-- Drop triggers if already existing
DROP TRIGGER IF EXISTS trg_prevent_double_booking_insert;
DROP TRIGGER IF EXISTS trg_prevent_double_booking_update;
DROP TRIGGER IF EXISTS trg_audit_booking_cancellation;
DROP TRIGGER IF EXISTS trg_validate_maintenance_blackout;

-- Trigger 1: Temporal Overlap Prevention on INSERT (BR-02)
-- Enforces interval invariant: NOT (S_new < E_exist AND S_exist < E_new)
CREATE TRIGGER trg_prevent_double_booking_insert
BEFORE INSERT ON bookings
FOR EACH ROW
WHEN NEW.status IN ('APPROVED', 'IN_USE')
BEGIN
    SELECT RAISE(ABORT, 'COLLISION ERROR: Resource is already booked for an overlapping time interval.')
    WHERE EXISTS (
        SELECT 1 FROM bookings b
        WHERE b.resource_id = NEW.resource_id
          AND b.status IN ('APPROVED', 'IN_USE')
          AND b.start_time < NEW.end_time
          AND b.end_time > NEW.start_time
    );
END;

-- Trigger 2: Temporal Overlap Prevention on UPDATE (BR-02)
CREATE TRIGGER trg_prevent_double_booking_update
BEFORE UPDATE OF status, start_time, end_time ON bookings
FOR EACH ROW
WHEN NEW.status IN ('APPROVED', 'IN_USE')
BEGIN
    SELECT RAISE(ABORT, 'COLLISION ERROR: Updating booking causes an interval collision with an existing approved reservation.')
    WHERE EXISTS (
        SELECT 1 FROM bookings b
        WHERE b.resource_id = NEW.resource_id
          AND b.booking_id <> NEW.booking_id
          AND b.status IN ('APPROVED', 'IN_USE')
          AND b.start_time < NEW.end_time
          AND b.end_time > NEW.start_time
    );
END;

-- Trigger 3: Maintenance Blackout Enforcement (BR-03)
-- Prevents booking a resource that is scheduled for downtime
CREATE TRIGGER trg_validate_maintenance_blackout
BEFORE INSERT ON bookings
FOR EACH ROW
BEGIN
    SELECT RAISE(ABORT, 'MAINTENANCE BLACKOUT ERROR: Resource is scheduled for technical maintenance during this period.')
    WHERE EXISTS (
        SELECT 1 FROM maintenance_records m
        WHERE m.resource_id = NEW.resource_id
          AND m.status IN ('SCHEDULED', 'IN_PROGRESS')
          AND m.scheduled_start < NEW.end_time
          AND COALESCE(m.completed_at, '2099-12-31') > NEW.start_time
    );
END;

-- Trigger 4: Automated Cancellation Audit Trail Logging (BR-11)
-- Automatically inserts an immutable audit log when a booking is revoked
CREATE TRIGGER trg_audit_booking_cancellation
AFTER UPDATE OF status ON bookings
FOR EACH ROW
WHEN NEW.status = 'CANCELLED' AND OLD.status <> 'CANCELLED'
BEGIN
    INSERT INTO cancellation_audit (
        booking_id,
        cancelled_by_user_id,
        reason,
        prior_status,
        cancelled_at
    ) VALUES (
        NEW.booking_id,
        NEW.requested_by_user_id,
        'Auto-audited cancellation transition from ' || OLD.status || ' to CANCELLED',
        OLD.status,
        CURRENT_TIMESTAMP
    );
END;


-- ============================================================================
-- SECTION 2: STORED PROCEDURES & FUNCTIONS (Standard SQL / MySQL / PL-SQL)
-- Presented for Enterprise Deployment & University Portal Submission
-- ============================================================================

/*
-- [MySQL / MariaDB Dialect]
DELIMITER //

-- Procedure 1: Atomic Reservation with Role Quota and Collision Check
CREATE PROCEDURE sp_reserve_campus_resource(
    IN  p_user_id       INT,
    IN  p_resource_id   INT,
    IN  p_start_time    DATETIME,
    IN  p_end_time      DATETIME,
    IN  p_purpose       TEXT,
    OUT p_booking_ref   VARCHAR(32),
    OUT p_result_code   VARCHAR(16),
    OUT p_message       VARCHAR(255)
)
BEGIN
    DECLARE v_role_max_hrs INT;
    DECLARE v_requested_hrs DECIMAL(5,2);
    DECLARE v_collision_cnt INT;
    DECLARE v_maint_cnt INT;
    DECLARE v_ref VARCHAR(32);

    -- Compute duration
    SET v_requested_hrs = TIMESTAMPDIFF(MINUTE, p_start_time, p_end_time) / 60.0;

    -- Step 1: Validate User Role Quota (BR-04)
    SELECT ur.max_booking_duration_hrs INTO v_role_max_hrs
    FROM users u
    JOIN user_roles ur ON u.role_id = ur.role_id
    WHERE u.user_id = p_user_id;

    IF v_requested_hrs > v_role_max_hrs THEN
        SET p_result_code = 'QUOTA_EXCEEDED';
        SET p_message = CONCAT('Requested duration exceeds maximum allowed: ', v_role_max_hrs, ' hours.');
    ELSE
        -- Step 2: Check for interval collisions (BR-02)
        SELECT COUNT(*) INTO v_collision_cnt
        FROM bookings
        WHERE resource_id = p_resource_id
          AND status IN ('APPROVED', 'IN_USE')
          AND start_time < p_end_time
          AND end_time > p_start_time;

        -- Step 3: Check maintenance blackout (BR-03)
        SELECT COUNT(*) INTO v_maint_cnt
        FROM maintenance_records
        WHERE resource_id = p_resource_id
          AND status IN ('SCHEDULED', 'IN_PROGRESS')
          AND scheduled_start < p_end_time
          AND (completed_at IS NULL OR completed_at > p_start_time);

        IF v_collision_cnt > 0 THEN
            SET p_result_code = 'INTERVAL_COLLISION';
            SET p_message = 'Resource already booked during requested time slot.';
        ELSEIF v_maint_cnt > 0 THEN
            SET p_result_code = 'MAINTENANCE_DOWNTIME';
            SET p_message = 'Resource is undergoing scheduled maintenance.';
        ELSE
            -- Generate unique booking reference
            SET v_ref = CONCAT('BKG-', DATE_FORMAT(NOW(), '%Y%m%d'), '-', LPAD(FLOOR(RAND() * 9999), 4, '0'));
            
            INSERT INTO bookings (booking_reference, requested_by_user_id, resource_id, start_time, end_time, purpose, status)
            VALUES (v_ref, p_user_id, p_resource_id, p_start_time, p_end_time, p_purpose, 'PENDING');

            SET p_booking_ref = v_ref;
            SET p_result_code = 'SUCCESS';
            SET p_message = 'Booking request successfully placed with PENDING status.';
        END IF;
    END IF;
END //


-- Procedure 2: Approval Decision Workflow with Audit Transition
CREATE PROCEDURE sp_process_approval_with_escalation(
    IN  p_booking_id    INT,
    IN  p_reviewer_id   INT,
    IN  p_decision      VARCHAR(16),
    IN  p_remarks       TEXT,
    OUT p_status        VARCHAR(16)
)
BEGIN
    DECLARE v_can_approve INT;

    -- Verify reviewer has approval rights
    SELECT ur.can_approve INTO v_can_approve
    FROM users u
    JOIN user_roles ur ON u.role_id = ur.role_id
    WHERE u.user_id = p_reviewer_id;

    IF v_can_approve = 0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Unauthorized: User role lacks approval privileges.';
    END IF;

    START TRANSACTION;
        -- Insert approval decision
        INSERT INTO booking_approvals (booking_id, reviewed_by_user_id, decision, remarks, decided_at)
        VALUES (p_booking_id, p_reviewer_id, p_decision, p_remarks, NOW());

        -- Update booking record state
        UPDATE bookings
        SET status = p_decision,
            updated_at = NOW()
        WHERE booking_id = p_booking_id;

        SET p_status = p_decision;
    COMMIT;
END //


-- Function 1: Calculate Resource Utilization Percentage
CREATE FUNCTION fn_calculate_resource_utilization(
    p_resource_id INT,
    p_start_date  DATETIME,
    p_end_date    DATETIME
) RETURNS DECIMAL(5,2)
DETERMINISTIC
BEGIN
    DECLARE v_total_booked_hours DECIMAL(10,2);
    DECLARE v_total_period_hours DECIMAL(10,2);
    DECLARE v_utilization_pct DECIMAL(5,2);

    SET v_total_period_hours = TIMESTAMPDIFF(HOUR, p_start_date, p_end_date);
    
    IF v_total_period_hours <= 0 THEN
        RETURN 0.00;
    END IF;

    SELECT COALESCE(SUM(TIMESTAMPDIFF(MINUTE, start_time, end_time) / 60.0), 0.0)
    INTO v_total_booked_hours
    FROM bookings
    WHERE resource_id = p_resource_id
      AND status = 'COMPLETED'
      AND start_time >= p_start_date
      AND end_time <= p_end_date;

    SET v_utilization_pct = (v_total_booked_hours / v_total_period_hours) * 100.0;
    RETURN ROUND(v_utilization_pct, 2);
END //

DELIMITER ;
*/
