-- ============================================================================
-- SMART CAMPUS RESOURCE & LAB BOOKING SYSTEM (ETCCMS304)
-- VIEWS, INDEXING & QUERY OPTIMIZATION ANALYSIS (CO2 Alignment)
-- Demonstrating Relational Views and B-Tree Indexes with EXPLAIN Optimization
-- ============================================================================

-- Clean existing views
DROP VIEW IF EXISTS vw_sla_breached_approvals;
DROP VIEW IF EXISTS vw_resource_maintenance_health;
DROP VIEW IF EXISTS vw_department_utilization_summary;
DROP VIEW IF EXISTS vw_current_available_resources;

-- ============================================================================
-- 1. RELATIONAL VIEWS
-- ============================================================================

-- View 1: Current Real-Time Resource Availability
-- Exposes clean real-time status of all cataloged labs and high-end equipment
CREATE VIEW vw_current_available_resources AS
SELECT 
    r.resource_id,
    r.resource_tag,
    r.resource_name,
    rt.category AS resource_category,
    l.building,
    l.room_number,
    l.seating_capacity,
    d.dept_code AS controlling_dept,
    CASE 
        WHEN EXISTS (
            SELECT 1 FROM maintenance_records m 
            WHERE m.resource_id = r.resource_id 
              AND m.status IN ('SCHEDULED', 'IN_PROGRESS')
              AND CURRENT_TIMESTAMP BETWEEN m.scheduled_start AND COALESCE(m.completed_at, '2099-12-31')
        ) THEN 'UNDER_MAINTENANCE'
        WHEN EXISTS (
            SELECT 1 FROM bookings b 
            WHERE b.resource_id = r.resource_id 
              AND b.status IN ('APPROVED', 'IN_USE')
              AND CURRENT_TIMESTAMP BETWEEN b.start_time AND b.end_time
        ) THEN 'OCCUPIED'
        ELSE 'AVAILABLE'
    END AS operational_availability
FROM resources r
JOIN resource_types rt ON r.type_id = rt.type_id
JOIN locations l ON r.location_id = l.location_id
JOIN departments d ON r.owning_dept_id = d.dept_id
WHERE r.is_active = 1;


-- View 2: Department Resource Consumption & Metric Summary
CREATE VIEW vw_department_utilization_summary AS
SELECT 
    d.dept_id,
    d.dept_code,
    d.dept_name,
    COUNT(DISTINCT u.user_id) AS registered_stakeholders,
    COUNT(DISTINCT b.booking_id) AS total_lifetime_bookings,
    SUM(CASE WHEN b.status = 'COMPLETED' THEN 1 ELSE 0 END) AS completed_sessions,
    ROUND(COALESCE(SUM(CASE 
        WHEN b.status = 'COMPLETED' 
        THEN (JULIANDAY(b.end_time) - JULIANDAY(b.start_time)) * 24.0 
        ELSE 0.0 
    END), 0.0), 2) AS total_hours_consumed
FROM departments d
LEFT JOIN users u ON d.dept_id = u.dept_id
LEFT JOIN bookings b ON u.user_id = b.requested_by_user_id
GROUP BY d.dept_id, d.dept_code, d.dept_name;


-- View 3: SLA Approval Breach & Unassigned Request Monitor
-- Flags booking requests awaiting coordinator decision beyond 24 hours
CREATE VIEW vw_sla_breached_approvals AS
SELECT 
    b.booking_id,
    b.booking_reference,
    u.full_name AS requester_name,
    u.email AS requester_email,
    r.resource_tag,
    r.resource_name,
    b.start_time,
    b.end_time,
    b.created_at AS request_timestamp,
    ROUND((JULIANDAY(CURRENT_TIMESTAMP) - JULIANDAY(b.created_at)) * 24.0, 2) AS pending_duration_hours,
    CASE 
        WHEN (JULIANDAY(CURRENT_TIMESTAMP) - JULIANDAY(b.created_at)) * 24.0 > 24.0 THEN 'CRITICAL_SLA_BREACH'
        WHEN (JULIANDAY(CURRENT_TIMESTAMP) - JULIANDAY(b.created_at)) * 24.0 > 12.0 THEN 'WARNING_SLA_APPROACHING'
        ELSE 'WITHIN_SLA'
    END AS sla_urgency_tier
FROM bookings b
JOIN users u ON b.requested_by_user_id = u.user_id
JOIN resources r ON b.resource_id = r.resource_id
WHERE b.status = 'PENDING';


-- View 4: Resource Maintenance & Reliability Health
CREATE VIEW vw_resource_maintenance_health AS
SELECT 
    r.resource_id,
    r.resource_tag,
    r.resource_name,
    d.dept_code,
    COUNT(m.maint_id) AS total_incidents,
    SUM(CASE WHEN m.status = 'RESOLVED' THEN 1 ELSE 0 END) AS resolved_incidents,
    SUM(CASE WHEN m.status IN ('SCHEDULED', 'IN_PROGRESS') THEN 1 ELSE 0 END) AS active_downtimes,
    COALESCE(SUM(m.repair_cost), 0.00) AS total_expenditure_incurred
FROM resources r
JOIN departments d ON r.owning_dept_id = d.dept_id
LEFT JOIN maintenance_records m ON r.resource_id = m.resource_id
GROUP BY r.resource_id, r.resource_tag, r.resource_name, d.dept_code;


-- ============================================================================
-- 2. PERFORMANCE INDEXING STRATEGY (B-Tree Indexes)
-- ============================================================================

-- Index 1: Composite B-Tree index for interval collision lookups
-- Crucial for BR-02: O(log N) search on (resource_id, start_time, end_time)
CREATE INDEX IF NOT EXISTS idx_bookings_res_interval 
ON bookings (resource_id, start_time, end_time, status);

-- Index 2: Index on booking status and creation for queue processing & SLA
CREATE INDEX IF NOT EXISTS idx_bookings_status_created 
ON bookings (status, created_at);

-- Index 3: Index for user lookup by role and department
CREATE INDEX IF NOT EXISTS idx_users_dept_role 
ON users (dept_id, role_id);

-- Index 4: Maintenance lookup index
CREATE INDEX IF NOT EXISTS idx_maint_res_status 
ON maintenance_records (resource_id, status, scheduled_start);


-- ============================================================================
-- 3. EXPLAIN QUERY PLAN BENCHMARK DEMONSTRATION
-- ============================================================================

-- Query to be optimized: Interval conflict lookup for Turing Lab-305
-- With idx_bookings_res_interval active, SQLite utilizes 'SEARCH bookings USING COVERING INDEX'
-- avoiding an expensive full table scan (SCAN bookings).
EXPLAIN QUERY PLAN
SELECT booking_id, booking_reference, status
FROM bookings
WHERE resource_id = 1
  AND status IN ('APPROVED', 'IN_USE')
  AND start_time < '2026-12-01 14:00:00'
  AND end_time > '2026-12-01 12:00:00';
